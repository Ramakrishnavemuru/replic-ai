"""Deterministic comparisons. No model may assign a result or change tolerance."""

import math
import re
import statistics
from sqlalchemy import select
from .comparison import assess, normalize
from .lab_models import Artifact, Snapshot, Decision, Execution, Verification, Plan, Version
from .planning import metric, model_name, source
from .protocol import METRICS, require, packed, sha
from .workspaces import iso

RATE = set(METRICS["classification"]) - {"log_loss"}
LOWER = {"mae", "mse", "rmse", "median_absolute_error", "davies_bouldin", "log_loss"}


def difference(name, reported, unit, observed, tolerance):
    if reported is None or observed is None or tolerance is None:
        return None
    unit = (unit or "").lower()
    if not all(math.isfinite(n) for n in (reported, observed, tolerance)) or tolerance < 0:
        return None
    scale = 1
    if name in RATE:
        reported, _ = normalize("accuracy", reported, "" if unit in ("fraction", "ratio") else unit)
        if reported is None or not 0 <= observed <= 1:
            return None
        scale = 100
        unit = "percentage points"
    elif unit not in ("", "unitless", "score", "ratio", "index"):
        return None
    delta = round(observed * scale - reported, 12)
    return dict(
        published=reported,
        observed=observed * scale,
        signed=delta,
        absolute=abs(delta),
        relative=delta / abs(reported) if reported else None,
        unit=unit or "native",
        tolerance=tolerance * scale,
        within=abs(delta) <= tolerance * scale,
        direction="lower" if name in LOWER else "higher",
    )


