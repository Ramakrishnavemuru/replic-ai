from pathlib import Path
import importlib
import io

from fastapi.testclient import TestClient
from pypdf import PdfReader

from backend.app.main import create_app
from backend.app import db
from backend.app.science import claim_candidates, parse_pdf, search_pages, verify


SAMPLE = Path(__file__).resolve().parents[2] / "sample-data" / "synthetic_iris_claim.pdf"


def test_supported_database_urls():
    assert db.make_engine("postgresql://localhost/replicai").dialect.name == "postgresql"
    import pytest
    with pytest.raises(ValueError, match="SQLite"):
        db.make_engine("mysql://localhost/replicai")


def client(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}", tmp_path / "storage")
    return TestClient(app)


def auth(c, email):
    body = {"email": email, "password": "a sufficiently long password"}
    assert c.post("/auth/register", json=body).status_code == 201
    token = c.post("/auth/login", json=body).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_pdf_claim_and_literal_citation():
    pages = parse_pdf(SAMPLE)
    candidates = claim_candidates(pages)
    assert len(candidates) == 1
    assert candidates[0]["reported_value"] == 0.95
    assert candidates[0]["dataset"] == "iris"
    results = search_pages([{"paper_id": 1, "number": 1, "text": pages[0]}], "accuracy iris")
    assert results and results[0]["quote"] in pages[0]
    assert "95%" in results[0]["quote"]
    assert results[0]["page"] == 1


def test_upload_to_report_and_approval_boundary(tmp_path, monkeypatch):
    monkeypatch.setattr("backend.app.main.podman_ready", lambda: False)
    c = client(tmp_path)
    h = auth(c, "one@example.com")
    project = c.post("/projects", headers=h, json={"name": "Iris review"}).json()["id"]
    # Altered bytes retain parseable PDF content but are not the trusted fixture.
    upload = c.post(f"/projects/{project}/papers", headers=h, files={"file": ("paper.pdf", SAMPLE.read_bytes() + b"\n", "application/pdf")})
    assert upload.status_code == 201, upload.text
    paper = upload.json()["id"]
    assert upload.json()["claim_count"] == 1
    claim = c.get(f"/papers/{paper}", headers=h).json()["claims"][0]
    search = c.get(f"/projects/{project}/search", headers=h, params={"q": "accuracy Iris"}).json()
    assert search["evidence"][0]["paper_id"] == paper
    assert search["answer"] is None
    graph = c.get(f"/projects/{project}/graph", headers=h).json()
    assert any(node["type"] == "claim" for node in graph["nodes"])
    # Uploaded papers are never silently treated as supported experiment fixtures.
    assert c.post(f"/claims/{claim['id']}/experiments", headers=h).status_code == 422

    sample = c.post(f"/projects/{project}/sample", headers=h).json()
    assert sample["fixture"] is True
    sample_claim = c.get(f"/papers/{sample['id']}", headers=h).json()["claims"][0]
    experiment = c.post(f"/claims/{sample_claim['id']}/experiments", headers=h)
    assert experiment.status_code == 201, experiment.text
    experiment_id = experiment.json()["id"]
    workflow = c.get(f"/experiments/{experiment_id}/workflow", headers=h).json()
    assert workflow["next"] == ["execution"]
    assert {event["agent"] for event in workflow["events"]} >= {"supervisor", "research", "methodology", "data", "coding"}
    # Workflow checkpoint survives an application restart.
    restarted = client(tmp_path)
    assert restarted.get(f"/experiments/{experiment_id}/workflow", headers=h).json()["next"] == ["execution"]
    assert c.post(f"/experiments/{experiment_id}/runs", headers=h).status_code == 403
    approval = c.post(f"/experiments/{experiment_id}/approve", headers=h).json()
    assert approval["code_sha256"] == experiment.json()["code_sha256"]
    assert c.put(f"/experiments/{experiment_id}/code", headers=h, json={"code": experiment.json()["code"] + "\n# edited"}).status_code == 200
    assert c.post(f"/experiments/{experiment_id}/runs", headers=h).status_code == 403
    c.post(f"/experiments/{experiment_id}/approve", headers=h)
    # Exercise the unavailable-engine path even when live Podman is running.
    monkeypatch.setattr("backend.app.main.check_engine",lambda: {"ready":False,"reason":"test engine offline"})
    assert c.post(f"/experiments/{experiment_id}/runs", headers=h).status_code == 503
    report = c.post(f"/experiments/{experiment_id}/reports", headers=h)
    assert report.status_code == 201, report.text
    result = c.get(report.json()["download_url"], headers=h)
    assert result.status_code == 200 and result.content.startswith(b"%PDF-")
    pdf = PdfReader(io.BytesIO(result.content))
    assert len(pdf.pages) == 1
    assert "No experiment has been executed" in pdf.pages[0].extract_text()


