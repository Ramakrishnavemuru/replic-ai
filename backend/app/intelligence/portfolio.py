"""Owner-scoped research activity, status and report catalog."""

from typing import Literal
from fastapi import Depends
from sqlalchemy import select, func, literal, cast, String, union_all
from .. import db
from . import models as m, research_models as research, lab_models as lab
from .agents import records as a
from .execution_state import ACTIVE
from .indexing import READY
from .workspaces import iso, Limit, Offset
from .protocol import require
from .datasets import get

Kind = Literal[
    "paper", "comparison", "dataset", "experiment", "optimization", "hypothesis", "workflow"
]
P = db.Paper
C = m.ScientificClaim
X = lab.Execution
V = lab.Verification
F = a.Flow
D = lab.Dataset
Plan = lab.Plan
I = research.IndexJob


def summary(s, projects, uid):
    papers = select(P.id).where(P.project_id.in_(projects))
    plans = select(Plan.id).where(Plan.workspace_id.in_(projects))
    flows = select(F.id).where(F.workspace_id.in_(projects), F.owner_id == uid)

    def count(column, *filters):
        return select(func.count(column)).where(*filters).scalar_subquery()

    # Only the most recent verification of the current claim version has standing.
    graded = (
        select(
            V.status,
            func.row_number()
            .over(partition_by=V.claim_id, order_by=(V.created_at.desc(), V.id.desc()))
            .label("rank"),
        )
        .join(C, C.id == V.claim_id)
        .where(C.paper_id.in_(papers), C.version == V.claim_version, C.review_status != "rejected")
        .subquery()
    )
    stats = dict(
        indexed=count(I.paper_id, I.paper_id.in_(papers), I.status.in_(READY), I.count > 0),
        vectors=count(I.paper_id, I.paper_id.in_(papers), I.vector_ready, I.status.in_(READY)),
        graph=count(I.paper_id, I.paper_id.in_(papers), I.graph_ready, I.status.in_(READY)),
        datasets=count(D.id, D.workspace_id.in_(projects), ~D.archived),
        analyzed=count(
            D.id,
            D.workspace_id.in_(projects),
            ~D.archived,
            select(lab.Version.id)
            .where(lab.Version.dataset_id == D.id, lab.Version.number == D.latest)
            .exists(),
        ),
        runs=count(X.id, X.plan_id.in_(plans)),
        running=count(X.id, X.plan_id.in_(plans), X.status.in_(ACTIVE)),
        queued=count(X.id, X.plan_id.in_(plans), X.status == "queued"),
        completed=count(X.id, X.plan_id.in_(plans), X.status == "completed"),
        failed=count(X.id, X.plan_id.in_(plans), X.status.in_(("failed", "timed_out"))),
        studies=count(a.Study.id, a.Study.flow_id.in_(flows)),
        hypotheses=count(a.Hypothesis.id, a.Hypothesis.flow_id.in_(flows)),
        gaps=count(
            research.Finding.id,
            research.Finding.kind == "gap",
            research.Finding.study_id.in_(
                select(research.Study.id).where(research.Study.workspace_id.in_(projects))
            ),
        ),
        active=count(
            F.id, F.id.in_(flows), F.status.in_(("running", "waiting_worker", "awaiting_approval"))
        ),
        approvals=count(F.id, F.id.in_(flows), F.status == "awaiting_approval"),
        processing_ms=select(func.avg(m.Job.duration_ms))
        .where(m.Job.paper_id.in_(papers))
        .scalar_subquery(),
    )
    for status in ("reproduced", "partially_reproduced", "inconclusive", "contradicted"):
        stats[status] = count(graded.c.status, graded.c.rank == 1, graded.c.status == status)
    values = dict(s.execute(select(*(v.label(k) for k, v in stats.items()))).mappings().one())
    for label, model, where in (
        ("workflows", F, F.id.in_(flows)),
        ("optimization", a.Study, a.Study.flow_id.in_(flows)),
        ("ingestion", m.Job, m.Job.paper_id.in_(papers)),
    ):
        values[label] = dict(
            s.execute(select(model.status, func.count()).where(where).group_by(model.status)).all()
        )
    pairs = s.execute(
        select(X.started_at, X.ended_at)
        .where(X.plan_id.in_(plans), X.started_at.is_not(None), X.ended_at.is_not(None))
        .order_by(X.ended_at.desc())
        .limit(100)
    ).all()
    values["execution_seconds"] = (
        sum((b - a).total_seconds() for a, b in pairs) / len(pairs) if pairs else None
    )
    values["duration_sample"] = len(pairs)
    return values


