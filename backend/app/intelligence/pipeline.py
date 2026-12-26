import base64
import logging
import secrets
import time
from contextlib import asynccontextmanager
from threading import BoundedSemaphore, Lock, Thread
from threading import Event as Signal

from fastapi import HTTPException
from sqlalchemy import delete, select, update

from .. import db
from ..rag.llm import ProviderError
from . import claims, parser, compact, indexing, clustering
from .models import Author, Element, Event, Figure, Job, Metadata, Preference, Table
from .security import confined
from .workspaces import FINISHED, touch

log = logging.getLogger("uvicorn.error")


def idle(s, paper_id):
    job = s.get(Job, paper_id)
    if job and job.status not in FINISHED:
        raise HTTPException(409, "Wait for paper processing to finish")


def transition(s, j, status, message=None):
    if status in ("completed", "partially_completed"):
        indexing.queue(s, s.get(db.Paper, j.paper_id))
    j.status = status
    j.error = message
    if status in FINISHED:
        j.duration_ms = max(
            0,
            int((db.now() - db.utc(j.started_at)).total_seconds() * 1000),
        )
    s.add(Event(paper_id=j.paper_id, attempt=j.attempt, status=status, message=message))
    s.commit()


def enqueue(s, p, mode, new=False):
    existing = s.get(indexing.IndexJob, p.id)
    if existing:
        indexing.queue(s, p)
    j = s.get(Job, p.id)
    if not j:
        j = Job(paper_id=p.id, attempt=1)
        s.add(j)
    else:
        idle(s, p.id)
        j.attempt += 1
    j.started_at = db.now()
    j.duration_ms = None
    j.error = None
    j.mode = mode
    j.status = "queued"
    if new:
        s.add(Event(paper_id=p.id, attempt=j.attempt, status="uploaded"))
    s.add(Event(paper_id=p.id, attempt=j.attempt, status="queued"))


def authors(s, id, values):
    s.execute(delete(Author).where(Author.paper_id == id))
    s.add_all([Author(paper_id=id, position=i, name=name) for i, name in enumerate(values) if name])


def extract_document(app, s, j, p, m, deadline):
    cfg = app.state.config
    path = confined(app.state.storage, p.storage_path)
    if not path.is_file():
        raise HTTPException(404, "Original PDF missing from storage")
    with app.state.parsers:
        doc = parser.run(path, "parse", cfg, timeout=remaining(deadline))
    warnings = doc["warnings"]
    if doc["scans"]:
        transition(s, j, "ocr_processing")
    for num in doc["scans"]:
        items = [e for e in doc["elements"] if e["page_number"] == num]
        message = None
        if not cfg.ocr:
            message = "OCR unavailable. Enable OCR and install Tesseract."
        else:
            try:
                with app.state.ocr_slots:
                    result = parser.run(path, "ocr", cfg, num, min(45, remaining(deadline)))
                if result["text"]:
                    if (result["confidence"] or 0) < 70:
                        message = "Low OCR confidence. Review against PDF."
                    items.append(
                        dict(
                            page_number=num,
                            method="ocr",
                            bbox=None,
                            section=items[0]["section"],
                            warnings=[message] if message else [],
                            **result,
                        )
                    )
                    doc["elements"].append(items[-1])
                else:
                    message = "OCR found no readable text."
            except (HTTPException, TimeoutError):
                message = "OCR failed or timed out."
        if message:
            warnings.append(f"Page {num} — {message}")
            if message not in items[-1]["warnings"]:
                items[-1]["warnings"].append(message)
    transition(s, j, "extracting_metadata")
    old_paths = [
        confined(app.state.storage, f)
        for f in s.scalars(select(Figure.path).where(Figure.paper_id == p.id))
    ]
    new_paths = []
    try:
        for model in (Element, Figure, Table, db.Page):
            s.execute(delete(model).where(model.paper_id == p.id))
        pages = {i: [] for i in range(1, p.pages + 1)}
        abstract = []
        for sequence, item in enumerate(
            sorted(doc["elements"], key=lambda item: item["page_number"])
        ):
            s.add(Element(paper_id=p.id, sequence=sequence, **item))
            if item["text"]:
                pages[item["page_number"]].append(item["text"])
                if item["section"] == "Abstract" and item["text"].lower() != "abstract":
                    abstract.append(item["text"])
        pages = {i: "\n\n".join(parts) for i, parts in pages.items()}
        s.add_all([db.Page(paper_id=p.id, number=i, text=text) for i, text in pages.items()])
        for t in doc["tables"]:
            s.add(Table(paper_id=p.id, **t))
        for fig in doc["figures"]:
            file = path.parent / (secrets.token_hex(20) + ".png")
            new_paths.append(file)
            file.write_bytes(base64.b64decode(fig.pop("png")))
            file.chmod(0o600)
            s.add(Figure(paper_id=p.id, path=str(file), **fig))
        metadata = doc["meta"]
        if not m.doi and metadata.get("doi") and "doi" not in m.edits:
            duplicate = s.scalar(
                select(Metadata.paper_id).where(
                    Metadata.project_id == p.project_id, Metadata.doi == metadata["doi"]
                )
            )
            if duplicate:
                warnings.append("Detected DOI already belongs to another paper. Review metadata.")
            else:
                m.doi = metadata["doi"]
        if (
            metadata["authors"]
            and "authors" not in m.edits
            and not s.scalar(select(Author.name).where(Author.paper_id == p.id))
        ):
            authors(s, p.id, metadata["authors"])
        if metadata["language"] and "language" not in m.edits:
            m.language = metadata["language"]
        if not m.abstract and "abstract" not in m.edits:
            m.abstract = "\n".join(abstract)[:30000]
        first = next((line.strip() for line in pages[1].splitlines() if line.strip()), "")
        if p.title == p.filename and "title" not in m.edits and first:
            p.title = first[:300]
        if not any(pages.values()) and not warnings:
            warnings.append("No readable document text")
        m.warnings = warnings
        m.updated_at = db.now()
        m.readiness = claims.readiness(pages, [])
        m.ready = m.readiness["available"] == m.readiness["total"]
        touch(s, p.project_id)
        s.commit()
    except Exception:
        for file in new_paths:
            file.unlink(missing_ok=True)
        raise
    for file in old_paths:
        file.unlink(missing_ok=True)
    return pages


