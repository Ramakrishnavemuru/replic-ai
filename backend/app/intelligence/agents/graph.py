"""One LangGraph superstep per transaction, with an application SQL checkpoint at the boundary."""

from contextvars import ContextVar
from time import monotonic
import logging
import json
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from sqlalchemy import select
from sqlalchemy.exc import OperationalError, IntegrityError
from sqlalchemy.orm.exc import StaleDataError
from fastapi import HTTPException
from ... import db
from .. import indexing
from ..lab_models import Execution
from ..protocol import require
from . import reports
from .core import Shared, Route, shared, charge, Exhausted, event, put, block, remember, scope
from .records import Flow, Step, Activity
from .bridge import Bridge, STAGES, tools

log = logging.getLogger(__name__)
runtime = ContextVar("workflow_runtime")


class State(TypedDict, total=False):
    shared: Shared
    decision: Route
    output: dict


def supervisor(state):
    a = state["shared"]
    stage = a.stage
    require(
        a.status == "running" and stage in STAGES and stage != "cancellation",
        "Unsupported route",
        409,
    )
    if a.remaining["steps"] < 1:
        raise Exhausted("Workflow step limit reached")
    if (
        stage in ("data", "methodology", "coding", "comparison", "hypothesis")
        and not a.progress.evidence
    ):
        raise HTTPException(409, "Source evidence required")
    if stage in ("trials", "submission", "evaluation"):
        require(a.progress.gate_id, "Approval request missing", 409)
    if stage == "observation":
        require(a.progress.active_id, "Worker reference missing", 409)
    if stage in ("optimization", "verification", "repair"):
        require(a.progress.baseline_id, "Baseline missing", 409)
    if stage == "repair" and a.remaining["repairs"] < 1:
        raise Exhausted("Repair attempt limit reached")
    if stage == "submission" and a.remaining["runs"] < 1:
        raise Exhausted("Run budget exhausted")
    return dict(
        decision=Route(
            stage=stage,
            agent=STAGES[stage][0],
            action=stage + " · " + a.progress.focus,
            evidence=a.progress.evidence,
        )
    )


def delegate(state):
    ctx = runtime.get()
    app, s, w = ctx["app"], ctx["session"], ctx["flow"]
    route = state["decision"]
    charge(w, steps=1)
    if route.stage == "report":
        w.status = "completed"
        return dict(output=reports.save(s, w))
    bridge = ctx["bridge"] = Bridge(app, s, w, route, w.used["steps"])
    return dict(output=bridge.invoke())


def reflect(state):
    ctx = runtime.get()
    w = ctx["flow"]
    stage = state["decision"].stage
    out = state["output"]
    if w.status == "running" and w.stage == stage:
        plan = w.state["plan"]
        require(stage in plan and plan.index(stage) + 1 < len(plan), "No valid continuation", 409)
        w.stage = plan[plan.index(stage) + 1]
    limitations = []
    if w.reason:
        limitations.append(w.reason)
    if out.get("missing_papers"):
        limitations.append("Evidence incomplete for selected sources.")
    if out.get("warning"):
        limitations.append(out["warning"])
    if out.get("status") == "inconclusive":
        limitations.append("Evidence cannot establish reproduction.")
    if out.get("name_match") is False:
        limitations.append("Dataset identity differs or was not reported.")
    if stage == "retrieval" and out.get("evidence_status") == "conflicting":
        limitations.append("Inspect conflicting evidence before drawing conclusions.")
    if w.status in ("completed", "needs_review", "awaiting_approval", "waiting_worker"):
        next_action = {
            "completed": "Read the report",
            "needs_review": "Inspect findings and resolve the blocker",
            "awaiting_approval": "Review the frozen request",
            "waiting_worker": "Await dedicated worker",
        }[w.status]
    else:
        next_action = w.stage
    return dict(
        decision=Route(
            agent=state["decision"].agent,
            stage=stage,
            action=state["decision"].action,
            limitations=limitations,
            evidence=w.state["evidence"],
            next_action=next_action,
        ),
        shared=shared(w),
    )


def build():
    graph = StateGraph(State)
    graph.add_node("supervisor", supervisor)
    graph.add_edge(START, "supervisor")
    destinations = {}
    for stage in STAGES:
        if stage == "cancellation":
            continue
        sub = StateGraph(State)
        sub.add_node("act", delegate)
        sub.add_node("assess", reflect)
        sub.add_edge(START, "act")
        sub.add_edge("act", "assess")
        sub.add_edge("assess", END)
        graph.add_node(stage, sub.compile())
        graph.add_edge(stage, END)
        destinations[stage] = stage
    graph.add_conditional_edges("supervisor", lambda state: state["decision"].stage, destinations)
    return graph.compile()


ENGINE = build()


