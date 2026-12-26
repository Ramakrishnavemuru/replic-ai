"""One evidence model for readable reports and portable run manifests."""

import csv
import io
import json
import re
from typing import Literal
from xml.sax.saxutils import escape
from zipfile import ZipFile, ZIP_DEFLATED
from fastapi import Depends, Response
from sqlalchemy import select
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, LongTable, TableStyle, Paragraph, Spacer
from reportlab.graphics.shapes import Drawing, Rect, String
from .. import db
from . import (
    claims,
    datasets,
    lab_api,
    lab_models as lab,
    models as m,
    research_models as research,
    studies,
    planning,
)
from .agents import records as a, reports
from .agents.core import safe
from .portfolio import Kind
from .workspaces import iso
from .protocol import require, packed, sha
from .security import audit

TITLE = {
    "paper": "Paper analysis",
    "comparison": "Paper comparison",
    "dataset": "Dataset intelligence",
    "experiment": "Experiment reproduction",
    "workflow": "Autonomous research",
    "optimization": "Optimization study",
    "hypothesis": "Research hypothesis",
}
Format = Literal["pdf", "markdown", "json", "csv"]
MIME = {
    "pdf": "application/pdf",
    "json": "application/json",
    "csv": "text/csv",
    "markdown": "text/markdown",
    "zip": "application/zip",
}


def clean(v):
    if isinstance(v, dict):
        return {
            str(k): clean(x)
            for k, x in v.items()
            if str(k).lower()
            not in {
                "note",
                "password",
                "token",
                "api_key",
                "storage_path",
                "database_url",
                "llm_base_url",
                "secret",
                "authorization",
                "raw",
                "table_data",
            }
        }
    if isinstance(v, (list, tuple)):
        return [clean(x) for x in v]
    if isinstance(v, str):
        return safe(re.sub(r"(?i)(https?://)[^\s/]+@|[?&](?:[^\s]*?=)[^\s]+", "[redacted]", v))
    return v


def line(value):
    if isinstance(value, dict):
        return (
            "  /  ".join(str(k).replace("_", " ") + " = " + line(v) for k, v in value.items())
            or "None recorded"
        )
    if isinstance(value, list):
        return " · ".join(line(v) for v in value) or "None recorded"
    if isinstance(value, tuple):
        if not value:
            return "None recorded"
        value = json.dumps(value, ensure_ascii=False, separators=(", ", " = "))
    return (
        re.sub(r"\s+", " ", str(value if value is not None else "Not reported")).strip()
        or "Not reported"
    )


def text_cell(s):
    return re.sub(r"([\\`*_{}\[\]()#+.!|<>~-])", r"\\\1", escape(line(s)))


