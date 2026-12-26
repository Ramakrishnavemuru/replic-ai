from sqlalchemy import select
from ..lab_models import Execution, Artifact
from ..workspaces import iso
from ..datasets import get
from .. import lab_api
from .records import Gate, Vote, Job, Repair, Hypothesis, Study, Step, Report
from .core import history
from .optimization import trials, analysis


def row(x):
    return {
        c.name: iso(v) if hasattr(v, "isoformat") else v
        for c in x.__table__.columns
        for v in (getattr(x, c.name),)
    }


def gate_view(s, g, full=True):
    vote = s.scalar(select(Vote).where(Vote.gate_id == g.id))
    out = dict(
        id=g.id,
        flow_id=g.flow_id,
        kind=g.kind,
        agent=g.agent,
        created_at=iso(g.created_at),
        digest=g.digest,
        decision=row(vote) if vote else None,
    )
    if full:
        out["payload"] = g.payload
    return out


def study_view(s, study):
    records = trials(s, study)
    return {
        **row(study),
        "results": study.results or analysis(study, records),
        "trials": [{**row(t), "run_id": get(s, Job, t.job_id).run_id} for t in records],
    }


def body(s, w):
    def rows(cls):
        return list(s.scalars(select(cls).where(cls.flow_id == w.id).order_by(cls.created_at)))

    observations = []
    for j in rows(Job):
        if not j.run_id:
            continue
        r = get(s, Execution, j.run_id)
        observations.append(
            dict(
                role=j.role,
                operation=j.operation,
                run=lab_api.run_view(s, r),
                resources=r.manifest.get("resources"),
                logs=r.logs,
                artifacts=[
                    dict(id=a.id, name=a.name, sha256=a.sha256, size=a.size)
                    for a in s.scalars(select(Artifact).where(Artifact.run_id == r.id))
                ],
            )
        )
    retrieval = history(s, w, "retrieval")
    verification = history(s, w, "verification")
    comparisons = history(s, w, "comparison")
    gaps = comparisons.get("gaps", [])
    papers = history(s, w, "discovery")
    study = rows(Study)
    return dict(
        workflow_id=w.id,
        status=w.status,
        objective=w.objective,
        plan=w.state["plan"],
        reason=w.reason,
        agents=[x.decision for x in rows(Step)],
        published_findings=papers,
        evidence=retrieval,
        paper_comparison=comparisons,
        dataset=history(s, w, "data"),
        methodology=history(s, w, "methodology"),
        code_review=history(s, w, "coding"),
        reproduction=[r for r in observations if r["role"] in ("baseline", "repair")],
        verification=verification,
        failures=[r for r in observations if r["run"]["status"] in ("failed", "timed_out")],
        repairs=[row(x) for x in rows(Repair)],
        optimization=[study_view(s, x) for x in study],
        hypotheses=[row(x) for x in rows(Hypothesis)],
        execution_ledger=observations,
        approvals=[gate_view(s, g) for g in rows(Gate)],
        usage=w.used,
        budget=w.limits,
        limitations=verification.get("limitations", [])
        + retrieval.get("warnings", [])
        + [
            "Generated hypotheses require independent testing. Validation selection is exploratory."
        ],
        next_investigations=[g["suggested_investigation"] for g in gaps[:4]]
        + [
            d["recommendation"]
            for d in verification.get("discrepancies", [])
            if "recommendation" in d
        ][:4],
        summary=dict(
            evidence_status=retrieval.get("evidence_status"),
            source_count=len(retrieval.get("evidence", [])),
            conflicts=len(comparisons.get("conflicts", [])),
            gap_titles=[g["title"] for g in gaps],
            verification=verification.get("status", "not_verified"),
            unresolved=retrieval.get("unresolved_questions", []),
        ),
    )


def save(s, w):
    data = body(s, w)
    s.add(Report(flow_id=w.id, number=w.used["steps"], body=data))
    return data["summary"]


