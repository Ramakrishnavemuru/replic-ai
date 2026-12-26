import json
import time
import httpx
import pytest
from sqlalchemy import select, func
from fastapi.testclient import TestClient
from backend.app.main import create_app
from backend.app.intelligence import chunking, discovery, comparison, network, research_search
from backend.app.intelligence.research_models import Chunk
from backend.app.rag.retrieval import terms
from backend.tests.test_intelligence import A, W, P, login, upload, wait
from backend.tests.phase_fixture import configure, pdf
from backend.tests.test_rag import FakeEmbeddings
from backend.tests.research_benchmark import metrics


def ok(response):
    assert response.is_success, response.text
    return response.json() if response.content else None


def indexed(c, pid):
    for _ in range(300):
        result = ok(c.get(f"{P}/{pid}/index-status"))
        if result["status"] in ("completed", "partially_indexed"):
            return result
        if result["status"] == "failed":
            raise AssertionError(result)
        time.sleep(0.05)
    raise AssertionError(result)


def scholar(request):
    return httpx.Response(
        200,
        json={
            "message": {
                "items": [
                    dict(
                        title=[title],
                        DOI="10.1234/" + str(i),
                        published={"date-parts": [[2024]]},
                        author=[{"family": "Tester"}],
                    )
                    for i, title in enumerate(["Synthetic discovery", "Synthetic research"])
                ]
            }
        },
    )


@pytest.fixture()
def research(tmp_path, monkeypatch):
    monkeypatch.setenv("ENABLE_GRAPHRAG", "false")
    app = create_app(f"sqlite:///{tmp_path}/test.db", tmp_path / "s")
    app.state.rag["settings"].research_vectors = True
    app.state.vectors.embeddings = FakeEmbeddings()
    app.state.discovery.transport = httpx.MockTransport(scholar)
    configure(app)
    with TestClient(app) as c:
        login(c)
        w = ok(c.post(W, json={"name": "Research"}))["id"]
        ids = [
            ok(upload(c, W + "/" + str(w), pdf(f"Synthetic Research {score}", score=score)))[
                "items"
            ][0]["id"]
            for score in (94, 89)
        ]
        for pid in ids:
            wait(c, pid)
            assert indexed(c, pid)["vector_ready"]
        yield c, w, ids


def test_boundaries_routing_metrics():
    assert {"resnet-50", "svm", "xgboost", "f1-score"} <= set(
        terms("ResNet-50 SVM XGBoost F1-score")
    )
    blocks = [
        (1, "accuracy was 98.95 percent across tests."),
        (2, "Other measurements follow here."),
    ]
    chunks = list(chunking.windows(blocks, 3, 1))
    assert "98.95 percent" in chunks[0][1]
    assert chunks == list(chunking.windows(blocks, 3, 1))
    assert research_search.route("Which papers share a dataset?", "automatic").method == "graph"
    assert research_search.route("SVM", "automatic").method == "keyword"
    assert research_search.route("methods and results", "automatic").parts == ["methods", "results"]
    assert metrics(["b", "a"], {"a"}, 2)["mrr"] == 0.5
    assert comparison.normalize("accuracy", 0.94, "") == comparison.normalize(
        "accuracy", 94, "percent"
    )
    assert comparison.normalize("training time", 500, "ms") == (0.5, "s")
    assert comparison.normalize("accuracy", 94, "") == (None, None)
    conditions = {k: ["same"] for k in comparison.CONDITIONS}
    value = dict(metric="accuracy", normalized_unit="%")
    assert (
        comparison.assess(conditions, conditions, value, value)["status"] == "directly_comparable"
    )
    assert (
        comparison.assess(conditions, conditions, value, dict(value, metric="macro f1"))["status"]
        == "not_directly_comparable"
    )
    assert (
        comparison.assess(conditions, dict(conditions, preprocessing=["other"]), value, value)[
            "status"
        ]
        == "comparable_with_qualifications"
    )
    assert (
        comparison.assess({}, {}, value, value)["status"] == "insufficient_experimental_information"
    )