def load(s, project, kind, key):
    wid = project.id
    rows = []
    chart = []
    sources = []

    def add(section, name, value):
        rows.append([section, line(name), line(value)])

    def local(x):
        require(x.workspace_id == wid, "Record unavailable", 404)
        return x

    def cite(items):
        for e in items:
            if e not in sources:
                sources.append(e)

    title = TITLE[kind]
    if kind == "paper":
        require(key.isdecimal() and len(key) <= 12, "Paper unavailable", 404)
        p = datasets.get(s, db.Paper, int(key))
        require(p.project_id == wid, "Paper unavailable", 404)
        meta = s.get(m.Metadata, p.id)
        info = meta.analysis if meta else {}
        data = dict(
            title=p.title,
            sha256=p.sha256,
            pages=p.pages,
            analysis=info,
            claims=[],
            readiness=meta.readiness if meta else {},
            metadata={k: getattr(meta, k) for k in ("doi", "abstract", "venue", "year")}
            if meta
            else {},
        )
        add("Source", "Title", p.title)
        for k, v in data["metadata"].items():
            add("Source", k, v)
        for fact in info.get("facts", []):
            add("Extraction", fact.get("field"), fact.get("value"))
            if fact.get("reference"):
                cite([fact["reference"]])
        for claim in s.scalars(
            select(m.ScientificClaim)
            .where(m.ScientificClaim.paper_id == p.id)
            .order_by(m.ScientificClaim.id)
        ):
            v = claims.view(s, claim)
            data["claims"].append(v)
            add("Reported", claim.claim_type, v.get("claim_text"))
            add("Review", claim.review_status, v["verification_status"])
            cite(v["source_references"])
        found = set()
        index = s.get(research.IndexJob, p.id)
        if index and index.status in ("completed", "partially_indexed"):
            chunks = (
                select(research.Chunk)
                .where(
                    research.Chunk.owner_id == project.user_id,
                    research.Chunk.workspace_id == wid,
                    research.Chunk.paper_id == p.id,
                    research.Chunk.source_version == index.source_version,
                    research.Chunk.content_type != "experiment_run",
                )
                .order_by(research.Chunk.chunk_index)
            )
            seen = set()
            for chunk in s.scalars(chunks):
                for fact in chunk.attributes.get("features", []):
                    if fact.get("basis") != "reported":
                        continue
                    field = fact["field"]
                    value = line(fact["value"])
                    if (field, value) in seen or len(seen) >= 60:
                        continue
                    found.add(field)
                    seen.add((field, value))
                    add(
                        "Indexed passage",
                        field.replace("_", " ") + " · p. " + str(chunk.page_start),
                        value,
                    )
                    cite(
                        [
                            dict(
                                chunk_id=chunk.id,
                                page_number=chunk.page_start,
                                evidence_text=chunk.content[:800],
                            )
                        ]
                    )
        for field in ("objective", "methodology", "algorithm", "dataset", "limitations"):
            if field in found:
                continue
            if not any(field in str(x.get("field")).lower() for x in info.get("facts", [])):
                add(
                    "Coverage",
                    field,
                    "No separate extracted fact. Check the paper and claim evidence.",
                )
        conclusion = "Extracted claims require source and methodological review."
    elif kind == "comparison":
        x = local(datasets.get(s, research.Study, key))
        require(
            x.kind == "comparison" and x.results.get("matrix"), "Run this comparison first", 409
        )
        data = dict(
            x.results,
            conflicts=[
                studies.present(f)
                for f in s.scalars(select(research.Finding).where(research.Finding.study_id == key))
            ],
        )
        missing = []
        for row in data["matrix"]:
            if not any(row["cells"]):
                missing.append(row["field"].replace("_", " "))
                continue
            for paper, cell in zip(data["papers"], row["cells"]):
                add(
                    "Reported",
                    paper["title"] + " / " + row["field"],
                    " · ".join(line(e["value"]) for e in cell),
                )
        if missing:
            add("Coverage", "Absent across papers", ", ".join(missing))
        for pair in data["assessments"]:
            add("Compatibility", pair["status"], pair["reasons"])
        for f in data["conflicts"]:
            add("Potential conflict", f["category"], f.get("claims"))
        cite(data["evidence"].values())
        conclusion = "This is a saved comparison. Confirm source versions and comparable protocols before interpreting differences."
    elif kind == "dataset":
        v = datasets.get(s, lab.Version, key)
        d = local(datasets.get(s, lab.Dataset, v.dataset_id))
        data = dict(dataset=datasets.summary(d, v, project.user_id), profile=v.profile)
        add("Dataset", d.name, "Version " + str(v.number) + (" / archived" if d.archived else ""))
        add("Source", "SHA-256", v.sha256)
        for k in (
            "rows",
            "features",
            "missing_rows",
            "duplicates",
            "distribution",
            "quality",
            "leakage",
            "recommendations",
        ):
            add("Profile", k.replace("_", " "), v.profile.get(k))
        columns = v.profile["columns"]
        for name, col in (
            columns.items() if isinstance(columns, dict) else [(c.get("name"), c) for c in columns]
        ):
            add(
                "Feature",
                name,
                {
                    k: col[k]
                    for k in (
                        "type",
                        "unique",
                        "missing",
                        "mean",
                        "std",
                        "min",
                        "max",
                        "iqr_outliers",
                    )
                    if k in col
                },
            )
            chart.append((str(name), col.get("missing_pct", 0)))
        conclusion = (
            "Missing values by feature are percentages. Check leakage and sampling before fitting."
        )
    elif kind == "experiment":
        run = datasets.get(s, lab.Execution, key)
        plan = local(datasets.get(s, lab.Plan, run.plan_id))
        x = lab_api.configuration(s, run)
        cfg = x.config
        require(
            x.plan_id == plan.id and cfg["workspace_id"] == wid, "Configuration unavailable", 409
        )
        z = s.scalar(select(lab.Verification).where(lab.Verification.run_id == key))
        data = dict(
            run=lab_api.run_view(s, run, True),
            configuration=cfg,
            validation=x.validation,
            verification=z.report if z else None,
        )
        add("Execution", run.status, plan.name)
        add("Method", "Role", cfg.get("automation", {}).get("role", "baseline"))
        for claim in cfg["published_results"]:
            add("Reported", claim["id"], claim["reported"])
            cite(claim["evidence"])
        for k in (
            "dataset_version",
            "algorithm",
            "hyperparameters",
            "features",
            "preprocessing",
            "split_configuration",
            "verification_tolerance",
            "methodology_deviations",
            "limitations",
        ):
            add("Approved", k.replace("_", " "), cfg[k])
        add("Dataset", cfg["dataset"]["name"], cfg["dataset"]["sha256"])
        add("Code", "Version " + str(x.number), x.validation["code_hash"])
        add("Execution", "Environment", run.manifest.get("environment"))
        for k, v in run.metrics.items():
            add("Measured", k, v.get("value"))
        if z:
            for item in z.report["comparison"]:
                add("Comparison", item["metric"], item["difference"])
                add("Conditions", item["comparability"]["grade"], item["explanation"])
            add("Limits", "Interpretation", z.report["limitations"])
        conclusion = "Verification snapshot · " + (
            z.status.replace("_", " ")
            if z
            else "No verdict recorded. A run alone cannot verify a claim."
        )
    else:
        item = datasets.get(
            s, {"workflow": a.Flow, "hypothesis": a.Hypothesis, "optimization": a.Study}[kind], key
        )
        flow = local(item if kind == "workflow" else datasets.get(s, a.Flow, item.flow_id))
        require(flow.owner_id == project.user_id, "Workflow unavailable", 404)
        add("Workflow", flow.status, flow.objective)
        if kind == "workflow":
            saved = s.scalar(
                select(a.Report).where(a.Report.flow_id == key).order_by(a.Report.number.desc())
            )
            data = saved.body if saved and flow.status == "completed" else reports.body(s, flow)
            for style, value in reports.sections(data):
                if style == "heading":
                    section = value
                else:
                    add(
                        section,
                        {"body": "Record", "highlight": "Outcome", "title": "Question"}.get(
                            style, style
                        ),
                        value,
                    )
            cite(data.get("evidence", {}).get("evidence", []))
            for row in data["execution_ledger"]:
                add("Execution", row["operation"], row["run"]["id"])
            conclusion = (
                "Workflow outcome and scientific verification are separate. Verification · "
                + str(data["summary"]["verification"])
            )
        elif kind == "optimization":
            data = reports.study_view(s, item)
            add("Protocol", "Baseline run", item.baseline_id)
            for k in (
                "metric",
                "direction",
                "trials",
                "seconds",
                "sampler",
                "protocol",
                "limitation",
                "candidates",
            ):
                add(
                    "Approved scope" if item.status == "completed" else "Study scope",
                    k,
                    item.spec.get(k),
                )
            for t in data["trials"]:
                label = "Control" if t["number"] < 0 else "Trial " + str(t["number"] + 1)
                add(
                    "Validation",
                    label,
                    [t["status"], t["params"].get("configuration"), t["value"], t["run_id"]],
                )
                if t["value"] is not None:
                    chart.append((label, t["value"]))
            for k, v in data["results"].items():
                add("Results", k.replace("_", " "), v)
            conclusion = (
                "Validation metric · "
                + item.spec["metric"]
                + ". Reused test results are exploratory."
            )
        else:
            data = reports.row(item)
            for k, v in item.proposal.items():
                if k not in ("background", "source_references"):
                    add("Proposed", k.replace("_", " "), v)
            cite(item.proposal["source_references"])
            add("Registered", "Design", item.design)
            add("Observed", "Evaluation", item.evaluation or "Not evaluated")
            conclusion = "Proposals are exploratory. Source references establish motivation only."
    for e in sources:
        add(
            "Citation",
            str(e.get("paper_title", "Source")) + " · p. " + str(e.get("page_number", "?")),
            e.get("evidence_text"),
        )
    add("Interpretation", "Limits", conclusion)
    return clean(
        dict(
            title=title,
            kind=kind,
            version=1,
            workspace=project.name,
            workspace_id=wid,
            key=key,
            generated=iso(db.now()),
            conclusion=conclusion,
            rows=rows,
            sources=sources,
            chart=chart,
            record=data,
        )
    )


