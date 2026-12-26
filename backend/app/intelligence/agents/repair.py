"""Repair only when an independently checkable precondition failed."""

import difflib
import json
import subprocess
import sys
from pathlib import Path
from pydantic import Field
from ..protocol import Input, frame, require
from ..datasets import get
from ..lab_models import Version, Split
from .. import planning
from . import approval
from .records import Repair
from .core import charge, owned_run, put, event, block


class Diagnosis(Input):
    category: str
    confirmed: list[str]
    possible: list[str]
    exit_code: int | None
    runtime_error: str | None
    logs: str = Field(max_length=4000)
    fingerprint: str
    validation: dict
    proposal: dict | None


def diagnose(s, r, x):
    msg = (r.logs + " " + str(r.error)).lower()
    category = next(
        (
            label
            for token, label in [
                ("timeout", "timeout"),
                ("time limit", "timeout"),
                ("syntaxerror", "syntax"),
                ("memoryerror", "memory"),
                ("modulenotfound", "dependency"),
                ("importerror", "dependency"),
                ("neighbors_exceed_training", "invalid_parameter"),
                ("component_count", "array_dimensions"),
                ("array_dimensions", "array_dimensions"),
                ("incompatible_type", "data_type"),
                ("typeerror", "data_type"),
                ("keyerror", "schema"),
                ("template", "integrity"),
                ("approval", "integrity"),
                ("evaluation", "metric"),
                ("inconsistent", "metric"),
                ("configuration", "configuration"),
                ("valueerror", "configuration"),
            ]
            if token in msg
        ),
        "infrastructure_or_unknown",
    )
    possible = ["Inspect worker diagnostics and source evidence before changing the protocol."]
    confirmed = [r.status]
    proposal = None
    c = x.config
    if r.exit_code == 137:
        possible.append("Process killed. Memory pressure is possible but not established.")
    if (
        category == "invalid_parameter"
        and c["algorithm"] == "knn"
        and c["preprocessing"]["balance"] == "under"
    ):
        v = get(s, Version, c["dataset"]["version_id"])
        y = frame(v)[c["target_column"]]
        limits = []
        for fold in get(s, Split, x.split_id).indices:
            counts = y.iloc[fold["train"]].value_counts()
            limits.append(int(counts.min()) * len(counts))
        k = c["hyperparameters"]["n_neighbors"]
        if min(limits) < k:
            confirmed.append(
                f"After registered undersampling only {min(limits)} training rows remain for {k} neighbors."
            )
            proposal = {"n_neighbors": min(5, min(limits))}
            possible = ["A smaller neighborhood changes methodology. Review as a new experiment."]
    return Diagnosis(
        category=category,
        confirmed=confirmed,
        possible=possible,
        exit_code=r.exit_code,
        runtime_error=r.error,
        logs=r.logs,
        fingerprint=x.fingerprint,
        validation=x.validation,
        proposal=proposal,
    ).model_dump()


def review(old, new):
    keys = "algorithm features target_column evaluation_metrics verification_tolerance split_hash dataset_version resources dependencies preprocessing hyperparameters".split()
    contract = [{k: x.config[k] for k in keys} for x in (old, new)]

    def lines(x):
        return (
            x.code + "\n" + json.dumps({k: x.config[k] for k in keys}, sort_keys=True, indent=2)
        ).splitlines()

    check = planning.check(new.code, new.config)
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as directory:
        tests = Path(directory) / "test_contract.py"
        tests.write_bytes(Path(__file__).with_name("contract_checks.py").read_bytes())
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-m",
                "pytest",
                "-q",
                "-c",
                "/dev/null",
                "--noconftest",
                "-p",
                "no:cacheprovider",
                str(tests),
            ],
            env={"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "REVIEW_CONTRACT": json.dumps(contract)},
            capture_output=True,
            timeout=18,
        )
    return dict(
        valid=check["valid"] and not result.returncode,
        validation=check,
        pytest=dict(
            exit_code=result.returncode,
            passed=result.returncode == 0,
            scope="Two JSON contract tests only",
        ),
        diff="\n".join(
            difflib.unified_diff(
                lines(old), lines(new), fromfile="original", tofile="proposed", lineterm=""
            )
        ),
        original_id=old.id,
        proposed_id=new.id,
        classification="new_experiment_configuration",
    )


def propose(app, s, w):
    r, x = owned_run(s, w.workspace_id, w.state["baseline_id"])
    require(r.status in ("failed", "timed_out"), "No failure to analyze")
    d = diagnose(s, r, x)
    charge(w, repairs=1)
    rep = Repair(
        flow_id=w.id,
        failed_id=r.id,
        attempt=w.used["repairs"],
        diagnosis=d,
        review={},
        outcome="needs_review",
    )
    s.add(rep)
    if not d["proposal"]:
        block(w, "No safe correction established. Review the failure and infrastructure.")
    else:
        b = approval.settings(x.config)
        b.hyperparameters.update(d["proposal"])
        b.methodology_deviations.append(
            "KNN neighborhood changed after failed training. New experimental configuration."
        )
        new = approval.freeze(app, s, w, "repair", f"repair {rep.attempt}", b, x.config)
        rep.review = review(x, new)
        if rep.review["valid"]:
            _, jobs = approval.request(
                s,
                w,
                "modified_code",
                "coding",
                [new],
                d["possible"][0],
                dict(diagnosis=d, review=rep.review),
            )
            rep.job_id = jobs[0].id
            rep.outcome = "awaiting_approval"
            put(w, snapshot_id=new.id)
            event(
                s,
                w,
                "repair_proposed",
                "Minimal configuration correction validated",
                "coding",
                artifacts=[r.id, new.id],
            )
        else:
            block(w, "Repair contract failed")
    s.flush()
    return dict(id=rep.id, diagnosis=d, review=rep.review)