def test_retrieval_and_citations(research, monkeypatch):
    c, w, ids = research

    def query(mode, q="accuracy", **extra):
        return ok(c.post(A + "/retrieval/" + mode, json=dict(workspace_id=w, query=q, **extra)))

    for mode in ("keyword", "vector", "hybrid", "automatic", "graph"):
        result = query(mode, paper_ids=ids[:1])
        assert result["citations"] and all(e["paper_id"] == ids[0] for e in result["evidence"])
        if mode == "graph":
            assert "unavailable" in str(result["warnings"])
        if mode == "hybrid":
            assert "rrf" in result["trace"]["methods"]
    assert query("keyword", content_types=["table"])["citations"][0]["columns"] == [
        "Method",
        "Accuracy",
    ]
    assert query("keyword", "diagram", content_types=["figure_caption"])["citations"][0][
        "figure_id"
    ]
    hit = query("keyword", content_types=["scientific_claim"])["evidence"][0]
    assert {e["claim_id"] for e in query("vector", claim_id=hit["claim_id"])["evidence"]} == {
        hit["claim_id"]
    }
    missing = query("corrective", "Zyxxyz impossible")
    assert missing["trace"]["retries"] == 2 and missing["evidence_status"] == "insufficient"

    def fake(request):
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "passages": [
                                        dict(chunk_id="spoof", quote="Invented 55% accuracy")
                                    ]
                                }
                            )
                        }
                    }
                ]
            },
        )

    c.app.state.rag["llm"].transport = httpx.MockTransport(fake)
    assert "Invented" not in str(query("hybrid"))
    monkeypatch.setattr(c.app.state.rag["retrieval"].reranker, "rank", lambda *args: 1 / 0)
    assert query("hybrid", rerank=True)["trace"]["reranker"] == "fallback"
    thread = ok(c.post(A + "/research/conversations", json=dict(workspace_id=w, title="New")))
    url = A + "/research/conversations/" + str(thread["id"])
    message = ok(c.post(url + "/messages", json=dict(query="accuracy")))
    assert ok(c.get(url))["total"] == 1
    assert (
        ok(c.get(A + "/research/messages/" + str(message["message_id"]) + "/citations"))
        == message["citations"]
    )
    response = c.post(url + "/messages?stream=true", json={"query": "accuracy"})
    assert response.is_success
    events = [json.loads(line)["event"] for line in response.iter_lines()]
    assert events[0] == "evidence" and "statement" in events and events[-1] == "saved"
    ok(c.delete(url))
    assert c.get(url).status_code == 404


def test_index_graph_versions_and_deletion(research):
    c, w, ids = research
    url = P + "/" + str(ids[0])
    initial = ok(c.get(url + "/chunks"))
    assert all(r["source_element_ids"] for r in initial["items"])
    ok(c.post(url + "/reindex"))
    assert indexed(c, ids[0])["details"]["encoded"] == 0
    assert [r["id"] for r in initial["items"]] == [
        r["id"] for r in ok(c.get(url + "/chunks"))["items"]
    ]
    graph = ok(c.get(url + "/graph"))
    assert "Dataset" in graph["types"] and "Scientific Claim" in graph["types"]
    assert all(e["chunk_id"] in graph["evidence"] for e in graph["edges"])
    assert len(ok(c.get(f"{W}/{w}/graph?limit=3"))["nodes"]) <= 3
    assert c.get(f"{W}/{w}/graph?limit=101").status_code == 422
    ok(c.patch(url, json={"title": "Updated title"}))
    assert indexed(c, ids[0])["source_version"] == 2
    assert ok(c.get(url + "/chunks"))["items"][0]["paper_title"] == "Updated title"
    cfg = c.app.state.rag["settings"]
    cfg.embedding_revision = "different"
    assert indexed_status(c, url) == "outdated"
    cfg.embedding_revision = "main"
    ok(c.delete(url))
    with c.app.state.SessionLocal() as s:
        assert not s.scalar(select(func.count()).select_from(Chunk).where(Chunk.paper_id == ids[0]))
    assert not c.app.state.vectors.collection().get(where={"paper_id": ids[0]})["ids"]
    ok(c.delete(f"{W}/{w}"))
    assert c.app.state.vectors.collection().count() == 0


