"""Versioned, owner-scoped HTTP controls. The MCP server cannot call reviewer routes."""

import asyncio
import json
from typing import Literal
from fastapi import APIRouter, Depends, Query, Header
from fastapi.responses import StreamingResponse
from pydantic import Field
from sqlalchemy import select
from ..datasets import get, report
from ..lab_models import Snapshot
from ..protocol import Input, require
from ..security import audit
from ..workspaces import Limit, Offset, many
from ..studies import Format
from . import approval, core, reports, bridge, repair, hypotheses
from .reports import row
from .records import Flow, Step, Activity, Memory, Gate, Repair, Study, Hypothesis, Report, Job


class Decision(Input):
    digest: str = Field(min_length=64, max_length=64)
    reviewed: bool = False
    note: str = Field("", max_length=600)


class Resources(Input):
    budget: core.Budget | None = None
    catalog_key: str | None = Field(None, max_length=80)


class Review(Input):
    status: Literal["under_review", "accepted_for_investigation", "rejected"]


class MemoryReview(Input):
    status: Literal["accepted", "rejected", "pending"]


def control(s, w, action):
    if action == "start":
        require(w.status == "draft", "Already started", 409)
        w.status = "running"
    elif action == "pause":
        require(w.status in ("running", "waiting_worker"), "Not running", 409)
        core.put(w, resume_status=w.status)
        w.status = "paused"
    elif action == "resume":
        require(
            w.status == "paused" and w.state["resume_status"] in ("running", "waiting_worker"),
            "No paused checkpoint",
            409,
        )
        core.scope(s, w)
        w.status = w.state["resume_status"]
        core.put(w, resume_status=None)
    else:
        require(w.status not in ("cancelled", "completed", "rejected"), "Already terminal", 409)
        approval.cancel(s, w)
    core.event(s, w, "workflow_" + action, action)
    audit(s, w.owner_id, "workflow." + action, w.id)
    s.commit()
    return row(w)


