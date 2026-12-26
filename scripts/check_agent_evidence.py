"""Check the exported synthetic approval, execution, study and paired-test records offline."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from statistics import mean


def check(condition, message):
    if not condition:
        raise ValueError(message)


def audit(directory):
    cycle = json.loads((directory / "cycle.json").read_text())
    events = json.loads((directory / "events.json").read_text())
    workflow = cycle["workflow_id"]
    check(cycle["status"] == "completed", "Incomplete demo")
    check(all(e["flow_id"] == workflow for e in events), "Unrelated event")
    ids = [e["id"] for e in events]
    check(ids == sorted(set(ids)), "Unordered or duplicate events")
    counts = Counter(e["kind"] for e in events)
    check(counts["checkpoint_saved"] == cycle["usage"]["steps"], "Checkpoint count")
    requests, completions = [
        Counter(e["tool"] for e in events if e["kind"] == kind)
        for kind in ("tool_requested", "tool_completed")
    ]
    check(
        requests == completions and requests.total() == cycle["usage"]["tool_calls"], "Tool ledger"
    )

    approved = {}
    for gate in cycle["approvals"]:
        frozen = [gate[k] for k in ("id", "flow_id", "kind", "agent", "payload")]
        encoded = json.dumps(
            frozen, sort_keys=True, allow_nan=False, separators=(",", ":")
        ).encode()
        vote = gate["decision"]
        check(gate["flow_id"] == workflow and vote["gate_id"] == gate["id"], "Review scope")
        check(vote["action"] == "approve", "Unapproved operation")
        check(sha256(encoded).hexdigest() == gate["digest"] == vote["digest"], "Changed review")
        for op in gate["payload"]["operations"]:
            check(op["plan_id"] not in approved and op["validation"]["valid"], "Invalid plan")
            approved[op["plan_id"]] = op

    ledger = cycle["execution_ledger"]
    runs = {x["run"]["id"]: x for x in ledger}
    check(
        len(runs) == len(ledger) == len(approved) == counts["experiment_started"] == 11, "Run count"
    )
    check({x["run"]["plan_id"] for x in ledger} == set(approved), "Plan coverage")
    for item in ledger:
        run = item["run"]
        op = approved[run["plan_id"]]
        check(run["automation"]["workflow_id"] == workflow, "Run scope")
        check(
            item["operation"] == op["operation"] and item["role"] == op["role"], "Operation scope"
        )
    check(
        [x["role"] for x in ledger if x["run"]["status"] != "completed"] == ["baseline"],
        "Failure set",
    )
    check(cycle["verification"]["status"] == "inconclusive", "Unexpected scientific verdict")

    def accuracy(run_id):
        return runs[run_id]["run"]["metrics"]["accuracy"]["value"]

    study = cycle["optimization"][0]
    results = study["results"]
    trials = study["trials"]
    check(len(trials) == 4 and all(t["status"] == "completed" for t in trials), "Trial set")
    for trial in trials:
        check(accuracy(trial["run_id"]) == trial["value"], "Trial measurement")
        check(
            trial["cost"]["cpu_seconds"] == runs[trial["run_id"]]["resources"]["cpu_seconds"],
            "Trial cost",
        )
    (control,) = [t for t in trials if t["number"] == -1]
    best = min(
        (t for t in trials if t["number"] >= 0),
        key=lambda t: (-t["value"], t["cost"]["cpu_seconds"]),
    )
    gain = best["value"] - control["value"]
    check(best["id"] == results["best_trial_id"] and gain == results["difference"], "Selection")
    check(
        isclose(sum(t["cost"]["cpu_seconds"] for t in trials), results["total_cpu_seconds"]),
        "CPU total",
    )
    final_id = results["final_run"]
    final_plan = approved[runs[final_id]["run"]["plan_id"]]
    check(
        final_plan["hyperparameters"] == best["params"]["configuration"]["hyperparameters"],
        "Final parameters",
    )
    check(accuracy(final_id) == results["final_metrics"]["accuracy"]["value"], "Final accuracy")

    hyp = cycle["hypotheses"][0]
    refs = hyp["proposal"]["source_references"]
    check(refs and all(r in cycle["evidence"]["evidence"] for r in refs), "Hypothesis sources")
    check(
        study["baseline_id"] in hyp["proposal"]["supporting_experiment_ids"], "Baseline reference"
    )
    paired = hyp["evaluation"]
    values = [accuracy(uid) for uid in paired["run_ids"]]
    pairs = [values[i : i + 2] for i in range(0, len(values), 2)]
    check(pairs == paired["paired_values"], "Pair measurements")
    paired_gain = mean(b - a for a, b in pairs)
    check(paired_gain == paired["mean_gain"], "Pair aggregation")
    return {
        "workflow_id": workflow,
        "scope": "Internal consistency of the synthetic export only. Source truth and independent validity were not assessed.",
        "events": len(events),
        "matched_tool_calls": requests.total(),
        "verified_review_digests": len(cycle["approvals"]),
        "distinct_runs": len(runs),
        "recorded_successful_run_cpu_seconds": sum(
            (x["resources"] or {}).get("cpu_seconds", 0) for x in ledger
        ),
        "validation_gain": gain,
        "final_exploratory_accuracy": accuracy(final_id),
        "matched_hypothesis_references": len(refs),
        "referenced_papers": len({e["paper_id"] for e in refs}),
        "paired_gain": paired_gain,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=Path("docs/phase-4"))
    print(json.dumps(audit(parser.parse_args().directory), indent=2))
