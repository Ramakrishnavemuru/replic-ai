"""Bounded LangGraph sample workflow with persistent SQLite checkpoints.

The nodes perform actual local operations. No LLM output is synthesized when a
provider is absent; this deterministic path is restricted to the included fixture.
"""
from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path
from typing import Any, TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from . import db
from .execution import execute
from .science import IRIS_CODE, iris_plan, search_pages, verify


class ResearchState(TypedDict, total=False):
    user_id: int
    experiment_id: int
    paper_id: int
    source_page: int
    source_text: str
    claim: dict[str, Any]
    stage: str
    next_agent: str
    iterations: int
    events: list[dict[str, Any]]
    evidence: list[dict[str, Any]]
    plan: dict[str, Any]
    dataset_assessment: dict[str, Any]
    code: str
    code_sha256: str
    outcome: dict[str, Any]
    verification: dict[str, Any]


ORDER = {"start": "research", "research": "methodology", "methodology": "data", "data": "coding", "coding": "execution", "execution": "critic", "critic": "done"}


def event(state: ResearchState, agent: str, detail: str) -> list[dict[str, Any]]:
    return [*state.get("events", []), {"agent": agent, "detail": detail}]


def build_workflow(session_factory, storage_root: Path):
    storage_root.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(storage_root / "workflows.sqlite", check_same_thread=False)
    saver = SqliteSaver(connection)
    graph = StateGraph(ResearchState)

    def supervisor(state: ResearchState):
        count = state.get("iterations", 0) + 1
        if count > 8:
            raise RuntimeError("Workflow exceeded maximum agent handoffs")
        stage = state.get("stage", "start")
        return {"next_agent": ORDER[stage], "iterations": count, "events": event(state, "supervisor", f"Routed {stage} to {ORDER[stage]}")}

    def research(state: ResearchState):
        evidence = search_pages([{"paper_id": state["paper_id"], "number": state["source_page"], "text": state["source_text"]}], state["claim"]["text"])
        if not evidence:
            raise ValueError("No source evidence for the claim")
        return {"stage": "research", "evidence": evidence, "events": event(state, "research", f"Retrieved {len(evidence)} cited source page(s)")}

    def methodology(state: ResearchState):
        plan = iris_plan()
        plan["claim_snapshot"] = state["claim"]
        return {"stage": "methodology", "plan": plan, "events": event(state, "methodology", "Prepared deterministic Iris baseline plan")}

    def data(state: ResearchState):
        assessment = {"dataset": "iris", "availability": "expected from the scikit-learn package declared in the runner image definition; unverified until the image is built", "inspection": "Schema and class distribution not inspected before execution", "leakage_check": "Planned stratified split before model fitting; execution not yet verified"}
        return {"stage": "data", "dataset_assessment": assessment, "events": event(state, "data", "Recorded dataset availability and inspection limits")}

    def coding(state: ResearchState):
        return {"stage": "coding", "code": IRIS_CODE, "code_sha256": hashlib.sha256(IRIS_CODE.encode()).hexdigest(), "events": event(state, "coding", "Generated preapproved scikit-learn baseline code")}

    def execution(state: ResearchState):
        approval = interrupt({"experiment_id": state["experiment_id"], "code_sha256": state["code_sha256"], "resources": state["plan"]["resources"]})
        if not isinstance(approval, dict):
            raise ValueError("Structured execution approval required")
        with session_factory() as session:
            experiment = session.get(db.Experiment, state["experiment_id"])
            run = session.get(db.Run, approval.get("run_id"))
            if not experiment or not run or run.experiment_id != experiment.id or run.approval_id != approval.get("approval_id") or experiment.code_sha256 != approval.get("code_sha256") or run.code_sha256 != experiment.code_sha256:
                raise PermissionError("Approval does not match the current experiment and run")
            approved = session.get(db.Approval, run.approval_id)
            project = session.get(db.Project, experiment.project_id)
            if not approved or not approved.consumed_at or approved.user_id != state["user_id"] or project.user_id != state["user_id"] or approved.code_sha256 != hashlib.sha256(experiment.code.encode()).hexdigest():
                raise PermissionError("Approved code or ownership changed")
            code = experiment.code
        outcome = execute(code)
        return {"stage": "execution", "code": code, "code_sha256": approval["code_sha256"], "outcome": outcome, "events": event(state, "execution", f"Podman run status: {outcome['status']}")}

    def critic(state: ResearchState):
        outcome = state["outcome"]
        metrics = outcome.get("metrics") or {}
        claim = state["claim"]
        assessment = verify(claim["reported_value"], metrics.get(claim["metric"]), outcome["status"], metrics.get("dataset") == claim["dataset"])
        return {"stage": "critic", "verification": assessment, "events": event(state, "critic", f"Classified outcome: {assessment['classification']}")}

    graph.add_node("supervisor", supervisor)
    for name, handler in (("research", research), ("methodology", methodology), ("data", data), ("coding", coding), ("execution", execution), ("critic", critic)):
        graph.add_node(name, handler)
        graph.add_edge(name, "supervisor")
    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges("supervisor", lambda state: state["next_agent"], {**{name: name for name in ("research", "methodology", "data", "coding", "execution", "critic")}, "done": END})
    return graph.compile(checkpointer=saver), connection


def config(user_id: int, experiment_id: int, created_at: str) -> dict:
    # SQLite drops timezone information when loading a datetime. Normalize the
    # thread key so fresh and reloaded ORM objects address the same checkpoint.
    timestamp = created_at if created_at.endswith("+00:00") else created_at + "+00:00"
    return {"configurable": {"thread_id": f"user:{user_id}:experiment:{experiment_id}:created:{timestamp}"}}
