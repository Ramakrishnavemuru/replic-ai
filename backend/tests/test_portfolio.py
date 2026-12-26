"""One signed-in synthetic workspace from source to report. No public credentials or datasets."""

import os
import json
import io
import zipfile
import hashlib
from pathlib import Path
import pymupdf
from backend.tests.test_agents import (
    lab4,  # noqa: F401
    second,
    UNEVEN,
    send,
    ok,
    A,
    W,
    request_for,
    start,
    advance,
)  # noqa: F401
from backend.tests.test_laboratory import lab3, login  # noqa: F401


def investigate(c, m, papers):
    w = m["workspace_id"]
    body = dict(workspace_id=w, paper_ids=papers)
    evidence = ok(
        c.post(
            A + "/retrieval/keyword",
            json=dict(**body, query="Which accuracy was reported on Example Set?"),
        )
    )
    hit = evidence["citations"][0]
    assert hit["paper_id"] in papers
    assert ok(c.get(A + "/claims/" + m["claim_id"] + "/evidence"))
    assert ok(c.get(f"{W}/{w}/graph"))["nodes"]
    study = A + "/comparisons/" + ok(c.post(A + "/comparisons", json=body))["id"]
    assert ok(c.post(study + "/run"))["matrix"]
    gaps = ok(c.post(A + "/research-gaps/analyze", json=body))
    assert gaps["items"][0]["supporting_evidence"]
    return study.split("/")[-1]


def check_exports(c, w, targets):
    for kind, key in targets.items():
        path = f"{A}/portfolio/{w}/reports/{kind}/{key}"
        for fmt in ("json", "markdown", "csv", "pdf"):
            response = c.get(path + "?format=" + fmt)
            assert response.status_code == 200, (path, response.text[:300])
            assert response.headers["content-disposition"].startswith("attachment")
            if fmt == "json":
                data = response.json()
                assert data["version"] == 1 and data["workspace_id"] == w and data["rows"]
            if fmt == "pdf":
                with pymupdf.open(stream=response.content, filetype="pdf") as doc:
                    assert all("Page " in page.get_text() for page in doc)
            if os.getenv("PORTFOLIO_OUTPUT"):
                out = Path(os.environ["PORTFOLIO_OUTPUT"])
                out.mkdir(exist_ok=True, parents=True)
                (out / (kind + "." + fmt)).write_bytes(response.content)


def first_half(c, m, papers):
    w = m["workspace_id"]
    comparison = investigate(c, m, papers)
    d = ok(send(c, m, UNEVEN))
    stats = ok(c.get(f"{A}/overview?workspace_id={w}"))["stats"]
    assert stats["indexed"] == 2 and stats["analyzed"] == 1 and stats["gaps"] > 0
    assert c.delete(f"{A}/papers/{m['paper_id']}").status_code == 409
    return d, dict(paper=m["paper_id"], comparison=comparison, dataset=d["version_id"])


def test_portfolio_and_scoping(lab4):  # noqa: F811
    c, m = lab4
    w = m["workspace_id"]
    papers = [m["paper_id"], second(c, m)]
    d, targets = first_half(c, m, papers)
    wid = start(c, request_for(m, "hypothesis", paper_ids=papers))
    state = advance(c, wid)
    assert state["status"] == "completed"
    targets.update(workflow=wid, hypothesis=state["state"]["hypothesis_id"])
    check_exports(c, w, targets)
    assert ok(c.get(A + "/portfolio?limit=2"))["total"] >= 6
    assert ok(c.get(A + "/portfolio?claim_id=" + m["claim_id"]))["items"]
    assert c.get(A + "/evaluations/retrieval").is_success
    paths = [f"{A}/portfolio/{w}/reports/{k}/{v}" for k, v in targets.items()]
    paths.extend(
        [
            f"{A}/portfolio/{w}/packages/absent",
            f"{A}/overview?workspace_id={w}",
            f"{A}/portfolio?workspace_id={w}",
        ]
    )
    c.cookies.clear()
    for p in paths:
        assert c.get(p).status_code == 401
    login(c, "outsider@example.org")
    for p in paths:
        assert c.get(p).status_code == 404
    assert ok(c.get(A + "/portfolio"))["total"] == 0
    assert ok(c.get(A + "/overview"))["stats"]["datasets"] == 0
    new = ok(c.post(W, json={"name": "Other"}))["id"]
    for p in paths[: len(targets)]:
        assert c.get(p.replace(f"/{w}/reports", f"/{new}/reports")).status_code == 404


def check_cycle(c, m, targets, w, key, base):
    wid = m["workspace_id"]
    targets.update(
        experiment=base,
        workflow=key,
        hypothesis=w["state"]["hypothesis_id"],
        optimization=w["state"]["study_id"],
    )
    check_exports(c, wid, targets)
    url = f"{A}/portfolio/{wid}/packages/{base}"
    response = c.get(url)
    assert response.is_success, response.text[:300]
    with zipfile.ZipFile(io.BytesIO(response.content)) as z:
        assert {
            "experiment.py",
            "execution.log",
            "verification_report.pdf",
            "metrics.json",
            "split_manifest.json",
        } <= set(z.namelist())
        assert {"table.json", "predictions.csv", "raw.csv"}.isdisjoint(z.namelist())
        for record in z.read("checksums.sha256").decode().splitlines():
            digest, name = record.split("  ")
            assert digest == hashlib.sha256(z.read(name)).hexdigest()
        assert json.loads(z.read("metrics.json"))["accuracy"]["status"] == "measured"
    if os.getenv("PORTFOLIO_OUTPUT"):
        (Path(os.environ["PORTFOLIO_OUTPUT"]) / "run.zip").write_bytes(response.content)
    assert ok(c.get(A + "/overview"))["stats"]["inconclusive"] == 1
    c.cookies.clear()
    login(c, "outsider@example.org")
    assert c.get(url).status_code == 404
    assert c.get(f"{A}/portfolio/{wid}/reports/experiment/{base}").status_code == 404


def test_schema_and_health(lab4):  # noqa: F811
    c, _ = lab4
    assert c.get("/health").json() == {"status": "ok"}
    assert c.get("/ready").headers["x-frame-options"] == "DENY"
    spec = c.app.openapi()["paths"]
    for path, method in [
        ("/workflows", "post"),
        ("/portfolio", "get"),
        ("/overview", "get"),
        ("/approvals/{id}/{action}", "post"),
        ("/portfolio/{workspace_id}/reports/{kind}/{key}", "get"),
    ]:
        assert method in spec[A + path]


def test_sanitized_cells():
    from backend.app.intelligence.publication import render, clean

    assert clean({"note": "private", "key": "Bearer sk-demo"}) == {"key": "[redacted]"}
    data = dict(
        rows=[["=1", "@f", "<script>"]],
        workspace="=evil",
        version=1,
        key="1234",
        title="Test",
        generated="utc",
    )
    assert b"'=evil" in render(data, "csv")
    assert b"<script>" not in render(data, "markdown")