def test_owner_isolation(tmp_path):
    c = client(tmp_path)
    first = auth(c, "first@example.com")
    second = auth(c, "second@example.com")
    project = c.post("/projects", headers=first, json={"name": "Private"}).json()["id"]
    paper = c.post(f"/projects/{project}/sample", headers=first).json()["id"]
    claim = c.get(f"/papers/{paper}", headers=first).json()["claims"][0]["id"]
    for path in [f"/papers/{paper}", f"/papers/{paper}/file", f"/projects/{project}/search?q=Iris", f"/projects/{project}/graph"]:
        assert c.get(path, headers=second).status_code == 404
    assert c.post(f"/claims/{claim}/experiments", headers=second).status_code == 404
    assert c.get("/dashboard", headers=second).json()["papers"] == 0


def test_claim_edit_rolls_back_when_graph_index_fails(tmp_path):
    c = client(tmp_path)
    h = auth(c, "claim-rollback@example.com")
    project = c.post("/projects", headers=h, json={"name": "Claim rollback"}).json()["id"]
    paper = c.post(f"/projects/{project}/sample", headers=h).json()["id"]
    original = c.get(f"/papers/{paper}", headers=h).json()["claims"][0]
    class FailingGraph:
        def index(self, *_args):
            raise RuntimeError("graph unavailable")
    c.app.state.rag["settings"] = c.app.state.rag["settings"].model_copy(update={"enable_graphrag": True})
    c.app.state.rag["graph"] = FailingGraph()
    response = c.put(f"/claims/{original['id']}", headers=h, json={"text": "Corrected accuracy is 80%", "reported_value": .8, "dataset": "iris", "model": "logistic_regression"})
    assert response.status_code == 503
    after = c.get(f"/papers/{paper}", headers=h).json()["claims"][0]
    assert after["text"] == original["text"]
    assert after["reported_value"] == original["reported_value"]


def test_approved_run_consumes_approval_and_uses_recorded_metrics(tmp_path, monkeypatch):
    module = importlib.import_module("backend.app.main")
    c = client(tmp_path)
    h = auth(c, "runner@example.com")
    project = c.post("/projects", headers=h, json={"name": "Run wiring"}).json()["id"]
    paper = c.post(f"/projects/{project}/sample", headers=h).json()["id"]
    claim = c.get(f"/papers/{paper}", headers=h).json()["claims"][0]["id"]
    exp = c.post(f"/claims/{claim}/experiments", headers=h).json()
    monkeypatch.setattr(module, "check_engine", lambda: {"ready": True, "reason": None})
    workflow = importlib.import_module("backend.app.workflow")
    monkeypatch.setattr(workflow, "execute", lambda code: {"status": "completed", "exit_code": 0, "logs": "test double, not a real execution", "metrics": {"accuracy": .9, "dataset": "iris"}})
    class UnavailableGraph:
        def index_experiment(self, *args):
            raise RuntimeError("Test graph offline")
    c.app.state.rag["settings"] = c.app.state.rag["settings"].model_copy(update={"enable_graphrag": True})
    c.app.state.rag["graph"] = UnavailableGraph()
    c.post(f"/experiments/{exp['id']}/approve", headers=h)
    started = c.post(f"/experiments/{exp['id']}/runs", headers=h)
    assert started.status_code == 202
    run = c.get(f"/runs/{started.json()['run_id']}", headers=h).json()
    assert run["metrics"]["accuracy"] == .9
    assert "Knowledge graph synchronization failed" in run["logs"]
    history = c.get(f"/projects/{project}/activity", headers=h).json()
    assert history["experiments"][0]["latest_run_id"] == run["id"]
    assert history["runs"][0]["metrics"]["accuracy"] == .9  # Mocked metric, not measured science.
    assert run["verification"]["difference_percentage_points"] == -5.0
    workflow = c.get(f"/experiments/{exp['id']}/workflow", headers=h).json()
    assert workflow["stage"] == "critic" and workflow["next"] == []
    assert {event["agent"] for event in workflow["events"]} >= {"execution", "critic"}
    assert c.post(f"/experiments/{exp['id']}/runs", headers=h).status_code == 403


def test_project_deletion_removes_records_and_files(tmp_path):
    c = client(tmp_path)
    h = auth(c, "delete@example.com")
    project = c.post("/projects", headers=h, json={"name": "Disposable"}).json()["id"]
    paper = c.post(f"/projects/{project}/sample", headers=h).json()["id"]
    claim = c.get(f"/papers/{paper}", headers=h).json()["claims"][0]["id"]
    exp = c.post(f"/claims/{claim}/experiments", headers=h).json()["id"]
    report = c.post(f"/experiments/{exp}/reports", headers=h).json()["id"]
    assert c.delete(f"/projects/{project}", headers=h).status_code == 204
    assert c.get(f"/papers/{paper}", headers=h).status_code == 404
    assert c.get(f"/reports/{report}/file", headers=h).status_code == 404
    assert not list((tmp_path / "storage").rglob("*.pdf"))


