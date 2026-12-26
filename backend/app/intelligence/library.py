import csv
import hashlib
import io
import re
import secrets
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, File, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse
from pydantic import Field, StringConstraints, field_validator
from sqlalchemy import Text, cast, func, or_, select
from sqlalchemy.exc import IntegrityError

from .. import db
from . import imports, parser, pipeline
from .models import Author, Element, Event, Figure, Job, Metadata, Table
from .security import audit, confined
from .workspaces import FINISHED, Input, Limit, Offset, Search, Tags, iso, many, touch


class Edit(Input):
    title: str = Field("", min_length=1, max_length=300)
    authors: list[
        Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]
    ] = Field(default=[], max_length=100)
    abstract: str = Field("", max_length=30000)
    year: int | None = Field(None, ge=1000, le=2200)
    venue: str = Field("", max_length=500)
    language: str = Field("", max_length=50)
    doi: str | None = None
    tags: Tags = []
    source_url: str | None = Field(None, max_length=2048)

    @field_validator("doi")
    @classmethod
    def doi_value(cls, v):
        return imports.normalize(v)

    @field_validator("source_url")
    @classmethod
    def source(cls, v):
        if v:
            imports.parse_url(v)
            return v.split("?")[0].split("#")[0]
        return None


class Source(Input):
    url: str = Field(min_length=1, max_length=2048)


def paper_info(s, p, app):
    m = s.get(Metadata, p.id)
    j = s.get(Job, p.id)
    size = m.size if m else None
    if size is None:
        path = confined(app.state.storage, p.storage_path)
        size = path.stat().st_size if path.is_file() else None
    return dict(
        id=p.id,
        workspace_id=p.project_id,
        title=p.title,
        filename=p.filename,
        sha256=p.sha256,
        pages=p.pages,
        created_at=iso(p.created_at),
        updated_at=iso(m.updated_at if m else p.created_at),
        status=j.status if j else "legacy",
        error=j.error if j else None,
        duration_ms=j.duration_ms if j else None,
        fixture=p.fixture,
        size=size,
        authors=list(
            s.scalars(select(Author.name).where(Author.paper_id == p.id).order_by(Author.position))
        ),
        doi=m.doi if m else None,
        abstract=m.abstract if m else "",
        venue=m.venue if m else "",
        source_url=m.source_url if m else None,
        year=m.year if m else None,
        tags=m.tags if m else [],
        language=m.language if m else "",
        edited_fields=m.edits if m else [],
        warnings=m.warnings if m else [],
    )


def check_duplicate(s, project_id, sha, doi=None, exclude=None):
    stmt = (
        select(db.Paper.id)
        .outerjoin(Metadata, Metadata.paper_id == db.Paper.id)
        .where(db.Paper.project_id == project_id, db.Paper.id != exclude)
    )
    if s.scalar(stmt.where(or_(db.Paper.sha256 == sha, Metadata.doi == doi if doi else False))):
        raise HTTPException(
            409, "A paper with this checksum or DOI already exists in this workspace"
        )


def save(app, s, u, project_id, content, name, source=None, meta=None):
    cfg = app.state.config
    meta = meta or {}
    if len(content) > cfg.limit:
        raise HTTPException(413, f"PDF exceeds {cfg.max_upload_mb} MB")
    if not content.startswith(b"%PDF-"):
        raise HTTPException(422, "Invalid PDF signature")
    sha = hashlib.sha256(content).hexdigest()
    check_duplicate(s, project_id, sha, meta.get("doi"))
    if (
        s.scalar(select(func.count(Job.paper_id)).where(Job.status.not_in(FINISHED)))
        >= cfg.max_pending_jobs
    ):
        raise HTTPException(429, "Processing queue is full. Retry later.")
    name = re.sub(r"[\x00-\x1f\x7f]", "", name.replace("\\", "/").split("/")[-1])[:300]
    if not name.lower().endswith(".pdf"):
        name = "document.pdf"
    folder = confined(app.state.storage, app.state.storage / str(u.id) / str(project_id) / "papers")
    folder.mkdir(mode=0o700, exist_ok=True, parents=True)
    path = folder / (secrets.token_hex(20) + ".pdf")
    try:
        with path.open("xb") as f:
            path.chmod(0o600)
            f.write(content)
        with app.state.parsers:
            info = parser.run(path, "inspect", cfg)
        doi = meta.get("doi") or info.get("doi")
        check_duplicate(s, project_id, sha, doi)
        fixture = Path(__file__).resolve().parents[3] / "sample-data/synthetic_iris_claim.pdf"
        p = db.Paper(
            project_id=project_id,
            title=meta.get("title") or info.get("title") or name,
            filename=name,
            storage_path=str(path),
            sha256=sha,
            pages=info["pages"],
            fixture=fixture.is_file() and content == fixture.read_bytes(),
        )
        s.add(p)
        s.flush()
        s.add(
            Metadata(
                paper_id=p.id,
                project_id=project_id,
                checksum=sha,
                size=len(content),
                source_url=source,
                doi=doi,
                venue=meta.get("venue", ""),
                year=meta.get("year"),
                abstract=meta.get("abstract", ""),
            )
        )
        pipeline.authors(s, p.id, meta.get("authors") or info["authors"])
        touch(s, project_id)
        pipeline.enqueue(s, p, "full", new=True)
        audit(s, u.id, "paper.received", p.id)
        s.commit()
    except Exception:
        s.rollback()
        path.unlink(missing_ok=True)
        raise
    return paper_info(s, p, app)


