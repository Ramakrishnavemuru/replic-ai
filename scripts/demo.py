"""Exercise the real HTTP API from PDF upload through report download."""
from __future__ import annotations

import argparse
import json
import sys
import time
import uuid
from pathlib import Path

import httpx


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--in-process", action="store_true", help="Exercise the ASGI app without opening a local port")
    parser.add_argument("--require-execution", action="store_true", help="Fail unless Podman execution completes")
    args = parser.parse_args()
    if args.in_process:
        sys.path.insert(0, str(ROOT))
        from fastapi.testclient import TestClient
        from backend.app.main import create_app
        client = TestClient(create_app(), base_url=args.url)
    else:
        client = httpx.Client(base_url=args.url, timeout=120)

    def request(method, path, **kwargs):
        response = client.request(method, path, **kwargs)
        if response.status_code >= 400:
            raise RuntimeError(f"{method} {path}: {response.status_code} {response.text}")
        return response.json() if response.content and response.headers.get("content-type", "").startswith("application/json") else response

    credentials = {"email": f"demo-{uuid.uuid4().hex[:8]}@example.com", "password": "local demo password 123"}
    request("POST", "/auth/register", json=credentials)
    token = request("POST", "/auth/login", json=credentials)["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    project = request("POST", "/projects", json={"name": "Synthetic Iris verification"})
    sample = ROOT / "sample-data" / "synthetic_iris_claim.pdf"
    with sample.open("rb") as stream:
        paper = request("POST", f"/projects/{project['id']}/papers", files={"file": (sample.name, stream, "application/pdf")})
    assert paper["fixture"], "Trusted sample PDF was not recognized"
    detail = request("GET", f"/papers/{paper['id']}")
    claim = detail["claims"][0]
    evidence = request("GET", f"/projects/{project['id']}/search", params={"q": "Iris accuracy"})["evidence"]
    assert evidence and evidence[0]["paper_id"] == paper["id"]
    graph = request("GET", f"/projects/{project['id']}/graph")
    assert graph["edges"]
    experiment = request("POST", f"/claims/{claim['id']}/experiments")
    approval = request("POST", f"/experiments/{experiment['id']}/approve")
    print(json.dumps({"project": project, "paper": paper, "claim": claim, "evidence": evidence, "graph_nodes": len(graph["nodes"]), "experiment_id": experiment["id"], "approval_id": approval["approval_id"]}, indent=2))

    execution_health = request("GET", "/health")["execution"]
    ready = execution_health["ready"]
    if not ready and args.require_execution:
        raise RuntimeError(f"Podman execution unavailable: {execution_health['reason']}")
    run = None
    if ready:
        started = request("POST", f"/experiments/{experiment['id']}/runs")
        for _ in range(80):
            run = request("GET", f"/runs/{started['run_id']}")
            if run["status"] != "running":
                break
            time.sleep(1)
        if not run or run["status"] != "completed":
            raise RuntimeError(f"Experiment failed: {run}")
        print(json.dumps({"measured_metrics": run["metrics"], "verification": run["verification"]}, indent=2))
    else:
        print("Podman is unavailable. Report will explicitly say execution has not occurred.")
    report = request("POST", f"/experiments/{experiment['id']}/reports")
    response = request("GET", report["download_url"])
    output = ROOT / "data" / "demo-report.pdf"
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(response.content)
    print(f"Report: {output}; run: {run['status'] if run else 'not executed'}")


if __name__ == "__main__":
    main()
