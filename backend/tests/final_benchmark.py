"""Replay synthetic policy inputs and audit recorded fixture runs. Never starts a worker."""

import json
from statistics import mean
from pathlib import Path
from types import SimpleNamespace

from backend.app.intelligence import verification as v
from backend.app.intelligence.agents import bridge, repair
from scripts.check_agent_evidence import audit

DATA = Path(__file__).resolve().parents[2] / "docs/phase-5"


def grade(case):
    cfg = dict(
        sources=dict(facts={}),
        dataset=dict(
            name="Example", source=dict(provider="upload", version="v1"), rows=10, target_column="y"
        ),
        task_type="classification",
        algorithm="decision_tree",
        features=["x"],
        split_configuration=dict(strategy="random", random_seed=42, test_size=0.2),
        preprocessing={},
        hyperparameters={},
        methodology_deviations=[],
        leakage=[],
    )
    claim = dict(
        reported=dict(
            dataset="Example", algorithm="decision_tree", metric="accuracy", basis="reported"
        ),
        evidence=[dict(evidence_text="Example decision_tree accuracy 94%")],
    )
    manifest = dict(environment=dict(machine="arm", versions={"numpy": "2"}))
    recorded = v.conditions(cfg, claim, manifest)["executed"]
    facts = {k: [dict(value=str(value))] for k, value in recorded.items()}
    cfg["sources"]["facts"] = facts
    if case == 2:
        facts["random_seed"] = [dict(value="27")]
    if case == 3:
        cfg["dataset"]["name"] = "Other"
    if case == 4:
        facts["metric_definition"] = [dict(value="precision")]
    if case == 5:
        del facts["preprocessing"]
    return v.conditions(cfg, claim, manifest)


def cases():
    rows = [
        line.split("|")[1:4]
        for line in (DATA / "expected.md").read_text().splitlines()
        if line.startswith("|")
    ][2:]
    assert len(rows) == 13
    for i, (name, inputs, label) in enumerate(rows):
        values = (
            []
            if "No measurement" in inputs
            else [int(x.strip().rstrip("%")) for x in inputs.split(",")]
        )
        expected = label.strip().lower().split(",")[0].split(" under")[0].replace(" ", "_")
        check = grade(i) if values else None
        status = check["grade"] if check else None
        stats = v.aggregate(
            [
                dict(seed=j, metrics=dict(accuracy=dict(value=x / 100)))
                for j, x in enumerate(values)
            ],
            "accuracy",
        )
        diff = v.difference("accuracy", 94, "percent", stats["mean"], 0.02) if stats else None
        supported = i != 9
        actual = v.verdict(status, diff, stats, supported)
        ablation = v.verdict("closely_matched", diff, stats, supported)
        if diff:
            assert abs(diff["signed"] - (mean(values) - 94)) < 1e-9
            assert diff["within"] == (abs(mean(values) - 94) <= 2)
            assert status == {
                2: "matched_with_documented_deviations",
                3: "approximate_replication",
                4: "incompatible_experimental_setup",
                5: "insufficient_information",
            }.get(i, "closely_matched")
        yield dict(
            case=name.strip(),
            input_percent=values,
            method=status,
            missing=check and check["missing"],
            different=check and check["different"],
            supported=supported,
            comparison=diff,
            expected=expected,
            actual=actual,
            assume_match=ablation,
        )


def diagnoses():
    # Inject messages only. Unknown is a safe abstention, never an exact diagnosis.
    for log, tag in [
        ("neighbors_exceed_training", "invalid_parameter"),
        ("array_dimensions", "array_dimensions"),
        ("KeyError: column", "schema"),
        ("evaluation failed", "metric"),
        ("SyntaxError", "syntax"),
        ("ImportError", "dependency"),
        ("incompatible_type in preprocessing", "data_type"),
        ("missing dataset", "dataset"),
        ("unsupported algorithm", "algorithm"),
        ("MemoryError", "memory"),
        ("disallowed dependency", "dependency_policy"),
        ("security policy violation", "policy"),
    ]:
        run = SimpleNamespace(exit_code=1, logs=log, error="", status="failed")
        snapshot = SimpleNamespace(
            config={"algorithm": "decision_tree"}, fingerprint="a" * 64, validation={}
        )
        d = repair.diagnose(None, run, snapshot)
        assert not d["proposal"]
        yield dict(message=log, expected=tag, actual=d["category"])


def routes(folder):
    audit(folder)
    events = json.loads((folder / "events.json").read_text())
    cycle = json.loads((folder / "cycle.json").read_text())
    valid_routes = []
    valid_tools = []
    for e in events:
        if e["kind"] == "agent_started":
            agent, allowed = bridge.STAGES[e["summary"]]
            valid_routes.append(e["agent"] == agent)
        if e["kind"] == "tool_requested":
            valid_tools.append(e["agent"] == agent and e["tool"] in allowed.split())
    proposal = cycle["hypotheses"][0]["proposal"]
    refs = proposal["source_references"]
    run = cycle["execution_ledger"][1]["run"]
    return dict(
        routes=len(valid_routes),
        matched_routes=sum(valid_routes),
        tools=len(valid_tools),
        permitted=sum(valid_tools),
        repair_ms=[
            e["duration_ms"]
            for e in events
            if e["kind"] == "agent_completed" and e["summary"].startswith("repair")
        ],
        retry_seconds=run["duration"],
        exit_code=run["exit_code"],
        references=len(refs),
        exact_trace_matches=sum(r in cycle["evidence"]["evidence"] for r in refs),
        controls=proposal["control_variables"],
    )


def main():
    results = list(cases())
    logs = list(diagnoses())
    output = dict(
        review="Unreviewed policy cases only",
        cases=results,
        agreement=sum(r["expected"] == r["actual"] for r in results),
        without_comparability=sum(r["expected"] == r["assume_match"] for r in results),
        diagnoses=logs,
        exact_categories=sum(r["actual"] == r["expected"] for r in logs),
        ledgers={name: routes(DATA / name) for name in ("grid", "random", "tpe", "regression")},
    )
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
