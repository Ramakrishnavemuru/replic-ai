"""Publish only numerical summaries and protocol notes from recorded evaluations."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / "docs" / name).read_text())


def record(name, n, source, config, **values):
    return dict(name=name, n=n, source=source, config=config, values=values)


def collect():
    agents, optimization, hypotheses, public = [], [], [], []
    for path in sorted((ROOT / "docs/phase-5/agents").glob("*.json")):
        src = str(path.relative_to(ROOT / "docs"))
        a = read(src)
        agents.append(
            record(
                a["mode"],
                len(a["success_by_case"]),
                src,
                a["scope"],
                completion_rate=a["task_completion_rate"],
                execution_success_per_attempt=a["execution_success_per_attempt"],
                repair_success_per_fault=a["repair_success_per_fault"],
                repair_attempts_per_fault=a["repair_attempts_per_fault"],
                tool_completion_rate=a["tool_completion_rate"],
                elapsed_seconds=a["elapsed_seconds"],
            )
        )
    for sampler in ["grid", "random", "tpe"]:
        src = f"phase-5/{sampler}/cycle.json"
        data = read(src)
        for x in data["optimization"]:
            s, r = x["spec"], x["results"]
            optimization.append(
                record(
                    s["sampler"],
                    s["trials"],
                    src,
                    f"{s['direction']} {s['metric']} · seed {s['seed']} · {s['seconds']} s budget. {r['limitation']}",
                    control_validation=r["baseline_validation"],
                    best_validation=r["best_validation"],
                    final_benchmark=r["final_metrics"][s["metric"]]["value"],
                    cpu_seconds=r["total_cpu_seconds"],
                )
            )
        for h in data["hypotheses"]:
            e = h["evaluation"]
            hypotheses.append(
                record(
                    sampler,
                    len(e["paired_values"]),
                    src,
                    f"{h['proposal']['research_question']} · {e['status']}",
                    mean_paired_gain=e["mean_gain"],
                )
            )
    src = "phase-3/results.json"
    for x in read(src)["results"]:
        s = x["settings"]
        public.append(
            record(
                f"{x['dataset']} · k = {x['k']}",
                1,
                src,
                f"{x['verification']} · {s['algorithm']} · scaling {s['preprocessing']['scaling']} · seed {s['split_configuration']['random_seed']} · tolerance {s['verification_tolerance']['silhouette']}. {' '.join(s['methodology_deviations'])}",
                observed_silhouette=x["observed"],
                reported_silhouette=x["reported_silhouette"],
                absolute_difference=x["comparison"]["absolute"],
                seconds=x["seconds"],
            )
        )
    src = "phase-5/policy.json"
    p = read(src)
    policy = [
        record(
            "comparability enabled",
            len(p["cases"]),
            src,
            p["review"],
            matching_labels=p["agreement"],
        ),
        record(
            "without comparability",
            len(p["cases"]),
            src,
            p["review"],
            matching_labels=p["without_comparability"],
        ),
    ]
    return {
        "Agents & repair": agents,
        "Reproduction": public,
        "Optimization": optimization,
        "Hypotheses": hypotheses,
        "Policy tests": policy,
    }


if __name__ == "__main__":
    output = ROOT / "frontend/src/lab/benchmarks.json"
    output.write_text(json.dumps(collect(), indent=2, ensure_ascii=False, allow_nan=False) + "\n")