def indexed_status(c, url):
    return ok(c.get(url + "/index-status"))["status"]


def test_comparison_gaps_discovery_and_authorization(research):
    c, w, ids = research
    body = dict(workspace_id=w, paper_ids=ids)
    root = A + "/comparisons"
    url = root + "/" + ok(c.post(root, json=body))["id"]
    result = ok(c.post(url + "/run"))
    assert result["conflicts"] and len(result["conflicts"][0]["supporting_evidence"]) == 2
    assert result["assessments"][0]["status"] == "insufficient_experimental_information"
    for fmt in ["csv", "json", "markdown", "pdf"]:
        res = c.get(url + "/export?format=" + fmt)
        assert res.is_success and res.content
    gap = A + "/research-gaps"
    analysis = ok(c.post(gap + "/analyze", json=body))
    g = analysis["items"][0]
    assert g["supporting_evidence"] and g["research_scope"] == "Selected paper collection"
    g_url = gap + "/" + g["id"]
    ok(c.patch(g_url, json={"description": "Investigate external validation", "saved": True}))
    assert ok(c.post(g_url + "/review", json={"status": "accepted"}))["review_status"] == "accepted"
    assert len(ok(c.get(g_url))["history"]) == 2
    assert ok(c.get(gap + f"/export?workspace_id={w}&saved=true"))["total"] == 1
    query = A + f"/discovery/search?workspace_id={w}&q=Synthetic&provider=crossref"
    x = ok(c.get(query))["items"][0]
    assert x["open_access"] is None and x["citation_count"] is None
    assert x["id"] == ok(c.get(query))["items"][0]["id"]
    ext = A + "/discovery/papers/" + x["id"]
    ok(c.post(ext + "/save"))
    assert c.post(ext + "/import").status_code == 422
    assert ok(c.get(ext + "/related"))[0]["reasons"]
    entity = ok(c.get(f"{W}/{w}/graph"))["nodes"][0]["id"]
    ok(c.post(A + "/auth/logout"))
    login(c, "other@example.org")
    other = ok(c.post(W, json={"name": "Other"}))["id"]
    for path in (
        url,
        url + "/results",
        url + "/conflicts",
        url + "/export",
        g_url,
        ext,
        query,
        f"{W}/{w}/graph",
        f"{P}/{ids[0]}/chunks",
        A + f"/graph/entities/{entity}?workspace_id={other}",
    ):
        assert c.get(path).status_code == 404, path
    for path, data in [
        (root, body),
        (root, dict(body, workspace_id=other)),
        (A + "/retrieval/hybrid", dict(body, query="accuracy")),
        (A + "/retrieval/graph", dict(body, workspace_id=other, query="accuracy")),
        (A + "/graph/search", body),
        (gap + "/analyze", body),
    ]:
        assert c.post(path, json=data).status_code == 404


def test_scholarly_and_traversal_limits():
    arxiv = b"<feed><entry><id>https://arxiv.org/abs/1234.00001</id><title>Synthetic</title><published>2023-01</published></entry></feed>"
    assert next(discovery.decode("arxiv", arxiv))["open_access"]
    raw = json.dumps(
        dict(
            results=[
                dict(
                    id="x",
                    doi="https://doi.org/10.1111/SYN",
                    title="Synthetic",
                    abstract_inverted_index={"word": [1], "first": [0]},
                    primary_location=dict(landing_page_url="javascript:bad"),
                )
            ]
        )
    )
    row = next(discovery.decode("openalex", raw))
    assert row["abstract"] == "first word" and row["source_url"].startswith("https:")
    assert discovery.identity(row) == discovery.identity(dict(row, provider="crossref"))
    with pytest.raises(Exception):
        network.traverse(None, 1, 1, [], "q", 5)