def conditions(cfg, claim, manifest):
    paper = claim["reported"]
    evidence = " ".join(e["evidence_text"] for e in claim["evidence"]).lower()
    facts = cfg["sources"]["facts"]
    expected = {
        k: list(dict.fromkeys(str(x["value"]).casefold() for x in values))
        for k, values in facts.items()
    }
    for k, v in {
        **paper.get("experimental_settings", {}),
        "dataset": paper.get("dataset"),
        "algorithm": paper.get("algorithm"),
    }.items():
        if v is not None and str(v).lower() in evidence:
            expected[k] = list(dict.fromkeys(expected.get(k, []) + [str(v).lower()]))
    ds = cfg["dataset"]
    sp = cfg["split_configuration"]
    kind = sp["strategy"]

    def fmt(values):
        return ", ".join(f"{k}={v}" for k, v in sorted(values.items())) or "defaults"

    split = (
        "full"
        if kind == "full"
        else str(sp["folds"]) + " folds"
        if kind.endswith("kfold")
        else f"{100 * (1 - sp['test_size']):g}/{100 * sp['test_size']:g}"
    )
    actual = dict(
        dataset=ds["name"],
        dataset_version=ds["source"].get("version"),
        samples=ds["rows"],
        algorithm=cfg["algorithm"],
        architecture=cfg["algorithm"],
        task=cfg["task_type"],
        target_column=ds["target_column"] or "none",
        features=", ".join(cfg["features"]),
        split=split,
        protocol=kind,
        random_seed=sp["random_seed"],
        metric_definition=metric(paper.get("metric")),
        hyperparameters=fmt(cfg["hyperparameters"]),
        preprocessing=fmt(cfg["preprocessing"]),
        hardware=manifest["environment"]["machine"],
        software_dependencies=fmt(manifest["environment"]["versions"]),
    )
    # Normalize explicit declarations without filling absent paper methods.
    actual["statistics"] = "unweighted fold mean" if kind.endswith("kfold") else "single evaluation"
    if cfg["algorithm"] != "ann" and not expected.get("architecture"):
        actual.pop("architecture")
    if kind == "train_validation_test":
        actual["split"] = (
            f"{100 * (1 - sp['test_size'] - sp['validation_size']):g}/{100 * sp['validation_size']:g}/{100 * sp['test_size']:g}"
        )

    def canonical(k, val):
        if k in ("algorithm", "architecture"):
            return model_name(val)
        text = " ".join(str(val).casefold().split()).rstrip(".")
        if k == "metric_definition" and re.fullmatch(
            r"silhouette_score\(\s*\w+\s*,\s*\w+\s*,\s*metric\s*=\s*['\"]?euclidean['\"]?\s*\)",
            text,
        ):
            return "silhouette"
        if k == "split" and re.fullmatch(
            r"use all rows and all feature columns(?:; do not shuffle, split, deduplicate, impute or remove outliers| without splitting)",
            text,
        ):
            return "full"
        if k in ("metric_definition", "protocol"):
            return metric(val)
        return str(val).lower().replace(" ", "")

    a = {k: [canonical(k, x) for x in expected.get(k, [])] for k in actual}
    b = {k: [canonical(k, x)] if x is not None and x != "" else [] for k, x in actual.items()}
    if str(sp["random_seed"]) in a.get("random_seed", []):
        a["random_seed"] = [str(sp["random_seed"])]
    # A source can specify scaling without documenting every pipeline setting.
    # Compare that operation explicitly and keep the remaining preprocessing unverified.
    if len(a["preprocessing"]) == 1 and cfg["algorithm"] == "kmeans":
        text = a["preprocessing"][0].rstrip(".")
        scale = None
        if re.fullmatch(r"donotapplyscaling(?:,normalizationoranyothertransformation)?", text):
            scale = "none"
        elif re.fullmatch(
            r"applystandardscaler\(with_mean=true,with_std=true\)to(?:theentireunlabeledfeaturematrixbeforeclustering|allfeatures)",
            text,
        ):
            scale = "standard"
        if scale:
            a["scaling"] = [scale]
            actual["scaling"] = cfg["preprocessing"]["scaling"]
            b["scaling"] = [actual["scaling"]]
            a["preprocessing"] = []
    paired = dict(metric=actual["metric_definition"], normalized_unit="native")
    base = assess(a, b, paired, paired)
    missing = set(base["missing"])
    different = set(base["different"])
    for k in actual:
        if len(a[k]) != 1 or not b[k]:
            missing.add(k)
        elif a[k] != b[k]:
            different.add(k)
    for k in ("group_column", "time_column", "positive_label"):
        if sp.get(k) or cfg.get(k):
            missing.add(k)
    essential = {
        "dataset",
        "dataset_version",
        "samples",
        "algorithm",
        "task",
        "target_column",
        "features",
        "split",
        "protocol",
        "metric_definition",
        "preprocessing",
        "hyperparameters",
    }
    uncertain = bool(
        cfg["methodology_deviations"] or cfg["leakage"] or ds["source"]["provider"] == "derived"
    )
    if different & {
        "task",
        "target_column",
        "protocol",
        "split",
        "metric_definition",
        "dataset_version",
    }:
        grade = "incompatible_experimental_setup"
    elif (
        different & {"dataset", "algorithm", "samples", "features", "architecture"}
        or ds["source"]["provider"] == "derived"
    ):
        grade = "approximate_replication"
    elif (
        missing & essential
        or paper.get("missing_information")
        or paper.get("basis") != "reported"
        or not claim["evidence"]
    ):
        grade = "insufficient_information"
    elif different or missing or uncertain:
        grade = "matched_with_documented_deviations"
    else:
        grade = "closely_matched"
    return dict(
        grade=grade,
        missing=sorted(missing),
        different=sorted(different),
        reported=a,
        executed=actual,
        phase_two=base,
    )


def series_key(c):
    return packed(
        {
            k: c[k]
            for k in (
                "claim_id",
                "dataset_id",
                "dataset_version",
                "task_type",
                "features",
                "algorithm",
                "preprocessing",
                "hyperparameters",
                "published_results",
                "verification_tolerance",
                "dependencies",
                "resources",
                "positive_label",
                "methodology_deviations",
            )
        }
        | {"protocol": {k: v for k, v in c["split_configuration"].items() if k != "random_seed"}}
    )


