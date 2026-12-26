"""Saved comparisons and scoped, reviewable gap analyses."""

import csv
import io
import json
import re
from typing import Literal
from xml.sax.saxutils import escape
from fastapi import Depends, HTTPException, Response
from pydantic import Field
from sqlalchemy import select, delete
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate
from .comparison import compare, opportunities
from .research_models import Study, Member, Finding, FindingEdit, IndexJob
from .research_search import papers
from .workspaces import Input, Limit, Offset, Search, many, iso

Category = Literal["general", "methodology", "datasets", "settings", "results", "limitations"]
Format = Literal["json", "csv", "markdown", "pdf"]


class Create(Input):
    workspace_id: int = Field(gt=0)
    title: str = Field("Paper comparison", min_length=1, max_length=160)
    paper_ids: list[int] = Field(min_length=2, max_length=10)
    categories: list[Category] = Field([], max_length=6)


class Change(Input):
    title: str = Field("", min_length=1, max_length=160)
    paper_ids: list[int] = Field([], min_length=2, max_length=10)
    categories: list[Category] = Field([], max_length=6)


class Review(Input):
    status: Literal["accepted", "rejected", "pending"]


class Edit(Input):
    description: str = Field("", min_length=5, max_length=3000)
    saved: bool | None = None


def present(f):
    return dict(
        id=f.id,
        **f.detail,
        category=f.category,
        evidence_strength=f.strength,
        supporting_evidence=f.evidence,
        review_status=f.review_status,
        saved=f.saved,
    )


def export(data, rows, format, name):
    def response(body, mime):
        return Response(
            body,
            media_type=mime,
            headers={"Content-Disposition": f'attachment; filename="{name}.{format}"'},
        )

    if format == "json":
        return response(json.dumps(data, ensure_ascii=False, indent=2), "application/json")
    if format == "csv":
        file = io.StringIO()
        writer = csv.writer(file)
        for row in rows:
            writer.writerow(
                [("'" + x if x.lstrip().startswith(("=", "+", "-", "@")) else x) for x in row]
            )
        return response(file.getvalue(), "text/csv")
    if format == "pdf":
        file = io.BytesIO()
        styles = getSampleStyleSheet()
        doc = SimpleDocTemplate(file)
        doc.build([Paragraph(escape("  ·  ".join(row)), styles["BodyText"]) for row in rows])
        return response(file.getvalue(), "application/pdf")
    return response(
        "# "
        + name
        + "\n\n"
        + "\n\n".join(
            " · ".join(re.sub(r"([\\\[\]<>*_#|!])", r"\\\1", x.replace("\n", " ")) for x in row)
            for row in rows
        ),
        "text/markdown",
    )


def source(e):
    return f"{e['paper_title']} p. {e['page_number']} [{e['chunk_id']}] {e['evidence_text']}"


