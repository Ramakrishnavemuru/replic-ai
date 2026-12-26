"""Evidence-bound exploratory designs. Contrasts are fixed before exposure to outcomes."""

from typing import Literal
from statistics import mean
from uuid import uuid4
from pydantic import Field
from ..datasets import get
from ..models import ScientificClaim
from ..research_search import corpus
from ..chunking import citation
from sqlalchemy import select
from ..lab_models import Version, Execution
from ..protocol import Input, require
from ..research_models import Finding
from . import approval
from .core import history, put, event, measurement
from .records import Hypothesis, Study, Job
from .optimization import MINIMUM


class Proposal(Input):
    title: str
    research_question: str
    research_gap_ids: list[str]
    supporting_paper_ids: list[int]
    supporting_experiment_ids: list[str]
    background: dict
    null_hypothesis: str
    alternative_hypothesis: str
    independent_variables: list[str]
    dependent_variables: list[str]
    control_variables: list[str]
    required_resources: list[str]
    proposed_experiment: dict
    success_criteria: list[str]
    source_references: list[dict] = Field(min_length=1)
    novelty_status: Literal["not_independently_verified"] = "not_independently_verified"
    limitations: list[str]
    feasibility: Literal["medium", "low"]


class Design(Input):
    seeds: list[int] = Field([42], min_length=1, max_length=5)
    minimum_effect: float = Field(0, ge=0, le=1e6)
    reviewed: bool


def generate(s, w):
    retrieval = history(s, w, "retrieval")
    comparison = history(s, w, "comparison")
    gaps = comparison.get("gaps", [])
    gap = get(s, Finding, w.inputs["gap_id"]) if w.inputs["gap_id"] else None
    refs = gap.evidence if gap else retrieval.get("evidence", [])
    require(refs, "Insufficient source evidence. Refine the research objective.", 409)
    background = dict(
        gap=gap.detail if gap else gaps[0]["title"] if gaps else None,
        conflicts=comparison.get("conflicts", [])[:2],
        observed=None,
    )
    base = w.state["baseline_id"]
    study = s.get(Study, w.state["study_id"]) if w.state["study_id"] else None
    if study:
        background["validation_analysis"] = study.results
    variable = "scaling"
    if base:
        r, x = measurement(s, w.workspace_id, base)
        c = x.config
        metric = c["evaluation_metrics"][0]
        profile = get(s, Version, c["dataset"]["version_id"]).profile
        background.update(
            observed=r.metrics,
            distribution=profile["distribution"],
            discrepancies=history(s, w, "verification").get("discrepancies", [])[:3],
        )
        if c["algorithm"] in ("logistic_regression", "decision_tree", "random_forest", "svm") and (
            profile["distribution"].get("imbalance_ratio", 0) > 1.5
            or "weight" in w.objective.lower()
            or not c["preprocessing"]["numeric"]
        ):
            variable = "balance"
        before = c["preprocessing"][variable]
        after = (
            ("class_weight" if variable == "balance" else "standard")
            if before == "none"
            else "none"
        )
        name = c["dataset"]["name"]
        algorithm = c["algorithm"]
    else:
        before, after = "none", "standard"
        # A planning-only question must not silently choose a classifier for a clustering paper.
        name = refs[0]["paper_title"]
        metric, algorithm = "a prespecified metric", "the reported method"
    if not base or (metric == "silhouette" and algorithm == "kmeans"):
        _, rows = corpus(s, w.owner_id, w.workspace_id, w.inputs["paper_ids"])
        by_id = {
            row.id: row
            for row in s.scalars(
                select(ScientificClaim).where(
                    ScientificClaim.paper_id.in_(w.inputs["paper_ids"]),
                    ScientificClaim.review_status != "rejected",
                    ScientificClaim.testable.is_(True),
                )
            )
        }
        evidence = []
        for row in rows:
            item = by_id.get(row.attributes.get("claim_id"))
            if (
                item
                and item.current["basis"] == "reported"
                and item.current["claim_text"] in row.content
            ):
                evidence.append((item.current, citation(row)))
        if evidence:
            methods = {v.get("algorithm") for v, _ in evidence}
            metrics = {v.get("metric") for v, _ in evidence}
            if not base:
                if len(methods) == 1 and all(methods):
                    algorithm = next(iter(methods))
                if len(metrics) == 1 and all(metrics):
                    metric = next(iter(metrics))
                name = (
                    ", ".join(sorted({v["dataset"] for v, _ in evidence if v.get("dataset")}))
                    or name
                )
            refs = [e for _, e in evidence[:12]] + refs
            background["reported_claims"] = [
                {"statement": v["claim_text"], "paper_id": e["paper_id"], "page": e["page_number"]}
                for v, e in evidence[:12]
            ]
    change = f"{variable} from {before} to {after}"
    outcome = f"{metric} for {algorithm} on {name}"
    feasible = bool(base and (variable != "scaling" or c["preprocessing"]["numeric"]))
    proposal = Proposal(
        title=f"Effect of {variable} on {metric}",
        research_question=f"Does changing {change} improve {outcome}?",
        research_gap_ids=[gap.id] if gap else [],
        supporting_paper_ids=sorted({e["paper_id"] for e in refs}),
        supporting_experiment_ids=[base] if base else [],
        background=background,
        null_hypothesis=f"Changing {change} yields no mean improvement in {outcome}.",
        alternative_hypothesis=f"Changing {change} improves mean {outcome}.",
        independent_variables=[variable],
        dependent_variables=[metric],
        control_variables=[
            "dataset version",
            "features",
            "split within each pair",
            "algorithm",
            "all other preprocessing",
            "hyperparameters",
        ],
        required_resources=[
            "Two isolated single-CPU jobs per seed",
            "Selected version" if base else "Compatible dataset and a completed baseline",
        ],
        proposed_experiment=dict(
            baseline_id=base,
            algorithm=algorithm,
            variable=variable,
            control=before,
            treatment=after,
            metric=metric,
            direction="minimize" if metric in MINIMUM else "maximize",
            protocol="Paired seed runs, exploratory only",
        ),
        source_references=refs[:12],
        success_criteria=[
            "Mean paired gain exceeds the registered threshold. Every pair must complete."
        ],
        limitations=[
            "This is a proposed contrast. Sources motivate investigation only.",
            "Shared data, post-selection and dependent seeds limit inference. No significance or novelty claim.",
        ],
        feasibility="medium" if feasible else "low",
    )
    if (
        metric == "silhouette"
        and variable == "scaling"
        and (not base or "rank" in w.objective.lower())
    ):
        proposal.research_question = f"Does scaling change the ranking of cluster counts by within-space silhouette for {algorithm} on {name}?"
        proposal.null_hypothesis = "The ordering of the prespecified cluster counts is unchanged by scaling for each dataset."
        proposal.alternative_hypothesis = (
            "At least one dataset shows a reversal of the within-space ranking under scaling."
        )
        proposal.independent_variables = ["scaling", "cluster count"]
        proposal.control_variables = [
            "dataset version",
            "feature columns",
            "rows",
            "initialization rule",
            "paired seeds",
            "other K-means settings",
        ]
        proposal.dependent_variables = ["within-representation silhouette rank"]
        proposal.success_criteria = [
            "Register cluster counts and new paired seeds before testing. Require a rank reversal in a majority of paired seeds for at least one dataset. Record ties separately."
        ]
        proposal.proposed_experiment.update(
            protocol="Compare prespecified cluster counts within each representation on the same rows. Repeat over paired seeds. Proposed only.",
            direction="rank reversal",
        )
        proposal.limitations.append(
            "Silhouette values from different feature spaces cannot establish model superiority. Confirmatory testing requires new observations and a separately reviewed multi-arm design."
        )
        # The executable pair adapter measures scalar gains, not rank reversals.
        proposal.feasibility = "low"
    h = Hypothesis(id=str(uuid4()), flow_id=w.id, proposal=proposal.model_dump())
    s.add(h)
    put(w, hypothesis_id=h.id)
    event(s, w, "hypothesis_generated", proposal.title, "hypothesis", artifacts=[h.id])
    return dict(hypothesis_id=h.id, proposal=h.proposal)


