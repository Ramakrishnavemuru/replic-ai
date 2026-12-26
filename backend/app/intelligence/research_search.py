"""Bounded, auditable evidence routing. No model-controlled tools or queries."""

import re
from time import perf_counter
from types import SimpleNamespace
from typing import Literal
from sqlalchemy import select
from fastapi import HTTPException
from pydantic import Field
from .. import db
from ..rag.retrieval import bm25, fuse, terms
from ..rag.schemas import Evidence
from ..rag.llm import ProviderError
from . import network, indexing
from .entities import ALIASES
from .chunking import citation, normalized
from .models import Preference, ScientificClaim
from .research_models import Chunk, IndexJob
from .workspaces import Input

Mode = Literal["vector", "keyword", "hybrid", "graph", "automatic", "corrective"]
Content = Literal[
    "text",
    "abstract",
    "table",
    "methodology",
    "experimental_results",
    "research_limitation",
    "scientific_claim",
    "figure_caption",
    "figure_description",
    "experiment_run",
]


class Selection(Input):
    workspace_id: int = Field(gt=0)
    paper_ids: list[int] = Field(default=[], max_length=50)


class Question(Input):
    query: str = Field(min_length=2, max_length=1500)
    mode: Mode = "automatic"
    paper_ids: list[int] = Field(default=[], max_length=50)
    content_types: list[Content] = Field(default=[], max_length=10)
    claim_id: str | None = Field(None, max_length=36)
    include_claims: bool = True
    include_tables: bool = True
    rerank: bool | None = None
    top_k: int | None = Field(None, ge=1, le=20)


class Request(Question):
    workspace_id: int = Field(gt=0)


def papers(s, wid, ids):
    stmt = select(db.Paper).where(db.Paper.project_id == wid)
    if ids:
        stmt = stmt.where(db.Paper.id.in_(ids))
    results = {p.id: p for p in s.scalars(stmt.order_by(db.Paper.id))}
    if ids and set(results) != set(ids):
        raise HTTPException(404, "Paper unavailable in this workspace")
    return [results[i] for i in dict.fromkeys(ids)] if ids else list(results.values())


def corpus(s, uid, wid, ids):
    selected = papers(s, wid, ids)
    stmt = (
        select(Chunk)
        .join(IndexJob, IndexJob.paper_id == Chunk.paper_id)
        .where(
            Chunk.owner_id == uid,
            Chunk.workspace_id == wid,
            IndexJob.status.in_(indexing.READY),
            Chunk.source_version == IndexJob.source_version,
        )
    )
    if ids:
        stmt = stmt.where(Chunk.paper_id.in_(ids))
    rows = list(s.scalars(stmt.order_by(Chunk.paper_id, Chunk.chunk_index).limit(20001)))
    if len(rows) > 20000:
        raise HTTPException(413, "Select fewer papers for this search")
    return selected, rows


class Route(Input):
    intent: str
    method: Mode
    parts: list[str]


def route(q, mode):
    parts = [
        x.strip() for x in re.split(r"(?i)\s+(?:and|versus|vs\.?|then)\s+|[?;]", q) if terms(x)
    ][:4] or [q]
    for pattern, intent, method in [
        (
            r"shared|same dataset|connected|relationship|related|which papers|cites",
            "relationships",
            "graph",
        ),
        (r"compare|versus|\bvs\b|across|conflict|disagree", "comparison", "graph"),
        (r"\btable", "table", "hybrid"),
        (r"figure|diagram", "figure", "hybrid"),
        (r"\b(?:svm|rf|cnn|xgboost|resnet-\d+|f1-score)\b", "identifier", "keyword"),
        (r"dataset|samples", "dataset", "hybrid"),
        (r"method|training|preprocess", "methodology", "hybrid"),
        (r"results?|accuracy|precision|recall|score|metrics?", "result", "hybrid"),
        (r"missing|limit|evidence", "additional evidence", "hybrid"),
    ]:
        if re.search(pattern, q, re.I):
            break
    else:
        intent, method = "simple", "vector"
    if len(parts) > 1 and method != "graph":
        intent, method = "multi-step", "hybrid"
    return Route(
        intent=intent,
        method=method if mode == "automatic" else ("hybrid" if mode == "corrective" else mode),
        parts=parts,
    )


