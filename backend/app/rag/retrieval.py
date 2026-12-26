import math
import re
import time
from collections import Counter
from .schemas import Evidence, RetrievalResult
from .index import IndexUnavailable


def terms(text):
    stop = {
        "the",
        "a",
        "an",
        "is",
        "was",
        "were",
        "what",
        "which",
        "how",
        "of",
        "in",
        "to",
        "and",
        "this",
        "paper",
        "it",
        "its",
        "did",
        "does",
        "for",
        "with",
        "used",
    }
    return [t for t in re.findall(r"[\w]+(?:[-.+/][\w]+)*%?", text.casefold()) if t not in stop]


def bm25(rows, query, top_k):
    docs = [row.get("tokens") or terms(row["text"]) for row in rows]
    df = Counter(t for doc in docs for t in set(doc))
    average = sum(map(len, docs)) / max(1, len(docs))
    hits = []
    for row, doc in zip(rows, docs):
        counts = Counter(doc)
        score = sum(
            math.log(1 + (len(docs) - df[t] + 0.5) / (df[t] + 0.5))
            * counts[t]
            * 2.2
            / (counts[t] + 1.2 * (0.25 + 0.75 * len(doc) / (average or 1)))
            for t in set(terms(query))
            if counts[t]
        )
        if score:
            meta = row["metadata"]
            hits.append(
                Evidence(
                    id=row["id"],
                    paper_id=meta["paper_id"],
                    page=meta["page"],
                    text=row["text"],
                    score=score,
                    title=meta["title"],
                    location=meta["location"],
                )
            )
    return sorted(hits, key=lambda h: (-h.score, h.id))[:top_k]


def fuse(*rankings, top_k=20, constant=60):
    scores, items = {}, {}
    for ranking in rankings:
        for rank, hit in enumerate(ranking, 1):
            scores[hit.id] = scores.get(hit.id, 0) + 1 / (constant + rank)
            items[hit.id] = hit
    return [
        items[key].model_copy(update={"score": scores[key]})
        for key in sorted(scores, key=lambda k: (-scores[k], k))[:top_k]
    ]


class Reranker:
    def __init__(self, settings):
        self.settings = settings
        self.model = None

    def rank(self, query, evidence):
        if not evidence:
            return []
        try:
            if self.model is None:
                import os

                os.environ.setdefault("USE_TF", "0")
                from sentence_transformers import CrossEncoder

                self.model = CrossEncoder(
                    self.settings.reranker_model,
                    device=self.settings.embedding_device,
                    trust_remote_code=False,
                )
            scores = []
            for start in range(0, len(evidence), self.settings.embedding_batch_size):
                scores.extend(
                    self.model.predict(
                        [
                            (query, item.text)
                            for item in evidence[start : start + self.settings.embedding_batch_size]
                        ]
                    )
                )
            return sorted(
                [
                    item.model_copy(update={"score": float(score)})
                    for item, score in zip(evidence, scores)
                ],
                key=lambda x: -x.score,
            )
        except Exception as exc:
            raise IndexUnavailable(
                "Cross-encoder model unavailable; download the model or disable reranking"
            ) from exc


class Retrieval:
    def __init__(self, settings, store, reranker=None, graph=None):
        self.settings, self.store, self.graph = settings, store, graph
        self.reranker = reranker or Reranker(settings)

    def search(self, request, rows, user_id, project_id):
        started = time.perf_counter()
        methods = []
        depth = min(60, request.top_k * 3)
        rankings = []
        if request.mode in ("bm25", "hybrid", "graphrag"):
            rankings.append(bm25(rows, request.query, depth))
            methods.append("bm25")
        if request.mode in ("vector", "hybrid", "graphrag"):
            rankings.append(
                self.store.query(request.query, user_id, project_id, request.paper_ids, depth)
            )
            methods.append("vector")
        if request.mode == "graphrag":
            from .graph import GraphUnavailable

            if self.graph is None:
                raise GraphUnavailable("GraphRAG is unavailable")
            graph_hits = self.graph.retrieve(
                request.query, user_id, project_id, request.paper_ids, depth
            )
            rankings.append(
                [
                    item["evidence"].model_copy(
                        update={
                            "graph_entities": item["entities"],
                            "relationship_path": item["path"],
                        }
                    )
                    for item in graph_hits
                ]
            )
            methods.append("neo4j")
        hits = fuse(*rankings, top_k=depth) if len(rankings) > 1 else rankings[0]
        if len(rankings) > 1:
            methods.append("rrf")
        if request.rerank or self.settings.enable_reranking:
            hits = self.reranker.rank(request.query, hits)
            methods.append("cross_encoder")
        return RetrievalResult(
            evidence=hits[: request.top_k],
            methods=methods,
            latency_ms=(time.perf_counter() - started) * 1000,
        )
