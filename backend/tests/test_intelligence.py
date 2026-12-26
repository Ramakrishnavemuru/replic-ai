from datetime import timedelta
import json
import shutil
import socket
import time
import httpx
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import inspect, select, text
from pydantic import ValidationError

from backend.app import db
from backend.app.main import create_app
from backend.app.intelligence import claims, imports, parser, security
from backend.app.intelligence.config import Config
from backend.app.intelligence.models import Job
from backend.tests.phase_fixture import configure, pdf, payload, QUOTE, ABSTRACT

A = "/api/v1"
W = A + "/workspaces"
P = A + "/papers"
C = A + "/claims"
AUTH = A + "/auth"


def login(c, email="one@example.com"):
    auth = dict(email=email, password="secure test password")
    assert c.post(AUTH + "/register", json=auth).status_code == 201
    response = c.post(AUTH + "/login", json=auth)
    assert response.status_code == 200
    assert "HttpOnly" in response.headers["set-cookie"]
    assert "token" not in response.text
    return auth


@pytest.fixture
def lab(tmp_path):
    app = create_app(f"sqlite:///{tmp_path}/test.db", tmp_path / "store")
    with TestClient(app) as c:
        login(c)
        w = c.post(W, json=dict(name="Testing", topic="Biased samples", tags=["qa"])).json()
        yield c, W + "/" + str(w["id"])


def upload(c, w, content):
    return c.post(
        w + "/papers/upload", files={"files": ("../../outside.pdf", content, "application/pdf")}
    )


def wait(c, id):
    for _ in range(180):
        r = c.get(f"{P}/{id}/status").json()
        if r["status"] in ("completed", "failed", "partially_completed"):
            return r
        time.sleep(0.075)
    raise AssertionError(r)


def test_auth_session_rotation_expiry_and_errors(tmp_path):
    app = create_app(f"sqlite:///{tmp_path}/auth.db", tmp_path)
    with TestClient(app) as c:
        r = c.get(W)
        assert r.status_code == 401 and r.headers["x-request-id"] == r.json()["request_id"]
        assert c.get("/ready").json()["database"]
        data = login(c)
        assert c.get(AUTH + "/me").json()["email"] == data["email"]
        assert c.post(AUTH + "/register", json=data).status_code == 409
        assert (
            c.post(AUTH + "/login", json={**data, "password": "different password"}).status_code
            == 401
        )
        assert (
            c.post(W, headers={"Origin": "https://evil.invalid"}, json={"name": "bad"}).status_code
            == 403
        )
        old = c.cookies[security.COOKIE]
        assert c.post(AUTH + "/refresh").status_code == 200
        assert old != c.cookies[security.COOKIE]
        assert c.get(W, headers={"Cookie": security.COOKIE + "=" + old}).status_code == 401
        assert c.post(AUTH + "/logout").status_code == 200
        assert c.get(W).status_code == 401
        c.post(AUTH + "/login", json=data)
        with app.state.SessionLocal() as s:
            assert s.scalar(select(db.User)).password_hash.startswith("$argon2id$")
            s.scalar(select(db.Session)).expires_at = db.now() - timedelta(hours=1)
            s.commit()
        assert c.get(W).status_code == 401
        assert (
            "password"
            not in c.post(
                AUTH + "/register", json={"email": "bad", "password": data["password"]}
            ).text
        )
        assert c.get("/openapi.json").status_code == 200
        assert any(c.post(AUTH + "/login", json={}).status_code == 429 for _ in range(25))


def test_workspace_crud_and_idor(lab):
    c, w = lab
    assert c.get(W + "?q=biased").json()["total"] == 1
    assert (
        c.patch(w, json={"description": "updated", "tags": ["ml"]}).json()["description"]
        == "updated"
    )
    assert c.patch(w, json={"name": "   "}).status_code == 422
    assert c.get(w).json()["tags"] == ["ml"]
    other = TestClient(c.app)
    login(other, "other@example.com")
    for method in ("GET", "DELETE", "PATCH"):
        assert other.request(method, w, json={"name": "attempt"}).status_code == 404
    assert upload(other, w, pdf()).status_code == 404
    assert c.delete(w).status_code == 204
    assert c.get(w).status_code == 404


