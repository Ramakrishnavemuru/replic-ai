"""Add provenance edges to existing source chunks after computing their source versions."""

from sqlalchemy import select
from ..lab_models import Execution
from .records import Source, Flow, Step, Study, Trial, Repair, Hypothesis, Job


def attach(s, p, uid, rows):
    refs = {r.id: r for r in rows}
    for w in s.scalars(
        select(Flow)
        .join(Source)
        .where(
            Source.paper_id == p.id,
            Flow.owner_id == uid,
            Flow.workspace_id == p.project_id,
            Flow.status == "completed",
        )
        .order_by(Flow.updated_at.desc())
        .limit(15)
    ):
        hits = [refs[k] for k in w.state["evidence"] if k in refs]
        if not hits:
            continue
        anchor = hits[0]
        links = anchor.attributes.setdefault("agent_links", [])

        def link(a, rel, b, basis="stored"):
            links.append([a, rel, b, basis])

        def node(kind, x):
            return [kind, x]

        workflow = node("Research Workflow", w.id)
        if w.inputs["claim_id"] and any(
            r.attributes.get("claim_id") == w.inputs["claim_id"] for r in rows
        ):
            link(workflow, "INVESTIGATES", node("Scientific Claim", w.inputs["claim_id"]))
        link(workflow, "USES_EVIDENCE", node("Source Evidence", anchor.id))
        for step in s.scalars(select(Step).where(Step.flow_id == w.id).limit(100)):
            link(node("Agent Task", step.id), "CONTRIBUTES_TO", workflow)
        for study in s.scalars(select(Study).where(Study.flow_id == w.id)):
            st = node("Optimization Study", study.id)
            run = s.get(Execution, study.baseline_id)
            if not run:
                continue
            plan = node("Experiment Plan", run.plan_id)
            link(st, "OPTIMIZES", plan)
            link(st, "CONTRIBUTES_TO", workflow)
            for t in s.scalars(select(Trial).where(Trial.study_id == study.id)):
                trial = node("Optimization Trial", t.id)
                link(st, "CONTAINS", trial)
                if t.value is not None:
                    job = s.get(Job, t.job_id)
                    link(trial, "PRODUCES", node("Evaluation Result", job.run_id), "measured")
                    if study.results.get("best_trial_id") == t.id:
                        link(node("Optimized Configuration", job.snapshot_id), "DERIVED_FROM", plan)
        for rep in s.scalars(select(Repair).where(Repair.flow_id == w.id)):
            if rep.job_id:
                n = node("Code Repair", rep.id)
                link(n, "MODIFIES", node("Code Version", rep.review["original_id"]))
                link(n, "CONTRIBUTES_TO", workflow)
        for h in s.scalars(select(Hypothesis).where(Hypothesis.flow_id == w.id)):
            hypothesis = node("Research Hypothesis", h.id)
            link(hypothesis, "CONTRIBUTES_TO", workflow, "proposed")
            for key in h.proposal["research_gap_ids"]:
                link(hypothesis, "DERIVED_FROM", node("Research Gap", key), "inferred")
            for e in h.proposal["source_references"]:
                if e["chunk_id"] in refs:
                    refs[e["chunk_id"]].attributes.setdefault("agent_links", []).append(
                        [
                            hypothesis,
                            "SUPPORTED_BY",
                            node("Source Evidence", e["chunk_id"]),
                            "motivation",
                        ]
                    )
            if h.evaluation:
                link(node("Hypothesis Evaluation", h.gate_id), "TESTS", hypothesis, "exploratory")
