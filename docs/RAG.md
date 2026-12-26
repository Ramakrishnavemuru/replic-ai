# Research retrieval

## Index and models

Install the [locked backend dependencies](../README.md). Chroma runs in the API process. Its default location is `STORAGE_ROOT/chroma` unless `CHROMA_PERSIST_DIRECTORY` overrides it. Use a private writable directory for each database. The v1 collection name includes a database namespace and model/revision fingerprint. The original assistant has separate page-offset collections.

This checkout can use the two downloaded CPU models in `data/models`. On another installation use the following from the repository root with network access once. Keep the pinned embedding revision in the API environment for consistent results.

```sh
export HF_HOME="$PWD/data/models" USE_TF=0
export EMBEDDING_REVISION=1110a243fdf4706b3f48f1d95db1a4f5529b4d41
.venv/bin/python -c 'from backend.app.rag.config import Settings; from backend.app.rag.index import Embeddings; print(len(Embeddings(Settings()).encode(["local test"])[0]))'
.venv/bin/python -c 'from sentence_transformers import CrossEncoder; from backend.app.rag.config import Settings; CrossEncoder(Settings().reranker_model, device="cpu", trust_remote_code=False)'
export HF_HUB_OFFLINE=1
```

The default embedding model is `sentence-transformers/all-MiniLM-L6-v2`. Its tested dimension is 384. A model name with `EMBEDDING_REVISION=main` tracks a moving branch. Pin an immutable revision before building a long-lived collection. Use a different explicit revision for a changed local model. The defaults use 32 texts per batch and CPU, with `EMBEDDING_DEVICE` accepting cuda or mps on supported machines. The encoder normalizes vectors. Invalid lengths, batch sizes and non-finite outputs prevent publication of the vector index. A failed encoder or an explicit `RESEARCH_VECTORS=false` leaves keyword retrieval available. Restart after changing configuration. Reindex outdated papers in Paper Analysis. Confirm chunk and vector counts before relying on dense search.

The processing worker queues indexing on completed and partially completed papers. Startup adopts finished Phase 1 jobs without index records. Original legacy papers can be processed explicitly. One writer resumes interrupted jobs. States progress from not indexed to queued, chunking, generating embeddings, building keyword index, updating knowledge graph and completed. A new generation supersedes earlier work. Partial, failed and outdated states appear with a retry action. The SQL record stores version, fingerprint, counts, dimensions, timings and warnings.

## Traceability

Text stays within one source page and section. The splitter prefers element boundaries, then sentence breaks, then whitespace. It preserves contiguous numbers and common adjacent units. The 175-word target and 24-word overlap suit MiniLM's relatively short input window. Tokenization varies by language. Adjust `RESEARCH_CHUNK_WORDS` and `RESEARCH_OVERLAP_WORDS` for another encoder. The encoder can truncate very long rows, while exact lookup and the evidence view retain the full row. Each row includes its column labels, caption and original cells. A row too large for the answer budget is skipped as a whole.

A UUID derives from the owner, workspace, paper, document hash, page, kind, index and content hash. Rebuilding identical inputs preserves IDs. Same-paper embeddings are reused by content hash within one model collection, even if positions change. Claim chunks use matched source text. Rejected candidates are excluded from the claim index. Ordinary source text remains searchable. Figure captions link to authenticated image endpoints. Optional `VISION_MODEL` uses the shared provider on up to eight images per paper with a 60-second budget. Model descriptions are marked inferred. Numeric descriptions are discarded and descriptions alone cannot support a quoted answer.

## Controller

| Request mode | Candidate generation |
|---|---|
| vector | Chroma cosine search over authorized, ready papers. Unavailable dense search is explicit |
| keyword | BM25 with k1 1.2 and b 0.75 over persisted scientific tokens. Recompute document frequencies on the selected corpus |
| hybrid | Dense and keyword candidates. Fuse ranks using the sum of 1 / (constant + one-based rank) |
| graph | Add source IDs from bounded [Neo4j traversal](KNOWLEDGE_GRAPH.md). Report graph failure and retain supported document retrieval |
| corrective | Hybrid followed by at most two default correction rounds |
| automatic | Typed rules choose graph for relationships/comparison, keyword for known identifiers, hybrid for domain-specific and multi-part questions and dense for simple questions. An unavailable dense route falls back to keywords |

Defaults are 25 dense and 25 sparse candidates, rank constant 60, 20 rerank candidates, five final passages and 12,000 context characters. See `VECTOR_CANDIDATES`, `KEYWORD_CANDIDATES`, `RRF_CONSTANT`, `RERANK_LIMIT`, `RETRIEVAL_TOP_K` and `CONTEXT_CHARS`. The optional cross-encoder uses `RERANKER_MODEL`, server default `ENABLE_RERANKING` or a request override. On failure the original ordering remains visible. Scores indicate retrieval relevance only.

Automatic and corrective modes split up to four question parts and check coverage using non-stopword overlap and aliases. A part requires at least half its informative terms. Retries expand uncovered terms, then retain the longest terms. `CORRECTIVE_RAG_MAX_RETRIES` defaults to 2 and is capped at 3. Comparisons prioritize representation of multiple papers. Reranking follows each merged search. Nested passages on the same page are suppressed. Coverage is heuristic and cannot establish entailment. Direct conflicts from saved comparisons require both source chunks to be present. Incomplete or inconsistent evidence warrants manual inspection.

The assistant asks the configured model to select verbatim sentences or full rows. It accepts only a matching retrieved ID and literal, relevant text. It can display extractive evidence without a model or after failed validation. This limits synthesis and makes each statement inspectable. Streaming sends evidence first and checked statements after validation. The trace includes routing, per-attempt rankings, methods used, final IDs, warnings in the response, latency and supplied token counts. Conversations preserve history. Each question is independently scoped. Use explicit terms in follow-up questions.

The in-process corpus limit is 20,000 chunks per request, 5,000 chunks per paper, 50 explicitly selected papers, 20 final passages and three simultaneous retrieval calls. Limit scope on larger projects. These are single-process research workflows.