def remaining(deadline):
    seconds = deadline - time.monotonic()
    if seconds <= 0:
        raise TimeoutError
    return seconds


def analyze(app, s, j, p, m, pages, deadline):
    llm = app.state.rag["llm"]
    status = llm.status()
    preference = s.get(Preference, s.get(db.Project, p.project_id).user_id)
    if not any(pages.values()):
        state = "no_readable_text"
    elif preference and (
        preference.provider == "none" or preference.provider not in ("server", status["provider"])
    ):
        state = "disabled"
    elif not status["configured"]:
        state = "configuration_required"
    else:
        state = "extracting"
    explicit = clustering.extract(pages)
    if explicit:
        transition(s, j, "extracting_claims")
        for result in explicit.claims:
            if all(
                claims.valid(ref, pages) for ref in result.source_references
            ) and claims.numeric_support(
                result, [r.evidence_text for r in result.source_references]
            ):
                claims.store(s, p, result)
        facts = [f.model_dump() for f in explicit.facts]
        m.analysis = dict(
            status="completed",
            provider="literal extraction",
            model="Cited clustering protocol",
            facts=facts,
            usage=[],
        )
        m.readiness = claims.readiness(pages, facts)
        m.ready = m.readiness["available"] == m.readiness["total"]
        return []
    previous = m.analysis
    if state != "extracting":
        m.analysis = {**previous, "status": state, "facts": previous.get("facts", [])}
        s.commit()
        return []
    transition(s, j, "extracting_claims")
    warnings = []
    facts = []
    usage = []
    for i, chunk in enumerate(
        claims.chunks(pages, 4000 if app.state.rag["settings"].llm_compact else 12000)
    ):
        if i >= app.state.config.llm_max_chunks:
            warnings.append("AI context limit reached. Analysis covers only part of the paper.")
            break
        remaining(deadline)
        try:
            if app.state.rag["settings"].llm_compact:
                result, used = compact.extract(llm, chunk, deadline, pages)
            else:
                result, used = llm.generate(
                    claims.Extraction, claims.TASK, {"pages": chunk}, deadline=deadline
                )
        except ProviderError as exc:
            warnings.append(str(exc))
            break
        usage.append(
            {
                k: v
                for k, v in used.items()
                if isinstance(v, int)
                and k
                in (
                    "completion_tokens",
                    "prompt_tokens",
                    "total_tokens",
                    "prompt_eval_count",
                    "eval_count",
                )
            }
        )
        for fact in result.facts:
            if claims.valid(fact.reference, chunk):
                facts.append(fact.model_dump())
            else:
                warnings.append("Discarded a fact without matching evidence.")
        for c in result.claims:
            if all(
                claims.valid(ref, chunk) for ref in c.source_references
            ) and claims.numeric_support(c, [ref.evidence_text for ref in c.source_references]):
                claims.store(s, p, c)
            else:
                warnings.append("Discarded a claim with unmatched evidence, value or unit.")
        m.analysis = dict(
            status="partial",
            facts=facts.copy(),
            usage=usage.copy(),
            model=status["model"],
            provider=status["provider"],
        )
        s.commit()
        remaining(deadline)
    m.analysis = {
        **m.analysis,
        "status": ("partial" if usage else "unavailable") if warnings else "completed",
        "facts": m.analysis.get("facts", []),
    }
    m.readiness = claims.readiness(pages, m.analysis["facts"])
    m.ready = m.readiness["available"] == m.readiness["total"]
    return list(dict.fromkeys(warnings))


