"""Freeze review scopes, record human decisions and delegate one authorized job at a time."""

from uuid import uuid4
import json
from types import SimpleNamespace
from sqlalchemy import select, update, func
from ... import db
from .. import planning, execution_state as executions
from ..protocol import require, Settings, packed, sha
from ..datasets import get
from ..lab_models import Decision, Plan, Execution, Snapshot, Split, Version, Artifact
from ..security import audit
from .records import Flow, Vote, Gate, Job, Study, Hypothesis, Trial, Repair
from .core import charge, event, put, scope, measurement, remember


def settings(config):
    return Settings.model_validate({k: config[k] for k in Settings.model_fields})


def project(s, w, base, v):
    """Only the original development rows are serialized for validation jobs."""
    _, x = measurement(s, w.workspace_id, base)
    original = get(s, Split, x.split_id)
    require(
        original.version_id == v.id
        and sha(packed(original.indices)) == x.config["split_hash"]
        and x.config["dataset"]["table_hash"] == sha(v.table),
        "Baseline split mismatch",
        409,
    )
    require(
        x.config["split_configuration"]["strategy"]
        in ("random", "stratified", "train_validation_test", "full"),
        "Use an independent random or stratified holdout. Grouped, temporal and cross-validation studies require a nested design.",
    )
    f = original.indices[0]
    rows = f["train"]
    if x.config["task_type"] == "clustering":
        from sklearn.model_selection import train_test_split

        rows, _ = train_test_split(
            rows, test_size=0.2, random_state=x.config["split_configuration"]["random_seed"]
        )
    require(not set(rows) & set(f["test"]), "Test overlap", 409)
    data = json.loads(v.table)
    data["data"] = [data["data"][i] for i in rows]
    return SimpleNamespace(
        id=v.id,
        sha256=v.sha256,
        table=packed(data),
        profile=v.profile,
        info={**v.info, "rows": len(rows)},
    )


def freeze(app, s, w, role, operation, body=None, source=None, projection=None):
    v = get(s, Version, w.inputs["dataset_version_id"])
    b = planning.Start(
        workspace_id=w.workspace_id,
        claim_id=w.inputs["claim_id"],
        dataset_id=v.dataset_id,
        dataset_version=v.number,
        settings=body,
        name=("Research · " + operation)[:160],
        additional_claims=[m["id"] for m in source["published_results"][1:]] if source else [],
    )
    p = Plan(workspace_id=w.workspace_id, claim_id=b.claim_id, version_id=v.id, name=b.name)
    s.add(p)
    s.flush()
    meta = dict(workflow_id=w.id, operation=operation, role=role)
    if projection:
        meta.update(
            development_sha256=sha(projection.table),
            baseline_id=w.state["baseline_id"],
            partition="validation",
        )
    if role == "final":
        meta["partition"] = "final (previous benchmark)"
    if role in ("validation", "final") and v.info["task_type"] == "clustering":
        meta["inductive"] = True
    if not source:
        charge(w, retrievals=1)
    x = planning.freeze(
        app,
        s,
        get(s, db.User, w.owner_id),
        p,
        b,
        automation=meta,
        projected=projection,
        context_override=source["sources"] if source else None,
    )
    s.flush()
    require(x.validation["valid"], "Template failed review", 409)
    executions.lock_tolerances(s, p, x)
    if source:
        require(
            source["verification_tolerance"] == x.config["verification_tolerance"]
            and source["target_column"] == x.config["target_column"]
            and source["published_results"] == x.config["published_results"]
            and source["dataset"]["version_id"] == v.id,
            "Source or scientific criteria changed",
            409,
        )
    return x


def digest(g):
    return sha(packed([g.id, g.flow_id, g.kind, g.agent, g.payload]))