def tick(app, s, w):
    # Ingestion can finish before the independent research index is published.
    # Waiting here avoids both stale hits and spending a retry on normal indexing.
    if w.stage in ("retrieval", "comparison", "methodology"):
        from ..research_models import IndexJob

        pending = s.scalar(
            select(IndexJob.paper_id)
            .where(
                IndexJob.workspace_id == w.workspace_id,
                IndexJob.paper_id.in_(w.inputs["paper_ids"]),
                IndexJob.status.in_(("queued", *indexing.WORKING)),
            )
            .limit(1)
        )
        if pending is not None:
            if not w.reason:
                w.reason = "Waiting for the selected paper indexes"
                event(s, w, "waiting_for_index", w.reason, "research")
                s.commit()
            elif (db.now() - db.utc(w.updated_at)).total_seconds() > 120:
                block(w, "Indexing did not finish within two minutes. Inspect the paper index.")
                event(s, w, "index_timeout", w.reason, "research")
                s.commit()
            return
        w.reason = ""
    if w.status == "waiting_worker":
        run = s.get(Execution, w.state["active_id"])
        if not run:
            block(w, "Missing run record")
            s.commit()
            return
        if run.started_at and not s.scalar(
            select(Activity.id).where(Activity.operation_key == "started/" + run.id)
        ):
            event(
                s,
                w,
                "experiment_started",
                "Worker picked up approved job",
                "execution",
                artifacts=[run.id],
                operation_key="started/" + run.id,
            )
            s.commit()
        if run.active_plan:
            return
        w.status = "running"
    stage = w.stage
    name = STAGES[stage][0]
    start = monotonic()
    event(s, w, "agent_started", stage, name)
    # Keep the waiting status durable until the observation transaction commits.
    if stage == "observation":
        w.status = "waiting_worker"
    s.commit()
    s.refresh(w)
    if w.status not in ("running", "waiting_worker"):
        return
    w.status = "running"
    ctx = dict(app=app, session=s, flow=w)
    token = runtime.set(ctx)
    try:
        scope(s, w)
        out = ENGINE.invoke(dict(shared=shared(w)), {"recursion_limit": 8})
        decision = out["decision"].model_dump()
        ms = int((monotonic() - start) * 1000)
        log.info(
            json.dumps(
                dict(workflow_id=w.id, stage=stage, step=w.used.get("steps"), status=w.status)
            )
        )
        summary = dict(**decision, objective=w.objective, tool_calls=tools(stage), outcome=w.status)
        s.add(
            Step(
                flow_id=w.id,
                number=w.used["steps"],
                stage=stage,
                agent=name,
                decision=summary,
                checkpoint=shared(w).model_dump(),
                output=out["output"],
                duration_ms=ms,
            )
        )
        event(
            s, w, "agent_completed", stage + " → " + decision["next_action"], name, duration_ms=ms
        )
        event(s, w, "checkpoint_saved", f"Step {w.used['steps']} committed")
        if w.status in ("completed", "needs_review"):
            remember(s, w, "episodic", dict(outcome=w.status, kind=w.kind, stage=stage), [w.id])
        if w.status == "completed":
            event(s, w, "workflow_completed", "Report available")
            for pid in w.inputs["paper_ids"]:
                indexing.queue(s, s.get(db.Paper, pid))
        elif stage == "discovery":
            remember(s, w, "working", dict(plan=w.state["plan"], kind=w.kind), [w.id])
        s.commit()
    except (StaleDataError, OperationalError, IntegrityError):
        s.rollback()
        raise
    except Exception as exc:
        consumed = w.used.copy()
        s.rollback()
        s.refresh(w)
        if w.status not in ("running", "waiting_worker"):
            return
        bridge = ctx.get("bridge")
        name_last = bridge.audit[-1][0] if bridge and bridge.audit else None
        retry = w.state["retries"].get(stage, 0)
        # Aborted transactions never commit queue entries. Charge consumed provider reservations.
        w.used = {
            **w.used,
            **{
                k: v
                for k, v in consumed.items()
                if k in ("external", "tokens", "llm_calls", "retrievals", "tool_calls")
            },
        }
        if isinstance(exc, Exhausted):
            w.status = "budget_exhausted"
            w.reason = str(exc)
        elif (
            isinstance(exc, HTTPException)
            and exc.status_code in (429, 502, 503, 504)
            and retry < 1
            and w.inputs["reflection"]
        ):
            put(w, retries={**w.state["retries"], stage: retry + 1})
            event(s, w, "retry_scheduled", "One bounded recovery attempt", name)
        else:
            if not isinstance(exc, HTTPException):
                log.error("Agent stage %s failed (%s)", stage, type(exc).__name__)
            block(
                w,
                str(exc.detail)
                if isinstance(exc, HTTPException)
                else "Stage failed safely. Review workflow inputs and service availability.",
            )
        event(
            s,
            w,
            "tool_failed" if name_last else "agent_failed",
            w.reason or "Attempt failed",
            name,
            tool=name_last,
            error=type(exc).__name__,
            duration_ms=int((monotonic() - start) * 1000),
        )
        s.commit()
        if getattr(app.state, "raise_agent_errors", False) and not isinstance(
            exc, (HTTPException, Exhausted)
        ):
            raise
    finally:
        runtime.reset(token)


def loop(app, stop):
    while not stop.wait(0.25):
        try:
            with app.state.SessionLocal() as s:
                keys = list(
                    s.scalars(
                        select(Flow.id)
                        .where(Flow.status.in_(("running", "waiting_worker")))
                        .order_by(Flow.updated_at)
                    )
                )
            for key in keys:
                with app.state.SessionLocal() as s:
                    w = s.get(Flow, key)
                    if w and w.status in ("running", "waiting_worker"):
                        tick(app, s, w)
        except (OperationalError, StaleDataError, IntegrityError):
            stop.wait(0.3)
        except Exception as exc:
            log.error("Workflow service failed (%s)", type(exc).__name__)
            stop.wait(1)
