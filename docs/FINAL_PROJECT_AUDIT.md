# ReplicAI Lab final project audit

## Podman follow-up — 2026-10-30

The prior Podman blocker is resolved for the synthetic Iris pipeline. Real integration: **6 passed** (one live pipeline, five mocked cases); real accuracy 0.9666666666666667 on 30 test samples, stored logs/metrics and measured PDF confirmed. Live sandbox checks passed; clean machine restart verified. Full default backend suite: 33 passed, 2 opt-in skips. See `docs/PODMAN_RECOVERY.md` for evidence and exact commands. This supersedes earlier Podman-unavailable statements only; other phase gaps remain.


**Audit date:** 2026-10-28. **Verdict:** The complete Phase 1–7 acceptance demonstration is **not complete**. This audit used the supplied master requirements and Phase 3–7 requirements as the acceptance contract, inspected implementation code, ran the available tests, and exercised local services. A passing unit suite or a visible UI control was not treated as proof of a working experiment.

## Evidence and status rules

- **Implemented and Tested** means the stated narrow function ran against the relevant real service or in the browser. It does not imply the entire phase passed.
- **Implemented but Untested** means code exists but the required integration did not run.
- **Partial** means some requested behavior works but material acceptance criteria are absent or blocked.
- **Not Implemented** means no credible implementation path was found. Repository searches excluded generated dependencies and data.
- Synthetic fixture PDFs and synthetic graph run values are identified as such. A mocked `execute` result is not a measured ML result.

## Module-by-module completion

| Phase / module | Status | Direct evidence and boundary |
|---|---|---|
| 1 — authentication, projects, PDF library, claim extraction | **Partial** | Real browser registration, project creation, sample ingestion, page-cited search; API tests cover upload, ownership and report access. PDF extraction is regex candidate detection on parseable text, without OCR or general claim understanding. |
| 1 — deterministic Iris workflow and scientific report | **Partial** | LangGraph checkpoint reaches approval; an unexecuted PDF report was parsed in tests. A report containing real measured results was blocked by Podman. |
| 2 — ChromaDB embeddings, BM25, vector, hybrid and reranking | **Implemented and Tested** for synthetic smoke only | `scripts/rag_demo.py` indexed a real persistent Chroma collection using the cached MiniLM model; retrieval and reranking ran on one synthetic page. Broader retrieval quality is unproven. |
| 2 — grounded LLM answers and corrective RAG | **Partial** | Local Ollama `qwen2.5:0.5b` returned a cited answer in the two-PDF GraphRAG demo and browser. Corrective mode had zero cases in the Phase 2 evaluation run made with no configured LLM; no faithfulness benchmark. |
| 3 — Neo4j graph persistence and scoped APIs | **Implemented and Tested** for synthetic smoke only | Live Neo4j test passed. Two uploaded synthetic PDFs produced 9 nodes, 12 edges; live retrieval returned both, with persisted evidence paths. Owner and graph namespace isolation were asserted. |
| 3 — graph construction, extraction, entity resolution and advanced multi-hop | **Partial** | Graph indexes claims, chunks, typed entities and reviewed literal extraction. The live test's Experiment/Result value was synthetic. Broad entity resolution and measured multi-hop scientific retrieval were not demonstrated. |
| 3 — React graph explorer and GraphRAG assistant | **Partial** | Browser displayed six Neo4j nodes/six relationships for a sample and returned a page-cited GraphRAG answer. No automated UI suite, accessibility audit or broad graph acceptance test. |
| 4 — six LangGraph agents and supervisor | **Partial** | Six node names and SQLite checkpoints exist, but `ORDER` in `backend/app/workflow.py` fixes every handoff. Planning and code are hard-coded Iris baseline; there is no autonomous agent/tool routing, self-correction, long-term or episodic memory. |
| 4 — approval and execution handoff | **Partial** | Exact code hash approval, single-use consumption and fail-closed readiness checks have API tests. Live execution and critic verification of actual metrics did not run. |
| 5 — MCP server, client and protocol calls | **Not Implemented** | No MCP dependency, server, client, tool discovery or protocol test in application source. Direct Python service calls are not MCP calls. |
| 5 — agent tool permissions, MCP execution and audit UI | **Not Implemented** | No trusted agent-level permission enforcement, MCP invocation audit trail or MCP tools page. Existing API ownership checks do not satisfy this criterion. |
| 6 — experiment registry, datasets and multiple scikit-learn models | **Not Implemented** | `plan_experiment` rejects anything outside the exact synthetic Iris/logistic-regression/accuracy fixture. No experiment type registry or breast cancer, wine, diabetes and digits execution paths. |
| 6 — PyTorch training and model comparisons | **Not Implemented** | No PyTorch dependency or training path; no comparison laboratory. |
| 6 — Podman execution and genuine metrics | **Implemented but Untested** for secure runner; **Partial** overall | Runner constructs rootless, network-disabled, read-only container command and validates a numeric accuracy file. Tests monkeypatch subprocess. The opt-in real pipeline failed before container start with HTTP 503. No measured model metrics were produced in this audit. |
| 7 — benchmark and ablation framework | **Partial** | Small synthetic retrieval smoke measurements exist. No curated research benchmark, ablation study, measured agent metrics or calibrated verification confidence. |
| 7 — PostgreSQL and Alembic migration | **Not Implemented** | Runtime defaults to SQLite and invokes `Base.metadata.create_all`; only local SQLite upgrade logic exists. No versioned Alembic revisions, PostgreSQL driver/configuration, data migration or disposable PostgreSQL migration test. |
| 7 — security, observability and professional dashboard | **Partial** | Some API ownership and sandbox controls have tests. MCP and agent threat tests, rate limiting, production headers, reconciliation, structured tracing and complete evaluation dashboard are absent or unverified. |

