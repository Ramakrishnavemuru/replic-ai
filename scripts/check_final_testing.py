"""Read-only reconciliation of the frozen synthetic QA records. Never import a worker."""

import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "docs" / "final-testing"
ART = ROOT / "benchmark-artifacts"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)


def records(name):
    return read(ROOT / "records" / (name + ".json"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(condition, detail):
    if not condition:
        raise ValueError(f"Evidence mismatch in {detail}")


def decisions():
    batch = ART / "review" / "batch.json"
    check(
        digest(batch) == "5ae4f93639ff5fc7e1f9d2dc83f8d1c4e261bad89224d0a31aaef1bf765e0ed2", batch
    )
    plans = {}
    for item in read(batch):
        key = item["key"]
        source = batch.parent / (key + ".py.txt")
        check(digest(source) == item["code_sha256"], key)
        plans[item["fingerprint"]] = (batch.parent / (key + ".json"), source)
    check(len(plans) == 8, "batch")
    for group, count in [("study", 5), ("repair", 1), ("study-next", 1), ("repair-next", 1)]:
        folder = ART / group
        gate = read(folder / "gate.json")
        ops = gate["payload"]["operations"]
        check(len(ops) == count, group)
        for idx, op in enumerate(ops):
            plan = folder / ("plan.json" if group == "repair" else f"{idx}.json")
            source = folder / ("source.py.txt" if group == "repair" else f"{idx}.py.txt")
            plans[op["fingerprint"]] = plan, source
    check(len(plans) == 16, "unique frozen operations")
    return plans


def audit_runs():
    plans = decisions()
    saved = {x["id"]: x["status"] for x in records("persisted")["runs"]}
    run_ids = set()
    votes = set()
    files = 0
    for path in sorted(ART.rglob("run.json")):
        run = read(path)
        folder = path.parent
        manifest = read(folder / "execution_manifest.json")
        key = manifest["fingerprint"]
        plan_path, source = plans.pop(key)
        plan = read(plan_path)
        config = read(folder / "experiment_config.json")
        check(plan["fingerprint"] == key and plan["config"] == config, path)
        check(plan["validation"]["valid"] and plan["id"] == run["plan_id"], path)
        check(digest(source) == manifest["code_hash"] == plan["validation"]["code_hash"], source)
        check(digest(folder / "experiment.py.txt") == digest(source), source)
        check(saved[run["id"]] == run["status"] == manifest["status"], path)
        check(manifest["approval_id"] and (folder / "execution.log").stat().st_size, path)
        limits = manifest["limits"]
        for k, v in dict(
            cpus=1,
            network="none",
            memory_mb=768,
            pids=64,
            timeout=90,
            uid=65534,
            output_bytes=8388608,
        ).items():
            check(limits[k] == v, f"{path} {k}")
        for file in run["artifacts"]:
            name = file["name"]
            item = folder / ("experiment.py.txt" if name == "experiment.py" else name)
            check(item.stat().st_size == file["size"] and digest(item) == file["sha256"], item)
            files += 1
        votes.add(manifest["approval_id"])
        run_ids.add(run["id"])
    check(not plans and run_ids == set(saved) and len(votes) == len(saved) == 16, "run ledger")
    check(Counter(saved.values()) == {"completed": 15, "failed": 1}, "run totals")
    print(f"16 approvals, 16 frozen jobs, {files} worker artifact hashes, one expected failure")


def audit_measurements():
    sources = records("datasets-source")
    errors = []
    for row in records("results"):
        name = row["case"]
        paper, dataset, k = name.split("-")
        folder = ART / "runs" / name
        config = read(folder / "experiment_config.json")
        score = read(folder / "metrics.json")["silhouette"]
        (claim,) = config["published_results"]
        check(score["status"] == "measured" and score["split"] == "full", name)
        check(
            config["algorithm"] == "kmeans" and config["split_configuration"]["random_seed"] == 42,
            name,
        )
        check(
            config["hyperparameters"]
            == dict(
                n_clusters=int(k),
                init="k-means++",
                n_init=10,
                max_iter=300,
                tol=Decimal("0.0001"),
                algorithm="lloyd",
            ),
            name,
        )
        check(config["preprocessing"]["scaling"] == {"A": "none", "B": "standard"}[paper], name)
        check(
            config["features"] == sources[dataset]["features"] and not config["target_column"], name
        )
        check(config["dataset"]["sha256"] == sources[dataset]["sha256"], name)
        check(
            read(folder / "fit_diagnostics.json")[0]["train_count"] == sources[dataset]["rows"],
            name,
        )
        check(claim["evidence"][0]["page_number"] == 2, name)
        check(claim["reported"]["reported_value"] == row["reference"], name)
        check(
            config["verification_tolerance"]["silhouette"] == row["tolerance"] == Decimal(".02"),
            name,
        )
        check(row["observed"] == score["value"], name)
        error = abs(score["value"] - row["reference"])
        check(error == Decimal(row["absolute_difference"]) <= row["tolerance"], name)
        errors.append(error)
        report = read(folder / "verification.json")
        check(report["status"] == "inconclusive" and report["run_id"] == row["run_id"], name)
        exported = read(ROOT / "exports" / f"verify-{name}.json")
        check(exported["comparison"][0]["measured"] == score["value"], name)
    check(len(errors) == 8, "result count")
    print(f"8 fixture matches, maximum absolute difference {max(errors)}, 8 inconclusive verdicts")


FOLLOW = ROOT / "follow-up"
GATES = {
    "objective": "7a0338a7d42e91abc2bcb3d2285d18bfc46475191dd46b9cad2b03ffdd1fa1da",
    "cancellation": "dda01fddfb4372b07c5431d09e7a22dde6960640113d7ba4be02ec50be087b39",
    "interrupt": "9e113698fa87f1150b77b4afc8e8635bb22914163562fa2f9406f5e217db78b7",
}


def paired_rankings():
    """Compare cluster counts in each feature space using only archived metrics."""
    rows = []
    totals = {}
    for dataset in ("Iris", "Wine"):
        counts = Counter(reversals=0, ties=0, pairs=0)
        for seed in (43, 44):
            row = {"dataset": dataset, "seed": seed}
            differences = []
            for arm in ("A", "B"):
                scores = []
                for k in (2, 3):
                    key = f"{arm}-{dataset}-{k}-s{seed}"
                    folder = FOLLOW / "ranking" / "runs" / key
                    cfg = read(folder / "experiment_config.json")
                    metric = read(folder / "metrics.json")["silhouette"]
                    source = records("datasets-source")[dataset]
                    check(metric["status"] == "measured" and metric["split"] == "full", key)
                    check(cfg["dataset"]["sha256"] == source["sha256"], key)
                    check(cfg["features"] == source["features"] and not cfg["target_column"], key)
                    check(cfg["split_configuration"]["random_seed"] == seed, key)
                    check(cfg["hyperparameters"]["n_clusters"] == k, key)
                    check(
                        cfg["preprocessing"]["scaling"] == ("none" if arm == "A" else "standard"),
                        key,
                    )
                    check(cfg["verification_tolerance"]["silhouette"] == Decimal(".02"), key)
                    scores.append(metric["value"])
                    row[f"{arm}_k{k}"] = str(metric["value"])
                differences.append(scores[0] - scores[1])
            row["tie"] = 0 in differences
            row["reversal"] = differences[0] * differences[1] < 0
            counts.update(pairs=1, reversals=int(row["reversal"]), ties=int(row["tie"]))
            rows.append(row)
        totals[dataset] = dict(counts)
    return {
        "scope": "Exploratory within-space rankings on reused data. No independent confirmation.",
        "pairs": rows,
        "totals": totals,
        "criterion_met": any(2 * x["reversals"] > x["pairs"] for x in totals.values()),
    }


def audit_packets(jobs):
    for group, expected in GATES.items():
        folder = FOLLOW / group
        gate = read(folder / "gate.json")
        approval = read(folder / "decision.json")
        decision = approval["decision"]
        check(gate["digest"] == expected == decision["digest"], group)
        check(decision["action"] == "approve" and decision["gate_id"] == gate["id"], group)
        check(gate["payload"] == approval["payload"], group)
        batch = read(folder / "batch.json")
        ops = gate["payload"]["operations"]
        check(
            [(op["plan_id"], op["fingerprint"]) for op in ops]
            == [(item["id"], item["fingerprint"]) for item in batch],
            group,
        )
    ranking = FOLLOW / "ranking"
    check(
        digest(ranking / "batch.json")
        == "e8c2e2787af3ddc1a4db8f20dee062698c2ca176a40d4f019f6012768b2322be",
        ranking,
    )
    submitted = read(ranking / "submitted.json")
    by_path = {job["path"]: job for job in jobs}
    for group in (*GATES, "ranking"):
        folder = FOLLOW / group
        batch = read(folder / "batch.json")
        check(len(batch) == sum(job["group"] == group for job in jobs), group)
        for item in batch:
            key = item["key"]
            path = f"{group}/runs/{key}"
            job = by_path[path]
            plan = read(folder / f"{key}.json")
            run = read(FOLLOW / path / "run.json")
            check(
                run["status"] == job["status"]
                and run["id"] == job["id"]
                and run["plan_id"] == job["plan_id"]
                and run["metrics"] == job["metrics"],
                path,
            )
            manifest = read(FOLLOW / path / "execution_manifest.json")
            check(plan["id"] == item["id"] == job["plan_id"], path)
            check(plan["fingerprint"] == item["fingerprint"] == job["fingerprint"], path)
            check(
                plan["validation"]["valid"]
                and plan["validation"]["code_hash"]
                == item["code_hash"]
                == manifest["code_hash"]
                == digest(folder / f"{key}.py.txt"),
                path,
            )
            check(plan["config"]["resources"] == item["limits"] == manifest["limits"], path)
            check(item["dataset_hash"] == manifest["dataset_sha256"], path)
            if job["status"] == "completed":
                check(plan["config"] == read(FOLLOW / path / "experiment_config.json"), path)
            if group == "ranking":
                check(
                    dict(name=key, run_id=job["id"], fingerprint=job["fingerprint"]) in submitted,
                    key,
                )
    check(paired_rankings() == read(ranking / "analysis.json"), "paired rank comparisons")


def audit_followup():
    check(
        digest(FOLLOW / "review.json")
        == "a7c11fe15176c6ceb0661d2afa72b0f074123fd0fe13fba2587714080ac55b67",
        "fixture review",
    )
    ledger = FOLLOW / "execution-ledger.json"
    check(
        digest(ledger) == "3d29524ed73b478cd6db7a217a49f2914c265dd035559780fae112bc7437cbae", ledger
    )
    jobs = read(ledger)
    env = read(FOLLOW / "environment.json")
    check(env["rootless"] and env["seccomp"], "worker environment")
    for field in ("id", "vote_id", "path"):
        check(len({job[field] for job in jobs}) == len(jobs) == 65, field)
    check(
        Counter(j["group"] for j in jobs)
        == dict(
            matrix=21,
            legacy=1,
            agents=15,
            browser=7,
            objective=1,
            cancellation=2,
            interrupt=2,
            ranking=16,
        ),
        "job scopes",
    )
    check(
        Counter(j["status"] for j in jobs) == dict(completed=62, failed=2, cancelled=1), "follow-up"
    )
    files = 0
    for job in jobs:
        folder = FOLLOW / job["path"]
        for item in job["files"]:
            path = folder / item["file"]
            check(path.stat().st_size == item["size"] and digest(path) == item["sha256"], path)
            files += 1
        check((folder / "execution.log").stat().st_size, folder)
        if job["status"] == "completed":
            check(read(folder / "metrics.json") == job["metrics"], folder)
        else:
            check(not job["metrics"] and not (folder / "metrics.json").exists(), folder)
            if job["status"] == "failed":
                check(job["algorithm"] == "knn" and job["group"] in ("agents", "browser"), folder)
        if job["group"] == "legacy":
            check(job["code_hash"] == digest(folder / "experiment.py.txt"), folder)
            continue
        manifest = read(folder / "execution_manifest.json")
        check(
            manifest["approval_id"] == job["vote_id"] and manifest["status"] == job["status"],
            folder,
        )
        check(
            manifest["fingerprint"] == job["fingerprint"] and manifest["image_id"] == env["image"],
            folder,
        )
        limits = dict(
            cpus=1,
            network="none",
            memory_mb=768,
            pids=64,
            timeout=90,
            uid=65534,
            output_bytes=8388608,
            extended=True,
            image_id=env["image"],
        )
        check(manifest["limits"] == limits, folder)
        if job["status"] != "cancelled":
            check(digest(folder / "experiment.py.txt") == manifest["code_hash"], folder)
    check(files == 669, "follow-up artifact count")
    audit_packets(jobs)
    objective = read(FOLLOW / "objective/outcome.json")
    check(
        objective["workflow"]["status"] == "needs_review"
        and "Critical leakage" in objective["events"]["items"][-1]["summary"],
        "Iris split",
    )
    check(
        read(FOLLOW / "cancellation/outcome.json")["request"]["status"] == 422,
        "initial client error",
    )
    response = read(FOLLOW / "interrupt/cancel-response.json")
    study = read(FOLLOW / "interrupt/outcome.json")["study"]
    check(
        response["http"] == 200 and response["prior"] == "running" and response["body"] is None,
        "cancel",
    )
    check(
        study["status"] == "cancelled"
        and [job["id"] for job in jobs if job["status"] == "cancelled"] == [response["run_id"]],
        "trial",
    )
    control, trial = study["trials"]
    control_job = next(j for j in jobs if j["id"] == control["run_id"])
    check(
        control_job["group"] == "interrupt"
        and control["status"] == "completed"
        and control["value"] == control_job["metrics"]["silhouette"]["value"],
        "retained control",
    )
    check(
        trial["run_id"] == response["run_id"]
        and trial["status"] == "cancelled"
        and trial["value"] is None,
        "cancelled trial without a score",
    )
    print(f"65 follow-up jobs, {files} artifact hashes, two expected failures, one cancellation")
    print("16 ranking measurements reconciled against four paired comparisons")


def audit_coverage():
    initial = {r["test"]: r["status"] for r in records("automated")["unique"]}
    final = read(FOLLOW / "automated.json")
    skipped = {test for test, status in initial.items() if status == "skipped"}
    observed = initial.copy()
    for suite in final["suites"]:
        for case in suite["cases"]:
            observed[case["test"]] = case["status"]
    check(
        {
            case["test"]
            for suite in final["suites"]
            if suite["name"] in ("worker", "cycle", "ai")
            for case in suite["cases"]
            if case["status"] == "passed"
        }
        == skipped,
        "opt-in reruns",
    )
    check(len(skipped) == 28 and len(initial) == 196, "original automated results")
    check(
        len(final["unique"]) == 196
        and observed == {r["test"]: r["status"] for r in final["unique"]},
        "consolidated results",
    )
    check(Counter(observed.values()) == final["logical"] == {"passed": 196}, "automated totals")
    scans = read(FOLLOW / "access-final.json")
    check(
        len(scans) == 129
        and all(not (s["violations"] or s["overflow"] or s["errors"]) for s in scans),
        "axe",
    )
    routes = {s["name"] for s in scans} - {"Sign in"}
    expected = {
        (name, mode, width)
        for name in routes
        for mode in ("light", "dark")
        for width in (1280, 390)
    }
    expected.add(("Sign in", "light", 1280))
    check(
        len(routes) == 32
        and {(s["name"], s["mode"].split()[0], s["width"]) for s in scans} == expected,
        "theme and viewport coverage",
    )
    check(
        Counter(rule for s in scans for rule in s["incomplete"]) == {"color-contrast": 125},
        "unresolved accessibility rules",
    )
    keyboard = read(FOLLOW / "keyboard.json")
    check(len(keyboard) == 6 and all(row["passed"] for row in keyboard), "keyboard")
    tools = {
        name
        for names in records("mcp-summary")["completed"].values()
        for name, count in names.items()
        if count
    }
    tools.update(
        e["tool"] for e in read(FOLLOW / "agent-events.json") if e["kind"] == "tool_completed"
    )
    available = {tool for agent in records("agents")["items"] for tool in agent["tools"]}
    check(
        len(tools) == 34 and tools == available - {"cancel_authorized_experiment"}, "tool coverage"
    )
    print(
        "28 prior skips passed, 196 distinct automated passes, 129 scans and 6 interaction checks"
    )


def main():
    audit_runs()
    audit_measurements()
    audit_followup()
    audit_coverage()
    exports = records("export-validation")
    for row in exports:
        path = ROOT / "exports" / row["file"]
        check(row["status"] == 200 and digest(path) == row["sha256"], path)
        check(not row.get("outside") and not row.get("empty"), path)
    check(len({x["file"] for x in exports}) == 108, "exports")
    cases = records("cases")
    check(len({c["id"] for c in cases}) == len(cases) == 52, "scenario inventory")
    check(
        Counter(c["status"] for c in cases) == {"pass": 50, "skipped": 1, "blocked": 1},
        "scenario totals",
    )
    check(
        {case["id"]: case["status"] for case in cases if case["status"] != "pass"}
        == {"22c": "skipped", "23b": "blocked"},
        "open scenarios",
    )
    for case in cases:
        check((ROOT / case["evidence"]).is_file(), case["id"])
    print(f"108 exports, {len(cases)} case evidence links")


if __name__ == "__main__":
    main()