def request(s, w, kind, agent, snapshots, reason, more=None, resume="submission"):
    require(snapshots, "No actions to review")
    operations = []
    for x in snapshots:
        meta = x.config["automation"]
        require(meta["workflow_id"] == w.id and x.validation["valid"], "Invalid review scope", 409)
        operations.append(
            dict(
                snapshot_id=x.id,
                plan_id=x.plan_id,
                operation=meta["operation"],
                role=meta["role"],
                fingerprint=x.fingerprint,
                validation=x.validation,
                algorithm=x.config["algorithm"],
                hyperparameters=x.config["hyperparameters"],
                split_hash=x.config["split_hash"],
            )
        )
    first = snapshots[0].config
    quality = get(s, Version, first["dataset"]["version_id"]).profile
    g = Gate(
        id=str(uuid4()),
        flow_id=w.id,
        kind=kind,
        agent=agent,
        payload=dict(
            operations=operations,
            objective=w.objective,
            dataset=first["dataset"],
            quality={
                k: quality[k]
                for k in (
                    "missing_rows",
                    "duplicates",
                    "distribution",
                    "quality",
                    "recommendations",
                )
            },
            warnings=first["leakage"],
            resources=first["resources"],
            budget=w.limits,
            resume=resume,
            justification=reason,
            expected_outputs=["metrics", "logs", "predictions", "manifest"],
            limitations=first["limitations"]
            + first["assumptions"]
            + first["methodology_deviations"],
            details=more or {},
        ),
    )
    g.digest = digest(g)
    s.add(g)
    s.flush()
    jobs = []
    for item in operations:
        j = Job(
            flow_id=w.id, gate_id=g.id, **{k: item[k] for k in ("operation", "snapshot_id", "role")}
        )
        s.add(j)
        jobs.append(j)
    s.flush()
    put(w, gate_id=g.id, job_ids=[j.id for j in jobs])
    w.status = "awaiting_approval"
    w.stage = resume
    event(s, w, "approval_requested", reason, agent, artifacts=[g.id])
    return g, jobs


def validate_gate(s, w, g, j, x):
    require(
        g.flow_id == j.flow_id == w.id
        and j.gate_id == g.id
        and g.digest == digest(g)
        and w.limits == g.payload["budget"]
        and j.snapshot_id == x.id
        and w.workspace_id == x.config["workspace_id"]
        and x.config["automation"]["workflow_id"] == w.id
        and any(
            i["snapshot_id"] == x.id
            and i["role"] == j.role
            and i["operation"] == j.operation
            and i["fingerprint"] == x.fingerprint
            for i in g.payload["operations"]
        ),
        "Operation outside frozen scope",
        409,
    )


def decide(s, cfg, w, g, uid, action, review):
    require(
        w.owner_id == uid
        and w.status == "awaiting_approval"
        and g.flow_id == w.id
        and g.id == w.state["gate_id"]
        and g.digest == review.digest == digest(g)
        and not s.scalar(select(Vote.id).where(Vote.gate_id == g.id)),
        "Stale request",
        409,
    )
    if action == "approve":
        require(review.reviewed, "Confirm settings, code, dataset warnings and limits")
        require(
            {j.snapshot_id for j in s.scalars(select(Job).where(Job.gate_id == g.id))}
            == {i["snapshot_id"] for i in g.payload["operations"]},
            "Approval scope changed",
            409,
        )
        scope(s, w)
        for j in s.scalars(select(Job).where(Job.gate_id == g.id)):
            x = get(s, Snapshot, j.snapshot_id)
            p = get(s, Plan, x.plan_id)
            validate_gate(s, w, g, j, x)
            planning.validate_snapshot(s, p, x, cfg)
            executions.lock_tolerances(s, p, x)
        w.status = "running"
        w.stage = g.payload["resume"]
    elif action == "reject":
        w.status = "rejected"
    else:
        w.status = "changes_requested"
    w.reason = "" if action == "approve" else review.note or action.replace("-", " ")
    vote = Vote(
        id=str(uuid4()),
        flow_id=w.id,
        user_id=uid,
        gate_id=g.id,
        digest=g.digest,
        action=action,
        note=review.note,
    )
    s.add(vote)
    if action == "approve":
        for j in s.scalars(select(Job).where(Job.gate_id == g.id)):
            x = get(s, Snapshot, j.snapshot_id)
            p = get(s, Plan, x.plan_id)
            p.status = "approved"
            s.add(
                Decision(
                    snapshot_id=x.id,
                    user_id=uid,
                    fingerprint=x.fingerprint,
                    decision="approved",
                    note="Approved operation " + vote.id,
                )
            )
    elif g.kind == "optimization_study":
        s.scalar(select(Study).where(Study.gate_id == g.id)).status = w.status
    elif g.kind == "modified_code":
        s.scalar(select(Repair).join(Job).where(Job.gate_id == g.id)).outcome = w.status
    elif g.kind == "hypothesis_experiment":
        s.scalar(select(Hypothesis).where(Hypothesis.gate_id == g.id)).review_status = w.status
    event(s, w, "approval_" + action, "Reviewer decision recorded", artifacts=[g.id])
    remember(s, w, "episodic", dict(reviewer_action=action), [g.id])
    audit(s, uid, "agent." + action, g.id)