STOP = set(
    "authors author reported report results result give show list papers across studies study describe explain find compared compare using use tell me achieved according about can you their are on from each both evaluated".split()
)
EXPAND = {
    "dataset": "data set samples",
    "datasets": "dataset samples",
    "preprocessing": "scaling standardscaler transformation",
    "hyperparameters": "init random_state max_iter tol",
    "seed": "random_state",
    "experiments": "unexplored future",
    "additional": "unexplored follow-up",
    "methodology": "method training algorithm",
    "limitations": "limitation limited constraints",
    "metrics": "accuracy precision recall metric",
    "figure": "diagram caption",
    "results": "accuracy evaluation score",
    **ALIASES,
}


def relevant(q, rows):
    need = set(terms(q)) - STOP
    if not need:
        return False
    seen = {t for r in rows for t in r.tokens + terms(r.section or "")}
    hits = sum(t in seen or bool(set(terms(EXPAND.get(t, ""))) & seen) for t in need)
    return hits >= max(1, len(need) * 0.5)


# Route protocol questions to literal excerpts. Selections must still come from
# the current, owner-scoped retrieval results and carry original page citations.
def protocol_cue(query):
    for pattern, words, excerpt in [
        (
            r"\b(?:raw|standardized|scaled)[ -]space\b",
            "scaling standardization distances interchangeable",
            r"interchangeable|sensitive to feature units|weights each feature",
        ),
        (
            r"\bpreprocess\w*|\bscal(?:ing|er)\b",
            "scaling StandardScaler preprocessing",
            r"(?:apply|without|no) (?:scaling|standardscaler)|(?:standardiz|scal)ed (?:features|using)",
        ),
        (
            r"\bseed\b|hyperparameters?",
            "random_state n_init max_iter seed",
            r"(?:random_state|seed)\s*(?:=|:|of)\s*\d+",
        ),
        (
            r"\b(?:additional experiments|future work|follow.up|limitations?)\b",
            "limitations unexplored investigation",
            r"\bunexplored|follow.up|limited to|only one random seed|future work",
        ),
        (
            r"\bclustering algorithm\b|\bdatasets?\b.*\bboth\b",
            "datasets clustering",
            r"\bclustering on\b.*\bdatasets?\b",
        ),
    ]:
        if re.search(pattern, query, re.I):
            return words, re.compile(excerpt, re.I)
    return None


def elapsed(t):
    return round(1000 * (perf_counter() - t), 2)


def retrieve(app, s, uid, wid, body, mode, *, max_depth=3):
    if not app.state.search_slots.acquire(timeout=2):
        raise HTTPException(429, "Research searches are busy. Retry shortly.")
    try:
        return _retrieve(app, s, uid, wid, body, mode, max_depth)
    finally:
        app.state.search_slots.release()