def test_populated_upgrade(tmp_path):
    from alembic import command
    from alembic.config import Config
    from backend.app import db
    from sqlalchemy import text

    engine = db.make_engine(f"sqlite:///{tmp_path}/migration.db")
    cfg = Config("alembic.ini")
    with engine.begin() as c:
        cfg.attributes["connection"] = c
        command.upgrade(cfg, "0001_foundation")
        c.execute(
            text(
                "INSERT INTO users VALUES (10,'synthetic@example.org','disabled',CURRENT_TIMESTAMP)"
            )
        )
        c.execute(text("INSERT INTO projects VALUES (10,10,'Synthetic',CURRENT_TIMESTAMP)"))
        c.execute(
            text(
                "INSERT INTO papers (id,project_id,title,filename,storage_path,sha256,pages,fixture,created_at) VALUES (10,10,'Trial','trial.pdf','synthetic','abc',1,true,CURRENT_TIMESTAMP)"
            )
        )
        c.execute(
            text(
                "INSERT INTO paper_pages (paper_id,number,text) VALUES (10,1,'Prior synthetic content')"
            )
        )
    db.upgrade(engine)
    db.upgrade(engine)
    with engine.begin() as c:
        assert c.scalar(text("SELECT version_num FROM alembic_version")) == "0005_operations"
        assert (
            c.scalar(text("SELECT text FROM paper_pages WHERE paper_id=10"))
            == "Prior synthetic content"
        )
        assert c.scalar(text("SELECT count(*) FROM research_chunks")) == 0
        assert not c.execute(text("PRAGMA foreign_key_check")).all()


def test_provider_backoff_and_failures():
    from backend.app.rag.config import Settings

    provider = discovery.Discovery(Settings(discovery_retries=1))
    log = []

    def fake(request):
        log.append(1)
        return httpx.Response(503 if len(log) == 1 else 429, headers={"Retry-After": "8"})

    provider.transport = httpx.MockTransport(fake)
    with pytest.raises(ValueError, match="Rate limited"):
        provider.fetch("crossref", {"query": "synthetic"})
    with pytest.raises(ValueError, match="Rate limited"):
        provider.fetch("crossref", {"query": "synthetic"})
    assert len(log) == 2


def test_claim_update_reindexes_and_import_protections(research, monkeypatch):
    c, w, ids = research
    url = P + "/" + str(ids[0])
    claim = next(
        r for r in ok(c.get(url + "/chunks"))["items"] if r["content_type"] == "scientific_claim"
    )
    ok(
        c.post(
            A + "/claims/" + claim["attributes"]["claim_id"] + "/review",
            json={"review_status": "rejected"},
        )
    )
    indexed(c, ids[0])
    assert not ok(c.get(url + "/chunks?content_type=scientific_claim"))["items"]
    service = c.app.state.discovery

    def fixture(request):
        return httpx.Response(
            200,
            json={
                "results": [
                    dict(
                        id="https://openalex.org/W100",
                        title="Trial three",
                        open_access=dict(is_oa=True),
                        best_oa_location=dict(pdf_url="https://example.org/test.pdf"),
                    )
                ]
            },
        )

    service.transport = httpx.MockTransport(fixture)
    item = ok(c.get(A + f"/discovery/search?workspace_id={w}&provider=openalex&q=Trial"))["items"][
        0
    ]
    path = A + "/discovery/papers/" + item["id"]
    requests = []

    def fetch(url, limit):
        requests.append(url)
        return pdf("Third")

    monkeypatch.setattr(discovery.imports, "fetch", fetch)
    imported = ok(c.post(path + "/import"))
    assert requests == ["https://example.org/test.pdf"]
    wait(c, imported["id"])
    indexed(c, imported["id"])
    ok(c.post(path + "/save?action=exclude"))
    assert (
        ok(c.get(A + f"/discovery/search?workspace_id={w}&provider=openalex&q=Trial"))["items"]
        == []
    )