def pdf(d):
    out = io.BytesIO()
    doc = SimpleDocTemplate(
        out,
        pagesize=(595, 842),
        leftMargin=42,
        rightMargin=42,
        topMargin=58,
        bottomMargin=48,
        title=d["title"],
    )
    ink = "#132D48"
    blue = "#175D8E"

    def para(text, size=9, color=ink, bold=False):
        return Paragraph(
            escape(line(text)),
            ParagraphStyle(
                "text",
                fontName="Helvetica-Bold" if bold else "Helvetica",
                fontSize=size,
                textColor=colors.HexColor(color),
                leading=size * 1.35,
                splitLongWords=True,
            ),
        )

    def page(c, _):
        c.setFillColor(colors.HexColor(blue))
        c.setFont("Helvetica-Bold", 9)
        c.drawString(48, 804, "REPLICAI LAB    /    RESEARCH RECORD")
        c.setFont("Helvetica", 8)
        c.drawString(48, 25, d["generated"] + "   /   Report v1")
        c.drawRightString(546, 25, "Page " + str(c.getPageNumber()))

    story = [
        para(d["title"], 21, ink, True),
        Spacer(1, 6),
        para(d["workspace"] + "   /   " + d["key"], 10, blue),
        Spacer(1, 12),
        para(d["conclusion"], 11),
        Spacer(1, 14),
    ]
    points = d["chart"][:8]
    if points:
        h = len(points) * 16
        story.append(
            para(
                "Figure 1    /    "
                + ("Missing values (%)" if d["kind"] == "dataset" else "Validation metric")
                + "    /    First "
                + str(len(points))
                + " entries",
                9,
                blue,
                True,
            )
        )
        chart = Drawing(480, h + 10)
        lo, hi = min(0, *[v for _, v in points]), max(0, *[v for _, v in points])
        scale = 280 / (hi - lo or 1)
        for i, (label, v) in enumerate(points):
            y = h - 16 * i - 8
            chart.add(String(0, y, line(label)[:22], fontName="Helvetica", fontSize=8))
            chart.add(
                Rect(
                    123 + (min(0, v) - lo) * scale,
                    y,
                    abs(v) * scale,
                    7,
                    fillColor=colors.HexColor(blue),
                    strokeColor=None,
                )
            )
            chart.add(String(416, y, f"{v:.6g}", fontName="Helvetica", fontSize=8))
        story.extend([chart, Spacer(1, 10)])
    table = [[para(x, 9, "#ffffff", True) for x in ["Section", "Item", "Evidence and findings"]]]
    for row in d["rows"]:
        cells = [s[:1400] + (" … See JSON" if len(s) > 1400 else "") for s in row]
        table.append([para(cells[0][:80], 8, blue, True), para(cells[1][:260], 8), para(cells[2])])
    story.append(
        LongTable(
            table,
            colWidths=[93, 119, 286],
            repeatRows=1,
            splitInRow=1,
            style=TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(ink)),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#EEF4F8")],
                    ),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            ),
        )
    )
    doc.build(story, onFirstPage=page, onLaterPages=page)
    return out.getvalue()


