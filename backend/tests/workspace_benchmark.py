"""Count read statements and latency on an isolated 30-workspace index."""

from time import perf_counter
import statistics
import tempfile
import json
from pathlib import Path
import os
from sqlalchemy import event
from fastapi.testclient import TestClient


def measure():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update(
            DATABASE_URL="sqlite:///" + tmp + "/db",
            STORAGE_ROOT=tmp,
            AGENT_SCHEDULER="false",
            LLM_PROVIDER="none",
        )
        from backend.app.main import app
        from backend.tests.test_intelligence import login, W

        with TestClient(app) as c:
            login(c)
            for i in range(30):
                assert c.post(W, json={"name": f"Workspace {i}"}).is_success
            with app.state.SessionLocal() as s:
                engine = s.get_bind()
            queries = []

            @event.listens_for(engine, "before_cursor_execute")
            def count(conn, cursor, stmt, *args):
                if stmt.startswith("SELECT") and (
                    "projects" in stmt or "workspace" in stmt or "papers" in stmt
                ):
                    queries.append(1)

            times = []
            counts = []
            for i in range(22):
                t = perf_counter()
                queries.clear()
                data = c.get(W).json()
                elapsed = 1000 * (perf_counter() - t)
                assert len(data["items"]) == 30 and all(
                    x["paper_count"] == 0 for x in data["items"]
                )
                if i >= 2:
                    times.append(elapsed)
                    counts.append(len(queries))
            return dict(
                samples=len(times),
                workspaces=30,
                sql_median=statistics.median(counts),
                ms_median=statistics.median(times),
                ms=times,
            )


if __name__ == "__main__":
    Path(os.environ["PERF_OUTPUT"]).write_text(json.dumps(measure(), indent=2))