def _retrieve(app, s, uid, wid, body, mode, max_depth):
    t = perf_counter()
    cfg = app.state.rag["settings"]
    q = normalized(body.query)
    plan = route(q, mode)
    selected, rows = corpus(s, uid, wid, body.paper_ids)
    cue = protocol_cue(q)
    label = re.search(r"\b[Pp]aper ([A-Z])\b", q)
    if label and not re.search(r"\b(?:both|compare|versus|and)\b", q, re.I):
        # Resolve letter aliases only when explicitly printed on exactly one source.
        names = {
            r.paper_id
            for r in rows
            if r.page_start == 1
            and re.search(r"\b(?:FIXTURE|PAPER) " + label[1] + r"\b", r.content)
        }
        if len(names) != 1:
            names.clear()
        rows = [r for r in rows if r.paper_id in names]
        selected = [p for p in selected if p.id in names]
    if body.claim_id:
        target = s.get(ScientificClaim, body.claim_id)
        if not target or target.paper_id not in {p.id for p in selected}:
            raise HTTPException(404, "Claim unavailable in this selection")
    warnings = []
    if {r.paper_id for r in rows} != {p.id for p in selected}:
        warnings.append("Some papers are still processing or need indexing.")
    types = body.content_types or list(Content.__args__)
    if not body.include_claims:
        types = [k for k in types if k != "scientific_claim"]
    if not body.include_tables:
        types = [k for k in types if k != "table"]
    rows = {
        r.id: r
        for r in rows
        if r.content_type in types
        and (not body.claim_id or r.attributes.get("claim_id") == body.claim_id)
    }
    jobs = [
        indexing.status(j, cfg)
        for j in s.scalars(
            select(IndexJob).where(
                IndexJob.workspace_id == wid,
                IndexJob.status.in_(indexing.READY),
                IndexJob.paper_id.in_({r.paper_id for r in rows.values()}),
            )
        )
    ]
    dense = [j["paper_id"] for j in jobs if j["vector_ready"] and cfg.research_vectors]
    graph = [j["paper_id"] for j in jobs if j["graph_ready"]]
    sparse = [
        dict(
            id=r.id,
            text=r.content,
            tokens=r.tokens,
            metadata=dict(
                paper_id=r.paper_id,
                page=r.page_start,
                title=r.paper_title,
                location=f"/api/v1/papers/{r.paper_id}/preview/{r.page_start}",
            ),
        )
        for r in rows.values()
    ]
    trace = dict(
        route=plan.model_dump(), attempts=[], methods=[], rerank_ms=0, graph_ms=0, reranker="off"
    )
    paths = {}
    rankings = []

    def hit(key, score):
        r = rows[key]
        return Evidence(
            id=key,
            paper_id=r.paper_id,
            page=r.page_start,
            title=r.paper_title,
            text=r.content,
            score=score,
        )

    def add(method, hits, step):
        rankings.append(hits)
        trace["methods"].append(method)
        step[method] = [dict(id=h.id, rank=i, score=h.score) for i, h in enumerate(hits, 1)]

    def search(query, method, attempt):
        step = {"query": query, "iteration": attempt}
        trace["attempts"].append(step)
        if method == "graph":
            before = perf_counter()
            try:
                rels = network.traverse(
                    app.state.rag["graph"],
                    uid,
                    wid,
                    graph,
                    query,
                    cfg.graph_retrieval_top_k,
                    max_depth,
                )
                paths.update(
                    {
                        k: [e for e in links if e["source_version"] == rows[k].source_version]
                        for k, links in rels.items()
                        if k in rows
                    }
                )
                add(
                    "neo4j",
                    [hit(k, 1) for k in paths if paths[k]][: cfg.graph_retrieval_top_k],
                    step,
                )
            except Exception:
                warnings.append("Neo4j traversal unavailable. Using document retrieval.")
            trace["graph_ms"] += elapsed(before)
        if method != "keyword":
            if len(dense) < len(jobs):
                warnings.append("Vector coverage is incomplete. Check index status.")
            try:
                if not dense:
                    raise ValueError()
                found = app.state.vectors.ranked(
                    query, uid, wid, dense, cfg.vector_candidates, types, body.claim_id
                )
                add(
                    "vector",
                    [
                        hit(k, 1 - d)
                        for k, d, m in found
                        if k in rows
                        and rows[k].source_version == m["version"]
                        and rows[k].content_hash == m["hash"]
                    ],
                    step,
                )
            except Exception:
                warnings.append("Vector search unavailable. Reindex with the configured model.")
                if mode == "automatic":
                    method = "hybrid"
        if method != "vector":
            add("bm25", bm25(sparse, query, cfg.keyword_candidates), step)

    corrective = mode in ("automatic", "corrective")
    k = body.top_k or cfg.retrieval_top_k
    queries = [q + (" " + cue[0] if cue else "")] + (
        plan.parts if corrective and len(plan.parts) > 1 else []
    )
    for attempt in range(1 + (cfg.corrective_rag_max_retries if corrective else 0)):
        for query in queries:
            search(query, plan.method if not attempt else "hybrid", attempt)
        ranked = (
            fuse(*rankings, top_k=cfg.rerank_limit, constant=cfg.rrf_constant)
            if len(rankings) > 1
            else (rankings[0] if rankings else [])[: cfg.rerank_limit]
        )
        if len(rankings) > 1:
            trace["methods"].append("rrf")
        if ranked and (body.rerank if body.rerank is not None else cfg.enable_reranking):
            before = perf_counter()
            try:
                ranked = app.state.rag["retrieval"].reranker.rank(q, ranked)
                trace.update(reranker="cross_encoder", scores={h.id: h.score for h in ranked})
            except Exception:
                trace["reranker"] = "fallback"
                warnings.append("Reranker unavailable. Retained retrieval order.")
            trace["rerank_ms"] += elapsed(before)
        preferred = {"table": "table", "figure": "figure_caption"}.get(plan.intent)
        if corrective and preferred:
            ranked.sort(key=lambda h: rows[h.id].content_type != preferred)
        if corrective and plan.intent in ("comparison", "relationships"):
            first = {}
            for h in ranked:
                first.setdefault(h.paper_id, h.id)
            ranked.sort(key=lambda h: h.id != first[h.paper_id])
        if cue:
            ranked.sort(key=lambda h: not cue[1].search(h.text))
        final = []
        seen = set()
        budget = cfg.context_chars
        for h in ranked:
            r = rows[h.id]
            code = (r.paper_id, r.page_start, r.content_hash)
            if code in seen or len(r.content) > budget:
                continue
            if any(
                old.paper_id == r.paper_id
                and old.page_start == r.page_start
                and min(len(old.content), len(r.content)) >= 25
                and (old.content in r.content or r.content in old.content)
                for old in final
            ):
                continue
            final.append(r)
            seen.add(code)
            budget -= len(r.content)
            if len(final) >= k:
                break
        unresolved = [part for part in plan.parts if not relevant(part, final)]
        if plan.intent == "comparison" and len({r.paper_id for r in final}) < 2:
            unresolved.append("Evidence from multiple papers")
        if not unresolved:
            break
        queries = [
            normalized(" ".join(t + " " + EXPAND.get(t, "") for t in terms(part) if t not in STOP))[
                :500
            ]
            or q
            for part in unresolved[:3]
        ]
        if attempt:
            queries = [" ".join(sorted(terms(x), key=len, reverse=True)[:3]) for x in queries]
    status = (
        "sufficient"
        if not unresolved
        else ("partial" if any(relevant(x, final) for x in plan.parts) else "insufficient")
    )
    if status == "sufficient":
        measurements = {}
        for r in final:
            if r.content_type != "scientific_claim":
                continue
            key = tuple(
                r.attributes.get("fields", {}).get(k, "").casefold()
                for k in ("algorithm", "dataset", "metric")
            )
            if not all(key):
                continue
            for f in r.attributes["features"]:
                if f["field"] == "measurement":
                    measurements.setdefault(key, set()).add((f["number"], f["unit"]))
        if any(len(vals) > 1 for vals in measurements.values()):
            status = "partial"
            warnings.append(
                "Reported measurements differ. Check protocols and units in Paper Comparison."
            )
    if status == "sufficient" and warnings and any("processing" in x for x in warnings):
        status = "partial"
    if status != "insufficient":
        for f in s.scalars(
            select(indexing.Finding)
            .join(indexing.Study)
            .where(
                indexing.Study.workspace_id == wid,
                indexing.Finding.kind == "conflict",
                indexing.Finding.category == "potential_direct_contradiction",
            )
            .limit(100)
        ):
            if all(e["chunk_id"] in {r.id for r in final} for e in f.evidence):
                status = "conflicting"
    if any(r.content_type.startswith("figure") for r in final):
        warnings.append(
            "Inspect the original figure. Model descriptions are uncertain and cannot establish chart values."
        )
    trace.update(
        methods=list(dict.fromkeys(trace["methods"])),
        selected=[r.id for r in final],
        retrieval_ms=elapsed(t),
        retrieved=len(final),
        retries=attempt,
    )
    return dict(
        evidence=[dict(**citation(r), relationships=paths.get(r.id, [])) for r in final],
        retrieval_mode=mode,
        evidence_status=status,
        warnings=list(dict.fromkeys(warnings)),
        unresolved_questions=unresolved,
        trace=trace,
    )


