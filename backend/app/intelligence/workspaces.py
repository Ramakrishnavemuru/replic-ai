import os
from typing import Annotated

from fastapi import Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from sqlalchemy import Text, cast, func, or_, select

from .. import db
from .models import Job, Metadata, Preference, ScientificClaim, Workspace
from .security import audit

Tag = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]
Tags = Annotated[list[Tag], Field(max_length=30)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0)]
Search = Annotated[str, Query(max_length=300)]
FINISHED = ("completed", "partially_completed", "failed")


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, allow_inf_nan=False)


class Details(Input):
    name: str = Field(min_length=1, max_length=200)
    topic: str = Field("", max_length=300)
    description: str = Field("", max_length=5000)
    tags: Tags = []


class Change(Details):
    name: str = Field(default="", min_length=1, max_length=200)


class Provider(Input):
    provider: str = Field(max_length=32)


def iso(t):
    return db.utc(t).isoformat()


def touch(s, project_id):
    row = s.get(Workspace, project_id)
    if not row:
        row = Workspace(project_id=project_id)
        s.add(row)
    row.updated_at = db.now()
    return row


def many(s, stmt, limit, offset, serialize):
    total = s.scalar(select(func.count()).select_from(stmt.order_by(None).subquery()))
    return {
        "total": total,
        "items": [serialize(row) for row in s.scalars(stmt.limit(limit).offset(offset))],
    }


def workspace(s, p, *prefetched):
    info = prefetched[0] if prefetched else s.get(Workspace, p.id)
    return dict(
        id=p.id,
        owner_id=p.user_id,
        name=p.name,
        created_at=iso(p.created_at),
        updated_at=iso(info.updated_at if info else p.created_at),
        topic=info.topic if info else "",
        description=info.description if info else "",
        tags=info.tags if info else [],
        paper_count=prefetched[1]
        if prefetched
        else s.scalar(select(func.count(db.Paper.id)).where(db.Paper.project_id == p.id)),
    )


def install(app, r, user, session, owned, remove):
    cfg = app.state.config

    @app.get("/ready")
    def ready(s=Depends(session)):
        s.execute(select(db.User.id).limit(1))
        if not os.access(app.state.storage, os.W_OK):
            raise HTTPException(503, "Storage directory is not writable")
        return dict(status="ready", database=True, storage=True, ocr=cfg.ocr)

    @r.get("/system/capabilities")
    def capabilities(probe: bool = False, u=Depends(user), s=Depends(session)):
        pref = s.get(Preference, u.id)
        llm = app.state.rag["llm"].status(probe)
        return dict(
            llm=llm,
            provider=pref.provider if pref else "server",
            ocr=cfg.ocr,
            max_upload_mb=cfg.max_upload_mb,
            max_batch=cfg.max_batch,
            max_pdf_pages=cfg.max_pdf_pages,
            workers=cfg.ingest_workers,
            timeout=cfg.process_timeout,
            ocr_workers=cfg.ocr_workers,
        )

    @r.patch("/auth/preferences")
    def preferences(body: Provider, u=Depends(user), s=Depends(session)):
        if body.provider not in (
            "server",
            "none",
            app.state.rag["settings"].llm_provider,
        ):
            raise HTTPException(422, "Select the configured server provider or disable AI")
        s.merge(Preference(user_id=u.id, provider=body.provider))
        s.commit()
        return body

    @r.get("/workspaces")
    def get_all(
        q: Search = "",
        limit: Limit = 30,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        stmt = select(db.Project).outerjoin(Workspace).where(db.Project.user_id == u.id)
        if q:
            stmt = stmt.where(
                or_(
                    *(
                        f.icontains(q, autoescape=True)
                        for f in (
                            db.Project.name,
                            Workspace.topic,
                            Workspace.description,
                            cast(Workspace.tags, Text),
                        )
                    )
                )
            )
        total = s.scalar(select(func.count()).select_from(stmt.subquery()))
        counts = (
            select(func.count(db.Paper.id))
            .where(db.Paper.project_id == db.Project.id)
            .scalar_subquery()
        )
        page = (
            stmt.add_columns(Workspace, counts)
            .order_by(
                func.coalesce(Workspace.updated_at, db.Project.created_at).desc(),
                db.Project.id.desc(),
            )
            .limit(limit)
            .offset(offset)
        )
        return dict(total=total, items=[workspace(s, p, meta, n) for p, meta, n in s.execute(page)])

    @r.post("/workspaces", status_code=201)
    def create(body: Details, u=Depends(user), s=Depends(session)):
        p = db.Project(user_id=u.id, name=body.name)
        s.add(p)
        s.flush()
        s.add(Workspace(project_id=p.id, **body.model_dump(exclude={"name"})))
        audit(s, u.id, "workspace.created", p.id)
        s.commit()
        return workspace(s, p)

    @r.get("/workspaces/{project_id}")
    def detail(project_id: int, u=Depends(user), s=Depends(session)):
        return workspace(s, owned(project_id, u, s))

    @r.patch("/workspaces/{project_id}")
    def edit(project_id: int, body: Change, u=Depends(user), s=Depends(session)):
        p = owned(project_id, u, s)
        info = touch(s, p.id)
        for key, value in body.model_dump(exclude_unset=True).items():
            setattr(p if key == "name" else info, key, value)
        audit(s, u.id, "workspace.edited", p.id)
        s.commit()
        return workspace(s, p)

    r.add_api_route(
        "/workspaces/{project_id}",
        remove,
        methods=["DELETE"],
        status_code=204,
        name="Delete workspace",
    )

    @r.get("/dashboard")
    def dashboard(u=Depends(user), s=Depends(session)):
        projects = select(db.Project.id).where(db.Project.user_id == u.id)
        papers = select(db.Paper.id).where(db.Paper.project_id.in_(projects))

        def count(stmt):
            return s.scalar(select(func.count()).select_from(stmt.subquery()))

        jobs = select(Job.status).where(Job.paper_id.in_(papers))
        claims = select(ScientificClaim.id).where(ScientificClaim.paper_id.in_(papers))
        from .library import paper_info

        return dict(
            workspaces=count(projects),
            papers=count(papers),
            completed=count(jobs.where(Job.status == "completed")),
            processing=count(jobs.where(Job.status.not_in(FINISHED))),
            failed=count(jobs.where(Job.status == "failed")),
            partial=count(jobs.where(Job.status == "partially_completed")),
            claims=count(claims),
            testable=count(
                claims.where(
                    ScientificClaim.testable,
                    ScientificClaim.review_status != "rejected",
                )
            ),
            needs_information=count(papers)
            - count(select(Metadata.paper_id).where(Metadata.paper_id.in_(papers), Metadata.ready)),
            recent=[
                paper_info(s, p, app)
                for p in s.scalars(
                    select(db.Paper)
                    .where(db.Paper.id.in_(papers))
                    .order_by(db.Paper.created_at.desc())
                    .limit(6)
                )
            ],
        )