def test_claim_edit_requires_replanning_before_approval(tmp_path):
    c = client(tmp_path)
    h = auth(c, "editor@example.com")
    project = c.post("/projects", headers=h, json={"name": "Review"}).json()["id"]
    paper = c.post(f"/projects/{project}/sample", headers=h).json()["id"]
    claim = c.get(f"/papers/{paper}", headers=h).json()["claims"][0]
    experiment = c.post(f"/claims/{claim['id']}/experiments", headers=h).json()["id"]
    changed = {"text": claim["text"], "reported_value": .94, "dataset": "iris", "model": "logistic_regression"}
    assert c.put(f"/claims/{claim['id']}", headers=h, json=changed).status_code == 200
    assert c.post(f"/experiments/{experiment}/approve", headers=h).status_code == 409


def test_verification_never_calls_one_discrepancy_a_contradiction():
    failed = verify(.95, None, "failed", True)
    assert failed["classification"] == "Inconclusive"
    assert failed["reproduction_status"] == "inconclusive"
    assert failed["missing_information"] and "execution logs" in failed["next_action"]
    assert failed["evidence_basis"]["same_dataset"] is None
    close = verify(.95, .94, "completed", True)
    assert close["difference_percentage_points"] == -1.0
    assert close["reproduction_status"] == "verified_within_tolerance"
    assert close["evidence_basis"]["observed_metric"] == .94
    assert close["missing_information"]  # Agreement on one split is not full-paper verification.
    discrepant = verify(.95, .70, "completed", True)
    assert discrepant["classification"] == "Partially reproduced"
    assert discrepant["reproduction_status"] != "contradicted"
    assert "methodology" in discrepant["next_action"]
    mismatch = verify(.95, .95, "completed", False)
    assert mismatch["classification"] == "Inconclusive"
    assert "dataset" in mismatch["missing_information"][0]


def test_logout_revokes_server_session(tmp_path):
    c = client(tmp_path)
    h = auth(c, "logout@example.com")
    assert c.get("/me", headers=h).status_code == 200
    assert c.post("/auth/logout", headers=h).status_code == 200
    assert c.get("/me", headers=h).status_code == 401




def test_cross_user_execution_and_superseded_approvals(tmp_path, monkeypatch):
    from backend.app import db
    from sqlalchemy import select
    c=client(tmp_path);h=auth(c,'approval@example.com');other=auth(c,'intruder@example.com')
    project=c.post('/projects',headers=h,json={'name':'approval'}).json()['id']
    paper=c.post(f'/projects/{project}/sample',headers=h).json()['id']
    claim=c.get(f'/papers/{paper}',headers=h).json()['claims'][0]['id']
    exp=c.post(f'/claims/{claim}/experiments',headers=h).json()
    for action in ['approve','runs']:
        assert c.post(f"/experiments/{exp['id']}/{action}",headers=other).status_code==404
    for _ in range(2): c.post(f"/experiments/{exp['id']}/approve",headers=h)
    with c.app.state.SessionLocal() as s:
        approvals=list(s.scalars(select(db.Approval).where(db.Approval.experiment_id==exp['id'])))
        assert approvals[0].consumed_at and not approvals[1].consumed_at
        e=s.get(db.Experiment,exp['id']);e.code+='\n# tampered without updating hash';s.commit()
    assert c.post(f"/experiments/{exp['id']}/runs",headers=h).status_code==403


def test_activity_history_persistence_and_scope(tmp_path):
    c = client(tmp_path)
    owner = auth(c, 'history@example.com')
    other = auth(c, 'outsider@example.com')
    assert c.post('/projects', headers=owner, json={'name': '   '}).status_code == 422
    project = c.post('/projects', headers=owner, json={'name': ' Saved research '}).json()
    assert project['name'] == 'Saved research'
    project_id = project['id']
    assert c.get(f'/projects/{project_id}/activity', headers=other).status_code == 404
    assert c.get(f'/projects/{project_id}/activity').status_code == 401
    paper = c.post(f'/projects/{project_id}/sample', headers=owner).json()
    claim = c.get(f'/papers/{paper["id"]}', headers=owner).json()['claims'][0]
    experiment = c.post(f'/claims/{claim["id"]}/experiments', headers=owner).json()
    report = c.post(f'/experiments/{experiment["id"]}/reports', headers=owner).json()
    restarted = client(tmp_path)
    history = restarted.get(f'/projects/{project_id}/activity', headers=owner).json()
    assert history['claims'][0]['id'] == claim['id']
    assert history['claims'][0]['paper_title'] == paper['title']
    assert history['experiments'][0]['id'] == experiment['id']
    assert history['experiments'][0]['latest_run_id'] is None
    assert history['runs'] == []  # A plan/report is not an execution.
    assert history['reports'][0]['run_id'] is None
    assert history['reports'][0]['download_url'] == report['download_url']
    assert restarted.get(report['download_url'], headers=owner).content.startswith(b'%PDF-')
    assert restarted.get('/dashboard', headers=owner).json()['claims'] == 1
    assert restarted.get('/dashboard', headers=other).json()['claims'] == 0
