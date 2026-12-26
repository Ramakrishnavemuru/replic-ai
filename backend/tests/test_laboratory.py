"""Synthetic data only. Opt-in runs use the reviewed static template and real rootless worker."""

import os
import pytest
from fastapi.testclient import TestClient
from backend.app.main import create_app
from backend.app.intelligence import worker, planning, verification
from backend.tests.phase_fixture import configure, pdf
from backend.tests.test_intelligence import A, W, P, login, upload, wait
from backend.tests.test_research import ok, indexed

D = A + "/datasets"
E = A + "/experiments"
R = A + "/runs/"
Z = A + "/verifications/"
DATA = b"x,y\n" + b"".join(f"{i},{int(i >= 20)}\n".encode() for i in range(40))


@pytest.fixture()
def lab3(tmp_path, monkeypatch):
    monkeypatch.setenv("RESEARCH_VECTORS", "false")
    monkeypatch.setenv("ENABLE_GRAPHRAG", "true" if os.getenv("LAB_GRAPH_TEST") == "1" else "false")
    monkeypatch.setenv("LAB_IMAGE_ID", os.environ.get("LAB_IMAGE_ID") or "a" * 64)
    app = create_app(f"sqlite:///{tmp_path}/lab.db", tmp_path / "files")
    configure(app)
    with TestClient(app) as c:
        login(c)
        wid = ok(c.post(W, json={"name": "Reproduction tests"}))["id"]
        pid = ok(upload(c, f"{W}/{wid}", pdf()))["items"][0]["id"]
        wait(c, pid)
        indexed(c, pid)
        cid = ok(c.get(f"{P}/{pid}/claims"))["items"][0]["claim_id"]
        yield c, dict(workspace_id=wid, paper_id=pid, claim_id=cid)


def send(c, meta, raw=DATA, filename="test.csv", task="classification", **kw):
    return c.post(
        D + "/upload",
        data=dict(**meta, name="Example Set", task_type=task, target_column="y", **kw),
        files={"file": (filename, raw)},
    )


def plan(c, meta, d, settings=None):
    args = dict(
        workspace_id=meta["workspace_id"],
        claim_id=meta["claim_id"],
        dataset_id=d["id"],
        dataset_version=d["version"],
    )
    if settings:
        args["settings"] = settings
    return c.post(E, json=args)


def enqueue(c, x):
    url = E + "/" + x["id"]
    review = dict(fingerprint=x["fingerprint"], reviewed=True)
    ok(c.post(url + "/approve", json=review))
    return ok(c.post(url + "/execute", json=review))


def test_approval(lab3):
    c, meta = lab3
    d = ok(send(c, meta))
    x = ok(plan(c, meta, d))
    assert x["validation"]["valid"] and x["config"]["resources"]["network"] == "none"
    assert not planning.check("import subprocess\n", x["config"])["valid"]
    url = E + "/" + x["id"]
    review = dict(fingerprint=x["fingerprint"], reviewed=True)
    assert c.post(url + "/execute", json=review).status_code == 409
    row = enqueue(c, x)
    assert c.post(url + "/execute", json=review).status_code == 409
    assert ok(c.post(R + row["id"] + "/cancel"))["status"] == "cancelled"
    new = ok(c.post(url + "/generate-code"))
    assert new["version"] == 2 and new["fingerprint"] != x["fingerprint"]
    assert c.post(url + "/execute", json=review).status_code == 409
    assert c.post(R + row["id"] + "/verify").status_code == 409
    assert ok(c.get(url + "?version_number=1"))["status"] == "superseded"
    assert c.get(url + "/code?bundle=true").content.startswith(b"PK")
    login(c, "outsider@example.org")
    for path in (url, D + "/" + d["id"] + "/download", R + row["id"], url + "/code"):
        assert c.get(path).status_code == 404


