"""Publish only numeric results and model identifiers from the frozen synthetic evaluation."""

import json
from pathlib import Path


def release(data):
    g = data.get("generation", {})
    gen = g.get("methods", {})
    methods = {}
    for name in (
        "no_retrieval",
        "keyword",
        "vector",
        "hybrid",
        "hybrid_reranked",
        "graph",
        "automatic",
    ):
        r = data["methods"].get(name, {})
        if not r.get("runs") and not gen.get(name):
            continue
        rows = r.get("runs") or gen[name]["runs"]
        if name in gen:
            assert [x["question"] for x in rows] == [x["question"] for x in gen[name]["runs"]]
        methods[name] = dict(
            n=len(rows), values={**r.get("averages", {}), **gen.get(name, {}).get("averages", {})}
        )
    return dict(
        corpus="ReplicAI synthetic trials · v1",
        documents=data["documents"],
        chunks=data["chunks"],
        k=data["k"],
        embedding=data["embedding_model"],
        reranker=data["reranker"],
        model=g.get("model", "Not evaluated"),
        revision=g.get("digest", "Not evaluated"),
        methods=methods,
    )


if __name__ == "__main__":
    summary = release(json.loads(Path("docs/phase-5/retrieval.json").read_text()))
    Path("backend/app/intelligence/evaluation.json").write_text(
        json.dumps(summary, allow_nan=False, indent=2) + "\n"
    )