def check_job(s, x, v, a, uid, run_id):
    j = s.scalar(select(Job).where(Job.snapshot_id == x.id))
    require(j and run_id and j.run_id == run_id, "Unregistered operation", 409)
    g = get(s, Gate, j.gate_id)
    w = get(s, Flow, j.flow_id)
    validate_gate(s, w, g, j, x)
    vote = s.scalar(select(Vote).where(Vote.gate_id == g.id))
    require(
        w.owner_id == uid
        and vote
        and vote.user_id == uid
        and vote.action == "approve"
        and vote.digest == g.digest
        and a.note == "Approved operation " + vote.id
        and w.status in ("running", "waiting_worker", "paused")
        and w.state["active_id"] == run_id
        and w.state["gate_id"] == g.id,
        "Fresh workflow approval required",
        409,
    )
    scope(s, w)
    if j.role == "validation":
        t = s.scalar(select(Trial).where(Trial.job_id == j.id))
        study = get(s, Study, t.study_id)
        index = t.params["candidate"]
        require(
            study.gate_id == g.id
            and study.spec == g.payload["details"]
            and -1 <= t.number < study.spec["trials"]
            and study.spec["ids"][index] == x.id
            and study.spec["candidates"][index] == t.params["configuration"]
            and (index == 0) == (t.number == -1),
            "Study scope mismatch",
            409,
        )
        meta = x.config["automation"]
        v = project(s, w, meta["baseline_id"], v)
        require(sha(v.table) == meta["development_sha256"], "Validation data changed", 409)
    if j.role == "hypothesis":
        h = s.scalar(select(Hypothesis).where(Hypothesis.gate_id == g.id))
        require(h and h.design == g.payload["details"], "Design changed", 409)
    return v


def enqueue(app, s, w, j):
    require(
        j.flow_id == w.id
        and j.id in w.state["job_ids"]
        and not j.run_id
        and not w.state["active_id"],
        "Duplicate submission",
        409,
    )
    cfg = app.state.config
    x = get(s, Snapshot, j.snapshot_id)
    p = get(s, Plan, x.plan_id)
    vote = s.scalar(select(Vote).where(Vote.gate_id == j.gate_id))
    require(vote and vote.action == "approve", "Review required", 409)
    s.execute(
        update(db.Project).where(db.Project.id == w.workspace_id).values(name=db.Project.name)
    )
    require(
        s.scalar(
            select(func.count()).select_from(Execution).where(Execution.active_plan.is_not(None))
        )
        < cfg.max_pending_jobs,
        "Worker queue full",
        429,
    )
    reserve = x.config["resources"]["timeout"]
    # Bound generated artifacts before submitting, then reconcile actual use.
    storage = 32
    charge(w, runs=1, seconds=reserve, artifact_mb=storage)
    d = s.scalar(
        select(Decision).where(
            Decision.snapshot_id == x.id, Decision.note == "Approved operation " + vote.id
        )
    )
    require(d and p.status == "approved", "Human decision missing", 409)
    r = Execution(plan_id=p.id, decision_id=d.id, active_plan=p.id)
    s.add(r)
    s.flush()
    j.run_id = r.id
    put(w, active_id=r.id, reserved=dict(seconds=reserve, artifact_mb=storage))
    executions.approved(s, p, x, d, w.owner_id, cfg, run_id=r.id)
    executions.transition(s, r, "queued", "Approved workflow operation")
    w.status = "waiting_worker"
    w.stage = "observation"
    event(s, w, "experiment_queued", j.operation, "execution", artifacts=[r.id])
    audit(s, w.owner_id, "agent.queued", r.id)
    return dict(run_id=r.id, status=r.status, role=j.role)


