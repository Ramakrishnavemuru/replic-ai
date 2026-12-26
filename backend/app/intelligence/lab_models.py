"""Append-only snapshots keep settings, findings and per-run observations together."""

from uuid import uuid4
from datetime import datetime
from sqlalchemy import JSON, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column as col
from ..db import Base, now


def ref(table, **kw):
    return col(ForeignKey(table + ".id", ondelete="CASCADE"), index=True, **kw)


class Record:
    id: Mapped[str] = col(String(36), primary_key=True, default=lambda: str(uuid4()))
    created_at: Mapped[datetime] = col(DateTime(timezone=True), default=now)


class Dataset(Record, Base):
    __tablename__ = "lab_datasets"
    workspace_id: Mapped[int] = ref("projects")
    name: Mapped[str] = col(String(160))
    description: Mapped[str] = col(Text, default="")
    archived: Mapped[bool] = col(default=False)
    latest: Mapped[int] = col(default=1)
    revision: Mapped[int] = col(default=1)
    __mapper_args__ = {"version_id_col": revision}


class Version(Record, Base):
    __tablename__ = "lab_data_versions"
    __table_args__ = (UniqueConstraint("dataset_id", "number"),)
    dataset_id: Mapped[str] = ref("lab_datasets")
    paper_id: Mapped[int | None] = col(ForeignKey("papers.id", ondelete="SET NULL"), index=True)
    claim_id: Mapped[str | None] = col(ForeignKey("scientific_claims.id", ondelete="SET NULL"))
    number: Mapped[int]
    raw: Mapped[bytes] = col(deferred=True)
    sha256: Mapped[str] = col(String(64), index=True)
    info: Mapped[dict] = col(JSON)
    profile: Mapped[dict] = col(JSON, deferred=True)
    table: Mapped[bytes] = col(deferred=True)


class Split(Record, Base):
    __tablename__ = "lab_splits"
    version_id: Mapped[str] = ref("lab_data_versions")
    settings: Mapped[dict] = col(JSON)
    indices: Mapped[list] = col(JSON, deferred=True)
    findings: Mapped[list] = col(JSON)
    sha256: Mapped[str] = col(String(64))


class Plan(Record, Base):
    __tablename__ = "lab_plans"
    workspace_id: Mapped[int] = ref("projects")
    claim_id: Mapped[str] = ref("scientific_claims")
    version_id: Mapped[str] = ref("lab_data_versions")
    name: Mapped[str] = col(String(160))
    current: Mapped[int] = col(default=1)
    status: Mapped[str] = col(String(40), default="draft")
    revision: Mapped[int] = col(default=1)
    __mapper_args__ = {"version_id_col": revision}


class Snapshot(Record, Base):
    __tablename__ = "lab_configurations"
    __table_args__ = (UniqueConstraint("plan_id", "number"),)
    plan_id: Mapped[str] = ref("lab_plans")
    number: Mapped[int]
    split_id: Mapped[str] = ref("lab_splits")
    config: Mapped[dict] = col(JSON)
    code: Mapped[str] = col(Text, deferred=True)
    validation: Mapped[dict] = col(JSON)
    fingerprint: Mapped[str] = col(String(64))


class Decision(Record, Base):
    __tablename__ = "lab_decisions"
    snapshot_id: Mapped[str] = ref("lab_configurations")
    user_id: Mapped[int] = ref("users")
    decision: Mapped[str] = col(String(32))
    note: Mapped[str] = col(Text)
    fingerprint: Mapped[str] = col(String(64))


class Execution(Record, Base):
    __tablename__ = "lab_executions"
    plan_id: Mapped[str] = ref("lab_plans")
    decision_id: Mapped[str] = ref("lab_decisions")
    active_plan: Mapped[str | None] = col(String(36), unique=True)
    status: Mapped[str] = col(String(40), index=True, default="queued")
    started_at: Mapped[datetime | None] = col(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = col(DateTime(timezone=True))
    exit_code: Mapped[int | None]
    error: Mapped[str | None] = col(Text)
    manifest: Mapped[dict] = col(JSON, default=dict)
    metrics: Mapped[dict] = col(JSON, default=dict)
    logs: Mapped[str] = col(Text, default="", deferred=True)


class Event(Record, Base):
    __tablename__ = "lab_run_events"
    run_id: Mapped[str] = ref("lab_executions")
    status: Mapped[str] = col(String(40))
    message: Mapped[str] = col(Text)


class Artifact(Record, Base):
    __tablename__ = "lab_artifacts"
    __table_args__ = (UniqueConstraint("run_id", "name"),)
    run_id: Mapped[str] = ref("lab_executions")
    name: Mapped[str] = col(String(80))
    content: Mapped[bytes] = col(deferred=True)
    size: Mapped[int]
    sha256: Mapped[str] = col(String(64))


class Verification(Record, Base):
    __tablename__ = "lab_verifications"
    run_id: Mapped[str] = ref("lab_executions", unique=True)
    claim_id: Mapped[str] = ref("scientific_claims")
    claim_version: Mapped[int]
    status: Mapped[str] = col(String(40))
    report: Mapped[dict] = col(JSON, deferred=True)