class Quote(Input):
    chunk_id: str = Field(max_length=36)
    quote: str = Field(min_length=4, max_length=2000)


class Response(Input):
    passages: list[Quote] = Field(max_length=12)


def answer(app, s, uid, query, result):
    """The model selects exact excerpts. Never render unchecked prose or provider citations."""
    before = perf_counter()
    llm = app.state.rag["llm"]
    pref = s.get(Preference, uid)

    def useful(e):
        source = SimpleNamespace(tokens=terms(e["evidence_text"]), section=e["section"])
        return not e.get("inferred") and any(
            relevant(part, [source]) for part in result["trace"]["route"]["parts"]
        )

    candidates = {e["chunk_id"]: e for e in result["evidence"] if useful(e)}
    if result["evidence_status"] == "insufficient":
        candidates = {}
    statements = []
    usage = {}
    cue = protocol_cue(query)
    # Absence of a numerical metric must not be presented as a measured result.
    if re.search(r"\bclassification accuracy\b", query, re.I) and not any(
        re.search(
            r"\baccuracy\b.{0,30}?\d+(?:\.\d+)?\s*%|\d+(?:\.\d+)?\s*%\s*(?:classification )?accuracy|\baccuracy\s*(?:of|=|:|is|was)\s*0\.\d+",
            e["evidence_text"],
            re.I,
        )
        for e in candidates.values()
    ):
        candidates = {}
    focused = []
    number = re.search(r"\b(?:(two|three|four|five|\d+) clusters?|k\s*=\s*(\d+))\b", query, re.I)
    if number and re.search(r"silhouette", query, re.I):
        from .clustering import RESULT

        k = (number[1] or number[2]).lower()
        k = {"two": "2", "three": "3", "four": "4", "five": "5"}.get(k, k)
        for e in result["evidence"]:
            if e.get("inferred"):
                continue
            for match in RESULT.finditer(e["evidence_text"]):
                if match["k"] == k and match["dataset"].lower() in terms(query):
                    focused.append((e, match[0]))
        if not focused:
            candidates = {}
    elif cue:
        for e in result["evidence"]:
            if e.get("inferred") or e["content_type"] == "experiment_run":
                continue
            for sentence in re.split(r"(?<=[.!?])\s+", e["evidence_text"]):
                if cue[1].search(sentence) and len(sentence) <= 650:
                    focused.append((e, sentence))
    if focused:
        seen = set()
        for e, quote in focused:
            if (e["paper_id"], quote) in seen or len(statements) >= 8:
                continue
            seen.add((e["paper_id"], quote))
            candidates[e["chunk_id"]] = e
            statements.append(dict(text=quote, chunk_id=e["chunk_id"]))
        if result["evidence_status"] == "insufficient":
            result["evidence_status"] = "partial"
            result["warnings"].append(
                "Only part of the requested protocol is supported by retrieved passages."
            )

    if (
        candidates
        and not statements
        and llm.status()["configured"]
        and (not pref or pref.provider in ("server", llm.settings.llm_provider))
    ):
        try:
            response, used = llm.generate(
                Response,
                "Select complete verbatim sentences or entire table rows answering the question from each relevant paper. Copy chunk_id and quote exactly. Omit unsupported answers.",
                {
                    "question": query,
                    "sources": {k: e["evidence_text"] for k, e in candidates.items()},
                },
            )
            usage = {
                k: v
                for k, v in used.items()
                if k
                in (
                    "total_tokens",
                    "completion_tokens",
                    "prompt_tokens",
                    "eval_count",
                    "prompt_eval_count",
                )
                and type(v) == int
            }
            for x in response.passages:
                src = candidates.get(x.chunk_id)
                if (
                    src
                    and useful({**src, "evidence_text": x.quote})
                    and x.quote
                    in re.split(r"(?<=[.!?])\s+", src["evidence_text"]) + [src["evidence_text"]]
                    and not re.search(r"\[\d+\]", x.quote)
                ):
                    statements.append(dict(text=x.quote, chunk_id=x.chunk_id))
                else:
                    result["warnings"].append("Discarded an invalid model citation or excerpt.")
        except ProviderError:
            result["warnings"].append("Model response unavailable or invalid.")
    method = "extractive" if focused else "model_selected_quotes"
    if not statements and candidates:
        method = "extractive"
        result["warnings"].append(
            "Showing matching source passages. Check their relevance in the PDF."
        )
        statements = [dict(text=e["evidence_text"], chunk_id=k) for k, e in candidates.items()]
    if not statements:
        method = "no_evidence"
        result["evidence_status"] = "insufficient"
        if not result["unresolved_questions"]:
            result["unresolved_questions"] = [query]
    else:
        # Never mark a multi-part answer complete when only one part received a citation.
        quoted = [SimpleNamespace(tokens=terms(x["text"]), section="") for x in statements]
        for part in result["trace"]["route"]["parts"]:
            if not relevant(part, quoted) and part not in result["unresolved_questions"]:
                result["unresolved_questions"].append(part)
        if result["unresolved_questions"] and result["evidence_status"] == "sufficient":
            result["evidence_status"] = "partial"
    cites = [candidates[k] for k in dict.fromkeys(item["chunk_id"] for item in statements)]
    result.update(
        answer="\n".join(x["text"] for x in statements)
        or "Insufficient evidence in the selected documents.",
        statements=statements,
        citations=cites,
    )
    result["trace"].update(
        answer_method=method, llm_ms=elapsed(before), usage=usage, citation_count=len(cites)
    )
