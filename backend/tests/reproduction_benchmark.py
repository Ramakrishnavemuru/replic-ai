"""Curated external table references, never paper uploads. Separate preparation and manual release."""

import argparse
import json
import os
from pathlib import Path

CASES = [
    ("iris", 3, 0.55, "https://aircconline.com/ijci/V5N2/5216ijci06.pdf#page=8", "Table 2"),
    ("wine", 3, 0.57, "https://aircconline.com/ijci/V5N2/5216ijci06.pdf#page=8", "Table 2"),
    (
        "iris",
        2,
        0.68,
        "https://cgi.csc.liv.ac.uk/~frans/PostScriptFiles/adma2010chaimontree.pdf#page=10",
        "Table 5",
    ),
    (
        "wine",
        2,
        0.66,
        "https://cgi.csc.liv.ac.uk/~frans/PostScriptFiles/adma2010chaimontree.pdf#page=10",
        "Table 5",
    ),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument(
        "--approve", help="Human-reviewed batch fingerprint from the preparation step"
    )
    args = parser.parse_args()
    root = args.directory.resolve()
    root.mkdir(exist_ok=True, parents=True)
    os.environ.update(
        DATABASE_URL="sqlite:///" + str(root / "evaluation.db"),
        STORAGE_ROOT=str(root / "store"),
        ENABLE_GRAPHRAG="false",
        RESEARCH_VECTORS="false",
        LLM_PROVIDER="none",
        LLM_API_KEY="",
    )
    from backend.app.main import app
    from backend.app.intelligence import worker, verification
    from backend.app.intelligence.lab_models import Plan, Artifact
    from backend.app.intelligence.planning import current
    from backend.app.intelligence.protocol import sha, packed
    from backend.tests.test_laboratory import (
        ok,
        W,
        D,
        E,
        login,
        upload,
        wait,
        indexed,
        pdf,
        configure,
    )
    from fastapi.testclient import TestClient
    from sqlalchemy import select

    configure(app)
    review = root / "review.json"

    def fingerprint(rows):
        return sha(packed(rows))

    if not args.approve:
        if review.exists():
            raise SystemExit("Use a fresh output directory")
        rows = []
        # Only the synthetic test paper supplies the owner and claim workflow.
        # Academic figures are independent CSV-style comparison targets below.
        with TestClient(app) as c:
            login(c, "evaluation@example.org")
            wid = ok(c.post(W, json=dict(name="Isolated evaluation")))["id"]
            pid = ok(upload(c, f"{W}/{wid}", pdf()))["items"][0]["id"]
            wait(c, pid)
            indexed(c, pid)
            cid = ok(c.get(f"/api/v1/papers/{pid}/claims"))["items"][0]["claim_id"]
            ds = {}
            for key, k, score, url, table in CASES:
                if key not in ds:
                    d = ok(
                        c.post(
                            D + "/import", json=dict(workspace_id=wid, key=key, terms_reviewed=True)
                        )
                    )
                    ds[key] = ok(
                        c.post(D + "/" + d["id"] + "/preprocess", json=dict(task_type="clustering"))
                    )
                d = ds[key]
                profile = ok(c.get(D + "/" + d["id"] + "/profile"))
                features = [f for f in profile["columns"] if f != "target"]
                settings = dict(
                    algorithm="kmeans",
                    features=features,
                    hyperparameters=dict(n_clusters=k),
                    preprocessing=dict(scaling="none"),
                    split_configuration=dict(strategy="full", random_seed=42),
                    evaluation_metrics=["silhouette"],
                    verification_tolerance={"silhouette": 0.02},
                    methodology_deviations=[
                        "External table reference only. No k search. Original seed and exact software not established."
                    ],
                )
                x = ok(
                    c.post(
                        E,
                        json=dict(
                            name=f"{key} k={k}",
                            workspace_id=wid,
                            claim_id=cid,
                            dataset_id=d["id"],
                            dataset_version=d["version"],
                            settings=settings,
                        ),
                    )
                )
                path = root / x["id"]
                path.mkdir()
                for name, value in [
                    ("config", x["config"]),
                    ("validation", x["validation"]),
                    ("quality", profile),
                ]:
                    (path / (name + ".json")).write_text(json.dumps(value, indent=2))
                (path / "experiment.py").write_text(x["code"])
                rows.append(
                    dict(
                        plan_id=x["id"],
                        fingerprint=x["fingerprint"],
                        dataset=key,
                        sha256=d["sha256"],
                        k=k,
                        reported_silhouette=score,
                        source=url,
                        table=table,
                        settings=settings,
                        resources=x["config"]["resources"],
                        validation=x["validation"],
                        warnings=d["warnings"],
                    )
                )
        review.write_text(json.dumps(rows, indent=2))
        print(review, fingerprint(rows))
        return
    rows = json.loads(review.read_text())
    if args.approve != fingerprint(rows) or len(rows) != 4:
        raise SystemExit("Review the unchanged manifest first")
    from backend.app import db
    from backend.app.intelligence.lab_models import Execution, Decision
    from backend.app.intelligence.planning import validate_snapshot, idle

    results = []
    with TestClient(app) as c, app.state.SessionLocal() as s:
        ok(
            c.post(
                "/api/v1/auth/login",
                json=dict(email="evaluation@example.org", password="secure test password"),
            )
        )
        if s.scalar(select(Execution.id).where(Execution.active_plan.is_not(None))):
            raise SystemExit("An evaluation is already active")
        for info in rows:
            plan = s.get(Plan, info["plan_id"])
            x = current(s, plan)
            if (
                plan.status not in ("approved", "awaiting_approval")
                or x.fingerprint != info["fingerprint"]
            ):
                raise SystemExit("Configuration changed")
            idle(s, plan)
            v, split = validate_snapshot(s, plan, x, app.state.config)
            config = x.config
            if (
                config["target_column"] in config["features"]
                or config["preprocessing"]["scaling"] != "none"
                or config["verification_tolerance"] != {"silhouette": 0.02}
                or config["algorithm"] != "kmeans"
                or any(f["severity"] == "critical" for f in v.profile["leakage"] + split.findings)
                or x.code != (root / plan.id / "experiment.py").read_text()
                or config != json.loads((root / plan.id / "config.json").read_text())
            ):
                raise SystemExit("Unresolved quality issue or configuration mismatch")
        s.rollback()
        for info in rows:
            plan = s.get(Plan, info["plan_id"])
            url = E + "/" + plan.id
            approval = dict(
                fingerprint=info["fingerprint"],
                reviewed=True,
                note="Explicit evaluation batch " + args.approve,
            )
            run = s.scalar(select(Execution).where(Execution.plan_id == plan.id))
            if run:
                if s.get(Decision, run.decision_id).note != approval["note"]:
                    raise SystemExit("Foreign execution")
            else:
                ok(c.post(url + "/approve", json=approval))
                row = ok(c.post(url + "/execute", json=approval))
                worker.worker_once(app.state.SessionLocal, app.state.config)
                run = s.get(Execution, row["id"])
            score = run.metrics.get("silhouette", {}).get("value")
            delta = verification.difference(
                "silhouette", info["reported_silhouette"], "index", score, 0.02
            )
            results.append(
                dict(
                    **info,
                    run_id=run.id,
                    execution_status=run.status,
                    error=run.error,
                    seconds=(db.utc(run.ended_at) - db.utc(run.started_at)).total_seconds(),
                    observed=score,
                    comparison=delta,
                    verification="inconclusive",
                    reason="Dataset release, seed, preprocessing and implementation equivalence unconfirmed. Fixed k, no selection.",
                )
            )
            for a in s.scalars(select(Artifact).where(Artifact.run_id == run.id)):
                (root / plan.id / a.name).write_bytes(a.content)
    output = dict(
        scope="Curated external targets. Synthetic workflow metadata excluded from scientific conclusions.",
        batch=args.approve,
        results=results,
        configured=sum(bool(row["settings"]) for row in rows),
        valid=sum(row["validation"]["valid"] for row in rows),
        matched_by_name=sum(r["dataset"] == c[0] for r, c in zip(rows, CASES)),
        completed=sum(r["execution_status"] == "completed" for r in results),
        within=sum(bool(r["comparison"] and r["comparison"]["within"]) for r in results),
        reproduced=sum(r["verification"] == "reproduced" for r in results),
        mean_seconds=sum(r["seconds"] for r in results) / len(results),
    )
    (root / "results.json").write_text(json.dumps(output, indent=2))
    print({k: v for k, v in output.items() if k != "results"})


if __name__ == "__main__":
    main()
