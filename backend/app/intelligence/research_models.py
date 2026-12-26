"""Phase two. Immutable evidence snapshots stay attached to the source selection."""

from datetime import datetime
from uuid import uuid4
from sqlalchemy import JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column as col
from ..db import Base
from .models import created, fk


def key():
    return col(String(36), primary_key=True, default=lambda: str(uuid4()))


class IndexJob(Base):
    __tablename__ = "research_indexes"
    paper_id: Mapped[int] = fk("papers.id", primary_key=True)
    workspace_id: Mapped[int] = fk("projects.id", index=True)
    status: Mapped[str] = col(String(32), index=True)
    generation: Mapped[str] = col(String(36))
    source_version: Mapped[int] = col(default=0)
    fingerprint: Mapped[str] = col(default="")
    embedding_model: Mapped[str] = col(default="")
    dimensions: Mapped[int | None]
    count: Mapped[int] = col(default=0)
    vector_ready: Mapped[bool] = col(default=False)
    graph_ready: Mapped[bool] = col(default=False)
    details: Mapped[dict] = col(JSON, default=dict)
    updated_at: Mapped[datetime] = created()


class Chunk(Base):
    __tablename__ = "research_chunks"
    id: Mapped[str] = key()
    owner_id: Mapped[int] = fk("users.id", index=True)
    workspace_id: Mapped[int] = fk("projects.id", index=True)
    paper_id: Mapped[int] = fk("papers.id", index=True)
    source_version: Mapped[int]
    paper_title: Mapped[str] = col(String(300))
    page_start: Mapped[int]
    page_end: Mapped[int]
    section: Mapped[str | None]
    content_type: Mapped[str] = col(String(32), index=True)
    content: Mapped[str] = col(Text)
    source_element_ids: Mapped[list] = col(JSON)
    chunk_index: Mapped[int]
    content_hash: Mapped[str] = col(String(64), index=True)
    embedding_model: Mapped[str]
    tokens: Mapped[list] = col(JSON)
    attributes: Mapped[dict] = col(JSON)
    created_at: Mapped[datetime] = created()


class Study(Base):
    __tablename__ = "research_studies"
    id: Mapped[str] = key()
    workspace_id: Mapped[int] = fk("projects.id", index=True)
    kind: Mapped[str] = col(String(20), index=True)
    title: Mapped[str]
    categories: Mapped[list] = col(JSON, default=list)
    results: Mapped[dict] = col(JSON, default=dict)
    created_at: Mapped[datetime] = created()


class Member(Base):
    __tablename__ = "study_papers"
    study_id: Mapped[str] = fk("research_studies.id", primary_key=True)
    paper_id: Mapped[int] = fk("papers.id", primary_key=True)
    position: Mapped[int]


class Finding(Base):
    __tablename__ = "research_findings"
    id: Mapped[str] = key()
    study_id: Mapped[str] = fk("research_studies.id", index=True)
    kind: Mapped[str] = col(String(20))
    category: Mapped[str] = col(index=True)
    strength: Mapped[str | None]
    detail: Mapped[dict] = col(JSON)
    evidence: Mapped[list] = col(JSON)
    review_status: Mapped[str] = col(default="pending")
    saved: Mapped[bool] = col(default=False)
    created_at: Mapped[datetime] = created()


class FindingEdit(Base):
    __tablename__ = "finding_history"
    id: Mapped[str] = key()
    finding_id: Mapped[str] = fk("research_findings.id", index=True)
    user_id: Mapped[int] = fk("users.id")
    snapshot: Mapped[dict] = col(JSON)
    created_at: Mapped[datetime] = created()


class SearchRun(Base):
    __tablename__ = "research_retrieval_runs"
    id: Mapped[str] = key()
    workspace_id: Mapped[int] = fk("projects.id", index=True)
    conversation_id: Mapped[int | None] = fk("conversations.id", index=True)
    message_id: Mapped[int | None] = fk("chat_messages.id", unique=True)
    paper_ids: Mapped[list] = col(JSON)
    question: Mapped[str]
    trace: Mapped[dict] = col(JSON)
    evidence: Mapped[list] = col(JSON)
    citations: Mapped[list] = col(JSON)
    created_at: Mapped[datetime] = created()


class External(Base):
    __tablename__ = "external_research"
    __table_args__ = (UniqueConstraint("workspace_id", "identity"),)
    id: Mapped[str] = key()
    workspace_id: Mapped[int] = fk("projects.id", index=True)
    identity: Mapped[str] = col(String(64))
    data: Mapped[dict] = col(JSON)
    saved: Mapped[bool] = col(default=False)
    excluded: Mapped[bool] = col(default=False)
    created_at: Mapped[datetime] = created()