def render(d, fmt):
    if fmt == "pdf":
        return pdf(d)
    if fmt == "json":
        return json.dumps(d, indent=2, ensure_ascii=False, allow_nan=False).encode()
    if fmt == "markdown":
        title = f"# {d['title']}\n\n{text_cell(d['workspace'])} · {d['key']} · {d['generated']} · v1\n\n"
        return (
            title
            + "| Section | Item | Evidence and findings |\n|---|---|---|\n"
            + "".join("| " + " | ".join(text_cell(x) for x in row) + " |\n" for row in d["rows"])
        ).encode()
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(
        ["report", "workspace", "record", "generated", "version", "section", "item", "value"]
    )
    for row in d["rows"]:
        writer.writerow(
            [
                ("'" + v if v.lstrip().startswith(("=", "+", "-", "@")) else v)
                for v in [d["title"], d["workspace"], d["key"], d["generated"], "1", *row]
            ]
        )
    return out.getvalue().encode()


def package(s, d):
    run = datasets.get(s, lab.Execution, d["key"])
    require(
        run.status == "completed" and run.exit_code == 0,
        "A successfully completed run is required",
        409,
    )
    x = lab_api.configuration(s, run)
    split = datasets.get(s, lab.Split, x.split_id)
    cfg = x.config
    code = x.code.encode()
    require(
        x.fingerprint == sha(packed([cfg, x.validation])) == run.manifest.get("fingerprint")
        and sha(code) == x.validation["code_hash"] == run.manifest.get("code_hash")
        and x.code == planning.template(cfg)
        and split.sha256 == sha(packed(split.indices)) == cfg["split_hash"],
        "Run snapshot integrity check failed",
        409,
    )
    # Do not silently substitute a sanitized configuration for the reviewed configuration.
    require(
        clean(cfg) == cfg,
        "This configuration contains private fields. Export a sanitized report instead.",
        409,
    )
    files = {
        "README.md": (
            "ReplicAI Lab · approved run " + run.id + "\n\n"
            "Inspect checksums.sha256, dataset_manifest.json and the frozen split. Obtain the identified data separately under its licence. "
            "Data rows, per-record predictions, private reviewer notes and infrastructure configuration are excluded. "
            "Use the original workspace and version to inspect the matching source. Restore the reviewed dataset and environment through the lab. "
            "A new execution requires new review and the dedicated rootless worker. Never run the template on your host. "
            "The original execution environment and measurements are historical. An absent verification means no verdict was recorded.\n"
        ).encode(),
        "experiment_config.json": packed(cfg),
        "experiment.py": code,
        "dependency_manifest.json": packed(cfg["dependencies"]),
        "dataset_manifest.json": packed(cfg["dataset"]),
        "split_manifest.json": packed(
            dict(settings=split.settings, indices=split.indices, sha256=split.sha256)
        ),
        "execution_manifest.json": packed(
            clean(
                dict(
                    run_id=run.id,
                    status=run.status,
                    completed_at=iso(run.ended_at),
                    **{
                        k: v
                        for k, v in run.manifest.items()
                        if k
                        in {
                            "fingerprint",
                            "code_hash",
                            "approval_id",
                            "image_id",
                            "config_version",
                            "limits",
                            "dataset_sha256",
                            "mounted_table_sha256",
                            "split_hash",
                            "environment",
                            "resources",
                        }
                    },
                )
            )
        ),
        "source_references.json": packed(
            dict(
                paper_id=cfg["paper_id"],
                paper_sha256=cfg["paper_sha256"],
                claims=cfg["published_results"],
            )
        ),
        "verification_report.pdf": pdf(d),
        "verification_report.json": packed(
            d["record"]["verification"] or {"status": "not_verified"}
        ),
    }
    for art in s.scalars(select(lab.Artifact).where(lab.Artifact.run_id == run.id)):
        require(sha(art.content) == art.sha256, "An artifact failed its checksum", 409)
        if art.name in {
            "metrics.json",
            "resource_usage.json",
            "classification_report.json",
            "confusion_matrix.json",
            "training_history.json",
        }:
            files[art.name] = art.content
        if art.name == "execution.log":
            files[art.name] = safe(art.content.decode()).encode()
    require(
        files.get("metrics.json") == packed(run.metrics) and "execution.log" in files,
        "Required artifacts unavailable",
        409,
    )
    files["checksums.sha256"] = "".join(
        f"{sha(body)}  {name}\n" for name, body in sorted(files.items())
    ).encode()
    out = io.BytesIO()
    with ZipFile(out, "w", compression=ZIP_DEFLATED) as z:
        for name, body in files.items():
            z.writestr(name, body)
    return out.getvalue()


