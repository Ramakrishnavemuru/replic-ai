"""Opt-in real local inference on two deterministic fixture PDFs. Print results as JSON."""

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
import tempfile
import time

from fastapi.testclient import TestClient
import httpx

from backend.tests.phase_fixture import pdf, QUOTE

BASE = "http://127.0.0.1:11654"
MODEL = "qwen2.5:0.5b"


def main():
    with tempfile.TemporaryDirectory() as folder:
        os.environ.update(
            DATABASE_URL=f"sqlite:///{folder}/fixture.db",
            STORAGE_ROOT=f"{folder}/storage",
            CHROMA_PERSIST_DIRECTORY=f"{folder}/chroma",
            APP_ENV="development",
            RESEARCH_VECTORS="false",
            ENABLE_GRAPHRAG="false",
            AGENT_SCHEDULER="false",
            LLM_PROVIDER="ollama",
            LLM_MODEL=MODEL,
            LLM_API_KEY="",
            OPENALEX_API_KEY="",
            NEO4J_PASSWORD="",
            VISION_MODEL="",
            LLM_BASE_URL=BASE,
            LLM_TEMPERATURE="0",
            LLM_COMPACT="true",
            LLM_RETRIES="0",
            LLM_MAX_TOKENS="1024",
        )
        from backend.app.main import app
        from backend.tests.test_intelligence import W, P, upload, login
        from backend.tests.test_research import indexed, ok

        with httpx.Client(base_url=BASE, trust_env=False) as client:
            tags = client.get("/api/tags").raise_for_status().json()["models"]
            digest = next(t["digest"] for t in tags if t["name"] == MODEL)
        result = dict(
            started_at=datetime.now(timezone.utc).isoformat(),
            model=MODEL,
            digest=digest,
            mode="compact",
            temperature=0,
            max_tokens=1024,
            scope="Synthetic pages only. Model selects passages. Server resolves quotations and numbers.",
            cases=[],
        )
        with TestClient(app) as c:
            login(c)
            wid = ok(c.post(W, json={"name": "Local extraction fixture"}))["id"]
            for score in (94, 89):
                source = pdf(f"Synthetic Trial {score}", score=score)
                started = time.monotonic()
                pid = ok(upload(c, f"{W}/{wid}", source))["items"][0]["id"]
                while time.monotonic() - started < 140:
                    status = ok(c.get(f"{P}/{pid}/status"))["status"]
                    if status in ("completed", "failed", "partially_completed"):
                        break
                    time.sleep(0.2)
                else:
                    raise TimeoutError("Paper processing timed out")
                rows = ok(c.get(f"{P}/{pid}/claims"))["items"]
                expected = QUOTE.replace("94", str(score))
                found = any(
                    r["reported_value"] == score
                    and r["unit"] == "percent"
                    and any(
                        ref["page_number"] == 2 and expected in ref["evidence_text"]
                        for ref in r["source_references"]
                    )
                    for r in rows
                )
                result["cases"].append(
                    dict(
                        pdf_sha256=sha256(source).hexdigest(),
                        status=status,
                        seconds=round(time.monotonic() - started, 4),
                        expected=expected,
                        page=2,
                        found=found,
                        indexed=indexed(c, pid)["status"] if status != "failed" else None,
                        claims=rows,
                    )
                )
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