def test_pdf_batch_artifacts_and_access(lab, tmp_path):
    c, w = lab
    data = pdf()
    r = c.post(
        w + "/papers/upload",
        files=[
            ("files", ("../main.pdf", data)),
            ("files", ("second.pdf", pdf("Extra"))),
            ("files", ("bad.pdf", b"text")),
        ],
    )
    assert r.status_code == 202, r.text
    assert len(r.json()["items"]) == 2 and len(r.json()["errors"]) == 1
    assert upload(c, w, data).status_code == 409
    status = wait(c, 1)
    assert status["status"] == "completed", status
    assert wait(c, 2)["status"] == "completed"
    assert status["duration_ms"] > 0
    assert {"parsing", "queued", "uploaded", "extracting_metadata"} <= {
        e["status"] for e in status["events"]
    }
    p = P + "/1"
    paper = c.get(p).json()
    assert paper["filename"] == "main.pdf" and not (tmp_path / "main.pdf").exists()
    assert (
        paper["pages"] == 2
        and paper["authors"] == ["Test Author"]
        and ABSTRACT in paper["abstract"]
    )
    assert "storage_path" not in paper
    assert c.get(p + "/download").content == data
    assert c.get(p + "/preview/2").content.startswith(b"\x89PNG")
    assert c.get(p + "/analysis").json()["status"] == "configuration_required"
    assert c.get(p + "/readiness").json()["available"] >= 3
    assert c.get(p + "/sections").json()["items"][1]["section"] == "Abstract"
    page = c.get(p + "/pages?offset=1&limit=1").json()["items"][0]
    assert QUOTE in page["text"] and page["elements"][0]["section"] == "Results"
    table = c.get(p + "/tables").json()["items"][0]
    assert (
        table["page_number"] == 2 and table["rows"][0][1] == "94%" and "Table 1" in table["caption"]
    )
    csv = f"/tables/{table['id']}/csv"
    assert "'=Example" in c.get(p + csv).text
    figure = c.get(p + "/figures").json()["items"][0]
    assert "path" not in figure and "Synthetic diagram" in figure["caption"]
    image = f"/figures/{figure['id']}/image"
    assert c.get(p + image).content.startswith(b"\x89PNG")
    assert c.get(P + "/2" + image).status_code == 404
    assert (
        c.patch(
            p, json={"doi": "https://doi.org/10.1234/TesT", "tags": ["focus"], "year": 2022}
        ).json()["doi"]
        == "10.1234/test"
    )
    assert c.patch(P + "/2", json={"doi": "10.1234/test"}).status_code == 409
    assert c.get(w + "/papers?tag=focus&q=author&sort=year").json()["total"] == 1
    assert c.get(P + "?q=10.1234").json()["total"] == 1
    assert c.get(A + "/dashboard").json()["completed"] == 2
    other = TestClient(c.app)
    login(other, "other@example.com")
    for suffix in (
        "",
        "/download",
        "/status",
        "/pages",
        "/sections",
        "/tables",
        "/figures",
        image,
        csv,
        "/preview/1",
        "/analysis",
        "/claims",
        "/readiness",
    ):
        assert other.get(p + suffix).status_code == 404
    assert other.delete(p).status_code == 404
    assert other.post(p + "/retry").status_code == 404
    assert other.get(P).json()["total"] == 0
    assert c.delete(p).status_code == 204
    assert c.get(p + "/download").status_code == 404
    assert c.delete(w).status_code == 204
    assert not list(tmp_path.rglob("*.png")) and not list(tmp_path.rglob("*.pdf"))


def test_limits_password_and_traversal(lab, tmp_path):
    c, w = lab
    assert upload(c, w, b"not pdf").status_code == 422
    assert upload(c, w, b"%PDF-1.5\ncorrupt").status_code == 422
    assert "Password-protected" in upload(c, w, pdf(locked=True)).text
    c.app.state.config.max_pdf_pages = 1
    assert "1 pages" in upload(c, w, pdf()).text
    c.app.state.config.max_upload_mb = 1
    assert upload(c, w, b"%PDF-" + b"x" * 1_000_000).status_code == 413
    with pytest.raises(HTTPException):
        security.confined(tmp_path, tmp_path / "../secrets")


def test_ocr_fallback_then_retry(lab):
    c, w = lab
    c.app.state.config.ocr_enabled = False
    assert upload(c, w, pdf(scan=True)).status_code == 202
    result = wait(c, 1)
    assert result["status"] == "partially_completed" and "OCR unavailable" in result["error"]
    if shutil.which("tesseract"):
        c.app.state.config.ocr_enabled = True
        assert c.post(P + "/1/retry").status_code == 202
        result = wait(c, 1)
        assert result["status"] == "completed", result
        elements = c.get(P + "/1/pages").json()["items"][0]["elements"]
        assert elements[0]["method"] == "native" and elements[1]["method"] == "ocr"
        assert "scanned research" in elements[1]["text"] and elements[1]["confidence"] > 70