## Commands run and actual results

All paths below are relative to repository root. `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` force use of the already cached model; without them the first RAG attempt retried unreachable Hugging Face DNS and did not finish promptly. Local Neo4j and Ollama checks required host access outside the shell sandbox.

| Command | Result | Kind |
|---|---|---|
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests` | **33 passed, 2 skipped**, one Starlette deprecation warning, 3.96 s after the fix. Skips: opt-in Neo4j and Podman. | Unit/API tests, mostly isolated or mocked |
| `cd frontend && npm run build` | **Passed** TypeScript/Vite build, 31 modules; Vite warned that the JS chunk exceeds 500 kB. | Static build, not browser E2E |
| `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv/bin/python scripts/rag_demo.py --evaluate --output data/final-audit-rag.json` | **Passed**; one synthetic PDF, one indexed chunk, BM25/vector/hybrid evidence, reranked evaluation; `live_answer=false` because provider was `none`. | Real local Chroma and embedding model; synthetic source |
| `NEO4J_PASSWORD="$(cat data/neo4j-test-password)" ENABLE_GRAPHRAG=true RUN_NEO4J_INTEGRATION=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests/test_graph_live.py` | **1 passed**. Idempotence, reviewed literal entity, owner/namespace isolation and graph traversal exercised. Experiment/Result node used a synthetic stored value. | Real local Neo4j |
| `NEO4J_PASSWORD="$(cat data/neo4j-test-password)" ENABLE_GRAPHRAG=true HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv/bin/python scripts/graph_demo.py --evaluate --output data/final-audit-graph.json` | **Passed**; two synthetic PDFs, 9 nodes, 12 edges, both pages retrieved. No LLM in this invocation. | Real Neo4j + Chroma; synthetic PDFs |
| `NEO4J_PASSWORD="$(cat data/neo4j-test-password)" ENABLE_GRAPHRAG=true LLM_PROVIDER=ollama LLM_MODEL=qwen2.5:0.5b HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv/bin/python scripts/graph_demo.py --require-llm --output data/final-audit-graph-llm.json` | **Passed**; returned a source-cited Ollama answer from the two synthetic PDFs. | Real local Neo4j + Chroma + Ollama |
| `RUN_PODMAN_INTEGRATION=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests/test_podman.py` | **1 failed, 5 passed**. Live pipeline expected HTTP 202 but received HTTP 503: Podman engine unavailable. Five passing tests monkeypatch engine/subprocess. | Failed real Podman acceptance + mocked runner tests |
| `podman machine list` / `podman info --format json` | Both failed because `~/.config` is root-owned. With an isolated `XDG_CONFIG_HOME`, machine list was empty. | Host runtime inspection |
| `ollama list` | **Passed** with host access; local `qwen2.5:0.5b` present. | Real local service |

The source inventory found no dedicated frontend test script, MCP test, PyTorch test, PostgreSQL migration test or broad benchmark command. There is no repository `.git` metadata in this checkout, so this report does not claim a commit diff.

### Reproduce the observed browser smoke path

From the repository root, in separate terminals:

```bash
NEO4J_PASSWORD="$(cat data/neo4j-test-password)" ENABLE_GRAPHRAG=true LLM_PROVIDER=ollama LLM_MODEL=qwen2.5:0.5b HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
cd frontend && npm run dev
```

Open `http://127.0.0.1:5173/`. With the local Neo4j and Ollama services running, register a throwaway account; create a project; add the labeled synthetic sample; open the paper; search for `Iris accuracy`; select GraphRAG and ask what accuracy it reports; plan the experiment and approve the displayed code. On this audited host, **Run in Podman** then displays the HTTP 503 engine-unavailable error. This path does not demonstrate real execution. The browser test used the sample button; the generated second PDF was uploaded via the API demo.