def test_live_research_graph(tmp_path):
    import os

    if os.environ.get("RUN_NEO4J_INTEGRATION") != "1":
        pytest.skip("Live Neo4j disabled")
    app = create_app(f"sqlite:///{tmp_path}/graph.db", tmp_path / "storage")
    graph = app.state.rag["graph"]
    with TestClient(app) as c:
        configure(app)
        login(c)
        w = ok(c.post(W, json={"name": "Synthetic graph"}))["id"]
        pid = ok(upload(c, W + "/" + str(w), pdf()))["items"][0]["id"]
        wait(c, pid)
        assert indexed(c, pid)["graph_ready"]
        hits = network.traverse(graph, 1, w, [pid], "Example Set", 10)
        assert hits
        assert not network.traverse(graph, 2, w, [pid], "Example Set", 10)
        assert not network.traverse(graph, 1, w, [pid + 1], "Example Set", 10)
        assert not network.traverse(graph, 1, w + 1, [pid], "Example Set", 10)
        result = ok(c.post(A + "/retrieval/graph", json=dict(workspace_id=w, query="Example Set")))
        assert "neo4j" in result["trace"]["methods"] and any(
            e["relationships"] for e in result["evidence"]
        )
        ok(c.delete(P + "/" + str(pid)))
        assert not network.traverse(graph, 1, w, [pid], "Example Set", 10)
        pid = ok(upload(c, W + "/" + str(w), pdf("Second")))["items"][0]["id"]
        wait(c, pid)
        assert indexed(c, pid)["graph_ready"]
        ok(c.delete(W + "/" + str(w)))
        assert not network.traverse(graph, 1, w, [pid], "Example Set", 10)


def test_numeric_conflict_safeguards_and_comparison_edit(research):
    c, w, ids = research
    body = dict(workspace_id=w, paper_ids=ids)
    url = A + "/comparisons/" + ok(c.post(A + "/comparisons", json=body))["id"]
    result = ok(c.post(url + "/run"))
    assert result["conflicts"][0]["category"] == "insufficient_evidence_for_comparison"
    assert (
        ok(c.patch(url, json=dict(paper_ids=ids[::-1], categories=["datasets"])))["paper_ids"]
        == ids[::-1]
    )
    assert all(r["category"] == "datasets" for r in ok(c.post(url + "/run"))["matrix"])
    assert "Example Set" in ok(c.get(f"{P}/{ids[0]}/search-terms"))
    # A report with this paper must be explicitly removed before its source.
    assert c.delete(f"{P}/{ids[1]}").status_code == 409
    assert ok(c.get(url))["paper_ids"] == ids[::-1]
    ok(c.delete(url))
    assert c.get(url).status_code == 404
    ok(c.delete(f"{P}/{ids[1]}"))


def test_caption_vision_and_unsupported_model_values(research):
    c, w, ids = research
    rag = c.app.state.rag
    rag["settings"].vision_model = "controlled-vision"

    def vision(request):
        payload = json.loads(request.content)
        assert payload["model"] == "controlled-vision"
        assert payload["messages"][1]["content"][1]["image_url"]["url"].startswith(
            "data:image/png;base64,"
        )
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps({"description": "Blue rectangle on the left"})
                        }
                    }
                ]
            },
        )

    rag["llm"].transport = httpx.MockTransport(vision)
    url = f"{P}/{ids[0]}"
    ok(c.post(url + "/index"))
    indexed(c, ids[0])
    row = ok(c.get(url + "/chunks?content_type=figure_description"))["items"][0]
    assert row["attributes"]["inferred"]
    hit = ok(
        c.post(
            A + "/retrieval/keyword",
            json=dict(workspace_id=w, query="Blue rectangle", content_types=["figure_description"]),
        )
    )
    assert not hit["citations"] and hit["evidence"][0]["inferred"]


def test_graph_alias_identity_and_inferred_provenance():
    from backend.app.intelligence.entities import enrich

    def item(idx, content):
        r = Chunk(
            id=str(idx),
            paper_id=idx,
            owner_id=1,
            workspace_id=1,
            source_version=1,
            paper_title="Trial " + str(idx),
            page_start=1,
            content_type="text",
            content=content,
            attributes={},
        )
        enrich(r)
        return r

    nodes, edges = network.projection(
        [
            item(1, "Algorithm: RF; Dataset: Set v1"),
            item(2, "Algorithm: Random Forest; Dataset: Set v2"),
        ]
    )
    assert len([v for v in nodes.values() if v["type"] == "Algorithm"]) == 1
    assert len([v for v in nodes.values() if v["type"] == "Dataset"]) == 2
    assert all(e["source_version"] and e["chunk_id"] and e["method"] for e in edges)