@pytest.mark.parametrize(
    "bad",
    [
        "http://127.0.0.1/",
        "file:///etc/hosts",
        "https://user@localhost/a",
        "http://[::1]/",
        "http://169.254.169.254/",
        "http://10.2.3.4/",
        "https://[::ffff:127.0.0.1]/",
        "http://localhost:3000/",
        "http://192.168.1.1/",
        "http://[fd00::1]/",
    ],
)
def test_private_addresses(bad):
    with pytest.raises(HTTPException, match="422"):
        imports.fetch(bad, 1024)


def test_redirect_revalidation_and_mixed_dns(monkeypatch):
    class Redirect:
        status = 302

        def __enter__(self):
            return self

        def __exit__(self, *a):
            pass

        def getheader(self, key):
            return "https://127.0.0.1/secret"

        def request(self, *a, **kw):
            pass

        def getresponse(self):
            return self

        def close(self):
            pass

    original = imports.connect
    monkeypatch.setattr(
        imports,
        "connect",
        lambda p, t: Redirect() if p.hostname == "example.org" else original(p, t),
    )
    with pytest.raises(HTTPException, match="public Internet"):
        imports.fetch("https://example.org/", 10)
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *a, **k: [(0, 0, 0, "", (ip, 443)) for ip in ["8.8.8.8", "10.1.1.1"]],
    )
    with pytest.raises(HTTPException):
        imports.resolve("example.org", 443)


def test_import_doi_arxiv_paywall(lab, monkeypatch):
    c, w = lab
    seen = []

    def get(url, limit):
        seen.append(url)
        if "crossref" in url:
            return json.dumps(
                {
                    "message": {
                        "title": ["Imported title"],
                        "link": [
                            {"content-type": "application/pdf", "URL": "https://example.org/file"}
                        ],
                    }
                }
            ).encode()
        if "paywall" in url:
            return b"<html>sign in</html>"
        return pdf("Synthetic preprint" if "arxiv.org" in url else "Synthetic publisher copy")

    monkeypatch.setattr(imports, "fetch", get)

    def send(url):
        return c.post(w + "/papers/import", json={"url": url})

    assert send("10.1234/example").json()["title"] == "Imported title"
    assert send("https://doi.org/10.1234/EXAMPLE").status_code == 409
    assert send("https://arxiv.org/abs/1234.0001").status_code == 202
    assert seen[-1] == "https://arxiv.org/pdf/1234.0001"
    assert "authorized local copy" in send("https://example.org/paywall").text
    wait(c, 1)
    wait(c, 2)


def test_extraction_review_revisions_and_isolation(lab):
    c, w = lab
    configure(c.app)
    upload(c, w, pdf())
    assert wait(c, 1)["status"] == "completed"
    item = c.get(P + "/1/claims").json()["items"][0]
    path = C + "/" + item["claim_id"]
    assert item["source_references"][0]["section"] == "Results"
    assert c.get(path + "/evidence").json()[0]["evidence_text"] == QUOTE
    assert c.get(P + "/1/analysis").json()["usage"] == [{"total_tokens": 90}]
    assert c.patch(path, json={"verification_status": "verified"}).status_code == 422
    assert c.patch(path, json={"reported_value": 93}).status_code == 422
    assert c.patch(path, json={"claim_text": "A corrected statement"}).json()["edited"]
    for status in ("accepted", "rejected"):
        r = c.post(path + "/review", json={"review_status": status}).json()
        assert r["review_status"] == status and r["verification_status"] == "not_verified"
    assert c.post(P + "/1/claims/extract").status_code == 202
    wait(c, 1)
    assert c.get(C + "?review=rejected").json()["total"] == 1
    assert c.get(C).json()["total"] == 1
    history = c.get(path + "/revisions").json()
    assert history["total"] == 3 and history["original"]["claim_text"] == QUOTE
    other = TestClient(c.app)
    login(other, "two@example.com")
    for suffix in ("", "/evidence", "/revisions"):
        assert other.get(path + suffix).status_code == 404
    assert other.patch(path, json={}).status_code == 404
    assert other.post(path + "/review", json={"review_status": "accepted"}).status_code == 404
    assert other.get(C).json()["total"] == 0


