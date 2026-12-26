"""Durable index queue, with a single writer and generation-checked publication."""

import base64
import logging
import os
from pathlib import Path
import time
from uuid import uuid4
from threading import RLock, BoundedSemaphore
from sqlalchemy import select, update, delete
from fastapi import HTTPException
from pydantic import Field
from .. import db
from . import chunking, entities, network
from .models import Figure, Preference, Job
from .research_models import IndexJob, Chunk, Member, Study, SearchRun, Finding
from .security import confined
from .workspaces import Input, FINISHED
from .vectors import ResearchStore

READY = ("completed", "partially_indexed")
WORKING = (
    "chunking",
    "generating_embeddings",
    "building_keyword_index",
    "updating_knowledge_graph",
)
log = logging.getLogger("uvicorn.error")


def queue(s, p):
    j = s.get(IndexJob, p.id)
    if not j:
        j = IndexJob(paper_id=p.id, workspace_id=p.project_id)
        s.add(j)
    j.status = "queued"
    j.generation = str(uuid4())
    j.updated_at = db.now()
    return j


def status(j, cfg):
    if not j:
        return {"status": "not_indexed", "count": 0}
    data = {
        c: getattr(j, c)
        for c in (
            "paper_id",
            "source_version",
            "embedding_model",
            "dimensions",
            "status",
            "count",
            "vector_ready",
            "graph_ready",
            "details",
            "updated_at",
        )
    }
    if j.status in READY and (
        (cfg.enable_graphrag and not j.graph_ready and not j.details.get("warnings"))
        or j.embedding_model != chunking.model_name(cfg)
        or j.details.get("chunking") != [cfg.research_chunk_words, cfg.research_overlap_words]
    ):
        data.update(status="outdated", vector_ready=False)
    return data


def cleanup(app, s, uid, wid, pid=None):
    with app.state.index_lock:
        graph = app.state.rag["graph"]
        if graph.settings.enable_graphrag and pid:
            try:
                network.persist(graph, uid, wid, pid, [])
            except Exception as exc:
                raise HTTPException(503, "Graph cleanup failed. Check Neo4j and retry.") from exc
        stmt = delete(IndexJob).where(IndexJob.workspace_id == wid)
        if pid:
            stmt = stmt.where(IndexJob.paper_id == pid)
            s.execute(
                delete(Study).where(
                    Study.id.in_(select(Member.study_id).where(Member.paper_id == pid))
                )
            )
            for run in s.scalars(select(SearchRun).where(SearchRun.workspace_id == wid)):
                if pid in run.paper_ids:
                    s.delete(run)
        s.execute(stmt)
        app.state.rag["store"].delete(uid, wid, [pid] if pid else None)


class Description(Input):
    description: str = Field(max_length=1000)


def describe(app, s, p, uid, cfg, warnings):
    pref = s.get(Preference, uid)
    if (
        not cfg.vision_model
        or cfg.llm_provider == "none"
        or pref
        and pref.provider not in ("server", cfg.llm_provider)
    ):
        return {}
    descriptions = {}
    deadline = time.monotonic() + 60
    for f in s.scalars(select(Figure).where(Figure.paper_id == p.id).limit(8)):
        try:
            raw = confined(app.state.storage, f.path).read_bytes()
            result, _ = app.state.rag["llm"].generate(
                Description,
                "Describe only visible diagram structure. Omit numbers, quantities and chart values.",
                {},
                image=base64.b64encode(raw).decode(),
                deadline=deadline,
            )
            if result.description and not any(ch.isdigit() for ch in result.description):
                descriptions[f.id] = result.description
        except Exception:
            warnings.append("Vision unavailable. Check original figures.")
            break
    return descriptions