def install(app, r, user, session, owned, owned_paper, remove):
    cfg = app.state.config

    @r.post("/workspaces/{project_id}/papers/upload", status_code=202)
    def upload(
        project_id: int,
        files: list[UploadFile] | None = File(None),
        file: UploadFile | None = File(None),
        u=Depends(user),
        s=Depends(session),
    ):
        """Send repeated files fields. A mixed batch reports individual rejections."""
        owned(project_id, u, s)
        files = (files or []) + ([file] if file else [])
        if not files:
            raise HTTPException(422, "Choose at least one PDF")
        if len(files) > cfg.max_batch:
            raise HTTPException(422, f"Select at most {cfg.max_batch} PDFs")
        items, errors = [], []
        for file in files:
            try:
                items.append(
                    save(
                        app,
                        s,
                        u,
                        project_id,
                        file.file.read(cfg.limit + 1),
                        file.filename or "document.pdf",
                    )
                )
            except (HTTPException, IntegrityError) as exc:
                s.rollback()
                if isinstance(exc, IntegrityError):
                    exc = HTTPException(409, "Duplicate paper or DOI")
                if len(files) == 1:
                    raise exc
                errors.append(dict(filename=file.filename, detail=exc.detail))
        return {"items": items, "errors": errors}

    @r.post("/workspaces/{project_id}/papers/import", status_code=202)
    def importer(project_id: int, body: Source, u=Depends(user), s=Depends(session)):
        owned(project_id, u, s)
        content, url, meta = imports.download(body.url, cfg.limit)
        return save(app, s, u, project_id, content, "import.pdf", url, meta)

    @r.get("/doi")
    def doi(doi: Search, u=Depends(user)):
        result = imports.lookup(doi)
        result.pop("pdf_url", None)
        return result

    @r.get("/papers")
    @r.get("/workspaces/{project_id}/papers")
    def library(
        project_id: int | None = None,
        q: Search = "",
        tag: Search = "",
        status: Search = "",
        sort: Literal["newest", "oldest", "title", "year"] = "newest",
        limit: Limit = 30,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        stmt = (
            select(db.Paper)
            .join(db.Project)
            .outerjoin(Metadata, Metadata.paper_id == db.Paper.id)
            .outerjoin(Job)
            .where(db.Project.user_id == u.id)
        )
        if project_id is not None:
            owned(project_id, u, s)
            stmt = stmt.where(db.Paper.project_id == project_id)
        if q:
            stmt = stmt.where(
                or_(
                    *(
                        f.icontains(q, autoescape=True)
                        for f in (
                            db.Paper.title,
                            Metadata.doi,
                            cast(Metadata.tags, Text),
                        )
                    ),
                    db.Paper.id.in_(
                        select(Author.paper_id).where(Author.name.icontains(q, autoescape=True))
                    ),
                )
            )
        if tag:
            import json

            stmt = stmt.where(cast(Metadata.tags, Text).icontains(json.dumps(tag), autoescape=True))
        if status:
            stmt = stmt.where(Job.status.is_(None) if status == "legacy" else Job.status == status)
        order = {
            "newest": db.Paper.created_at.desc(),
            "oldest": db.Paper.created_at,
            "title": db.Paper.title,
            "year": Metadata.year.desc().nullslast(),
        }
        return many(
            s,
            stmt.order_by(order[sort], db.Paper.id),
            limit,
            offset,
            lambda p: paper_info(s, p, app),
        )

    @r.get("/papers/{paper_id}")
    def detail(paper_id: int, u=Depends(user), s=Depends(session)):
        return paper_info(s, owned_paper(paper_id, u, s), app)

    @r.patch("/papers/{paper_id}")
    def edit(paper_id: int, body: Edit, u=Depends(user), s=Depends(session)):
        p = owned_paper(paper_id, u, s)
        pipeline.idle(s, p.id)
        m = s.get(Metadata, p.id)
        if not m:
            m = Metadata(paper_id=p.id, project_id=p.project_id, edits=[])
            s.add(m)
        changes = body.model_dump(exclude_unset=True)
        for key, value in changes.items():
            if key == "authors":
                pipeline.authors(s, p.id, value)
            else:
                setattr(p if key == "title" else m, key, value)
        m.updated_at = db.now()
        m.edits = sorted(set(m.edits).union(changes))
        touch(s, p.project_id)
        pipeline.indexing.queue(s, p)
        audit(s, u.id, "paper.edited", p.id)
        s.commit()
        return paper_info(s, p, app)

    r.add_api_route(
        "/papers/{paper_id}",
        remove,
        methods=["DELETE"],
        status_code=204,
        name="Delete paper",
    )

    @r.get("/papers/{paper_id}/download")
    def download(paper_id: int, u=Depends(user), s=Depends(session)):
        p = owned_paper(paper_id, u, s)
        file = confined(app.state.storage, p.storage_path)
        if not file.is_file():
            raise HTTPException(404, "PDF is missing from storage")
        return FileResponse(file, media_type="application/pdf", filename=p.filename)

    @r.get("/papers/{paper_id}/preview/{number}")
    def preview(paper_id: int, number: int, u=Depends(user), s=Depends(session)):
        p = owned_paper(paper_id, u, s)
        if number < 1 or number > p.pages:
            raise HTTPException(404, "Page not found")
        with app.state.parsers:
            return Response(
                parser.run(
                    confined(app.state.storage, p.storage_path),
                    "preview",
                    cfg,
                    number=number,
                ),
                media_type="image/png",
            )

    @r.get("/papers/{paper_id}/status")
    def status(paper_id: int, u=Depends(user), s=Depends(session)):
        p = owned_paper(paper_id, u, s)
        j = s.get(Job, p.id)
        return dict(
            status=j.status if j else "legacy",
            error=j.error if j else None,
            duration_ms=j.duration_ms if j else None,
            events=[
                dict(
                    id=e.id,
                    attempt=e.attempt,
                    status=e.status,
                    paper_id=e.paper_id,
                    message=e.message,
                    created_at=iso(e.created_at),
                )
                for e in s.scalars(
                    select(Event).where(Event.paper_id == p.id).order_by(Event.id.desc()).limit(100)
                )
            ],
        )

    @r.post("/papers/{paper_id}/retry", status_code=202)
    def retry(paper_id: int, u=Depends(user), s=Depends(session)):
        p = owned_paper(paper_id, u, s)
        j = s.get(Job, p.id)
        if j and j.status == "completed":
            raise HTTPException(
                409,
                "Paper is already processed. Use claim extraction to refresh AI analysis.",
            )
        if not j or j.status in FINISHED:
            pipeline.enqueue(s, p, "full")
            audit(s, u.id, "paper.retry", p.id)
            s.commit()
        return paper_info(s, p, app)

    @r.get("/papers/{paper_id}/pages")
    def pages(
        paper_id: int,
        limit: Limit = 20,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        owned_paper(paper_id, u, s)
        return many(
            s,
            select(db.Page).where(db.Page.paper_id == paper_id).order_by(db.Page.number),
            limit,
            offset,
            lambda pg: dict(
                id=pg.id,
                paper_id=paper_id,
                page_number=pg.number,
                text=pg.text,
                elements=list(
                    s.scalars(
                        select(Element)
                        .where(
                            Element.paper_id == paper_id,
                            Element.page_number == pg.number,
                        )
                        .order_by(Element.sequence)
                    )
                ),
            ),
        )

    def collection(model, kind):
        def get(
            paper_id: int,
            limit: Limit = 50,
            offset: Offset = 0,
            u=Depends(user),
            s=Depends(session),
        ):
            owned_paper(paper_id, u, s)
            return many(
                s,
                select(model).where(model.paper_id == paper_id).order_by(model.id),
                limit,
                offset,
                lambda item: {
                    c.name: getattr(item, c.name)
                    for c in model.__table__.columns
                    if c.name != "path"
                },
            )

        r.add_api_route("/papers/{paper_id}/" + kind, get, methods=["GET"], name="List " + kind)

    collection(Table, "tables")
    collection(Figure, "figures")
    collection(Element, "sections")

    @r.get("/papers/{paper_id}/figures/{figure_id}/image")
    def image(paper_id: int, figure_id: int, u=Depends(user), s=Depends(session)):
        owned_paper(paper_id, u, s)
        fig = s.get(Figure, figure_id)
        if not fig or fig.paper_id != paper_id:
            raise HTTPException(404, "Figure unavailable")
        return FileResponse(confined(app.state.storage, fig.path), media_type="image/png")

    @r.get("/papers/{paper_id}/tables/{table_id}/csv")
    def export(paper_id: int, table_id: int, u=Depends(user), s=Depends(session)):
        owned_paper(paper_id, u, s)
        t = s.get(Table, table_id)
        if not t or t.paper_id != paper_id:
            raise HTTPException(404, "Table unavailable")
        out = io.StringIO()
        writer = csv.writer(out)
        for row in [t.columns, *t.rows]:
            writer.writerow(
                [
                    "'" + cell if cell and cell.lstrip().startswith(("=", "+", "-", "@")) else cell
                    for cell in row
                ]
            )
        return Response(
            out.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=table-{t.id}.csv"},
        )