def sections(data):
    def metrics(values):
        return (
            ", ".join(pretty(k) + " " + number(v["value"]) for k, v in values.items())
            or "No measured metrics"
        )

    def number(value):
        return f"{value:.6g}" if isinstance(value, (int, float)) else "unavailable"

    def pretty(text):
        return str(text).replace("_", " ")

    def pairs(obj):
        return ", ".join(f"{pretty(k)} = {v}" for k, v in obj.items())

    summary = data["summary"]
    yield "heading", "Research objective"
    yield "title", data["objective"]
    yield (
        "highlight",
        f"Workflow {pretty(data['status'])}   /   Scientific verification {pretty(summary['verification'])}",
    )
    if data["reason"]:
        yield "body", data["reason"]
    yield "heading", "Reported evidence"
    for source in data["published_findings"].get("papers", []):
        yield "body", source["title"]
    for entry in data["evidence"].get("evidence", []):
        yield (
            "body",
            f"{entry['paper_title']}, p. {entry['page_number']}  /  {entry['evidence_text'][:460]}",
        )
    if not summary["source_count"]:
        yield "body", "No retrieved passages available."
    if data["paper_comparison"]:
        yield "heading", "Comparison and research gaps"
        for entry in data["paper_comparison"]["conflicts"]:
            yield "body", entry["issue"]
        for gap in summary["gap_titles"]:
            yield "body", gap
    if data["dataset"]:
        v = data["dataset"]
        yield "heading", "Dataset and preprocessing"
        yield (
            "body",
            f"{v['dataset']['name']} v{v['dataset']['version']}  /  {v['profile']['rows']} rows, {v['profile']['missing_rows']} incomplete, {v['profile']['duplicates']} duplicates.",
        )
        for f in v["leakage"][:10]:
            yield "body", f"{f['title']}. {f['evidence']}"
        for item in v["recommendations"]:
            yield "body", item
    if data["methodology"]:
        c = data["methodology"]["configuration"]
        yield (
            "body",
            f"Planned {c['algorithm']} with {pairs(c['hyperparameters']) or 'estimator defaults'}. Target {c['target_column']}. Scaling {c['preprocessing']['scaling']}. Balance {c['preprocessing']['balance']}.",
        )
        yield (
            "body",
            f"Split {c['split_configuration']['strategy']}, seed {c['split_configuration']['random_seed']}. Absolute tolerances {pairs(c['verification_tolerance'])}.",
        )
    if data["reproduction"] or data["verification"]:
        yield "heading", "Reproduction and verification"
        for record in data["reproduction"]:
            r = record["run"]
            yield (
                "body",
                f"{record['operation'].capitalize()}  /  {r['algorithm']}, {r['status']}, exit {r['exit_code']}. {metrics(r['metrics'])}.",
            )
        for comparison in data["verification"].get("comparison", []):
            percent = comparison["original_unit"] in ("%", "percent", "percentage")
            original = number(comparison["original_value"]) + (
                " %" if percent else " " + (comparison["original_unit"] or "")
            )
            value = comparison["measured"]
            observed = (
                number(value * 100) + " %"
                if percent and isinstance(value, (int, float))
                else number(value)
            )
            yield (
                "highlight",
                f"{comparison['metric']}  /  Reported {original}, observed {observed}. Verdict {pretty(comparison['status'])}.",
            )
        for rep in data["repairs"]:
            d = rep["diagnosis"]
            yield (
                "body",
                f"Repair {rep['attempt']}  /  {pretty(d['category'])}. {' '.join(d['confirmed'])} {' '.join(d['possible'])}",
            )
            if d["proposal"]:
                yield (
                    "body",
                    f"Proposed {pairs(d['proposal'])}. Contract validation {rep['review']['valid']}. Outcome {pretty(rep['outcome'])}.",
                )
    for study in data["optimization"]:
        spec, r = study["spec"], study["results"]
        yield "heading", "Optimization on validation data"
        yield "body", spec["protocol"]
        yield (
            "highlight",
            f"{pretty(spec['metric'])}  /  Control {number(r['baseline_validation'])}. Best trial {number(r['best_validation'])}. Difference {number(r['difference'])}.",
        )
        for t in study["trials"]:
            a = t["params"]["configuration"]
            label = "Control" if t["number"] < 0 else f"Trial {t['number'] + 1}"
            yield (
                "body",
                f"{label}  /  {a['algorithm']}, {pairs(a['hyperparameters'])}, {a['scaling']} scaling. {t['status'].capitalize()} with {number(t['value'])} in {number(t['cost'].get('duration'))} s.",
            )
        yield (
            "body",
            f"{r['successful']} successful, {r['failed']} failed and {r['pruned']} pruned. {number(r['total_cpu_seconds'])} CPU seconds including control. Peak RSS {r['peak_kib']} KiB.",
        )
        if r["best_configuration"]:
            best = r["best_configuration"]
            yield (
                "body",
                f"Selected {best['algorithm']} with {pairs(best['hyperparameters'])}. Ties use the lowest recorded CPU time.",
            )
        if r["improved"] is False:
            yield "body", "No validation improvement over the control."
        yield "heading", "Final benchmark evaluation"
        yield "body", metrics(r.get("final_metrics", {})) + ". " + spec["limitation"]
    for h in data["hypotheses"]:
        p = h["proposal"]
        yield "heading", "Proposed hypothesis"
        yield "body", p["research_question"]
        yield "body", "Null  /  " + p["null_hypothesis"]
        yield "body", "Alternative  /  " + p["alternative_hypothesis"]
        yield "body", " ".join(p["success_criteria"] + p["limitations"])
        if h["evaluation"]:
            e = h["evaluation"]
            yield "heading", "Observed paired evaluation"
            yield (
                "highlight",
                f"{pretty(e['status']).capitalize()}. Mean gain {number(e['mean_gain'])}. Minimum effect {number(h['design']['minimum_effect'])}.",
            )
            for seed, pair in zip(h["design"]["seeds"], e["paired_values"]):
                yield (
                    "body",
                    f"Seed {seed}  /  Control {number(pair[0])}, treatment {number(pair[1])}.",
                )
        else:
            yield (
                "body",
                "Review status  /  " + pretty(h["review_status"]) + ". No completed evaluation.",
            )
    yield "heading", "Limitations and next investigations"
    for item in dict.fromkeys(data["limitations"] + data["next_investigations"]):
        yield "body", item
    yield "heading", "Workflow record"
    yield "body", "Plan  /  " + " > ".join(data["plan"])
    yield "body", "Agents  /  " + ", ".join(dict.fromkeys(t["agent"] for t in data["agents"]))
    yield "body", "Usage  /  " + pairs(data["usage"])
    for g in data["approvals"]:
        result = g["decision"]["action"] if g["decision"] else "pending or closed"
        yield "body", f"{pretty(g['kind']).capitalize()}  /  {result}. Request {g['id']}."
    yield (
        "body",
        "The JSON export contains the detailed evidence, approvals, configuration hashes, run identifiers and trial ledger.",
    )


