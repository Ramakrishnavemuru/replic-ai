# Phase 2 completion report

## Audit and scope

The starting checkout already contained the Phase 1 workspace, OCR, parser, source evidence, reviewer history, readiness checks, provider adapter and protected files. The older assistant and graph used page offsets, integer experiment candidates and separate manual indexing. Their retrieval code lacked artifact-aware indexing and reliable fallbacks. Comparison, gap review, external discovery and cross-mode evaluation were missing. The directory has no Git metadata.

The implementation reuses FastAPI, SQLAlchemy, Alembic, the original owner hierarchy, Chroma, Sentence Transformers, Neo4j, ReportLab, React, TanStack Query and Cytoscape. The experiment workflow, code approvals, sandbox and historical views retain their original contracts. All database experiments used disposable stores. No production migration, real user account or private paper was used for testing.

## Run and inspect

Use [README setup](../README.md#local-setup). With the existing virtual environment and npm modules, run the following after backing up the target database and storage.

```sh
export HF_HOME="$PWD/data/models" USE_TF=0
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Run `npm --prefix frontend run dev` in another terminal. Visit [the workspace](http://127.0.0.1:5173). Model downloads, optional graph setup and provider choices are covered in [RAG](RAG.md), [Knowledge graph](KNOWLEDGE_GRAPH.md) and [Discovery](RESEARCH_DISCOVERY.md). The temporary validation services were stopped. A persistent graph configuration requires your own Neo4j connection. Vector and keyword search can run without a hosted LLM key. The LLM selects quotations when configured. Ollama worked locally. Live hosted and vision providers were not tested.

| Screen | What to do |
|---|---|
| Dashboard | Select a workspace to see current research counts, partial jobs and reindex controls |
| Research Workspaces and Paper Library | Add multiple authorized PDFs or public imports. Wait for processing and indexing |
| Paper Analysis and Scientific Claims | Inspect status, counts, related records, entities, citations and claim review. Reindex when outdated |
| [Research Assistant](phase-2/assistant.png) | Choose papers or the full workspace, select a strategy and ask a question. Open a citation without leaving the thread. Export an answer as JSON |
| [Knowledge Graph](phase-2/network.png) | Filter the scientific network, inspect a connection or expand a node. Rebuild after configuring Neo4j |
| [Paper Comparison](phase-2/comparison.png) | Select categories and papers. Run, filter, inspect cited differences and export |
| [Research Gaps](phase-2/gaps.png) | Select papers, analyze, filter and review suggestions. Save opportunities and inspect their supporting passages |
| Research Discovery | Search metadata, inspect reasons, save, exclude or import an authorized open PDF |
| Settings | Review service connectivity, models, provider configuration and limits. Infrastructure changes stay on the server |

## Acceptance checklist

- [x] Preserved Phase 1 paths and original experiment controls. Both new and legacy browser tests ran against the real API with vectors enabled and again with keyword fallback.
- [x] Automatic job queue, page-preserving chunks, inspectable index versions, retry, updates and deletion.
- [x] Live persistent vector search, keyword search, rank fusion, cross-encoder, corrective retries and bounded automatic routing.
- [x] Table rows, claims, captions, protected figures and optional model descriptions. Vision transport tested with a controlled response.
- [x] Validated quotes, original PDF navigation, saved conversations, streamed evidence and answer export.
- [x] Entity provenance, typed graph relationships, live Neo4j traversal with scope and depth limits, graph fallback.
- [x] [Comparison](PAPER_COMPARISON.md) with original metrics, unit normalization, comparability, qualified conflict records and exports.
- [x] [Gap review](RESEARCH_GAPS.md) with scoped evidence, suggested investigation, revisions, review status and exports.
- [x] Three live scholarly metadata adapters. Bookmark, recommendation, exclusion and open-import flows tested with controlled responses.
- [x] Authorization checks for retrieval, graph, comparisons, citations, files and discovery. Real backend data in the React shell.
- [x] [Automated checks](TESTING.md), [BEIR-checked benchmark](EVALUATION.md), [API](API.md), [schema](DATABASE.md), [security](SECURITY.md) and [architecture](ARCHITECTURE.md) recorded.

## Changed files

| Area | Paths under the repository |
|---|---|
| New backend | `backend/app/intelligence/{research_models,indexing,chunking,vectors,entities,network,research_search,research_api,comparison,studies,discovery}.py` |
| Integration | `backend/app/intelligence/{__init__,claims,library,pipeline,security}.py`, `backend/app/rag/{config,index,retrieval,graph,routes,llm}.py` and `backend/app/main.py` |
| Migration | `backend/migrations/env.py` and `backend/migrations/versions/0002_research.py` add eight tables and reuse conversation and message records |
| New frontend | `frontend/src/lab/{Research,Network,Studies,Discovery}.tsx` and `research.css` |
| Shell | `frontend/src/{main.tsx,api.ts}` and `frontend/src/lab/{Analysis,context}.tsx` |
| Tests | `backend/tests/{test_research,research_benchmark,phase_fixture,test_intelligence,conftest,browser_server}.py`, `frontend/acceptance/research.spec.ts`, `frontend/playwright.phase.config.ts` and `frontend/unit/lab.test.tsx` |
| Operator guidance | `README.md`, `AGENTS.md`, `.env.example`, docs for architecture, API, database, security, tests, project status, Phase 2, RAG, graph, comparison, gaps, discovery, evaluation, `research-benchmark.json` and `phase-2/` captures |

No runtime dependencies changed. The npm and Python lockfiles remain unchanged. The previously missing model blobs were restored under the ignored local cache after digest verification. BEIR scoring used a separate temporary directory.

## Limitations and next phase

The graph explorer can project local evidence without Neo4j. Graph-enhanced search needs the live service. The local assistant prioritizes verbatim evidence over open-ended generation. Structured extraction, entity identity, relevance, missing-information rules, polarity and comparability are heuristic. Review every potential conflict against the original settings. Recommendations rank recent discoveries and require explicit searches to expand the pool. Research scope stays limited to selected sources. Global novelty, correctness and reproducibility are unverified.

Phase 3 should freeze reviewed claim UUIDs, source versions, original units, dataset licenses and experimental conditions into an explicit handoff. Require human approval to resolve ambiguous protocols. Keep experiment execution isolated from retrieval. Later work can address controlled orchestration and independent large-scale evaluation.