@pytest.mark.skipif(
    os.getenv("RUN_LAB_INTEGRATION") != "1", reason="Disposable rootless Podman only"
)
@pytest.mark.parametrize(
    "task,algorithm,metric",
    [
        ("classification", "decision_tree", "accuracy"),
        ("regression", "linear_regression", "rmse"),
        ("clustering", "kmeans", "silhouette"),
        ("classification", "ann", "accuracy"),
        ("classification", "xgboost", "accuracy"),
        ("classification", "logistic_regression", "accuracy"),
        ("classification", "random_forest", "accuracy"),
        ("classification", "svm", "accuracy"),
        ("classification", "knn", "accuracy"),
        ("classification", "gaussian_nb", "accuracy"),
        ("classification", "gradient_boosting", "accuracy"),
        ("regression", "ridge", "rmse"),
        ("regression", "lasso", "rmse"),
        ("regression", "random_forest_regressor", "rmse"),
        ("regression", "decision_tree_regressor", "rmse"),
        ("regression", "gradient_boosting_regressor", "rmse"),
        ("regression", "svr", "rmse"),
        ("regression", "ann", "rmse"),
        ("clustering", "dbscan", "silhouette"),
        ("clustering", "agglomerative", "silhouette"),
    ],
)
def test_live(lab3, task, algorithm, metric):
    c, meta = lab3
    if algorithm in ("ann", "xgboost") and not c.app.state.config.lab_extended:
        pytest.skip("extended image needed")
    raw = (
        DATA
        if task != "regression"
        else ("x,y\n" + "".join(f"{i},{2 * i + 1}\n" for i in range(40))).encode()
    )
    if algorithm == "dbscan":
        raw = (
            "x,y\n" + "".join(f"{i + (200 if i >= 20 else 0)},{int(i >= 20)}\n" for i in range(40))
        ).encode()
    d = ok(send(c, meta, raw, task=task))
    strategy = (
        "full"
        if task == "clustering"
        else "train_validation_test"
        if algorithm == "ann"
        else "stratified_kfold"
        if task == "classification"
        else "random"
    )
    settings = dict(
        algorithm=algorithm,
        features=["x"],
        split_configuration=dict(strategy=strategy, random_seed=42),
        evaluation_metrics=[metric],
        verification_tolerance={metric: 0.02},
    )
    x = ok(plan(c, meta, d, settings))
    run = enqueue(c, x)
    key = R + run["id"]
    assert worker.worker_once(c.app.state.SessionLocal, c.app.state.config)
    view = ok(c.get(key))
    print(
        algorithm, view["status"], view["error"], view["logs"], view["exit_code"], view["metrics"]
    )
    assert view["status"] == "completed"
    assert view["metrics"][metric]["status"] == "measured"
    if algorithm == "linear_regression":
        assert view["metrics"][metric]["value"] < 1e-10
    assert c.get(key + "/artifacts/predictions.csv").content.startswith(b"fold,row")
    rec = ok(c.post(key + "/verify"))
    assert rec["status"] == "inconclusive"
    for fmt in ("json", "csv", "markdown", "pdf"):
        res = c.get(Z + rec["id"] + "/export?format=" + fmt)
        assert res.status_code == 200 and res.content
    assert ok(c.get(Z + rec["id"]))["comparison"]
    assert ok(c.get(Z[:-1] + f"?workspace_id={meta['workspace_id']}"))["total"] == 1
    job = indexed(c, meta["paper_id"])
    wid = meta["workspace_id"]
    if os.getenv("LAB_GRAPH_TEST") == "1":
        assert job["graph_ready"]
    graph = ok(c.get(f"{W}/{wid}/graph?kind=Verification%20Record"))
    assert any(e["kind"] == "SUPPORTED_BY" and e["basis"] == "measured" for e in graph["edges"])
    answers = ok(
        c.post(
            A + "/retrieval/keyword",
            json=dict(
                workspace_id=wid,
                query="independent experiment run measured",
                content_types=["experiment_run"],
            ),
        )
    )
    assert any(run["id"] in e["evidence_text"] for e in answers["evidence"])
    login(c, "other@example.org")
    assert c.get(key + "/artifacts/predictions.csv").status_code == 404
    assert c.get(Z + rec["id"] + "/export").status_code == 404