def catalog(projects, uid, claim=None):
    def record(kind, key, title, when, wid, status=None, paper=None):
        return select(
            literal(kind).label("kind"),
            cast(key, String).label("key"),
            title.label("title"),
            when.label("at"),
            wid.label("workspace_id"),
            (status if status is not None else literal("saved")).label("status"),
            (paper if paper is not None else literal(None, type_=P.id.type)).label("paper_id"),
        ).where(wid.in_(projects))

    q = {
        "paper": record(
            "paper", P.id, P.title, P.created_at, P.project_id, m.Job.status, P.id
        ).outerjoin(m.Job, m.Job.paper_id == P.id),
        "comparison": record(
            "comparison",
            research.Study.id,
            research.Study.title,
            research.Study.created_at,
            research.Study.workspace_id,
        ).where(research.Study.kind == "comparison"),
        "dataset": record(
            "dataset",
            lab.Version.id,
            D.name + literal(" · v") + cast(lab.Version.number, String),
            lab.Version.created_at,
            D.workspace_id,
            lab.Version.info["task_type"].as_string(),
            lab.Version.paper_id,
        ).join(D, D.id == lab.Version.dataset_id),
        "experiment": record(
            "experiment", X.id, Plan.name, X.created_at, Plan.workspace_id, X.status, C.paper_id
        )
        .join(Plan, X.plan_id == Plan.id)
        .join(C, Plan.claim_id == C.id),
        "workflow": record(
            "workflow", F.id, F.objective, F.created_at, F.workspace_id, F.status
        ).where(F.owner_id == uid),
        "optimization": record(
            "optimization",
            a.Study.id,
            F.objective,
            a.Study.created_at,
            F.workspace_id,
            a.Study.status,
        )
        .join(F, F.id == a.Study.flow_id)
        .where(F.owner_id == uid),
        "hypothesis": record(
            "hypothesis",
            a.Hypothesis.id,
            a.Hypothesis.proposal["title"].as_string(),
            a.Hypothesis.created_at,
            F.workspace_id,
            a.Hypothesis.review_status,
        )
        .join(F, F.id == a.Hypothesis.flow_id)
        .where(F.owner_id == uid),
    }
    if claim:
        q["paper"] = q["paper"].where(P.id == claim.paper_id)
        q["dataset"] = q["dataset"].where(
            (lab.Version.claim_id == claim.id)
            | lab.Version.id.in_(select(Plan.version_id).where(Plan.claim_id == claim.id))
        )
        q["experiment"] = q["experiment"].where(Plan.claim_id == claim.id)
        q["comparison"] = q["comparison"].where(
            research.Study.id.in_(
                select(research.Member.study_id).where(research.Member.paper_id == claim.paper_id)
            )
        )
        for name in ("workflow", "optimization", "hypothesis"):
            q[name] = q[name].where(F.inputs["claim_id"].as_string() == claim.id)
    return q


def listing(s, q, limit, offset):
    data = union_all(*q).subquery()
    rows = s.execute(
        select(data).order_by(data.c.at.desc(), data.c.key).offset(offset).limit(limit)
    ).mappings()
    return dict(
        total=s.scalar(select(func.count()).select_from(data)),
        items=[dict(r) | {"at": iso(r.at)} for r in rows],
    )


def install(app, r, user, session, owned):
    def scope(s, u, wid):
        if wid is not None:
            owned(wid, u, s)
        q = select(db.Project.id).where(db.Project.user_id == u.id)
        return q if wid is None else q.where(db.Project.id == wid)

    @r.get("/overview")
    def overview(workspace_id: int | None = None, u=Depends(user), s=Depends(session)):
        ids = scope(s, u, workspace_id)
        stats = summary(s, ids, u.id)
        pulse = s.get(m.WorkerPulse, "laboratory")
        cfg = app.state.config
        fresh = pulse and 0 <= (db.now() - db.utc(pulse.at)).total_seconds() < cfg.lab_timeout + 65
        statuses = dict(
            api="online",
            database="connected",
            ocr="available" if cfg.ocr else "disabled or unavailable",
            scheduler="enabled" if cfg.agent_scheduler else "disabled",
            processing="running"
            if getattr(app.state, "research_workers", [])
            and all(t.is_alive() for t in app.state.research_workers)
            else "unavailable",
            sandbox=(
                "ready at last check"
                if pulse.ready and pulse.image == cfg.lab_image_id.removeprefix("sha256:")
                else "preflight unavailable"
            )
            if fresh
            else "no recent worker signal",
            last_worker=iso(pulse.at) if pulse else None,
            llm="configured" if app.state.rag["llm"].status(False)["configured"] else "disabled",
        )
        events = s.execute(
            select(
                a.Activity.created_at,
                a.Activity.agent,
                a.Activity.summary,
                a.Activity.status,
                F.workspace_id,
            )
            .join(F)
            .where(F.workspace_id.in_(ids), F.owner_id == u.id)
            .order_by(a.Activity.id.desc())
            .limit(6)
        ).all()
        latest = s.execute(
            select(X.id, X.status, Plan.name, X.metrics, Plan.workspace_id, X.created_at)
            .join(Plan)
            .where(Plan.workspace_id.in_(ids))
            .order_by(X.created_at.desc())
            .limit(5)
        ).all()
        return dict(
            stats=stats,
            services=statuses,
            events=[
                dict(at=iso(t), agent=a1, summary=b, status=st, workspace_id=w)
                for t, a1, b, st, w in events
            ],
            runs=[
                dict(
                    id=i,
                    status=st,
                    title=n,
                    workspace_id=w,
                    at=iso(t),
                    metrics={k: v.get("value") for k, v in vals.items() if isinstance(v, dict)},
                )
                for i, st, n, vals, w, t in latest
            ],
        )

    @r.get("/portfolio")
    def portfolio(
        workspace_id: int | None = None,
        kind: Kind | None = None,
        claim_id: str | None = None,
        limit: Limit = 12,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        ids = scope(s, u, workspace_id)
        claim = None
        if claim_id:
            claim = get(s, C, claim_id)
            require(
                s.scalar(select(P.id).where(P.id == claim.paper_id, P.project_id.in_(ids))),
                "Claim unavailable",
                404,
            )
        choices = catalog(ids, u.id, claim)
        return listing(s, [choices[kind]] if kind else list(choices.values()), limit, offset)