def install(r, user, session, owned):
    def deliver(s, u, d, fmt):
        content = package(s, d) if fmt == "zip" else render(d, fmt)
        audit(s, u.id, "research.export." + fmt, d["key"])
        s.commit()
        return Response(
            content,
            media_type=MIME[fmt],
            headers={"Content-Disposition": f'attachment; filename="replicai-{d["kind"]}.{fmt}"'},
        )

    @r.get("/portfolio/{workspace_id}/reports/{kind}/{key}")
    def report(
        workspace_id: int,
        kind: Kind,
        key: str,
        format: Format = "json",
        s=Depends(session),
        u=Depends(user),
    ):
        p = owned(workspace_id, u, s)
        return deliver(s, u, load(s, p, kind, key), format)

    @r.get("/portfolio/{workspace_id}/packages/{run_id}")
    def bundle(workspace_id: int, run_id: str, s=Depends(session), u=Depends(user)):
        p = owned(workspace_id, u, s)
        return deliver(s, u, load(s, p, "experiment", run_id), "zip")

    @r.get("/evaluations/retrieval")
    def evaluation(u=Depends(user)):
        from pathlib import Path

        source = Path(__file__).with_name("evaluation.json")
        return json.loads(source.read_text()) if source.is_file() else {"methods": {}}