def test_units():
    diff = verification.difference("accuracy", 94, "%", 0.924, 0.02)
    assert diff["within"] and diff["signed"] == -1.6
    assert verification.difference("rmse", 1, "", 0.9, 0.02)["direction"] == "lower"
    assert verification.difference("accuracy", 94, "", 0.94, 0.02) is None


def test_dataset_intelligence(lab3):
    c, m = lab3
    for filename, raw in [
        ("x.pkl", b"unsafe"),
        ("x.csv", b"x,x,y\n1,2,3"),
        ("x.json", b'[{"x":{"y":2}}]'),
        ("../file.csv", DATA),
        ("x.csv", b"\x80\x03"),
    ]:
        assert send(c, m, raw, filename).status_code == 422
    c.app.state.config.dataset_mb = 1
    assert send(c, m, b"x" * 1000001).status_code == 413
    raw = b"a,b,id,y\n1,1,10,0\n1,1,10,0\n2,2,11,0\n3,?,12,0\n4,4,14,0\n100,100,15,1\n"
    d = ok(send(c, m, raw))
    path = D + "/" + d["id"]
    p = ok(c.get(path + "/profile"))
    assert p["duplicates"] == 1 and p["missing_rows"] == 1 and p["columns"]["b"]["missing"] == 1
    assert p["columns"]["a"]["iqr_outliers"] == 1 and p["distribution"]["imbalance_ratio"] == 5
    assert p["correlations"]["a"]["b"] == pytest.approx(1)
    assert p["columns"]["id"]["duplicate_ids"] == 1
    assert ok(c.get(path + "/leakage")) and ok(c.post(path + "/analyze")) == p
    child = ok(
        c.post(
            path + "/preprocess",
            json=dict(remove_duplicates=True, drop_missing=["b"], drop_columns=["id"]),
        )
    )
    assert child["version"] == 2 and child["rows"] == 4
    assert c.get(path + "/download?version_number=1").content == raw
    assert len(ok(c.get(path + "/versions"))) == 2
    for fmt in ("pdf", "csv", "markdown", "json"):
        assert c.get(path + "/reports?format=" + fmt).status_code == 200
    assert ok(c.patch(path, json={"archived": True}))["archived"]
    assert c.delete(path).is_success


def test_formats(lab3):
    import io
    import pandas as pd

    c, m = lab3
    buffer = io.BytesIO()
    pd.DataFrame({"x": [0, 1], "y": [1, 0]}).to_parquet(buffer)
    for ext, raw in [
        ("parquet", buffer.getvalue()),
        ("tsv", b"x\ty\n0\t1\n1\t0\n"),
        ("json", b'[{"x":0,"y":1},{"x":1,"y":0}]'),
        ("jsonl", b'{"x":0,"y":1}\n{"x":1,"y":0}'),
    ]:
        assert ok(send(c, m, raw, "data." + ext))["rows"] == 2
    assert (
        c.post(
            D + "/import",
            json=dict(workspace_id=m["workspace_id"], key="http://127.0.0.1", terms_reviewed=True),
        ).status_code
        == 422
    )