def run(app, pid, generation):
    rag = app.state.rag
    cfg = rag["settings"]
    t = time.monotonic()
    warnings = []
    details = {
        "warnings": warnings,
        "chunking": [cfg.research_chunk_words, cfg.research_overlap_words],
    }
    with app.state.SessionLocal() as s:

        def publish(stage, **values):
            count = s.execute(
                update(IndexJob)
                .where(IndexJob.paper_id == pid, IndexJob.generation == generation)
                .values(status=stage, updated_at=db.now(), **values)
            ).rowcount
            if not count:
                s.rollback()
                return False
            s.commit()
            return True

        if not publish("chunking"):
            return
        p = s.get(db.Paper, pid)
        if not p:
            return
        uid = s.get(db.Project, p.project_id).user_id
        j = s.get(IndexJob, pid)
        rows, fingerprint = chunking.build(s, p, uid, cfg, describe(app, s, p, uid, cfg, warnings))
        if not rows:
            publish(
                "failed",
                details={"warnings": ["No readable evidence. Check OCR and retry processing."]},
            )
            return
        from .agents.projection import attach

        attach(s, p, uid, rows)
        version = j.source_version + int(j.fingerprint != fingerprint)
        for row in rows:
            row.source_version = version
            entities.enrich(row)
        versions = {
            f["value"]
            for row in rows
            for f in row.attributes["features"]
            if f["field"] == "dataset_version" and f["basis"] == "reported"
        }
        datasets = {
            f["value"].casefold()
            for row in rows
            for f in row.attributes["features"]
            if f["field"] == "dataset"
        }
        if versions:
            for row in rows:
                row.attributes["dataset_version"] = (
                    next(iter(versions))
                    if len(versions) == len(datasets) == 1
                    else "ambiguous version in paper " + str(pid)
                )
        if not publish("generating_embeddings"):
            return
        dim = None
        before = time.monotonic()
        with app.state.index_lock:
            if not s.scalar(
                select(IndexJob.paper_id).where(
                    IndexJob.paper_id == pid, IndexJob.generation == generation
                )
            ):
                return
            s.commit()
            if cfg.research_vectors:
                try:
                    dim, details["encoded"] = app.state.vectors.index(rows)
                except Exception as e:
                    log.warning("Vector indexing unavailable (%s)", type(e).__name__)
                    warnings.append(
                        "Embedding model or Chroma unavailable. Check model cache and reindex."
                    )
            else:
                warnings.append("Vector indexing disabled. Keyword retrieval available.")
        details["embedding_ms"] = round(1000 * (time.monotonic() - before))
        if not publish("building_keyword_index"):
            return
        s.execute(delete(Chunk).where(Chunk.paper_id == pid))
        s.add_all(rows)
        if not publish(
            "updating_knowledge_graph",
            source_version=version,
            fingerprint=fingerprint,
            count=len(rows),
            vector_ready=bool(dim),
            dimensions=dim,
            graph_ready=False,
            embedding_model=chunking.model_name(cfg),
        ):
            return
        graph_ready = False
        if cfg.enable_graphrag:
            with app.state.index_lock:
                if not s.scalar(
                    select(IndexJob.paper_id).where(
                        IndexJob.paper_id == pid, IndexJob.generation == generation
                    )
                ):
                    return
                gaps = s.scalars(
                    select(Finding)
                    .join(Member, Member.study_id == Finding.study_id)
                    .where(
                        Member.paper_id == pid,
                        Finding.kind == "gap",
                        Finding.review_status != "rejected",
                    )
                    .limit(500)
                ).all()
                try:
                    network.persist(rag["graph"], uid, p.project_id, pid, rows, gaps)
                    graph_ready = True
                except Exception as e:
                    log.warning("Graph indexing unavailable (%s)", type(e).__name__)
                    warnings.append("Neo4j unavailable. Rebuild when connected.")
        details["duration_ms"] = round(1000 * (time.monotonic() - t))
        publish(
            "partially_indexed" if warnings else "completed",
            details=details,
            graph_ready=graph_ready,
        )


def setup(app):
    rag = app.state.rag
    if Path("data/models/hub").is_dir():
        os.environ.setdefault("HF_HOME", str(Path("data/models").resolve()))
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    app.state.search_slots = BoundedSemaphore(3)
    app.state.index_lock = RLock()
    app.state.vectors = ResearchStore(rag["settings"], rag["store"].embeddings)


def worker(app, stop):
    with app.state.SessionLocal() as s:
        # Adopt only previously processed Phase 1 records. Legacy PDFs stay opt-in.
        for p in s.scalars(
            select(db.Paper)
            .join(Job)
            .outerjoin(IndexJob, IndexJob.paper_id == db.Paper.id)
            .where(
                Job.status.in_(("completed", "partially_completed")), IndexJob.paper_id.is_(None)
            )
        ):
            queue(s, p)
        s.execute(update(IndexJob).where(IndexJob.status.in_(WORKING)).values(status="queued"))
        s.commit()
    while not stop.is_set():
        key = None
        try:
            with app.state.SessionLocal() as s:
                key = s.execute(
                    select(IndexJob.paper_id, IndexJob.generation)
                    .where(
                        IndexJob.status == "queued",
                        ~IndexJob.paper_id.in_(
                            select(Job.paper_id).where(Job.status.not_in(FINISHED))
                        ),
                    )
                    .order_by(IndexJob.updated_at)
                    .limit(1)
                ).first()
            if key:
                run(app, *key)
            else:
                stop.wait(0.25)
        except Exception as exc:
            log.error("Index job failed (%s)", type(exc).__name__)
            if key:
                with app.state.SessionLocal() as s:
                    s.execute(
                        update(IndexJob)
                        .where(IndexJob.paper_id == key[0], IndexJob.generation == key[1])
                        .values(
                            status="failed",
                            details={
                                "warnings": [
                                    "Index failed. Check document size, service logs and retry."
                                ]
                            },
                        )
                    )
                    s.commit()
            stop.wait(0.5)
