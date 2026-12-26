"""Only state transitions and immutable approval checks are shared with the API."""

from .. import db
from .lab_models import Event, Snapshot, Execution, Plan, Decision
from .planning import validate_snapshot
from .protocol import require
from sqlalchemy import select


def lock_tolerances(s, p, x):
    prior = (
        select(Snapshot)
        .join(Decision)
        .join(Execution, Execution.decision_id == Decision.id)
        .join(Plan, Plan.id == Execution.plan_id)
        .where(
            Plan.workspace_id == p.workspace_id,
            Execution.status.in_(
                ("queued", "preparing_sandbox", "running", "evaluating", "completed")
            ),
        )
    )
    ids = {m["id"] for m in x.config["published_results"]}
    for prev in s.scalars(prior):
        if ids.intersection(m["id"] for m in prev.config["published_results"]):
            old = prev.config["verification_tolerance"]
            require(
                all(old[k] == v for k, v in x.config["verification_tolerance"].items() if k in old),
                "A previously executed claim metric has a locked tolerance",
                409,
            )


ACTIVE = ("preparing_sandbox", "running", "evaluating", "cancelling")


def transition(s, r, status, message):
    r.status = status
    s.add(Event(run_id=r.id, status=status, message=message))
    if status not in ACTIVE and status != "queued":
        r.active_plan = None
        r.ended_at = db.now()
        if status != "completed":
            r.error = message


def approved(s, p, x, a, uid, cfg, run_id=None):
    require(
        a
        and a.decision == "approved"
        and a.snapshot_id == x.id
        and a.user_id == uid
        and a.fingerprint == x.fingerprint
        and p.status == "approved",
        "Explicit current approval required",
        409,
    )
    lock_tolerances(s, p, x)
    v, split = validate_snapshot(s, p, x, cfg)
    if x.config.get("automation"):
        from .agents.approval import check_job

        v = check_job(s, x, v, a, uid, run_id)
    return v, split