## Acceptance evidence, criterion by criterion

For Phase 3's explicit gate: Neo4j connectivity, real graph nodes/edges, duplicate indexing, source-backed chunks, graph traversal, fused text/graph retrieval, a cited local LLM answer, authenticated graph APIs, React graph inspection and a two-PDF demo were observed. The evidence is restricted to synthetic fixtures. Rich extraction/entity resolution, broadly relevant multi-hop retrieval, evaluation on independent papers and complete browser coverage remain open, so **Phase 3 is Partial**.

For the 26-step final demonstration in the Phase 7 master prompt:

| Steps | Observed evidence | Status |
|---|---|---|
| 1–2 register/login, create project | Direct browser flow with throwaway local account/project | Verified |
| 3 upload document | API two-PDF demo uploaded a generated synthetic PDF; browser used “Add synthetic sample” | Verified for synthetic API upload; browser file chooser untested |
| 4 extract claims | Regex extracted the sample claim; no general paper extraction acceptance | Partial |
| 5 generate embeddings | Real cached MiniLM + Chroma indexing in RAG and graph demos | Verified for fixtures |
| 6 Hybrid RAG | Real Chroma/BM25 hybrid evidence in demos | Verified for fixtures |
| 7 GraphRAG relationships | Real Neo4j relationship paths in live demo | Verified for fixtures |
| 8 display graph | React showed six nodes and six relationships | Verified for fixture |
| 9–10 ask and receive cited LLM answer | React GraphRAG answer cited Paper 24 p. 1; separate Ollama demo passed | Verified for fixture |
| 11–16 autonomous task, routing, MCP retrieval, plan, MCP data inspection, generated training code | Fixed Iris sequence/code exists; no autonomous routing or MCP calls | Not met |
| 17 exact-code human approval | Browser approval succeeded; API checks hash/single-use | Verified for sample |
| 18 authorized MCP execution request | No MCP execution tool | Not met |
| 19–20 Podman execution and actual predictions/metrics | HTTP 503 before launch; no real run | Not met |
| 21–22 critic and result comparison | Unit tests use mocked execution metrics; no real run | Not met |
| 23 persistent agent memory | SQLite checkpoint survives restart in test; long-term and episodic memory absent | Partial |
| 24 genuine benchmark dashboard | Only tiny synthetic retrieval evaluation, no complete dashboard | Not met |
| 25–26 scientific report and download | API test generated/downloaded one-page **unexecuted** report; measured report not verified | Partial |

Additional final gates are **not met**: binary classification, regression, PyTorch, authorized MCP permission enforcement, agent interruption/resume with autonomous routing, recorded ablation and PostgreSQL migration test. The graph test exercises a synthetic Experiment/Result traversal but does not establish a real multi-hop scientific answer.

## Benchmark results and limits

