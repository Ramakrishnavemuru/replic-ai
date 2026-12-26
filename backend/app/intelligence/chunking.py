"""One-page retrieval units. Only literal evidence or lossless row projections are indexed as source text."""

from hashlib import sha256
from uuid import uuid5, NAMESPACE_URL
import json
import re
from itertools import groupby
from sqlalchemy import select
from .. import db
from ..rag.retrieval import terms
from .models import Author, Metadata, Element, Table, Figure, ScientificClaim, Evidence
from .research_models import Chunk


def digest(text):
    return sha256(text.encode()).hexdigest()


def normalized(text):
    return " ".join(text.split())


def windows(blocks, size, overlap):
    # Prefer paragraph, then sentence boundaries. Never break a non-space token.
    words = []
    for ident, text in blocks:
        for word in re.findall(r"\S+", text):
            words.append([ident, word, 1 if word.endswith((".", "?", "!")) else 0])
        if words:
            words[-1][2] = 2
    start = 0
    while start < len(words):
        end = min(start + size, len(words))
        if end < len(words):
            low = start + max(overlap + 1, size // 2)
            end = max(range(low, end + 1), key=lambda i: (words[i - 1][2], i))
            while end < len(words) and re.match(
                r"^[%±]|^(?:ms|s|kg|MB|GB|percent)\b", words[end][1]
            ):
                end += 1
        part = words[start:end]
        yield list(dict.fromkeys(w[0] for w in part)), " ".join(w[1] for w in part)
        if end >= len(words):
            break
        start = end - overlap


def kind(section):
    label = (section or "").casefold()
    for pattern, name in (
        ("abstract", "abstract"),
        ("method|setup|approach", "methodology"),
        ("result|evaluation", "experimental_results"),
        ("limitation", "research_limitation"),
    ):
        if re.search(pattern, label):
            return name
    return "text"


def model_name(cfg):
    return cfg.embedding_model + "@" + cfg.embedding_revision


def build(s, p, uid, cfg, descriptions=None):
    rows = []

    def add(page, section, typ, content, ids, **attributes):
        if not content.strip():
            return
        if len(content) > 50000 or len(rows) >= 5000:
            raise ValueError("Research index limit")
        h = digest(content)
        index = len(rows)
        key = str(
            uuid5(NAMESPACE_URL, f"{uid}/{p.project_id}/{p.id}/{p.sha256}/{page}/{typ}/{index}/{h}")
        )
        rows.append(
            Chunk(
                id=key,
                owner_id=uid,
                workspace_id=p.project_id,
                paper_id=p.id,
                paper_title=p.title,
                page_start=page,
                page_end=page,
                section=section,
                content_type=typ,
                content=content,
                source_element_ids=ids,
                chunk_index=index,
                content_hash=h,
                embedding_model=model_name(cfg),
                attributes=attributes,
                tokens=terms(content),
            )
        )

    pages = {
        x.number: normalized(x.text)
        for x in s.scalars(select(db.Page).where(db.Page.paper_id == p.id).order_by(db.Page.number))
    }
    m = s.get(Metadata, p.id)
    facts = (m.analysis or {}).get("facts", []) if m else []
    elements = list(
        s.scalars(select(Element).where(Element.paper_id == p.id).order_by(Element.sequence))
    )
    groups = [
        (k, [(e.id, e.text) for e in group])
        for k, group in groupby(elements, key=lambda e: (e.page_number, e.section))
    ]
    if not groups:
        groups = [((n, None), [(n, text)]) for n, text in pages.items()]
    for (page, section), blocks in groups:
        for ids, text in windows(blocks, cfg.research_chunk_words, cfg.research_overlap_words):
            supported = [
                f
                for f in facts
                if f["reference"]["page_number"] == page
                and normalized(f["reference"]["evidence_text"]) in text
                and normalized(f["value"]).casefold()
                in normalized(f["reference"]["evidence_text"]).casefold()
            ]
            add(page, section, kind(section), text, ids, facts=supported)

    def artifacts(cls):
        return s.scalars(select(cls).where(cls.paper_id == p.id).order_by(cls.id))

    for t in artifacts(Table):
        for i, row in enumerate(t.rows or [[]]):
            cells = " | ".join(
                f"{t.columns[j] if j < len(t.columns) else j + 1} = {value}"
                for j, value in enumerate(row)
            )
            add(
                t.page_number,
                "Table",
                "table",
                ((t.caption or "") + " " + cells).strip(),
                [t.id],
                columns=t.columns,
                row=row,
                row_index=i,
                caption=t.caption,
            )
    for f in artifacts(Figure):
        add(f.page_number, "Figure", "figure_caption", f.caption or "", [f.id], figure_id=f.id)
        if descriptions and f.id in descriptions:
            add(
                f.page_number,
                "Figure",
                "figure_description",
                descriptions[f.id],
                [f.id],
                figure_id=f.id,
                inferred=True,
            )
    for c, e in s.execute(
        select(ScientificClaim, Evidence)
        .join(Evidence)
        .where(ScientificClaim.paper_id == p.id, ScientificClaim.review_status != "rejected")
        .order_by(Evidence.id)
    ):
        text = normalized(e.evidence_text)
        if text not in pages.get(e.page_number, ""):
            continue
        fields = {
            k: v
            for k, v in c.current.items()
            if k in ("algorithm", "dataset", "metric")
            and v
            and re.search(r"(?<!\w)" + re.escape(normalized(v)) + r"(?!\w)", text, re.I)
        }
        add(
            e.page_number,
            e.section,
            "scientific_claim",
            text,
            [c.id, e.id],
            claim_id=c.id,
            review=c.review_status,
            basis=c.current["basis"],
            fields=fields,
            revision=c.version,
        )
    from .lab_models import Plan, Execution, Decision, Snapshot, Verification, Artifact

    runs = (
        select(Execution, Snapshot, ScientificClaim)
        .join(Plan, Plan.id == Execution.plan_id)
        .join(ScientificClaim, ScientificClaim.id == Plan.claim_id)
        .join(Decision, Decision.id == Execution.decision_id)
        .join(Snapshot, Snapshot.id == Decision.snapshot_id)
        .where(
            Plan.workspace_id == p.project_id,
            ScientificClaim.paper_id == p.id,
            Execution.status == "completed",
            ScientificClaim.review_status != "rejected",
        )
        .order_by(Execution.created_at.desc())
        .limit(200)
    )
    for run, snap, claim in s.execute(runs):
        snapshot = snap.config
        if snapshot.get("automation", {}).get("role", "baseline") not in ("baseline", "repair"):
            continue
        original = snapshot["published_results"][0]
        if claim.version != original["version"] or not original["evidence"]:
            continue
        z = s.scalar(select(Verification).where(Verification.run_id == run.id))
        status = z.status if z else "not_verified"
        values = ", ".join(k + " " + str(v["value"]) for k, v in run.metrics.items())
        info = dict(
            run_id=run.id,
            plan_id=run.plan_id,
            version_id=snapshot["dataset"]["version_id"],
            config_id=snap.id,
            algorithm=snapshot["algorithm"],
            dataset=snapshot["dataset"]["name"] + " v" + str(snapshot["dataset_version"]),
            verification_id=z.id if z else None,
            status=status,
            values=values,
            reported=original["reported"]["claim_text"][:180],
            artifacts=[
                [a.id, a.name]
                for a in s.scalars(
                    select(Artifact).where(Artifact.run_id == run.id).order_by(Artifact.name)
                )
            ],
        )
        text = f"Independent experiment run {run.id} with {info['algorithm']} on {info['dataset']} measured {values}. Verification {status}. The page refers to the original claim only."
        add(
            original["evidence"][0]["page_number"],
            "Independent execution",
            "experiment_run",
            text,
            [run.id, snap.id],
            claim_id=claim.id,
            execution=info,
            review=claim.review_status,
        )
    authors = list(
        s.scalars(select(Author.name).where(Author.paper_id == p.id).order_by(Author.position))
    )
    for row in rows:
        if row.page_start == 1 and row.content_type == "text":
            names = [a for a in authors if a.casefold() in row.content.casefold()]
            if names:
                row.attributes["authors"] = names
        if row.section == "References":
            row.attributes["citations"] = [
                x.rstrip(".,").casefold()
                for x in re.findall(r"10\.\d{4,9}/[-._;()/:a-zA-Z0-9]+", row.content)
            ][:30]
    fields = [p.title, authors] + (
        [m.year, m.doi, m.tags, m.abstract, m.venue, m.language, m.source_url] if m else []
    )
    fingerprint = digest(
        json.dumps([fields, [(r.id, r.section, r.attributes) for r in rows]], sort_keys=True)
    )
    return rows, fingerprint


def citation(r):
    return dict(
        chunk_id=r.id,
        paper_id=r.paper_id,
        paper_title=r.paper_title,
        page_number=r.page_start,
        section=r.section,
        evidence_text=r.content,
        content_type=r.content_type,
        source_version=r.source_version,
        source_element_ids=r.source_element_ids,
        **{
            k: v
            for k, v in r.attributes.items()
            if k
            in (
                "figure_id",
                "columns",
                "row",
                "row_index",
                "claim_id",
                "review",
                "inferred",
                "execution",
            )
        },
    )
