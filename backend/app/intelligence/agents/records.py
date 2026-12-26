"""SQL is authoritative for both graph checkpoints and operation identities."""

from datetime import datetime
from sqlalchemy import JSON, DateTime, UniqueConstraint, Text
from sqlalchemy.orm import Mapped, mapped_column as col
from ...db import Base, now
from ..lab_models import Record, ref


class Flow(Record, Base):
    __tablename__ = "agent_workflows"
    __table_args__ = (UniqueConstraint("workspace_id", "request_key"),)
    workspace_id: Mapped[int] = ref("projects")
    owner_id: Mapped[int] = ref("users")
    request_key: Mapped[str]
    objective: Mapped[str] = col(Text)
    kind: Mapped[str]
    inputs: Mapped[dict] = col(JSON)
    status: Mapped[str] = col(index=True, default="draft")
    stage: Mapped[str] = col(default="discovery")
    state: Mapped[dict] = col(JSON, default=dict)
    limits: Mapped[dict] = col(JSON)
    used: Mapped[dict] = col(JSON, default=dict)
    reason: Mapped[str] = col(default="")
    updated_at: Mapped[datetime] = col(DateTime(timezone=True), default=now, onupdate=now)
    revision: Mapped[int] = col(default=1)
    __mapper_args__ = {"version_id_col": revision}


class Source(Base):
    __tablename__ = "agent_sources"
    flow_id: Mapped[str] = ref("agent_workflows", primary_key=True)
    paper_id: Mapped[int] = ref("papers", primary_key=True)


class Child(Record):
    flow_id: Mapped[str] = ref("agent_workflows")


class Step(Child, Base):
    __tablename__ = "agent_checkpoints"
    __table_args__ = (UniqueConstraint("flow_id", "number"),)
    number: Mapped[int]
    stage: Mapped[str]
    agent: Mapped[str]
    decision: Mapped[dict] = col(JSON)
    checkpoint: Mapped[dict] = col(JSON)
    output: Mapped[dict] = col(JSON)
    duration_ms: Mapped[int]


class Activity(Base):
    __tablename__ = "agent_events"
    id: Mapped[int] = col(primary_key=True)
    flow_id: Mapped[str] = ref("agent_workflows")
    created_at: Mapped[datetime] = col(DateTime(timezone=True), default=now)
    agent: Mapped[str]
    kind: Mapped[str]
    summary: Mapped[str]
    status: Mapped[str]
    tool: Mapped[str | None]
    duration_ms: Mapped[int] = col(default=0)
    artifacts: Mapped[list] = col(JSON, default=list)
    error: Mapped[str | None]
    operation_key: Mapped[str | None] = col(unique=True)


class Memory(Child, Base):
    __tablename__ = "agent_memories"
    workspace_id: Mapped[int] = ref("projects")
    category: Mapped[str] = col(index=True)
    content: Mapped[dict] = col(JSON)
    provenance: Mapped[dict] = col(JSON)
    review_status: Mapped[str] = col(default="pending")
    updated_at: Mapped[datetime] = col(DateTime(timezone=True), default=now, onupdate=now)
    expires_at: Mapped[datetime | None] = col(DateTime(timezone=True))


class Gate(Child, Base):
    __tablename__ = "agent_requests"
    agent: Mapped[str]
    kind: Mapped[str]
    payload: Mapped[dict] = col(JSON)
    digest: Mapped[str] = col(unique=True)


class Vote(Child, Base):
    __tablename__ = "agent_reviews"
    gate_id: Mapped[str] = ref("agent_requests", unique=True)
    user_id: Mapped[int] = ref("users")
    digest: Mapped[str]
    action: Mapped[str]
    note: Mapped[str]


class Job(Child, Base):
    __tablename__ = "agent_operations"
    __table_args__ = (UniqueConstraint("flow_id", "operation"),)
    operation: Mapped[str]
    role: Mapped[str]
    snapshot_id: Mapped[str] = ref("lab_configurations", unique=True)
    gate_id: Mapped[str] = ref("agent_requests")
    run_id: Mapped[str | None] = ref("lab_executions", unique=True)


class Repair(Child, Base):
    __tablename__ = "agent_repairs"
    __table_args__ = (UniqueConstraint("flow_id", "attempt"),)
    failed_id: Mapped[str] = ref("lab_executions")
    attempt: Mapped[int]
    diagnosis: Mapped[dict] = col(JSON)
    review: Mapped[dict] = col(JSON)
    job_id: Mapped[str | None] = ref("agent_operations")
    outcome: Mapped[str]


class Study(Child, Base):
    __tablename__ = "agent_studies"
    baseline_id: Mapped[str] = ref("lab_executions")
    spec: Mapped[dict] = col(JSON)
    status: Mapped[str]
    results: Mapped[dict] = col(JSON, default=dict)
    gate_id: Mapped[str] = ref("agent_requests", unique=True)


class Trial(Record, Base):
    __tablename__ = "agent_trials"
    __table_args__ = (UniqueConstraint("study_id", "number"),)
    study_id: Mapped[str] = ref("agent_studies")
    number: Mapped[int]
    job_id: Mapped[str] = ref("agent_operations", unique=True)
    params: Mapped[dict] = col(JSON)
    status: Mapped[str]
    value: Mapped[float | None]
    cost: Mapped[dict] = col(JSON, default=dict)


class Hypothesis(Child, Base):
    __tablename__ = "agent_hypotheses"
    proposal: Mapped[dict] = col(JSON)
    review_status: Mapped[str] = col(default="candidate")
    design: Mapped[dict] = col(JSON, default=dict)
    evaluation: Mapped[dict] = col(JSON, default=dict)
    gate_id: Mapped[str | None] = ref("agent_requests")
    revision: Mapped[int] = col(default=1)
    __mapper_args__ = {"version_id_col": revision}


class Report(Child, Base):
    __tablename__ = "agent_reports"
    __table_args__ = (UniqueConstraint("flow_id", "number"),)
    number: Mapped[int]
    body: Mapped[dict] = col(JSON)
