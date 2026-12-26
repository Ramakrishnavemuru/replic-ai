"""Local teaching fixture. Seeds two artificial papers, findings and data, never approvals."""

import argparse
import os
from getpass import getpass
from pathlib import Path
import secrets
import tempfile

import httpx
import uvicorn
from fastapi.testclient import TestClient


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Seed, check and close without serving"
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="replicai-class-") as directory:
        os.environ.update(
            DATABASE_URL=f"sqlite:///{directory}/demo.db",
            STORAGE_ROOT=directory,
            CHROMA_PERSIST_DIRECTORY=str(Path(directory) / "chroma"),
            APP_ENV="development",
            AUTH_SECRET=secrets.token_urlsafe(32),
            LLM_PROVIDER="none",
            LLM_API_KEY="",
            OPENALEX_API_KEY="",
            LLM_BASE_URL="http://127.0.0.1:11434",
            VISION_MODEL="",
            RESEARCH_VECTORS="false",
            ENABLE_GRAPHRAG="false",
            NEO4J_PASSWORD="",
            LAB_IMAGE_ID="",
            AGENT_SCHEDULER="true",
            EXPERIMENT_RUNNER="disabled",
            ALLOWED_ORIGINS="http://127.0.0.1:5186",
        )
        from backend.app.main import app, create_app
        from backend.tests.phase_fixture import configure, pdf
        from backend.tests.test_research import scholar, indexed, ok
        from backend.tests.test_intelligence import AUTH, P, W, upload, wait
        from backend.tests.test_agents import second
        from backend.tests.test_portfolio import first_half

        def setup(server):
            configure(server)
            server.state.discovery.transport = httpx.MockTransport(scholar)
            return server

        email = "demo@example.org"
        password = (
            secrets.token_urlsafe(18)
            if args.check
            else getpass("Choose a temporary demo password (12+ characters): ")
        )
        credentials = dict(email=email, password=password)
        with TestClient(setup(app)) as c:
            ok(c.post(AUTH + "/register", json=credentials))
            ok(c.post(AUTH + "/login", json=credentials))
            w = ok(
                c.post(
                    W,
                    json={
                        "name": "Synthetic classroom study",
                        "topic": "Controlled extraction and discovery. Synthetic evidence only.",
                    },
                )
            )["id"]
            pid = ok(upload(c, f"{W}/{w}", pdf()))["items"][0]["id"]
            wait(c, pid)
            indexed(c, pid)
            claim = ok(c.get(f"{P}/{pid}/claims"))["items"][0]["claim_id"]
            meta = dict(workspace_id=w, paper_id=pid, claim_id=claim)
            first_half(c, meta, [pid, second(c, meta)])
        server = setup(create_app(os.environ["DATABASE_URL"], Path(directory)))
        if args.check:
            with TestClient(server) as c:
                ok(c.post(AUTH + "/login", json=credentials))
                assert ok(c.get("/api/v1/overview"))["stats"]["indexed"] == 2
                print("Verified synthetic workspace and restart")
        else:
            print(
                f"Demo user {email}. Controlled providers. Saved runs are separate. Temporary workspace expires on exit."
            )
            uvicorn.run(server, host="127.0.0.1", port=8016, access_log=False)


if __name__ == "__main__":
    main()
