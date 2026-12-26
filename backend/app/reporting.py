from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from xml.sax.saxutils import escape


def create_report(path: Path, paper, claim, experiment, run) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(path), pagesize=A4, topMargin=45, bottomMargin=45)
    story = [Paragraph("ReplicAI Lab - Scientific Verification Report", styles["Title"]), Spacer(1, 10)]

    def section(title: str, body: str):
        story.append(Paragraph(escape(title), styles["Heading2"]))
        story.append(Paragraph(escape(body), styles["BodyText"]))
        story.append(Spacer(1, 8))

    section("Source", f"Paper #{paper.id}: {paper.title}. SHA-256: {paper.sha256}. Claim source: page {claim.page_number}.")
    section("Claim", claim.text)
    section("Reported result", f"{claim.metric}: {claim.reported_value * 100:.2f}% (extracted candidate; human review required).")
    plan = json.loads(experiment.plan_json)
    story.append(Paragraph("Planned method", styles["Heading2"]))
    for key in ("objective", "dataset", "preprocessing", "model", "split", "metric", "seed"):
        story.append(Paragraph(f"<b>{escape(key.replace('_', ' ').title())}:</b> {escape(str(plan.get(key, 'Not recorded')))}", styles["BodyText"]))
    resources = plan.get("resources", {})
    story.append(Paragraph(f"<b>Resources:</b> {resources.get('cpus', '?')} CPU, {resources.get('memory_mb', '?')} MB, {resources.get('timeout_seconds', '?')} seconds", styles["BodyText"]))
    story.append(Spacer(1, 8))
    assessment = plan.get("dataset_assessment", {})
    section("Dataset assessment", f"{assessment.get('availability', 'Not assessed')}. {assessment.get('inspection', 'Not inspected')}. {assessment.get('leakage_check', 'Not checked')}.")
    section("Code reference", f"Experiment #{experiment.id}; code SHA-256: {(run.code_sha256 or experiment.code_sha256) if run else experiment.code_sha256}.")
    if run:
        section("Execution", f"Run #{run.id}; status: {run.status}; exit code: {run.exit_code}.")
        if run.metrics_json:
            section("Measured results", json.dumps(json.loads(run.metrics_json), sort_keys=True))
        if run.verification_json:
            section("Verification", json.dumps(json.loads(run.verification_json), sort_keys=True))
        else:
            section("Verification", "Inconclusive: no completed run with validated measured metrics.")
    else:
        section("Execution", "No experiment has been executed. Verification is inconclusive.")
    section("Limitations", "This deterministic baseline uses a synthetic claim fixture and one fixed split. It does not establish the scientific validity of an external publication. Scanned content and figure interpretation are not supported.")
    doc.build(story)