def design(app, s, w, h, b):
    require(
        h.review_status == "accepted_for_investigation"
        and not h.gate_id
        and b.reviewed
        and h.proposal["feasibility"] == "medium"
        and w.status == "completed",
        "Review an executable candidate first",
        409,
    )
    require(
        len(set(b.seeds)) == len(b.seeds) and all(0 <= i <= 2147483647 for i in b.seeds),
        "Choose distinct valid seeds",
    )
    require(
        2 * len(b.seeds) + w.used.get("runs", 0) <= w.limits["runs"],
        "Insufficient remaining experiment budget",
    )
    proto = h.proposal["proposed_experiment"]
    _, x = measurement(s, w.workspace_id, proto["baseline_id"])
    snapshots = []
    for seed in b.seeds:
        for arm in ("control", "treatment"):
            cfg = approval.settings(x.config)
            cfg.split_configuration.random_seed = seed
            setattr(cfg.preprocessing, proto["variable"], proto[arm])
            snapshots.append(
                approval.freeze(app, s, w, "hypothesis", f"{arm} seed {seed}", cfg, x.config)
            )
        require(
            snapshots[-1].config["split_hash"] == snapshots[-2].config["split_hash"],
            "Paired split mismatch",
        )
    h.design = {
        **proto,
        **b.model_dump(),
        "hypothesis_id": h.id,
        "analysis": "Arithmetic mean of paired gains. No significance tests or multiple endpoints.",
    }
    h.gate_id = approval.request(
        s,
        w,
        "hypothesis_experiment",
        "hypothesis",
        snapshots,
        "Evaluate paired controls and treatments against the registered criterion.",
        h.design,
    )[0].id
    h.review_status = "awaiting_approval"
    event(s, w, "experiment_planned", "Registered hypothesis test", "hypothesis", artifacts=[h.id])


def evaluate(s, w):
    h = get(s, Hypothesis, w.state["hypothesis_id"])
    d = h.design
    values = []
    runs = []
    for key in w.state["job_ids"]:
        j = get(s, Job, key)
        r = get(s, Execution, j.run_id)
        runs.append(r.id)
        if r.status == "completed":
            measurement(s, w.workspace_id, r.id)
        values.append(r.metrics.get(d["metric"], {}).get("value"))
    delta = None
    status = "inconclusive"
    if None not in values and len(values) == 2 * len(d["seeds"]):
        delta = mean(b - a for a, b in zip(values[::2], values[1::2])) * (
            -1 if d["direction"] == "minimize" else 1
        )
        status = (
            "supported" if delta > d["minimum_effect"] else "not_supported"
        ) + "_by_available_evidence"
    h.evaluation = dict(
        status=status,
        run_ids=runs,
        paired_values=[list(pair) for pair in zip(values[::2], values[1::2])],
        mean_gain=delta,
        exploratory=True,
    )
    h.review_status = status
    return h.evaluation
