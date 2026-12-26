"""Application-owned workflow state. A model can recommend a focus, never mutate this state."""

from datetime import timedelta
import re
from typing import Literal, Any
from pydantic import Field
from sqlalchemy import select
from ... import db
from .. import research_search, lab_api
from ..datasets import get
from ..models import ScientificClaim
from ..lab_models import Dataset, Version, Plan, Execution, Artifact
from ..protocol import Settings, Input, packed, sha, require
from ..research_models import Finding, Study as Comparison, Chunk
from .records import Flow, Step, Source, Memory, Activity


class Budget(Input):
    tool_calls: int = Field(300, ge=1, le=800)
    steps: int = Field(80, ge=1, le=200)
    llm_calls: int = Field(3, ge=0, le=8)
    tokens: int = Field(32000, ge=0, le=150000)
    external: int = Field(6, ge=0, le=30)
    retrievals: int = Field(8, ge=1, le=25)
    graph_depth: int = Field(1, ge=1, le=3)
    repairs: int = Field(3, ge=0, le=3)
    runs: int = Field(20, ge=0, le=60)
    trials: int = Field(12, ge=0, le=40)
    seconds: int = Field(2400, ge=1, le=14400)
    concurrent: Literal[1] = 1
    artifact_mb: int = Field(512, ge=1, le=2048)


class Search(Input):
    metric: str | None = Field(None, max_length=60)
    sampler: Literal["grid", "random", "tpe"] = "tpe"
    seed: int = Field(42, ge=0, le=2147483647)
    trials: int = Field(10, ge=1, le=40)
    seconds: int = Field(1200, ge=1, le=7200)
    candidates: list[dict[str, Any]] = Field([], max_length=40)


Kind = Literal[
    "investigation",
    "reproduction",
    "discrepancy",
    "optimization",
    "hypothesis",
    "complete",
    "repair",
]


class Request(Input):
    workspace_id: int = Field(gt=0)
    objective: str = Field(min_length=3, max_length=800)
    workflow_type: Kind = "investigation"
    paper_ids: list[int] = Field([], max_length=8)
    claim_id: str | None = Field(None, max_length=36)
    dataset_version_id: str | None = Field(None, max_length=36)
    baseline_id: str | None = Field(None, max_length=36)
    gap_id: str | None = Field(None, max_length=36)
    settings: Settings | None = None
    depth: int = Field(6, ge=2, le=15)
    mode: research_search.Mode = "automatic"
    discovery_provider: Literal["openalex", "arxiv", "crossref"] | None = None
    use_ai: bool = False
    memory: bool = True
    reflection: bool = True
    budget: Budget = Budget()
    search: Search = Search()
    request_key: str = Field(min_length=8, max_length=80, pattern=r"^[\w-]+$")


class Progress(Input):
    plan: list[str]
    baseline_id: str | None = None
    snapshot_id: str | None = None
    gate_id: str | None = None
    job_ids: list[str] = []
    active_id: str | None = None
    results: list[str] = []
    study_id: str | None = None
    hypothesis_id: str | None = None
    verification_id: str | None = None
    evidence: list[str] = []
    retries: dict[str, int] = {}
    focus: str = ""
    resume_status: str | None = None
    reserved: dict[str, int] = {}


class Shared(Input):
    workflow_id: str
    owner_id: int
    workspace_id: int
    objective: str
    inputs: Request
    stage: str
    status: str
    progress: Progress
    remaining: dict[str, int]


class Route(Input):
    agent: str
    stage: str
    action: str
    limitations: list[str] = []
    evidence: list[str] = []
    next_action: str = ""


def event(s, w, kind, summary, agent="supervisor", **fields):
    a = Activity(
        flow_id=w.id, kind=kind, agent=agent, summary=summary[:500], status=w.status, **fields
    )
    s.add(a)
    return a


def put(w, **fields):
    w.state = Progress.model_validate({**w.state, **fields}).model_dump()


def shared(w):
    return Shared(
        workflow_id=w.id,
        owner_id=w.owner_id,
        workspace_id=w.workspace_id,
        objective=w.objective,
        inputs=w.inputs,
        stage=w.stage,
        status=w.status,
        progress=w.state,
        remaining={k: v - w.used.get(k, 0) for k, v in w.limits.items()},
    )