def test_partition_issues_and_validation(lab3):
    c, m = lab3
    data = "x,subject_id,copy,y\n" + "".join(f"{i},{i // 2},{i % 2},{i % 2}\n" for i in range(60))
    d = ok(send(c, m, data.encode()))
    path = D + "/" + d["id"]

    def split(strategy, cols, **kwargs):
        return ok(
            c.post(
                path + "/split",
                json=dict(features=cols, split_configuration=dict(strategy=strategy, **kwargs)),
            )
        )

    random = split("random", ["x", "y", "copy"])
    assert random["sha256"] == split("random", ["x"])["sha256"]
    assert {"Target in features", "Identical to target", "Cross-split overlap"} <= {
        f["title"] for f in random["findings"] if f["severity"] == "critical"
    }
    p = split("group", ["x"], group_column="subject_id")
    assert not any(f["severity"] == "critical" for f in p["findings"])
    f = p["indices"][0]
    assert {i // 2 for i in f["train"]}.isdisjoint(i // 2 for i in f["test"])
    t = split("time_series", ["x"], time_column="x")["indices"][0]
    assert max(t["train"]) < min(t["test"])
    settings = dict(
        features=["x"],
        split_configuration=dict(strategy="group", group_column="subject_id"),
        algorithm="logistic_regression",
        evaluation_metrics=["accuracy"],
        verification_tolerance={"accuracy": 0.02},
    )
    for invalid in (
        dict(features=["y"]),
        dict(algorithm="svr"),
        dict(hyperparameters=dict(C=-1)),
        dict(evaluation_metrics=["rmse"]),
        dict(verification_tolerance={}),
        dict(features=["copy"]),
        dict(algorithm="os.system"),
    ):
        assert plan(c, m, d, settings | invalid).status_code == 422
    assert ok(plan(c, m, d, settings))["validation"]["valid"]


def test_verdict_cases_and_ranges():
    for grade, values, expected in [
        ("closely_matched", [0.94], "reproduced"),
        ("closely_matched", [0.8], "inconclusive"),
        ("closely_matched", [0.8, 0.81, 0.79], "contradicted"),
        ("incompatible_experimental_setup", [0.8, 0.81, 0.79], "inconclusive"),
        ("approximate_replication", [0.94], "inconclusive"),
        ("matched_with_documented_deviations", [0.94], "partially_reproduced"),
        ("closely_matched", [0.3, 0.94, 0.8], "inconclusive"),
        ("insufficient_information", [0.94], "inconclusive"),
    ]:
        stats = verification.aggregate(
            [dict(seed=i, metrics=dict(accuracy=dict(value=a))) for i, a in enumerate(values)],
            "accuracy",
        )
        diff = verification.difference("accuracy", 94, "percent", stats["mean"], 0.02)
        assert verification.verdict(grade, diff, stats, True) == expected
        assert verification.verdict(grade, diff, stats, False) == "inconclusive"


def test_tamper_before_worker(lab3, monkeypatch):
    from backend.app.intelligence.lab_models import Plan

    c, m = lab3
    x = ok(plan(c, m, ok(send(c, m))))
    run = enqueue(c, x)
    with c.app.state.SessionLocal() as s:
        planning.current(s, s.get(Plan, x["id"])).code += "\n# modified"
        s.commit()
    monkeypatch.setattr(
        worker.sandbox, "engine", lambda x: pytest.fail("must fail before contacting engine")
    )
    worker.worker_once(c.app.state.SessionLocal, c.app.state.config)
    result = ok(c.get(R + run["id"]))
    assert result["status"] == "failed" and "integrity" in result["error"]
    assert not result["metrics"] and c.post(R + run["id"] + "/verify").status_code == 409


@pytest.mark.skipif(os.getenv("RUN_LAB_INTEGRATION") != "1", reason="Disposable Podman only")
def test_runtime_boundaries(monkeypatch):
    """Fixed inspection probe, no user code and no network connection attempts."""
    import json
    from uuid import uuid4
    from backend.app.intelligence import sandbox
    from backend.app.intelligence.config import Config

    limits = planning.runtime(Config())
    sandbox.engine(limits)
    monkeypatch.setenv("LAB_PRIVATE_CANARY", "temporary")
    probe = b"""
import os,json
from pathlib import Path
cg=Path('/sys/fs/cgroup')
state=Path('/proc/self/status').read_text().splitlines()
assert os.getuid()==65534
assert os.statvfs('/').f_flag & os.ST_RDONLY
assert os.statvfs('/work').f_flag & os.ST_RDONLY
assert not Path('/run/podman/podman.sock').exists()
assert not Path('/var/run/docker.sock').exists()
assert not Path('/Users').exists() and not Path('/work/.env').exists()
assert not set(os.environ).intersection({'DATABASE_URL','LAB_PRIVATE_CANARY','AUTH_SECRET','LLM_API_KEY'})
assert os.listdir('/sys/class/net')==['lo']
assert all(any(l.startswith(k+':') and int(l.split()[-1])==v for l in state) for k,v in [('NoNewPrivs',1),('Seccomp',2),('CapEff',0)])
print(json.dumps([(cg/f).read_text().strip() for f in ('pids.max','memory.max','cpu.max')]))
"""

    def name():
        return "replicai-check-" + uuid4().hex

    status, code, raw, _ = sandbox.run(
        name(), {"experiment.py": probe}, limits, lambda: False, lambda *args: None
    )
    assert status == "completed" and code == 0
    pids, memory, cpu = json.loads(raw)
    assert int(pids) == 64 and int(memory) == limits["memory_mb"] * 1024**2
    quota, period = map(int, cpu.split())
    assert quota == period
    for target in ("cancelled", "timed_out"):
        key = name()
        signal = []

        def cancel():
            return bool(signal) and target == "cancelled"

        result = sandbox.run(
            key,
            {"experiment.py": b"import time\ntime.sleep(15)\n"},
            dict(limits, timeout=2),
            cancel,
            lambda *args: signal.append(True),
        )
        assert result[0] == target
        assert key.encode() not in sandbox.invoke("ps", "-a", "--format", "{{.Names}}")


@pytest.mark.skipif(os.getenv("RUN_LAB_INTEGRATION") != "1", reason="Disposable Podman only")
def test_fold_isolation(lab3):
    import statistics

    c, m = lab3
    raw = (
        "x,colour,constant,y\n"
        + "".join(f"{i if i % 7 else '?'},{'a' if i % 3 else 'b'},10,{i % 2}\n" for i in range(60))
    ).encode()
    settings = dict(
        features=["x", "colour", "constant"],
        algorithm="logistic_regression",
        preprocessing=dict(
            missing_values="mean",
            remove_constants=True,
            scaling="standard",
            encoding="one_hot",
            balance="under",
        ),
        split_configuration=dict(strategy="stratified_kfold", folds=3),
        evaluation_metrics=["accuracy", "pr_auc", "f1_macro"],
        verification_tolerance={"accuracy": 0.01, "pr_auc": 0.01, "f1_macro": 0.01},
    )
    # Distinct inputs across partitions are required for the duplicate rows in this fixture.
    raw = raw.replace(b"x,colour", b"control,x,colour")
    lines = raw.splitlines()
    raw = lines[0] + b"\n" + b"\n".join(str(i).encode() + b"," + r for i, r in enumerate(lines[1:]))
    d = ok(send(c, m, raw))
    x = ok(plan(c, m, d, settings))
    run = enqueue(c, x)
    worker.worker_once(c.app.state.SessionLocal, c.app.state.config)
    key = R + run["id"]
    result = ok(c.get(key))
    assert result["status"] == "completed", result["error"]
    stats = ok(c.get(key + "/artifacts/fit_diagnostics.json"))
    splits = ok(c.get(key + "/artifacts/indices.json"))
    for stat, fold in zip(stats, splits):
        assert stat["encoded_width"] == 3
        assert stat["training_fill"][0] == pytest.approx(
            statistics.mean(i for i in fold["train"] if i % 7)
        )
    assert len(set(f["training_fill"][0] for f in stats)) > 1
    assert result["manifest"]["roc"] and result["manifest"]["pr"]
    settings["verification_tolerance"]["accuracy"] = 0.99
    changed = ok(plan(c, m, d, settings))
    assert (
        c.post(
            E + "/" + changed["id"] + "/approve",
            json=dict(fingerprint=changed["fingerprint"], reviewed=True),
        ).status_code
        == 409
    )


def test_proposal_provider_restricted_to_citations(lab3, monkeypatch):
    c, m = lab3
    d = ok(send(c, m))
    args = dict(
        workspace_id=m["workspace_id"],
        claim_id=m["claim_id"],
        dataset_id=d["id"],
        dataset_version=1,
        use_ai=True,
    )
    llm = c.app.state.rag["llm"]

    def fake(schema, task, data):
        assert "approval" not in data
        return schema(
            algorithm="knn",
            reasoning="A proposed baseline.",
            chunk_id=data["evidence"][0]["chunk_id"],
        ), {}

    monkeypatch.setattr(llm, "generate", fake)
    x = ok(c.post(E, json=args))
    assert x["config"]["algorithm"] == "knn"
    assert x["config"]["origins"]["algorithm"] == "proposed assumption"
    assert x["status"] == "awaiting_approval" and not x["decisions"]
    monkeypatch.setattr(
        llm,
        "generate",
        lambda schema, task, data: (
            schema(algorithm="knn", reasoning="test", chunk_id="missing"),
            {},
        ),
    )
    assert c.post(E, json=args).status_code == 422


def test_recovery_and_invalid_artifacts(lab3, monkeypatch):
    from backend.app.intelligence.lab_models import Execution
    from backend.app.intelligence.collection import Result
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        Result.model_validate_json(b'{"metrics":{"accuracy":1},"file":"../output"}')
    c, m = lab3
    x = ok(plan(c, m, ok(send(c, m))))
    r = enqueue(c, x)
    with c.app.state.SessionLocal() as s:
        s.get(Execution, r["id"]).status = "running"
        s.commit()
    removed = []
    monkeypatch.setattr(worker.sandbox, "remove", removed.append)
    worker.recover(c.app.state.SessionLocal)
    assert removed == ["replicai-lab-" + r["id"]]
    assert ok(c.get(R + r["id"]))["status"] == "failed"
    assert c.delete(D + "/" + x["config"]["dataset_id"]).status_code == 409


def test_regression_eligibility_and_template_security(lab3):
    c, m = lab3
    data = ok(send(c, m))
    x = ok(plan(c, m, data))
    for source in ["import os", "import socket", "eval('1')", "open('/etc/no')", "if :"]:
        assert not planning.check(x["code"] + "\n" + source, x["config"])["valid"]
    assert (
        ok(
            c.post(
                E + "/" + x["id"] + "/reject",
                json=dict(fingerprint=x["fingerprint"], request_changes=True),
            )
        )["status"]
        == "changes_requested"
    )
    assert (
        c.post(E + "/" + x["id"] + "/execute", json=dict(fingerprint=x["fingerprint"])).status_code
        == 409
    )
    assert c.get(A + "/lab/stats").json()["datasets"] == 1


def test_explanation_is_only_a_ranking(lab3, monkeypatch):
    from fastapi import HTTPException
    from backend.app.intelligence.lab_api import explain

    c, _ = lab3
    llm = c.app.state.rag["llm"]
    source = {"page_number": 2, "evidence_text": "Synthetic comparison evidence."}
    issue = dict(setting="split", basis="missing", recommendation="Check the paper.")
    report = dict(
        claims=[dict(evidence=[source])],
        discrepancies=[issue],
        comparison=[dict(metric="accuracy", difference=None)],
    )
    with c.app.state.SessionLocal() as s:
        monkeypatch.setattr(
            llm, "generate", lambda schema, *args: (schema(issue_ids=[0], evidence_ids=[0]), {})
        )
        result = explain(c.app, s, 1, report)
        assert (
            result["issues"] == [issue]
            and result["citations"] == [source]
            and "status" not in result
        )
        monkeypatch.setattr(
            llm, "generate", lambda schema, *args: (schema(issue_ids=[10], evidence_ids=[0]), {})
        )
        with pytest.raises(HTTPException):
            explain(c.app, s, 1, report)


def test_method_agreement_requires_all_essential_conditions():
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
        evidence=[dict(evidence_text="Example decision_tree accuracy 90%")],
    )
    manifest = dict(environment=dict(machine="arm", versions={"numpy": "2"}))
    incomplete = verification.conditions(cfg, claim, manifest)
    assert incomplete["grade"] == "insufficient_information"
    facts = {k: [dict(value=str(v))] for k, v in incomplete["executed"].items()}
    cfg["sources"]["facts"] = facts
    assert verification.conditions(cfg, claim, manifest)["grade"] == "closely_matched"
    facts["split"] = [dict(value="60/40")]
    assert (
        verification.conditions(cfg, claim, manifest)["grade"] == "incompatible_experimental_setup"
    )