def cohort(s, r, cfg):
    entries = []
    stmt = (
        select(Execution, Snapshot)
        .join(Decision, Execution.decision_id == Decision.id)
        .join(Snapshot, Snapshot.id == Decision.snapshot_id)
        .join(Plan, Plan.id == Execution.plan_id)
        .where(
            Plan.claim_id == cfg["claim_id"],
            Plan.workspace_id == cfg["workspace_id"],
            Execution.status == "completed",
            Execution.ended_at <= r.ended_at,
        )
        .order_by(Execution.ended_at)
    )
    key = series_key(cfg)
    for run, snap in s.execute(stmt):
        evidence = s.scalar(
            select(Artifact).where(Artifact.run_id == run.id, Artifact.name == "metrics.json")
        )
        if (
            snap.config.get("automation", {}).get("role", "baseline") in ("baseline", "repair")
            and series_key(snap.config) == key
            and evidence
            and run.exit_code == 0
            and evidence.sha256 == sha(evidence.content) == sha(packed(run.metrics))
            and snap.fingerprint
            == run.manifest.get("fingerprint")
            == sha(packed([snap.config, snap.validation]))
        ):
            entries.append(
                dict(
                    id=run.id,
                    seed=snap.config["split_configuration"]["random_seed"],
                    metrics=run.metrics,
                )
            )
    return entries


def aggregate(entries, k):
    values = [e["metrics"].get(k, {}).get("value") for e in entries]
    if not values or None in values:
        return None
    return dict(
        n=len(values),
        seeds=len({e["seed"] for e in entries}),
        mean=statistics.mean(values),
        std=statistics.stdev(values) if len(values) > 1 else None,
        min=min(values),
        max=max(values),
        confidence_interval=None,
    )


def verdict(grade, comparison, stats, supported):
    if (
        not supported
        or not comparison
        or not stats
        or grade not in ("closely_matched", "matched_with_documented_deviations")
    ):
        return "inconclusive"
    scale = 100 if comparison["unit"] == "percentage points" else 1
    low, high = stats["min"] * scale, stats["max"] * scale
    value, tolerance = comparison["published"], comparison["tolerance"]
    if high - low > 2 * tolerance + 1e-10:
        return "inconclusive"
    if (
        comparison["within"]
        and low >= value - tolerance - 1e-10
        and high <= value + tolerance + 1e-10
    ):
        return "reproduced" if grade == "closely_matched" else "partially_reproduced"
    if (
        grade == "closely_matched"
        and stats["seeds"] >= 3
        and (high < value - tolerance or low > value + tolerance)
    ):
        return "contradicted"
    return "inconclusive"


