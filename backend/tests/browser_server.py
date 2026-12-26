"""Isolated Playwright server. Only ever imports the controlled test transport here."""

import tempfile
import os
from pathlib import Path
import uvicorn


def main():
    with tempfile.TemporaryDirectory() as directory:
        os.environ.update(
            DATABASE_URL=f"sqlite:///{directory}/browser.db",
            STORAGE_ROOT=directory,
            CHROMA_PERSIST_DIRECTORY=str(Path(directory) / "chroma"),
            ENABLE_GRAPHRAG="false",
            RESEARCH_VECTORS=os.getenv("TEST_VECTORS", "false"),
            OPENALEX_API_KEY="",
            VISION_MODEL="",
            SCHOLARLY_PROVIDERS="crossref,arxiv,openalex",
            APP_ENV="development",
            LLM_PROVIDER="none",
            LLM_API_KEY="",
            ALLOWED_ORIGINS="http://127.0.0.1:5186",
        )
        from backend.app.main import app
        from backend.tests.phase_fixture import configure

        import httpx
        from backend.tests.test_research import scholar

        app.state.discovery.transport = httpx.MockTransport(scholar)
        configure(app)
        import subprocess
        import sys

        worker = None
        if os.getenv("RUN_LAB_INTEGRATION") == "1":
            worker = subprocess.Popen([sys.executable, "-m", "backend.app.intelligence.worker"])
        try:
            uvicorn.run(app, host="127.0.0.1", port=8016, log_level="warning")
        finally:
            if worker:
                worker.terminate()
                worker.wait(timeout=10)


if __name__ == "__main__":
    main()