- `data/final-audit-rag.json`: on **one** synthetic relevant page and three questions, BM25, vector, hybrid and hybrid-reranked each had mean Recall@K, Precision@K and MRR of **1.0**. Corrective mode measured **zero** cases because LLM was unconfigured; citation validity and answer faithfulness were null.
- `data/final-audit-graph.json`: on **two** synthetic PDFs and two questions, BM25, vector, hybrid and GraphRAG each had Recall@10 and Precision@10 of **1.0**. GraphRAG evidence paths matched edges in this tiny graph. Retrieval latency is recorded per query in the JSON; these are local smoke timings, not comparative performance claims. Answer faithfulness was null.
- `data/final-audit-graph-llm.json`: one local Ollama cited answer succeeded. No independently labeled faithfulness or citation-validity score was computed.
- There are no real experiment accuracy numbers or ablation outcomes from this audit. Any `0.9` in unit tests or `0.91` in the graph integration test is synthetic/mock data.

## Security and integrity findings

1. **Fixed, high: stale claim in Neo4j after edit.** Reproduced with an authenticated claim edit: SQLite returned the corrected 80% claim while Neo4j still returned the original 95% text. `update_claim` now rejects edits during an active run, reindexes the graph before committing the edited SQL claim, and rolls back with HTTP 503 on graph failure. The same live isolated test then returned matching Neo4j/SQL text. A new unit test verifies rollback when graph indexing fails. Cross-store crash consistency and reconciliation still need design.
2. **Open, high: execution unavailable.** The HTTP 503 fail-closed response is correct security behavior, but there is no real evidence that Podman flags, rootlessness, limits, cleanup or metrics parsing work on this host. `~/.config` is root-owned and no Podman machine appeared with an isolated config. Do not substitute host Python execution.
3. **Open, high: MCP and agent permission controls absent.** No protocol server/client or trusted agent role enforcement exists; prompt injection and privilege escalation acceptance tests cannot pass.
4. **Open, medium: PDF parsing and indexing run in the API process.** Upload size and PDF header are checked, but untrusted parsing has no separate worker/process isolation. Graph/vector indexing can fail after SQL ingestion and returns a status string; there is no reconciliation job for stale or missing cross-store records.
5. **Open, medium: production protections not established.** No login rate limiting, documented security-header policy, structured security audit log or end-to-end authorization test across MCP exists. Bearer tokens are held in browser `sessionStorage`; XSS resistance and token lifecycle need a dedicated review.
6. **Verified narrow controls:** scrypt password hashes, hashed bearer tokens, expiration check, project/paper/run ownership checks, exact code hash approval, atomic single-use approval update, and fail-closed Podman readiness appear in code and have API/unit coverage. Live graph owner isolation passed. These do not constitute a full production penetration test.

## Unverified functionality and prioritized remaining work

1. **Restore and verify the real Podman pipeline.** Repair host configuration ownership with appropriate local administration, provision/start a rootless machine and sandbox image, then rerun `test_live_podman_pipeline`. Verify actual predictions, metrics, critic classification and measured PDF report. Do not report an experiment result until this passes.
2. **Complete Phase 3 on independent papers.** Test reviewed extraction, aliases, evidence links, multi-hop paths, GraphRAG citations, tenant isolation and browser file upload with a larger labeled corpus. Add cross-store reconciliation for failed indexes and edits.
3. **Implement Phase 4 autonomous behavior.** Replace fixed `ORDER` and hard-coded Iris plan/code with bounded task-based supervisor decisions, real specialist actions, interruption/resume, correction and persistent scoped long-term/episodic memory. Test failure, conflicting evidence and prompt injection scenarios.
4. **Implement Phase 5 MCP end to end.** Add maintained SDK server/client, real protocol discovery/calls, server-enforced user and agent permissions, approval-bound execution tool, audit logs, frontend activity and adversarial integration tests.
5. **Implement Phase 6 general experiments.** Add type/spec registry, at least binary/multiclass/regression and small PyTorch runs, genuine prediction-derived metrics, model comparison and React laboratory. Run each in approved Podman containers.
6. **Implement Phase 7 production and research gates.** Versioned PostgreSQL/Alembic migrations and validated SQLite import; curated RAG/agent/experiment benchmarks, ablations, calibrated or explicitly qualitative verification, observability, security hardening, full dashboard and automated browser E2E tests.

**Final determination:** Current evidence supports a functional synthetic retrieval/GraphRAG/browser smoke path and an approval gate. It does **not** support declaring the full research reproduction application or Phases 1–7 complete.