def install(app, user, session, owned):
    r = APIRouter(prefix="/api/v1", tags=["Autonomous research"], dependencies=[Depends(user)])

    def flow(s, u, key):
        w = get(s, Flow, key)
        owned(w.workspace_id, u, s)
        require(w.owner_id == u.id, "Workflow unavailable", 404)
        return w

    def child(s, u, cls, key):
        x = get(s, cls, key)
        return x, flow(s, u, x.flow_id)

    def current(id: str, u=Depends(user), s=Depends(session)):
        return flow(s, u, id)

    def list_rows(cls, wid, u, s, limit, offset, show=row, flow_id=None):
        owned(wid, u, s)
        stmt = select(cls)
        if cls != Flow:
            stmt = stmt.join(Flow, Flow.id == cls.flow_id)
        if flow_id:
            stmt = stmt.where(Flow.id == flow_id)
        return many(
            s,
            stmt.where(Flow.workspace_id == wid, Flow.owner_id == u.id).order_by(
                cls.created_at.desc()
            ),
            limit,
            offset,
            show,
        )

    def agents():
        return [
            dict(
                id=name,
                stages=[k for k, v in bridge.STAGES.items() if v[0] == name],
                tools=[
                    t for k, v in bridge.STAGES.items() if v[0] == name for t in bridge.tools(k)
                ],
            )
            for name in sorted({v[0] for v in bridge.STAGES.values()})
        ]

    @r.get("/agents")
    @r.get("/system/agent-capabilities")
    def capabilities():
        return dict(
            items=agents(),
            budget=core.Budget().model_dump(),
            resources=approval.planning.runtime(app.state.config),
            enabled=app.state.config.agent_scheduler,
        )

    @r.get("/agents/{id}/capabilities")
    def agent(id: str):
        require(id in {x["id"] for x in agents()}, "Unknown agent", 404)
        return next(x for x in agents() if x["id"] == id)

    @r.get("/system/mcp-capabilities")
    def mcp():
        return dict(
            groups=agents(),
            transport="private memory",
            remote=False,
            input=bridge.Call.model_json_schema(),
            output=bridge.Result.model_json_schema(),
        )

    @r.post("/workflows", status_code=201)
    def create(body: core.Request, u=Depends(user), s=Depends(session)):
        w = core.create(s, u, body)
        s.commit()
        return row(w)

    @r.get("/workflows")
    def workflows(
        workspace_id: int,
        limit: Limit = 30,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        return list_rows(Flow, workspace_id, u, s, limit, offset)

    @r.get("/workflows/{id}")
    @r.get("/workflows/{id}/status")
    def status(w=Depends(current)):
        return row(w)

    @r.get("/system/agent-catalog")
    def available():
        from ..datasets import catalog

        return catalog()

    @r.get("/workflows/{id}/report")
    def workflow_report(format: Format | None = None, w=Depends(current), s=Depends(session)):
        saved = s.scalar(
            select(Report).where(Report.flow_id == w.id).order_by(Report.number.desc())
        )
        body = saved.body if saved and w.status == "completed" else reports.body(s, w)
        if format in ("pdf", "markdown"):
            return reports.document(body, format)
        return report(body, format, "research-report") if format else body

    @r.get("/workflows/{id}/events")
    def events(
        w=Depends(current),
        s=Depends(session),
        after: int = Query(0, ge=0),
        limit: Limit = 100,
        offset: Offset = 0,
    ):
        return many(
            s,
            select(Activity)
            .where(Activity.flow_id == w.id, Activity.id > after)
            .order_by(Activity.id),
            limit,
            offset,
            row,
        )

    @r.get("/workflows/{id}/stream")
    def stream(
        w=Depends(current),
        after: int = Query(0, ge=0),
        last: int = Header(0, alias="Last-Event-ID", ge=0),
    ):
        uid, fid = w.owner_id, w.id

        async def replay():
            cursor = max(last, after)
            for _ in range(20):
                with app.state.SessionLocal() as reader:
                    found = reader.get(Flow, fid)
                    if not found or found.owner_id != uid:
                        return
                    batch = [
                        row(e)
                        for e in reader.scalars(
                            select(Activity)
                            .where(Activity.flow_id == fid, Activity.id > cursor)
                            .order_by(Activity.id)
                            .limit(100)
                        )
                    ]
                    terminal = found.status not in ("running", "waiting_worker")
                for e in batch:
                    cursor = e["id"]
                    yield f"id: {cursor}\ndata: {json.dumps(e)}\n\n"
                if terminal and len(batch) < 100:
                    return
                yield ": heartbeat\n\n"
                await asyncio.sleep(0.6)

        return StreamingResponse(
            replay(), media_type="text/event-stream", headers={"X-Accel-Buffering": "no"}
        )

    @r.get("/workflows/{id}/tasks")
    @r.get("/workflows/{id}/agent-runs")
    def tasks(limit: Limit = 50, offset: Offset = 0, w=Depends(current), s=Depends(session)):
        return many(
            s,
            select(Step).where(Step.flow_id == w.id).order_by(Step.number),
            limit,
            offset,
            lambda x: {k: v for k, v in row(x).items() if k not in ("checkpoint", "output")},
        )

    @r.get("/workflows/{id}/tool-calls")
    def calls(limit: Limit = 50, offset: Offset = 0, w=Depends(current), s=Depends(session)):
        return many(
            s,
            select(Activity)
            .where(Activity.flow_id == w.id, Activity.tool.is_not(None))
            .order_by(Activity.id),
            limit,
            offset,
            row,
        )

    @r.post("/workflows/{id}/{action}")
    def command(
        action: Literal["start", "pause", "resume", "cancel"],
        w=Depends(current),
        s=Depends(session),
    ):
        return control(s, w, action)

    @r.post("/workflows/{id}/resources/request")
    def resources(body: Resources, w=Depends(current), u=Depends(user), s=Depends(session)):
        approval.resource_request(s, w, body)
        s.commit()
        return row(w)

    @r.get("/approvals")
    def requests(
        workspace_id: int,
        flow_id: str | None = None,
        limit: Limit = 30,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        return list_rows(
            Gate,
            workspace_id,
            u,
            s,
            limit,
            offset,
            lambda g: reports.gate_view(s, g, False),
            flow_id,
        )

    @r.get("/approvals/{id}")
    def detail(id: str, u=Depends(user), s=Depends(session)):
        g, w = child(s, u, Gate, id)
        return dict(**reports.gate_view(s, g), status=w.status)

    @r.post("/approvals/{id}/{action}")
    def vote(
        id: str,
        action: Literal["approve", "reject", "request-changes", "clarify"],
        body: Decision,
        u=Depends(user),
        s=Depends(session),
    ):
        g, w = child(s, u, Gate, id)
        require(core.safe(body.note) == body.note, "Remove credentials from reviewer feedback")
        approval.decide(s, app.state.config, w, g, u.id, action, body)
        if not g.payload["operations"] and action == "approve":
            approval.apply_resource(app, s, u, w, g)
        s.commit()
        return row(w)

    @r.get("/memory")
    def memories(
        workspace_id: int,
        limit: Limit = 40,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        return list_rows(Memory, workspace_id, u, s, limit, offset)

    @r.get("/memory/{id}")
    def memory(id: str, u=Depends(user), s=Depends(session)):
        return row(child(s, u, Memory, id)[0])

    @r.patch("/memory/{id}")
    def review_memory(id: str, body: MemoryReview, u=Depends(user), s=Depends(session)):
        m, _ = child(s, u, Memory, id)
        m.review_status = body.status
        audit(s, u.id, "memory.review", id)
        s.commit()
        return row(m)

    @r.delete("/memory/{id}")
    def forget(id: str, u=Depends(user), s=Depends(session)):
        s.delete(child(s, u, Memory, id)[0])
        audit(s, u.id, "memory.delete", id)
        s.commit()
        return {"deleted": True}

    def failed(s, u, id):
        from ..lab_models import Plan, Execution

        run = get(s, Execution, id)
        wid = get(s, Plan, run.plan_id).workspace_id
        owned(wid, u, s)
        require(run.status in ("failed", "timed_out"), "Run did not fail")
        return wid, core.owned_run(s, wid, id)

    @r.post("/runs/{id}/analyze-failure")
    def analyze(id: str, u=Depends(user), s=Depends(session)):
        return repair.diagnose(s, *failed(s, u, id)[1])

    @r.post("/runs/{id}/repair")
    def heal(id: str, u=Depends(user), s=Depends(session)):
        wid, _ = failed(s, u, id)
        w = core.create(
            s,
            u,
            core.Request(
                workspace_id=wid,
                baseline_id=id,
                request_key="repair-" + id,
                workflow_type="repair",
                objective="Diagnose and review a failed reproduction",
            ),
        )
        return control(s, w, "start") if w.status == "draft" else row(w)

    @r.get("/repairs")
    def repairs(
        workspace_id: int,
        flow_id: str | None = None,
        limit: Limit = 30,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        return list_rows(Repair, workspace_id, u, s, limit, offset, row, flow_id)

    @r.get("/repairs/{id}")
    @r.get("/repairs/{id}/diff")
    def difference(id: str, u=Depends(user), s=Depends(session)):
        x, w = child(s, u, Repair, id)
        _, old = core.owned_run(s, w.workspace_id, x.failed_id)
        j = get(s, Job, x.job_id) if x.job_id else None
        return dict(
            **row(x),
            original=old.code,
            proposed=get(s, Snapshot, j.snapshot_id).code if j else None,
            approval_id=j.gate_id if j else None,
            run_id=j.run_id if j else None,
        )

    @r.get("/repairs/{id}/attempts")
    def attempts(id: str, u=Depends(user), s=Depends(session)):
        _, w = child(s, u, Repair, id)
        return list_rows(Repair, w.workspace_id, u, s, 3, 0, row, w.id)

    @r.post("/repairs/{id}/validate")
    def validate(id: str, u=Depends(user), s=Depends(session)):
        x, w = child(s, u, Repair, id)
        require(x.job_id, "No eligible repair", 409)
        return repair.review(
            core.owned_run(s, w.workspace_id, x.failed_id)[1],
            get(s, Snapshot, get(s, Job, x.job_id).snapshot_id),
        )

    @r.post("/repairs/{id}/retry")
    def retry(id: str, body: Decision, u=Depends(user), s=Depends(session)):
        x, w = child(s, u, Repair, id)
        require(x.job_id, "No eligible repair", 409)
        return vote(get(s, Job, x.job_id).gate_id, "approve", body, u, s)

    def spawn(s, u, b, kind):
        b.workflow_type = kind
        w = core.create(s, u, b)
        return control(s, w, "start") if w.status == "draft" else row(w)

    @r.post("/optimization/studies")
    def optimize(body: core.Request, u=Depends(user), s=Depends(session)):
        return spawn(s, u, body, "optimization")

    @r.get("/optimization/studies")
    def studies(
        workspace_id: int,
        flow_id: str | None = None,
        limit: Limit = 20,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        return list_rows(
            Study, workspace_id, u, s, limit, offset, lambda x: reports.study_view(s, x), flow_id
        )

    @r.get("/optimization/studies/{id}")
    def study(id: str, u=Depends(user), s=Depends(session)):
        return reports.study_view(s, child(s, u, Study, id)[0])

    @r.get("/optimization/studies/{id}/{section}")
    def results(
        id: str,
        section: Literal["trials", "results", "best-configuration", "export"],
        format: Format = "json",
        u=Depends(user),
        s=Depends(session),
    ):
        out = study(id, u, s)
        if section == "export":
            return report(out, format, "optimization-study")
        if section == "best-configuration":
            return out["results"]["best_configuration"]
        return out[section]

    @r.post("/optimization/studies/{id}/{action}")
    def steer(
        id: str,
        action: Literal["pause", "resume", "cancel", "start"],
        body: Decision | None = None,
        u=Depends(user),
        s=Depends(session),
    ):
        x, w = child(s, u, Study, id)
        if action == "start":
            require(body, "Review the frozen study")
            return vote(x.gate_id, "approve", body, u, s)
        return control(s, w, action)

    @r.post("/hypotheses/generate")
    def generate(body: core.Request, u=Depends(user), s=Depends(session)):
        return spawn(s, u, body, "hypothesis")

    @r.get("/hypotheses")
    def proposals(
        workspace_id: int,
        flow_id: str | None = None,
        limit: Limit = 20,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        return list_rows(Hypothesis, workspace_id, u, s, limit, offset, row, flow_id)

    @r.get("/hypotheses/{id}")
    def candidate(id: str, u=Depends(user), s=Depends(session)):
        return row(child(s, u, Hypothesis, id)[0])

    @r.patch("/hypotheses/{id}")
    @r.post("/hypotheses/{id}/review")
    def review(id: str, body: Review, u=Depends(user), s=Depends(session)):
        h, w = child(s, u, Hypothesis, id)
        require(
            not h.gate_id and w.status == "completed",
            "Finish the workflow or review the active request",
            409,
        )
        h.review_status = body.status
        core.event(s, w, "hypothesis_reviewed", body.status, artifacts=[h.id])
        audit(s, u.id, "hypothesis." + body.status, id)
        s.commit()
        return row(h)

    @r.post("/hypotheses/{id}/design-experiment")
    def design(id: str, body: hypotheses.Design, u=Depends(user), s=Depends(session)):
        h, w = child(s, u, Hypothesis, id)
        core.scope(s, w)
        hypotheses.design(app, s, w, h, body)
        s.commit()
        return row(h)

    @r.post("/hypotheses/{id}/evaluate")
    def evaluate(id: str, body: Decision, u=Depends(user), s=Depends(session)):
        h, w = child(s, u, Hypothesis, id)
        require(h.gate_id, "Register a design first", 409)
        return vote(h.gate_id, "approve", body, u, s)

    @r.get("/hypotheses/{id}/{section}")
    def evidence(
        id: str, section: Literal["results", "evidence"], u=Depends(user), s=Depends(session)
    ):
        h, w = child(s, u, Hypothesis, id)
        return h.proposal["source_references"] if section == "evidence" else h.evaluation

    app.include_router(r)
