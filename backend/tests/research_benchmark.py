"""Run as a module. Synthetic PDFs only, with real installed retrieval models."""

import os
import math
import time
import statistics
import tempfile
import json
from pathlib import Path
from fastapi.testclient import TestClient
from backend.tests.phase_fixture import pdf

TASKS = [
    ("Which dataset was used?", 1, "Dataset name: Example Set"),
    ("What was the random seed?", 1, "Random seed: 27"),
    ("What accuracy was reported?", 2, "accuracy on Example Set"),
    ("What is the figure caption?", 2, "Figure 1. Synthetic diagram"),
    ("Which method is in the accuracy table?", 2, "Method = =Example"),
    (
        "Which papers evaluated a synthetic classifier on Example Set?",
        2,
        "synthetic classifier achieved",
    ),
]
MODES = [
    ("keyword", False),
    ("vector", False),
    ("hybrid", False),
    ("hybrid", True),
    ("graph", False),
    ("automatic", False),
]
K = 3


def metrics(ranks, gold, k=K):
    matches = [int(x in gold) for x in ranks[:k]]

    def dcg(xs):
        return sum(v / math.log2(i + 2) for i, v in enumerate(xs))

    return dict(
        precision=sum(matches) / k,
        recall=sum(matches) / len(gold),
        mrr=1 / (1 + matches.index(1)) if any(matches) else 0,
        ndcg=dcg(matches) / dcg([1] * min(k, len(gold))),
    )


def benchmark(c, w, ids):
    chunks = [row for pid in ids for row in c.get(f"/api/v1/papers/{pid}/chunks").json()["items"]]
    out = {"k": K, "documents": len(ids), "chunks": len(chunks), "methods": {}}
    for mode, rerank in MODES:
        runs = []
        qrels = {}
        rankings = {}
        for q, page, excerpt in TASKS:
            gold = {r["id"] for r in chunks if r["page_start"] == page and excerpt in r["content"]}
            assert gold, (q, [r["content"] for r in chunks])
            res = c.post(
                "/api/v1/retrieval/" + mode,
                json=dict(workspace_id=w, paper_ids=ids, query=q, top_k=K, rerank=rerank),
            )
            assert res.is_success, res.text
            body = res.json()
            trace = body["trace"]
            if mode == "graph" and "neo4j" not in trace["methods"]:
                out["methods"]["graph"] = {"unavailable": "Enable Neo4j and reindex"}
                break
            if rerank:
                assert trace["reranker"] == "cross_encoder", "Reranker unavailable"
            if mode in ("vector", "hybrid", "graph"):
                assert "vector" in trace["methods"], "Vector service unavailable"
            ranks = trace["selected"]
            qrels[q] = {key: 1 for key in gold}
            rankings[q] = {key: K - i for i, key in enumerate(ranks)}
            cited = {r["chunk_id"] for r in body["citations"]}
            valid = sum(
                any(
                    st["chunk_id"] == r["chunk_id"] and st["text"] in r["evidence_text"]
                    for r in body["citations"]
                )
                for st in body["statements"]
            )
            count = len(body["statements"])
            runs.append(
                dict(
                    question=q,
                    context=[
                        e["paper_title"] + " · " + e["evidence_text"] for e in body["evidence"]
                    ],
                    page=page,
                    passage=excerpt,
                    methods=trace["methods"],
                    reranking=trace["reranker"],
                    warnings=body["warnings"],
                    **metrics(ranks, gold),
                    citation_correctness=len(cited & gold) / len(cited) if cited else None,
                    evidence_coverage=len(
                        {r["paper_id"] for r in body["evidence"] if r["chunk_id"] in gold}
                    )
                    / len(ids),
                    quote_faithfulness=valid / count if count else None,
                    answer_completeness=len(
                        {r["paper_id"] for r in body["citations"] if r["chunk_id"] in gold}
                    )
                    / len(ids),
                    retrieval_ms=trace["retrieval_ms"],
                    total_ms=trace["total_ms"],
                )
            )
        if len(runs) != len(TASKS):
            continue
        averages = {
            k: round(statistics.mean(values), 4) if values else None
            for k, v in runs[0].items()
            if (isinstance(v, (int, float)) or v is None) and k != "page"
            for values in [[r[k] for r in runs if r[k] is not None]]
        }
        label = mode + ("_reranked" if rerank else "")
        out["methods"][label] = dict(averages=averages, runs=runs)
        if os.getenv("CHECK_BEIR") == "1":
            from beir.retrieval.evaluation import EvaluateRetrieval

            ndcg, _, recall, precision = EvaluateRetrieval.evaluate(qrels, rankings, [K])
            mrr = EvaluateRetrieval.evaluate_custom(qrels, rankings, [K], metric="mrr")
            checks = {"ndcg": ndcg, "precision": precision, "recall": recall, "mrr": mrr}
            for key, values in checks.items():
                assert math.isclose(next(iter(values.values())), averages[key], abs_tol=0.0001), (
                    key,
                    values,
                    averages,
                )
            out["methods"][label]["beir"] = {k: next(iter(v.values())) for k, v in checks.items()}
        print(label, averages, flush=True)
    return out


def main():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update(
            DATABASE_URL="sqlite:///" + tmp + "/lab.db",
            STORAGE_ROOT=tmp,
            CHROMA_PERSIST_DIRECTORY=tmp + "/vectors",
            LLM_PROVIDER="none",
            RESEARCH_VECTORS="true",
            LLM_API_KEY="",
            VISION_MODEL="",
        )
        from backend.app.main import app
        from backend.tests.test_intelligence import login, upload, wait, W, P

        with TestClient(app) as c:
            login(c)
            w = c.post(W, json={"name": "Synthetic benchmark"}).json()["id"]
            ids = [
                upload(c, W + "/" + str(w), pdf(f"Synthetic Trial {n}", score=n)).json()["items"][
                    0
                ]["id"]
                for n in (94, 89)
            ]
            for pid in ids:
                wait(c, pid)
                for _ in range(300):
                    j = c.get(f"{P}/{pid}/index-status").json()
                    if j["status"] in ("completed", "failed", "partially_indexed"):
                        break
                    time.sleep(0.3)
                print(j, flush=True)
                assert j.get("vector_ready")
            result = benchmark(c, w, ids)
            result["embedding_model"] = j["embedding_model"]
            if os.getenv("BENCHMARK_OLLAMA") == "1":
                from backend.tests.answer_benchmark import compare

                result["generation"] = compare(TASKS, result["methods"])
            result["graph_ready"] = j["graph_ready"]
            result["reranker"] = app.state.rag["settings"].reranker_model
            Path(
                os.environ.get("RESEARCH_BENCHMARK_OUTPUT", "docs/research-benchmark.json")
            ).write_text(json.dumps(result, indent=2) + "\n")
            assert c.delete(W + "/" + str(w)).status_code == 204


if __name__ == "__main__":
    main()