def process(app, paper_id):
    deadline = time.monotonic() + app.state.config.process_timeout
    with app.state.SessionLocal() as s:
        try:
            j = s.get(Job, paper_id)
            p = s.get(db.Paper, paper_id)
            m = s.get(Metadata, paper_id)
            if not m:
                m = Metadata(paper_id=p.id, project_id=p.project_id, edits=[], analysis={})
                s.add(m)
                s.flush()
            if j.mode == "full":
                pages = extract_document(app, s, j, p, m, deadline)
            else:
                pages = {
                    pg.number: pg.text
                    for pg in s.scalars(
                        select(db.Page).where(db.Page.paper_id == p.id).order_by(db.Page.number)
                    )
                }
            warnings = list(m.warnings)
            warnings.extend(analyze(app, s, j, p, m, pages, deadline))
            m.updated_at = db.now()
            transition(
                s,
                j,
                "partially_completed" if warnings else "completed",
                " ".join(warnings)[:1000] or None,
            )
            return
        except HTTPException as exc:
            error = exc.detail
        except TimeoutError:
            error = "Document processing timed out. Retry or adjust PROCESS_TIMEOUT."
        except Exception as exc:
            log.error(
                '{"event":"processing_failed","type":"%s","paper_id":%s}',
                type(exc).__name__,
                paper_id,
            )
            error = "Document processing failed. Retry or check the service logs."
        s.rollback()
        j = s.get(Job, paper_id)
        if j:
            m = s.get(Metadata, paper_id)
            if m and j.status == "extracting_claims":
                m.analysis = {
                    **m.analysis,
                    "status": "partial",
                    "facts": m.analysis.get("facts", []),
                }
            has_pages = s.scalar(select(db.Page.id).where(db.Page.paper_id == paper_id))
            transition(s, j, "partially_completed" if has_pages else "failed", error)


def setup(app):
    indexing.setup(app)
    cfg = app.state.config
    app.state.parsers = BoundedSemaphore(cfg.ingest_workers)
    app.state.ocr_slots = BoundedSemaphore(cfg.ocr_workers)
    claim_lock = Lock()

    def worker(stop):
        while not stop.is_set():
            try:
                with claim_lock, app.state.SessionLocal() as s:
                    key = s.scalar(
                        select(Job.paper_id)
                        .where(Job.status == "queued")
                        .order_by(Job.started_at)
                        .limit(1)
                    )
                    if key is not None:
                        if not s.execute(
                            update(Job)
                            .where(Job.paper_id == key, Job.status == "queued")
                            .values(status="parsing")
                        ).rowcount:
                            continue
                        transition(s, s.get(Job, key), "parsing")
                if key is None:
                    stop.wait(0.35)
                else:
                    process(app, key)
            except Exception as exc:
                log.error('{"event":"worker_error","type":"%s"}', type(exc).__name__)
                stop.wait(2)

    @asynccontextmanager
    async def lifespan(app):
        with app.state.SessionLocal() as s:
            for j in list(s.scalars(select(Job).where(Job.status.not_in((*FINISHED, "queued"))))):
                transition(s, j, "queued", "Resuming interrupted processing")
        stop = Signal()
        workers = [
            Thread(target=worker, args=(stop,), daemon=True) for _ in range(cfg.ingest_workers)
        ]
        workers.append(Thread(target=indexing.worker, args=(app, stop), daemon=True))
        if cfg.agent_scheduler:
            from .agents.graph import loop

            workers.append(Thread(target=loop, args=(app, stop), daemon=True))
        app.state.research_workers = workers
        for thread in workers:
            thread.start()
        try:
            yield
        finally:
            stop.set()
            for thread in workers:
                thread.join(timeout=2)

    app.router.lifespan_context = lifespan