def block(w, message):
    w.status = "needs_review"
    w.reason = message[:500]


class Exhausted(Exception):
    pass


def charge(w, **items):
    used = w.used.copy()
    for key, value in items.items():
        used[key] = used.get(key, 0) + value
        if used[key] > w.limits[key]:
            raise Exhausted(f"Workflow {key} limit reached")
    w.used = used


def history(s, w, stage):
    step = s.scalar(
        select(Step).where(Step.flow_id == w.id, Step.stage == stage).order_by(Step.number.desc())
    )
    return step.output if step else {}


def owned_run(s, wid, key):
    r = get(s, Execution, key)
    p = get(s, Plan, r.plan_id)
    require(p.workspace_id == wid, "Run unavailable", 404)
    x = lab_api.configuration(s, r)
    require(x.plan_id == p.id and x.config["workspace_id"] == wid, "Run scope mismatch", 409)
    return r, x


def measurement(s, wid, key):
    r, x = owned_run(s, wid, key)
    a = s.scalar(select(Artifact).where(Artifact.run_id == key, Artifact.name == "metrics.json"))
    require(
        r.status == "completed"
        and r.exit_code == 0
        and a
        and a.sha256 == sha(a.content) == sha(packed(r.metrics))
        and x.fingerprint == r.manifest.get("fingerprint") == sha(packed([x.config, x.validation])),
        "Validated measurements unavailable",
        409,
    )
    return r, x


def validate_scope(s, uid, b: Request):
    project = get(s, db.Project, b.workspace_id)
    require(project.user_id == uid, "Workspace unavailable", 404)
    if b.baseline_id:
        r, x = owned_run(s, b.workspace_id, b.baseline_id)
        require(
            x.config.get("automation", {}).get("role", "baseline") in ("baseline", "repair"),
            "Choose a reproduction baseline",
        )
        require(
            b.workflow_type in ("discrepancy", "optimization", "hypothesis", "repair"),
            "Incompatible baseline",
        )
        if b.workflow_type == "repair":
            require(r.status in ("timed_out", "failed"), "Choose a failed execution")
        else:
            measurement(s, b.workspace_id, r.id)
        for key, value in (
            ("claim_id", x.config["claim_id"]),
            ("dataset_version_id", x.config["dataset"]["version_id"]),
        ):
            require(getattr(b, key) in (None, value), "Baseline inputs cannot be replaced")
            setattr(b, key, value)
    if b.workflow_type in ("discrepancy", "optimization", "repair"):
        require(b.baseline_id, "Select a baseline")
    if b.claim_id:
        c = get(s, ScientificClaim, b.claim_id)
        require(
            get(s, db.Paper, c.paper_id).project_id == b.workspace_id
            and c.review_status != "rejected",
            "Claim unavailable",
            404,
        )
        if not b.paper_ids:
            b.paper_ids = [c.paper_id]
        require(c.paper_id in b.paper_ids, "Include the paper for this claim")
    if b.dataset_version_id:
        d = get(s, Dataset, get(s, Version, b.dataset_version_id).dataset_id)
        require(d.workspace_id == b.workspace_id and not d.archived, "Dataset unavailable", 404)
    if b.settings:
        require(
            b.workflow_type in ("complete", "reproduction"),
            "Only reproduction drafts accept baseline settings",
        )
    if b.workflow_type in ("complete", "reproduction"):
        require(b.claim_id and b.dataset_version_id, "Choose a claim and dataset version")
    require(b.paper_ids and len(set(b.paper_ids)) == len(b.paper_ids), "Select distinct papers")
    research_search.papers(s, b.workspace_id, b.paper_ids)
    if b.gap_id:
        gap = get(s, Finding, b.gap_id)
        require(
            get(s, Comparison, gap.study_id).workspace_id == b.workspace_id
            and gap.kind == "gap"
            and gap.review_status != "rejected"
            and gap.evidence
            and all(e["paper_id"] in b.paper_ids for e in gap.evidence),
            "Gap unavailable",
            404,
        )
        for e in gap.evidence:
            ref = get(s, Chunk, e["chunk_id"])
            require(
                ref.workspace_id == b.workspace_id
                and ref.owner_id == uid
                and ref.source_version == e["source_version"],
                "Refresh gap evidence",
                409,
            )
    return b