def install(app, r, user, session, owned):
    def get(s, u, id, kind="comparison"):
        record = s.get(Study, id)
        if not record or record.kind != kind:
            raise HTTPException(404, "Study unavailable")
        owned(record.workspace_id, u, s)
        return record

    def ids(s, study):
        return list(
            s.scalars(
                select(Member.paper_id).where(Member.study_id == study.id).order_by(Member.position)
            )
        )

    def brief(s, x):
        return dict(
            id=x.id,
            title=x.title,
            workspace_id=x.workspace_id,
            paper_ids=ids(s, x),
            categories=x.categories,
            created_at=iso(x.created_at),
            generated=bool(x.results),
        )

    def findings(s, id):
        return [present(f) for f in s.scalars(select(Finding).where(Finding.study_id == id))]

    def detail(s, x):
        stale = any(
            not (j := s.get(IndexJob, p["id"]))
            or j.source_version != p["version"]
            or j.status not in ("completed", "partially_indexed")
            for p in x.results.get("papers", [])
        )
        return dict(**brief(s, x), **x.results, conflicts=findings(s, x.id), outdated=stale)

    def refresh_graph(s, x):
        if app.state.rag["settings"].enable_graphrag:
            from .indexing import queue, READY

            # The worker will reuse existing embeddings when only gap links changed.
            for p in papers(s, x.workspace_id, ids(s, x)):
                j = s.get(IndexJob, p.id)
                if j and j.status in READY:
                    queue(s, p)

    def assign(s, x, selected):
        if len(set(selected)) != len(selected):
            raise HTTPException(422, "Select distinct papers")
        papers(s, x.workspace_id, selected)
        s.execute(delete(Member).where(Member.study_id == x.id))
        s.add_all(
            [Member(study_id=x.id, paper_id=pid, position=i) for i, pid in enumerate(selected)]
        )

    def create(s, u, body, kind):
        owned(body.workspace_id, u, s)
        x = Study(
            kind=kind, workspace_id=body.workspace_id, title=body.title, categories=body.categories
        )
        s.add(x)
        s.flush()
        assign(s, x, body.paper_ids)
        return x

    @r.post("/comparisons", status_code=201)
    def new(body: Create, u=Depends(user), s=Depends(session)):
        x = create(s, u, body, "comparison")
        s.commit()
        return brief(s, x)

    @r.get("/comparisons")
    def listing(
        workspace_id: int,
        paper_id: int | None = None,
        limit: Limit = 25,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        owned(workspace_id, u, s)
        stmt = select(Study).where(Study.workspace_id == workspace_id, Study.kind == "comparison")
        if paper_id:
            papers(s, workspace_id, [paper_id])
            stmt = stmt.join(Member).where(Member.paper_id == paper_id)
        return many(s, stmt.order_by(Study.created_at.desc()), limit, offset, lambda x: brief(s, x))

    @r.get("/comparisons/{id}")
    @r.get("/comparisons/{id}/results")
    def read(id: str, u=Depends(user), s=Depends(session)):
        return detail(s, get(s, u, id))

    @r.patch("/comparisons/{id}")
    def change(id: str, body: Change, u=Depends(user), s=Depends(session)):
        x = get(s, u, id)
        if body.title:
            x.title = body.title
        if body.paper_ids:
            assign(s, x, body.paper_ids)
        if "categories" in body.model_fields_set:
            x.categories = body.categories
        if body.paper_ids or "categories" in body.model_fields_set:
            x.results = {}
            s.execute(delete(Finding).where(Finding.study_id == id))
        s.commit()
        return brief(s, x)

    @r.delete("/comparisons/{id}", status_code=204)
    def remove(id: str, u=Depends(user), s=Depends(session)):
        s.delete(get(s, u, id))
        s.commit()

    @r.post("/comparisons/{id}/run")
    def run(id: str, u=Depends(user), s=Depends(session)):
        x = get(s, u, id)
        x.results, conflicts, _ = compare(s, u.id, x.workspace_id, ids(s, x), x.categories)
        s.execute(delete(Finding).where(Finding.study_id == id))
        for c in conflicts:
            s.add(
                Finding(
                    study_id=id,
                    kind="conflict",
                    category=c.pop("category"),
                    evidence=c.pop("evidence"),
                    detail=c,
                )
            )
        s.commit()
        return detail(s, x)

    @r.get("/comparisons/{id}/conflicts")
    def conflicts(id: str, u=Depends(user), s=Depends(session)):
        return findings(s, get(s, u, id).id)

    @r.get("/comparisons/{id}/export")
    def report(id: str, format: Format = "json", u=Depends(user), s=Depends(session)):
        data = read(id, u, s)
        if not data["generated"]:
            raise HTTPException(409, "Run the comparison first")
        rows = [["Field", "Paper", "Reported value", "Source"]]
        for row in data["matrix"]:
            for p, cell in zip(data["papers"], row["cells"]):
                if not cell:
                    rows.append([row["field"], p["title"], "Not reported", ""])
                for v in cell:
                    rows.append(
                        [
                            row["field"],
                            p["title"],
                            v["value"],
                            source(data["evidence"][v["chunk_id"]])
                            if v["chunk_id"]
                            else "Library metadata",
                        ]
                    )
        for pair in data["assessments"]:
            rows.append(
                [
                    "Comparability",
                    str(pair["paper_ids"]),
                    pair["status"],
                    ", ".join(pair["reasons"]),
                ]
            )
        for f in data["conflicts"]:
            rows.append(
                [
                    "Potential difference",
                    f["category"],
                    " / ".join(f["claims"]),
                    " / ".join(map(source, f["supporting_evidence"])),
                ]
            )
        return export(data, rows, format, "comparison")

    @r.post("/research-gaps/analyze", status_code=201)
    def analyze(body: Create, u=Depends(user), s=Depends(session)):
        x = create(s, u, body, "gaps")
        x.results, conflicts, cells = compare(s, u.id, x.workspace_id, body.paper_ids, [])
        for item in list(opportunities(x.results, conflicts, cells))[:60]:
            s.add(
                Finding(
                    study_id=x.id,
                    kind="gap",
                    category=item.pop("category"),
                    strength=item.pop("evidence_strength"),
                    evidence=item.pop("evidence"),
                    detail=dict(**item, workspace_id=x.workspace_id, analysis_id=x.id),
                )
            )
        refresh_graph(s, x)
        s.commit()
        return dict(id=x.id, items=findings(s, x.id))

    def filter_gaps(s, u, w, category, strength, saved, analysis_id, status):
        owned(w, u, s)
        stmt = select(Finding).join(Study).where(Finding.kind == "gap", Study.workspace_id == w)
        for k, v in (
            (Finding.category, category),
            (Finding.strength, strength),
            (Finding.study_id, analysis_id),
            (Finding.review_status, status),
        ):
            if v:
                stmt = stmt.where(k == v)
        if saved:
            stmt = stmt.where(Finding.saved.is_(True))
        return stmt.order_by(Finding.created_at.desc())

    @r.get("/research-gaps")
    def gaps(
        workspace_id: int,
        category: Search = "",
        strength: Search = "",
        saved: bool = False,
        analysis_id: Search = "",
        status: Search = "",
        limit: Limit = 25,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        return many(
            s,
            filter_gaps(s, u, workspace_id, category, strength, saved, analysis_id, status),
            limit,
            offset,
            present,
        )

    @r.get("/research-gaps/export")
    def gap_export(
        workspace_id: int,
        format: Format = "json",
        category: Search = "",
        strength: Search = "",
        saved: bool = False,
        analysis_id: Search = "",
        status: Search = "",
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        data = gaps(workspace_id, category, strength, saved, analysis_id, status, 100, offset, u, s)
        rows = [
            [
                "Title",
                "Category",
                "Scope",
                "Basis",
                "Strength",
                "Description",
                "Investigation",
                "Review",
                "Sources",
            ]
        ]
        for f in data["items"]:
            rows.append(
                [
                    f[k]
                    for k in (
                        "title",
                        "category",
                        "research_scope",
                        "basis",
                        "evidence_strength",
                        "description",
                        "suggested_investigation",
                        "review_status",
                    )
                ]
                + [" / ".join(map(source, f["supporting_evidence"]))]
            )
        return export(data, rows, format, "research-gaps")

    def gap(s, u, id):
        f = s.get(Finding, id)
        if not f or f.kind != "gap":
            raise HTTPException(404, "Gap unavailable")
        get(s, u, f.study_id, "gaps")
        return f

    @r.get("/research-gaps/{id}")
    def opportunity(id: str, u=Depends(user), s=Depends(session)):
        f = gap(s, u, id)
        history = [
            dict(created_at=iso(h.created_at), **h.snapshot)
            for h in s.scalars(
                select(FindingEdit)
                .where(FindingEdit.finding_id == id)
                .order_by(FindingEdit.created_at.desc())
                .limit(50)
            )
        ]
        return dict(**present(f), history=history)

    @r.get("/research-gaps/{id}/evidence")
    def refs(id: str, u=Depends(user), s=Depends(session)):
        return gap(s, u, id).evidence

    def record(s, u, f):
        s.add(
            FindingEdit(
                finding_id=f.id,
                user_id=u.id,
                snapshot=dict(
                    description=f.detail["description"], status=f.review_status, saved=f.saved
                ),
            )
        )

    @r.patch("/research-gaps/{id}")
    def edit(id: str, body: Edit, u=Depends(user), s=Depends(session)):
        f = gap(s, u, id)
        record(s, u, f)
        if body.description:
            f.detail = {**f.detail, "description": body.description, "basis": "reviewer_edit"}
            f.review_status = "pending"
        if body.saved is not None:
            f.saved = body.saved
        s.commit()
        return present(f)

    @r.post("/research-gaps/{id}/review")
    def review(id: str, body: Review, u=Depends(user), s=Depends(session)):
        f = gap(s, u, id)
        record(s, u, f)
        f.review_status = body.status
        refresh_graph(s, get(s, u, f.study_id, "gaps"))
        s.commit()
        return present(f)
