"""Pin the tracked route inventory and protect the report surface against anonymous use."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app


def test_contract_inventory():
    tracked = json.loads(Path("docs/openapi.json").read_text())
    live = app.openapi()
    assert tracked == live
    operations = [op["operationId"] for group in live["paths"].values() for op in group.values()]
    assert len(operations) == len(set(operations))
    for path in [
        "/workflows/{id}/{action}",
        "/approvals/{id}/{action}",
        "/runs/{run_id}/verify",
    ]:
        assert "post" in live["paths"]["/api/v1" + path]


def test_private_portfolio():
    with TestClient(app) as client:
        for route in [
            "overview",
            "evaluations/retrieval",
            "system/legacy-execution",
            "portfolio",
            "portfolio/1/reports/paper/1",
            "portfolio/1/packages/abc",
        ]:
            assert client.get("/api/v1/" + route).status_code == 401, route
        assert client.get("/health").json().keys() == {"status"}