def cancel(s, w):
    if w.state["active_id"]:
        s.execute(
            update(Execution)
            .where(Execution.id == w.state["active_id"])
            .values(status=Execution.status)
        )
        r, _ = active_run(s, w)
        if r.status == "queued":
            executions.transition(s, r, "cancelled", "Workflow cancelled")
        elif r.status in executions.ACTIVE:
            executions.transition(s, r, "cancelling", "Workflow cancelled")
        t = s.scalar(select(Trial).join(Job).where(Job.run_id == r.id))
        if t and r.status in ("cancelled", "cancelling"):
            t.status = "cancelled"
    if w.state["study_id"]:
        study = get(s, Study, w.state["study_id"])
        if study.status not in ("completed", "failed"):
            study.status = "cancelled"
    w.status = "cancelled"
    event(s, w, "workflow_cancelled", "Stopped by owner")


def active_run(s, w):
    from .core import owned_run

    return owned_run(s, w.workspace_id, w.state["active_id"])


def reconcile(s, w, r):
    import math

    total = s.scalar(select(func.sum(Artifact.size)).where(Artifact.run_id == r.id)) or 0
    usage = dict(
        artifact_mb=math.ceil(total / 1048576),
        seconds=math.ceil((db.utc(r.ended_at) - db.utc(r.started_at)).total_seconds())
        if r.started_at
        else 0,
    )
    w.used = {**w.used, **{k: w.used[k] - v + usage[k] for k, v in w.state["reserved"].items()}}
    put(w, reserved={}, active_id=None, results=w.state["results"] + [r.id])
    return usage


def resource_request(s, w, body):
    from ..datasets import catalog

    require(
        w.status == "draft" and not w.state["active_id"],
        "Resource changes require a new draft",
        409,
    )
    require(bool(body.budget) != bool(body.catalog_key), "Choose one action")
    if body.budget:
        limits = body.budget.model_dump()
        require(
            limits != w.limits and all(limits[k] >= v for k, v in w.limits.items()),
            "Only expanded draft budgets",
        )
        kind = "expanded_budget"
        details = dict(previous=w.limits, requested=limits)
        reason = "Review higher workflow ceilings before scheduling any work."
        agent = "supervisor"
    else:
        item = next((x for x in catalog() if x["key"] == body.catalog_key), None)
        require(item, "Unknown catalog source")
        kind = "external_data_acquisition"
        agent = "data"
        details = dict(source=item)
        reason = "Review source, terms and license. Import one new library version. Existing selections are unchanged."
    g = Gate(
        id=str(uuid4()),
        flow_id=w.id,
        kind=kind,
        agent=agent,
        payload=dict(
            operations=[],
            objective=w.objective,
            details=details,
            resume=w.stage,
            budget=w.limits,
            justification=reason,
            warnings=[],
            limitations=[],
        ),
    )
    g.digest = digest(g)
    s.add(g)
    put(w, gate_id=g.id)
    w.status = "awaiting_approval"
    event(s, w, "approval_requested", reason, agent, artifacts=[g.id])


def apply_resource(app, s, u, w, g):
    from ..datasets import acquire, catalog
    from .core import Budget

    details = g.payload["details"]
    require(
        w.limits == g.payload["budget"] and not w.state["job_ids"], "Outdated resource request", 409
    )
    if g.kind == "expanded_budget":
        w.limits = Budget.model_validate(details["requested"]).model_dump()
    else:
        item = details["source"]
        require(
            g.kind == "external_data_acquisition" and item in catalog(), "Unexpected source", 409
        )
        if item["provider"] != "scikit-learn":
            require(w.used.get("external", 0) < w.limits["external"], "External operation limit")
            charge(w, external=1)
        data = acquire(item, app.state.config.dataset_mb * 1000000)
        result = app.state.register_reviewed_data(
            s,
            u,
            w.workspace_id,
            w.inputs["paper_ids"][0],
            None,
            item["name"],
            item["description"],
            item["key"] + ".csv",
            data,
            item["task_type"],
            item["target_column"],
            item,
            commit=False,
        )
        event(
            s,
            w,
            "dataset_registered",
            "Reviewed source added to the library",
            "data",
            artifacts=[result["version_id"]],
        )
    w.status = "draft"
    put(w, gate_id=None)