def document(data, fmt):
    import io
    import re
    from fastapi.responses import Response
    from xml.sax.saxutils import escape
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph
    from reportlab.lib.colors import HexColor

    parts = list(sections(data))

    def response(content, mime):
        return Response(
            content,
            media_type=mime,
            headers={"Content-Disposition": f'attachment; filename="research-report.{fmt}"'},
        )

    if fmt == "markdown":

        def clean(text):
            return re.sub(r"([\\<>#\[\]_*|!])", r"\\\1", text.replace("\n", " "))

        text = "\n\n".join(
            dict(title="# ", heading="## ", highlight="**", body="")[k]
            + clean(t)
            + ("**" if k == "highlight" else "")
            for k, t in parts
            if t
        )
        return response(text, "text/markdown")
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        title="ReplicAI Lab research report",
        leftMargin=46,
        rightMargin=46,
        topMargin=53,
        bottomMargin=51,
    )

    def frame(canvas, doc):
        canvas.setFillColor(HexColor("#315b87"))
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(52, doc.pagesize[1] - 38, "REPLICAI LAB     /     AUTONOMOUS RESEARCH")
        canvas.setFont("Helvetica", 8)
        canvas.drawString(52, 30, "Workflow   " + data["workflow_id"])
        canvas.drawRightString(doc.pagesize[0] - 52, 30, f"Page {doc.page}")

    def style(font, size, **opts):
        return ParagraphStyle(
            font,
            fontName=font,
            fontSize=size,
            leading=size * 1.36,
            textColor=HexColor("#21394C"),
            spaceAfter=6,
            **opts,
        )

    styles = dict(
        body=style("Helvetica", 10),
        title=style("Helvetica-Bold", 18),
        heading=style("Helvetica-Bold", 13, spaceBefore=10, keepWithNext=True),
        highlight=style(
            "Helvetica-Bold",
            10,
            backColor=HexColor("#EAF1F7"),
            borderPadding=6,
            leftIndent=6,
            rightIndent=6,
            spaceBefore=6,
        ),
    )
    doc.build(
        [Paragraph(escape(t), styles[k]) for k, t in parts if t],
        onFirstPage=frame,
        onLaterPages=frame,
    )
    return response(buf.getvalue(), "application/pdf")