def verify(s, r, x):
    cfg = x.config
    require(
        cfg.get("automation", {}).get("role", "baseline") in ("baseline", "repair"),
        "Exploratory runs cannot verify claims",
        409,
    )
    require(
        r.status == "completed"
        and r.exit_code == 0
        and r.metrics
        and r.manifest.get("fingerprint") == x.fingerprint
        and x.fingerprint == sha(packed([cfg, x.validation])),
        "A completed validated execution is required",
        409,
    )
    require(
        all(source(s, z["id"], cfg["paper_id"]) == z for z in cfg["published_results"]),
        "The underlying claim changed. Run a new reviewed version",
        409,
    )
    measurement = s.scalar(
        select(Artifact).where(Artifact.run_id == r.id, Artifact.name == "metrics.json")
    )
    require(
        measurement
        and measurement.sha256 == sha(measurement.content) == sha(packed(r.metrics))
        and r.manifest.get("code_hash") == sha(x.code.encode()),
        "Result integrity check failed",
        409,
    )
    old = s.scalar(select(Verification).where(Verification.run_id == r.id))
    if old:
        return old
    v = s.get(Version, cfg["dataset"]["version_id"])
    require(
        sha(packed(v.profile)) == cfg["quality_hash"] and v.sha256 == cfg["dataset"]["sha256"],
        "Quality snapshot unavailable",
        409,
    )
    entries = cohort(s, r, cfg)
    comparisons = []
    issues = []
    for claim in cfg["published_results"]:
        paper = claim["reported"]
        name = metric(paper.get("metric"))
        matched = conditions(cfg, claim, r.manifest)
        stats = aggregate(entries, name)
        tolerance = cfg["verification_tolerance"].get(name)
        actual = r.metrics.get(name, {}).get("value")
        delta = difference(name, paper.get("reported_value"), paper.get("unit"), actual, tolerance)
        avg = difference(
            name,
            paper.get("reported_value"),
            paper.get("unit"),
            stats["mean"] if stats else None,
            tolerance,
        )
        support = bool(
            claim["review"] == "accepted"
            and claim["evidence"]
            and paper.get("basis") == "reported"
            and any(
                name.replace("_", " ") in metric(e["evidence_text"]).replace("_", " ")
                for e in claim["evidence"]
            )
        )
        status = verdict(matched["grade"], avg, stats, support)
        if status == "contradicted":
            # Changing a single reported seed is a methodology deviation.
            recorded = {str(v["value"]) for v in cfg["sources"]["facts"].get("random_seed", [])}
            if not {str(e["seed"]) for e in entries} <= recorded:
                status = "inconclusive"
        reasons = [f"Different {k}" for k in matched["different"]] + [
            f"Missing or ambiguous {k}" for k in matched["missing"]
        ]
        if not support:
            reasons.append("Metric needs an accepted, literal source citation")
        if not delta:
            reasons.append("Missing or incompatible metric, units or tolerance")
        if delta and not delta["within"]:
            reasons.append(
                "Outside the predefined absolute tolerance. One run cannot establish contradiction."
            )
        if stats and stats["n"] > 1:
            reasons.append("Check the observed range across the recorded runs.")
        comparisons.append(
            dict(
                claim_id=claim["id"],
                metric=name,
                original_value=paper.get("reported_value"),
                original_unit=paper.get("unit"),
                measured=actual,
                difference=delta,
                aggregate=stats,
                aggregate_difference=avg,
                status=status,
                comparability=matched,
                explanation=reasons
                or ["Conditions checked against cited evidence and predefined tolerances."],
            )
        )
        for k in matched["different"] + matched["missing"]:
            issues.append(
                dict(
                    setting=k,
                    claim_id=claim["id"],
                    observed_difference=delta,
                    basis="documented mismatch"
                    if k in matched["different"]
                    else "missing evidence",
                    evidence=dict(
                        reported=matched["reported"].get(k), actual=matched["executed"].get(k)
                    ),
                    recommendation="Review the cited methods and confirm "
                    + k.replace("_", " ")
                    + ". Its effect is hypothetical.",
                )
            )
    for deviation in cfg["methodology_deviations"]:
        issues.append(
            dict(
                setting="protocol review",
                basis="documented deviation",
                evidence=deviation,
                recommendation="Inspect the approved version and cited methods. The impact is unknown.",
            )
        )
    for warning in cfg["leakage"]:
        issues.append(
            dict(
                setting=warning["title"],
                basis="hypothesis",
                evidence=warning["evidence"],
                recommendation=warning["recommendation"],
            )
        )
    if v.profile["distribution"].get("imbalance_ratio", 0) > 2:
        issues.append(
            dict(
                setting="class imbalance",
                basis="hypothesis",
                evidence=v.profile["distribution"],
                recommendation="Check class prevalence and averaging.",
            )
        )
    states = {x["status"] for x in comparisons}
    overall = (
        next(iter(states))
        if len(states) == 1
        else "partially_reproduced"
        if states & {"reproduced", "partially_reproduced"}
        else "inconclusive"
    )
    report = dict(
        status=overall,
        paper=cfg["paper_title"],
        claims=cfg["published_results"],
        comparison=comparisons,
        discrepancies=issues,
        configuration=cfg,
        quality=v.profile,
        validation=x.validation,
        run_id=r.id,
        completed_at=iso(r.ended_at),
        metrics=r.metrics,
        manifest=r.manifest,
        runs=entries,
        limitations=cfg["limitations"]
        + [
            "No causal attribution. Repeated runs on shared data are dependent. No population confidence interval is inferred.",
            "A dataset name alone does not establish identity. Missing evidence and unreviewed claims limit conclusions.",
        ],
    )
    record = Verification(
        run_id=r.id,
        claim_id=cfg["claim_id"],
        claim_version=cfg["published_results"][0]["version"],
        status=overall,
        report=report,
    )
    s.add(record)
    return record
