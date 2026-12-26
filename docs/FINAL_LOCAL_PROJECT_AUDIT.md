# ReplicAI Lab local system audit — 2026-11-01

**Verdict:** The local synthetic Iris workflow, retrieval services and a subset of browser flows work. The specified complete system is **not 100% complete**: dynamic six-agent routing, MCP, four additional experiment families, a PyTorch run and ablation pipeline are absent. Results below distinguish live services from mocked tests.

## Scope and environment

Audited the repository code, tests and local services. Required stack: SQLite for relational data, local Ollama, persistent local ChromaDB, local Neo4j, LangGraph and rootless Podman. No PostgreSQL, MySQL, Docker or cloud dependency was added. Existing legacy Docker files and optional `openai-compatible` configuration remain in the repository; neither was used for this audit. `backend/app/db.py` now rejects non-SQLite database URLs.

## Acceptance checks

| Check | Observed result | Status |
|---|---|---|
| SQLite migrations/persistence | Legacy `runs` table received `code_sha256` on a disposable DB; repeating migration preserved row 7. Current `data/replicai.db`: `PRAGMA integrity_check=ok`, zero foreign-key violations, one stored measured run. API checkpoint restart is covered by backend test. Migration is a small ad hoc upgrade, not a versioned migration framework. | **Partial, tested** |
| React production build and routes | `npm run build` passed (33 modules); `npm run lint` passed. App uses state-based sections, not URL router paths. | **Tested for implemented UI** |
| FastAPI/authenticated API | Backend suite and real Playwright API flow passed registration, project, PDF upload, claim planning, unexecuted report, reload/persistence and cleanup. | **Tested** |
| Local Ollama inference | Started local `ollama serve`; `qwen2.5:0.5b` produced a cited answer in the live RAG and GraphRAG demonstrations. No independent faithfulness score. | **Tested on synthetic fixture** |
| ChromaDB/Hybrid/Corrective RAG | `scripts/rag_demo.py --require-llm --evaluate` indexed a real Chroma chunk. BM25, vector, hybrid, hybrid reranked and corrective each completed three synthetic page relevance cases with mean Recall@K, Precision@K and MRR 1.0. One relevant page makes this a wiring smoke check. | **Tested on synthetic fixture** |
| Neo4j/GraphRAG | Two synthetic PDFs produced 9 nodes/12 edges and evidence from both. Cited Ollama answer returned; three live Neo4j tests passed owner isolation, reviewed paths, aliases and correction. | **Tested on synthetic fixture** |
| Six LangGraph agents/dynamic routing | Six named nodes exist, but the supervisor uses the fixed `ORDER` mapping and a hard-coded Iris plan/code. No state-based selection across different task types. | **Partial; dynamic routing failed code inspection** |
| MCP server/client/permissions | No MCP server, client, SDK dependency, discovery call, protocol integration or agent tool permission implementation found in application source. | **Not implemented** |
| LangGraph memory after restart | SQLite `SqliteSaver` checkpoints; backend test restarts the app and reads the pending execution checkpoint. Long-term/episodic agent memory absent. | **Partial, tested** |
| Approved Podman execution | Real rootless `replicai-live` machine rebuilt the image; opt-in suite **6 passed** (one real pipeline, five mocked runner cases). Application demo completed approved run with exact-code hash and single-use checks. | **Tested for Iris** |
| Iris/Breast Cancer/Wine/Diabetes/PyTorch | Real Iris logistic regression completed. `plan_experiment` rejects nonfixture methods; no other dataset/model registry or PyTorch dependency/training path. | **Iris tested; others not implemented** |
| Metrics and scientific verification | Stored real Iris accuracy **0.9666666666666667** on 30 test samples, seed 42. Verification classified within five-point tolerance of the synthetic 95% claim (difference +1.6667 points). This single run does not establish paper reproducibility. | **Tested for Iris fixture** |
| Benchmark/ablation | Tiny synthetic retrieval relevance checks ran. No independent scientific benchmark, agent benchmark, calibrated faithfulness measure or ablation pipeline found. | **Partial** |
| PDF report | Parsed `data/demo-report.pdf` (2 pages); it contains the measured results and verification classification. | **Tested for Iris fixture** |
| Browser workflow | Default Playwright: 5 passed, 2 opt-in skips (mostly mocked UI). Real API opt-in: 1 passed. Real AI opt-in: 1 passed for upload → graph view → GraphRAG answer/citation. No real browser test spanning approved Podman run through measured report. | **Partial** |

## Commands and actual outcomes

Run from repository root unless noted:

| Command | Outcome |
|---|---|
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests` | **35 passed, 4 skipped** after SQLite-only fix; one Starlette deprecation warning. Skips are opt-in Neo4j and Podman. |
| `cd frontend && npm run build` | Pass, 33 modules. |
| `cd frontend && npm run lint` | Pass. |
| `cd frontend && npm run test:e2e` | **5 passed, 2 skipped**; ordinary UI tests use mocks. Needed host access to bind 5173; initial sandbox-only attempt failed with `listen EPERM`. |
| `RUN_REAL_E2E=1 npm --prefix frontend run test:e2e -- --grep 'real API:'` with local FastAPI | **1 passed**, actual browser and API. |
| `RUN_AI_E2E=1 npm --prefix frontend run test:e2e -- --grep 'real AI services'` with local FastAPI/Neo4j/Ollama | **1 passed**, actual browser upload, graph inspection and cited answer. |
| `LLM_PROVIDER=ollama LLM_MODEL=qwen2.5:0.5b HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv/bin/python scripts/rag_demo.py --require-llm --evaluate --output data/local-audit-rag.json` | Pass, real local Ollama/Chroma, three corrective cases completed. |
| `NEO4J_PASSWORD="$(cat data/neo4j-test-password)" ENABLE_GRAPHRAG=true LLM_PROVIDER=ollama LLM_MODEL=qwen2.5:0.5b HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv/bin/python scripts/graph_demo.py --require-llm --evaluate --output data/local-audit-graph.json` | Pass, real Neo4j/Chroma/Ollama, two synthetic PDFs. |
| `NEO4J_PASSWORD="$(cat data/neo4j-test-password)" RUN_NEO4J_INTEGRATION=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests/test_graph_live.py` | **3 passed** with Neo4j running. |
| `XDG_CONFIG_HOME="$PWD/data/podman-config" XDG_DATA_HOME="$PWD/data/podman-data" PODMAN_MACHINE_NAME=replicai-live CONTAINER_CONNECTION=replicai-live bash scripts/podman_verify.sh` | **6 passed** in opt-in Podman suite and real demo `run: completed`; machine stopped cleanly afterward. |

The exact Podman run log is `data/podman-diagnostics/local-audit-verification.log`. RAG and graph result JSON are under `data/local-audit-*.json`. The real report is `data/demo-report.pdf`. Metrics in mocked backend tests are test doubles and are not counted as live experiments.

## Run locally

In separate Terminal windows, with the same repository working directory:

```bash
cd /Users/ramakrishnavemuru/Desktop/replicai-lab
ollama serve
```

```bash
cd /Users/ramakrishnavemuru/Desktop/replicai-lab
neo4j start
export XDG_CONFIG_HOME="$PWD/data/podman-config"
export XDG_DATA_HOME="$PWD/data/podman-data"
export CONTAINER_CONNECTION=replicai-live
podman machine start replicai-live
NEO4J_PASSWORD="$(cat data/neo4j-test-password)" ENABLE_GRAPHRAG=true LLM_PROVIDER=ollama LLM_MODEL=qwen2.5:0.5b HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

```bash
cd /Users/ramakrishnavemuru/Desktop/replicai-lab/frontend
npm run dev
```

Open `http://127.0.0.1:5173/`. The included sample is a synthetic fixture. Stop the Podman machine and Neo4j cleanly after use. The configured embedding model must already be cached when offline flags are set.

## Failures, limits and priorities

1. Implement and test a genuine MCP server/client with tool discovery, invocation, scoped user/agent permissions and approval-bound execution. Current MCP acceptance is zero.
2. Replace the fixed LangGraph route and Iris-only plan with state-based specialist selection, bounded retry/correction and durable scoped agent memory. Preserve the existing exact-code approval and rootless Podman sandbox.
3. Add approved real Breast Cancer, Wine, Diabetes and small PyTorch experiments; measure predictions and metrics. No results for these are claimed.
4. Build independent benchmark and ablation datasets, plus citation/faithfulness and agent-quality evaluation. The current one/two-page synthetic scores cannot establish general quality.
5. Build a browser test from PDF upload through approval, real Podman run and measured PDF download. Existing real browser tests cover separate halves of that flow.
6. Define versioned SQLite migrations and tests for upgrades across multiple historical schemas. Current upgrade handles only the observed `runs.code_sha256` column.
7. Remove or explicitly retire legacy Docker/Compose files and optional remote LLM configuration when finalizing a strictly local distribution. They were not used here.

**Security boundary:** The live Podman runner retained network isolation, read-only mounts, dropped capabilities, no-new-privileges and resource limits per the prior real probe. This audit reran the real execution suite; it did not repeat every low-level sandbox probe. API ownership and approval checks are tested, but MCP/agent privilege tests cannot exist until those components are implemented.
