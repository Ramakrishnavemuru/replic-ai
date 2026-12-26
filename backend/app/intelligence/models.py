"""Extensions share original owner, project, paper and page IDs."""

from datetime import datetime
from uuid import uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column as col

from ..db import Base, now


def fk(target, **kwargs):
    return col(ForeignKey(target, ondelete="CASCADE"), **kwargs)


def created():
    return col(DateTime(timezone=True), default=now)


class Workspace(Base):
    __tablename__ = "workspace_details"
    project_id: Mapped[int] = fk("projects.id", primary_key=True)
    topic: Mapped[str] = col(String(300), default="")
    description: Mapped[str] = col(Text, default="")
    tags: Mapped[list] = col(JSON, default=list)
    updated_at: Mapped[datetime] = created()


class Preference(Base):
    __tablename__ = "user_preferences"
    user_id: Mapped[int] = fk("users.id", primary_key=True)
    provider: Mapped[str] = col(String(32), default="server")


class Metadata(Base):
    __tablename__ = "paper_metadata"
    __table_args__ = (
        UniqueConstraint("project_id", "doi"),
        UniqueConstraint("project_id", "checksum"),
    )
    paper_id: Mapped[int] = fk("papers.id", primary_key=True)
    project_id: Mapped[int] = fk("projects.id", index=True)
    checksum: Mapped[str | None] = col(String(64))
    doi: Mapped[str | None] = col(String(256))
    abstract: Mapped[str] = col(Text, default="")
    year: Mapped[int | None]
    venue: Mapped[str] = col(String(500), default="")
    language: Mapped[str] = col(String(50), default="")
    source_url: Mapped[str | None] = col(Text)
    size: Mapped[int | None]
    tags: Mapped[list] = col(JSON, default=list)
    edits: Mapped[list] = col(JSON, default=list)
    analysis: Mapped[dict] = col(JSON, default=dict)
    warnings: Mapped[list] = col(JSON, default=list)
    readiness: Mapped[dict] = col(JSON, default=dict)
    ready: Mapped[bool] = col(default=False)
    updated_at: Mapped[datetime] = created()


class Author(Base):
    __tablename__ = "paper_authors"
    paper_id: Mapped[int] = fk("papers.id", primary_key=True)
    position: Mapped[int] = col(primary_key=True)
    name: Mapped[str] = col(String(300), index=True)


class Element(Base):
    __tablename__ = "paper_sections"
    id: Mapped[int] = col(primary_key=True)
    paper_id: Mapped[int] = fk("papers.id", index=True)
    page_number: Mapped[int]
    section: Mapped[str | None] = col(String(200))
    sequence: Mapped[int]
    text: Mapped[str] = col(Text)
    bbox: Mapped[list | None] = col(JSON)
    method: Mapped[str] = col(String(20))
    confidence: Mapped[float | None]
    warnings: Mapped[list] = col(JSON, default=list)


class Artifact:
    id: Mapped[int] = col(primary_key=True)
    paper_id: Mapped[int] = fk("papers.id", index=True)
    page_number: Mapped[int]
    caption: Mapped[str | None] = col(Text)
    bbox: Mapped[list] = col(JSON)
    warnings: Mapped[list] = col(JSON, default=list)


class Table(Artifact, Base):
    __tablename__ = "paper_tables"
    columns: Mapped[list] = col(JSON)
    rows: Mapped[list] = col(JSON)


class Figure(Artifact, Base):
    __tablename__ = "paper_figures"
    path: Mapped[str] = col(Text)


class Job(Base):
    __tablename__ = "processing_jobs"
    paper_id: Mapped[int] = fk("papers.id", primary_key=True)
    status: Mapped[str] = col(String(32), index=True)
    mode: Mapped[str] = col(String(16), default="full")
    attempt: Mapped[int] = col(default=1)
    error: Mapped[str | None] = col(Text)
    started_at: Mapped[datetime] = created()
    duration_ms: Mapped[int | None]


class Event(Base):
    __tablename__ = "processing_events"
    id: Mapped[int] = col(primary_key=True)
    paper_id: Mapped[int] = fk("papers.id", index=True)
    attempt: Mapped[int]
    status: Mapped[str] = col(String(32))
    message: Mapped[str | None] = col(Text)
    created_at: Mapped[datetime] = created()


class ScientificClaim(Base):
    __tablename__ = "scientific_claims"
    __table_args__ = (UniqueConstraint("paper_id", "fingerprint"),)
    id: Mapped[str] = col(String(36), primary_key=True, default=lambda: str(uuid4()))
    paper_id: Mapped[int] = fk("papers.id", index=True)
    fingerprint: Mapped[str] = col(String(64))
    original: Mapped[dict] = col(JSON)
    current: Mapped[dict] = col(JSON)
    review_status: Mapped[str] = col(String(20), default="pending", index=True)
    testable: Mapped[bool]
    claim_type: Mapped[str] = col(String(32))
    version: Mapped[int] = col(default=1)
    __mapper_args__ = {"version_id_col": version}


class Evidence(Base):
    __tablename__ = "claim_evidence"
    id: Mapped[int] = col(primary_key=True)
    claim_id: Mapped[str] = fk("scientific_claims.id", index=True)
    page_number: Mapped[int]
    section: Mapped[str | None] = col(String(200))
    evidence_text: Mapped[str] = col(Text)


class Revision(Base):
    __tablename__ = "claim_revisions"
    id: Mapped[int] = col(primary_key=True)
    claim_id: Mapped[str] = fk("scientific_claims.id", index=True)
    user_id: Mapped[int] = fk("users.id")
    snapshot: Mapped[dict] = col(JSON)
    created_at: Mapped[datetime] = created()


class Audit(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = col(primary_key=True)
    user_id: Mapped[int] = fk("users.id", index=True)
    action: Mapped[str] = col(String(64))
    resource: Mapped[str] = col(String(80))
    created_at: Mapped[datetime] = created()


class WorkerPulse(Base):
    """No identity, secrets or host details in the shared health signal."""

    __tablename__ = "worker_pulse"
    role: Mapped[str] = col(String(32), primary_key=True)
    at: Mapped[datetime] = created()
    image: Mapped[str] = col(String(64))
    ready: Mapped[bool]