@pytest.mark.parametrize("failure", ["malformed", "rate", "unsupported"])
def test_provider_partial_preserves_pages(lab, failure):
    c, w = lab
    llm = configure(c.app)
    data = payload()
    data["claims"][0]["source_references"][0]["page_number"] = 1
    llm.transport = httpx.MockTransport(
        lambda req: httpx.Response(
            429 if failure == "rate" else 200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(data) if failure == "unsupported" else "bad"
                        }
                    }
                ]
            },
        )
    )
    upload(c, w, pdf())
    assert wait(c, 1)["status"] == "partially_completed"
    assert c.get(C).json()["total"] == 0 and c.get(P + "/1/pages").json()["total"] == 2
    assert c.patch(AUTH + "/preferences", json={"provider": "none"}).status_code == 200
    assert c.post(P + "/1/claims/extract").status_code == 409


def test_schema_config_and_migration(tmp_path):
    with pytest.raises(ValidationError):
        claims.Candidate.model_validate({**payload()["claims"][0], "reported_value": 101})
    with pytest.raises(ValidationError):
        Config(app_env="production", auth_secret="")
    engine = db.make_engine(f"sqlite:///{tmp_path}/legacy.db")
    with engine.begin() as conn:
        conn.execute(
            text(
                "CREATE TABLE users (id INTEGER PRIMARY KEY,email VARCHAR(320),password_hash TEXT,created_at DATETIME)"
            )
        )
        conn.execute(
            text("INSERT INTO users VALUES(81,'preserve@example.com','fixture',CURRENT_TIMESTAMP)")
        )
    db.upgrade(engine)
    db.upgrade(engine)
    with engine.connect() as conn:
        assert "paper_metadata" in inspect(conn).get_table_names()
        assert conn.scalar(text("select id from users")) == 81


def test_restart_after_timeout(lab, monkeypatch):
    c, w = lab
    original = parser.run

    def fail(path, mode, *a, **kw):
        if mode == "parse":
            raise TimeoutError
        return original(path, mode, *a, **kw)

    monkeypatch.setattr(parser, "run", fail)
    upload(c, w, pdf())
    assert wait(c, 1)["status"] == "failed"
    monkeypatch.setattr(parser, "run", original)
    with c.app.state.SessionLocal() as s:
        s.get(Job, 1).status = "parsing"
        s.commit()
    with TestClient(c.app):
        assert wait(c, 1)["status"] == "completed"


def test_compact_model_selects_results_only(lab):
    c, w = lab
    service = configure(c.app)
    service.settings.llm_compact = True

    def handler(req):
        raw = json.loads(req.content)
        passages = json.loads(raw["messages"][1]["content"])["passages"]
        choices = [
            {"passage": item["id"], "claim_type": "performance", "testable": True}
            for item in passages
            if QUOTE in item["text"]
            or item["text"] == "Synthetic Research Study"
            or "=Example" in item["text"]
        ]
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": json.dumps({"facts": [], "claims": choices})}}]
            },
        )

    service.transport = httpx.MockTransport(handler)
    assert c.post(w + "/papers/upload", files={"file": ("file.pdf", pdf())}).status_code == 202
    assert wait(c, 1)["status"] == "completed"
    result = c.get(C).json()
    assert result["total"] == 1
    assert result["items"][0]["reported_value"] == 94
    assert result["items"][0]["source_references"][0]["page_number"] == 2


@pytest.mark.parametrize(
    "provider,host", [("groq", "api.groq.com"), ("gemini", "generativelanguage.googleapis.com")]
)
def test_cloud_adapter_credentials_are_server_only(provider, host):
    from backend.app.rag.llm import LLM
    from backend.app.rag.config import Settings

    def handler(req):
        assert req.url.host == host
        assert req.headers["authorization"] == "Bearer synthetic-secret"
        assert "synthetic-secret" not in str(req.url)
        return httpx.Response(
            200, json={"choices": [{"message": {"content": json.dumps(payload())}}]}
        )

    server = LLM(
        Settings(llm_provider=provider, llm_api_key="synthetic-secret", llm_model="fixture"),
        httpx.MockTransport(handler),
    )
    assert "synthetic-secret" not in json.dumps(server.status())
    result, _ = server.generate(claims.Extraction, claims.TASK, {"pages": {2: QUOTE}})
    assert claims.numeric_support(result.claims[0], [QUOTE])
    assert not claims.numeric_support(
        result.claims[0].model_copy(update={"claim_text": "The result is 95%."}), [QUOTE]
    )