def create(s, u, b):
    require(safe(b.objective) == b.objective, "Remove credentials from the objective")
    validate_scope(s, u.id, b)
    old = s.scalar(
        select(Flow).where(Flow.workspace_id == b.workspace_id, Flow.request_key == b.request_key)
    )
    if old:
        require(old.inputs == b.model_dump(), "Idempotency key already used", 409)
        return old
    kind = b.workflow_type
    # Objectives narrow the research question, never expand the selected permissions.
    focus = next(
        (
            topic
            for topic, pattern in (
                ("limitations", r"gap|limit|missing|hypoth"),
                ("comparison", r"compare|difference|discrepan"),
                ("datasets", r"data|leakage|preprocess"),
                ("methodology", r"method|reproduc|replicat"),
            )
            if re.search(pattern, b.objective, re.I)
        ),
        "measurement",
    )
    plan = ["discovery", "retrieval"]
    if len(b.paper_ids) > 1:
        plan.append("comparison")
    if kind in ("reproduction", "complete"):
        plan += ["data", "methodology", "coding", "submission", "observation", "verification"]
    if kind == "repair":
        plan = ["repair", "submission", "observation", "verification"]
    if kind == "discrepancy":
        plan += ["data", "verification"]
    if kind in ("optimization", "complete"):
        plan += ["optimization", "trials", "selection", "submission", "observation"]
    if kind in ("hypothesis", "complete"):
        plan += ["hypothesis"]
    plan += ["report"]
    w = Flow(
        workspace_id=b.workspace_id,
        owner_id=u.id,
        request_key=b.request_key,
        kind=kind,
        objective=b.objective,
        stage=plan[0],
        inputs=b.model_dump(),
        limits=b.budget.model_dump(),
        state=Progress(plan=plan, baseline_id=b.baseline_id, focus=focus).model_dump(),
    )
    s.add(w)
    s.flush()
    s.add_all(Source(flow_id=w.id, paper_id=i) for i in b.paper_ids)
    event(s, w, "workflow_created", "Research plan ready for review")
    return w


def scope(s, w):
    require(
        get(s, db.Project, w.workspace_id).user_id == w.owner_id
        and w.inputs["workspace_id"] == w.workspace_id,
        "Workflow ownership changed",
        403,
    )
    require(
        set(s.scalars(select(Source.paper_id).where(Source.flow_id == w.id)))
        == set(w.inputs["paper_ids"]),
        "Source removed",
        409,
    )
    validate_scope(s, w.owner_id, Request.model_validate(w.inputs))


def safe(text):
    return re.sub(
        r"(?i)(?:bearer\s+|(?:password|token|api[_-]?key|secret)\s*[:=]\s*|sk-|ghp_|AIza)[^\s]+",
        "[redacted]",
        text,
    )


def remember(s, w, category, content, refs):
    if not w.inputs["memory"]:
        return
    s.add(
        Memory(
            flow_id=w.id,
            workspace_id=w.workspace_id,
            category=category,
            content=content,
            provenance=dict(
                paper_ids=w.inputs["paper_ids"],
                artifacts=refs,
                stage=w.stage,
                origin="workflow observation",
                validity="Recheck current evidence and approvals on each use",
            ),
            expires_at=db.now() + timedelta(days=30 if category == "working" else 180),
        )
    )


def recall(s, w, rows):
    if not w.inputs["memory"]:
        return []
    # Source vectors have already been resolved by the scoped retrieval service.
    hits = {e["chunk_id"]: e for e in rows}
    found = []
    for m in s.scalars(
        select(Memory)
        .where(
            Memory.workspace_id == w.workspace_id,
            Memory.flow_id != w.id,
            Memory.review_status == "accepted",
            Memory.expires_at > db.now(),
        )
        .order_by(Memory.updated_at.desc())
        .limit(100)
    ):
        if not set(m.provenance["paper_ids"]) <= set(w.inputs["paper_ids"]):
            continue
        overlap = [
            a
            for a in m.provenance["artifacts"]
            if a in hits and m.content.get("versions", {}).get(a) == hits[a]["source_version"]
        ]
        if overlap:
            found.append(dict(id=m.id, category=m.category, current_sources=overlap, advisory=True))
    return found[:6]
