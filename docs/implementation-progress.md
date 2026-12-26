# Implementation progress — 2026-10-28

## Target architecture and verification decision — 2026-11-01

The supplied full-platform vision is mapped to ordered local acceptance gates in `docs/PROJECT_BUILD_BLUEPRINT.md`. The existing Iris workflow remains a partial baseline, not an autonomous multi-agent system. The first confidence-aware critic slice now persists deterministic evidence basis, missing information, a recommended next action and a reproduction status alongside the existing classification. It assigns no invented confidence percentage and never calls a single discrepant run a contradiction. The default backend suite after this change: **36 passed, 4 optional live-service skips**. No new live Podman, Neo4j or broad benchmark result is claimed by this entry.

## Local system audit — 2026-11-01

See `docs/FINAL_LOCAL_PROJECT_AUDIT.md` for commands and evidence. SQLite-only database URL enforcement was added and regression tested. Backend suite: **35 passed, 4 opt-in skips**. React build and lint passed. Playwright: **5 passed, 2 opt-in skips**; separately, real API browser and real GraphRAG browser tests each passed. Live Neo4j suite: **3 passed**. Real local Ollama/Chroma hybrid/corrective and two-PDF GraphRAG demos passed. The real Podman suite: **6 passed**; Iris accuracy 0.9666666666666667, measured verification and PDF confirmed. MCP, dynamic LangGraph routing, Breast Cancer/Wine/Diabetes/PyTorch experiments and ablations remain absent. The project is not complete.


## Phase 3 continuation — 2026-10-30

Fixed graph retrieval that required every source to have a numeric claim. Reviewed Paper → Dataset/Model/Methodology → DocumentChunk paths now return evidence without a numeric claim, retaining source IDs and actual persisted edges. Queries enforce owner, project, selected paper and human-review filters; results merge by source ID. Entity alias dictionaries now respect type, and CNN aliases resolve within Model only.

Verification: default backend suite **33 passed, 3 opt-in skips**. Real Neo4j suite **2 passed**, including a new methods-only synthetic document test: no result before reviewed indexing, idempotent reviewed indexing, exact source evidence and two-edge path, owner/project/paper isolation. Initial live attempts failed because Neo4j was stopped; startup and tests in one host process succeeded. No new real LLM or browser acceptance result is claimed. Podman runner and approval code were not changed; the previously verified real pipeline remains the last execution evidence.

Phase 3 remains partial: automatic semantic relationship extraction, ambiguity review/correction, broader cross-paper evaluation and complete browser acceptance remain outstanding. Phase 4 has not started because the required Phase 3 gate is not yet complete. Existing fixed Iris workflow remains operational, not autonomous.


## Podman follow-up — 2026-10-30

The prior Podman blocker is resolved for the synthetic Iris pipeline. Real integration: **6 passed** (one live pipeline, five mocked cases); real accuracy 0.9666666666666667 on 30 test samples, stored logs/metrics and measured PDF confirmed. Live sandbox checks passed; clean machine restart verified. Full default backend suite: 33 passed, 2 opt-in skips. See `docs/PODMAN_RECOVERY.md` for evidence and exact commands. This supersedes earlier Podman-unavailable statements only; other phase gaps remain.


## Independent final audit update

See `docs/FINAL_PROJECT_AUDIT.md` for the current module table, exact commands, observed results and remaining acceptance gates. The final standard suite passed **33 tests with 2 opt-in skips**. Live Neo4j and two-synthetic-PDF GraphRAG/Ollama smoke tests passed; the opt-in Podman pipeline failed before execution with HTTP 503, so no real experiment metric or measured report is claimed. A stale Neo4j claim after a SQL edit was reproduced and fixed; live recheck and a rollback regression test passed. Direct browser smoke testing reached a cited GraphRAG answer and exact-code approval, then displayed the Podman failure. Phases 4–7 remain materially incomplete.

## Audit and prerequisite status

Phase 3 is partial. Live Neo4j persistence, scoped graph queries and a two-synthetic-PDF GraphRAG retrieval and cited Ollama answer were exercised. Rich entity resolution, broad evaluation and complete browser acceptance remain outstanding. The current LangGraph workflow is a fixed Iris workflow, not the six-agent supervisor required by Phase 4. MCP integration cannot be truthfully described as integrated with agents until those agents exist. Phase 4 remains unimplemented. The Phase 3/4 request explicitly requires Phase 3 acceptance before Phase 4; the Phase 5 request requires working prior agents and orders Phase 5 before Phase 6 and Phase 7.

## Completed work and verification

- Added an opt-in two-question synthetic retrieval comparison to `scripts/graph_demo.py`. The live run compared BM25, vector, hybrid and GraphRAG on the same two labeled PDF pages. All modes had Recall@10 and Precision@10 of 1.0 for these two questions; GraphRAG evidence paths matched persisted graph edges. Measured latencies and null unmeasured answer-faithfulness fields are stored in `data/graph-demo-evaluation.json`. This is a small smoke evaluation, not a general benchmark or evidence of improvement.
- Restored local Ollama with `qwen2.5:0.5b`. The authenticated two-synthetic-PDF demonstration returned evidence from both papers and a real cited LLM answer after the namespace fix; output is `data/graph-demo-restored-ollama.json`.
- Graph retrieval now includes authorized Experiment and Result entities and the `TESTS_CLAIM` and `PRODUCES_RESULT` path. The opt-in live Neo4j test passed using a synthetic stored run; this verifies graph traversal, not experiment execution or a measured model result. Standard suite: 32 passed, 2 skipped.
- Follow-up: fixed a cross-database collision in Neo4j DocumentChunk keys while preserving the Chroma source ID for citations. The live Neo4j test now indexes identical documents with identical numeric IDs in two namespaces and retrieves both independently: 1 passed. Existing graph chunks created before this change must be reindexed through `POST /papers/{id}/graph-index` to use namespaced keys.
- After this fix, the two-synthetic-PDF retrieval demonstration returned 9 nodes, 12 edges and evidence from both papers (`data/graph-demo-namespace.json`). The attempted real LLM answer in this run failed with HTTP 503 because Ollama did not respond; the earlier cited answer remains a separate historical result. Standard backend suite: 32 passed, 2 skipped.
- Added Neo4j graph indexing, retrieval, authenticated routes, Cytoscape explorer and synthetic demonstration. See `docs/phase3-verification.md` and `docs/completion-table.md`.
- Fixed PDF line-wrapped claim extraction, missing graph refresh after upload, and graph namespace isolation between separate application databases. Added authenticated page text for inspecting source evidence.
- Standard suite: 32 passed, 2 opt-in integration tests skipped. The live Neo4j test passed separately, including same-ID database namespace isolation. Before the namespace change, the full suite with Neo4j enabled passed 33 tests with one Podman skip. Frontend production build passed with a bundle-size warning.
- Browser verification showed an empty graph for a new project after the namespace fix, then six real nodes after adding the synthetic sample. The new page-text view has API tests but its final browser interaction remains unverified.
- Podman verification failed to connect to the machine socket; no live experiment metric is claimed.

## Remaining work and continuation

1. Finish Phase 3 extraction, entity review, multi-hop evaluation and browser acceptance; re-run the two-PDF demo after namespace changes.
2. Implement and verify Phase 4 supervisor, six specialist agents, bounded correction, persistent memory and approval resume.
3. Phase 5: audit official MCP SDK and implement server, client, authorized tools, permission enforcement, audit trail and real protocol integration tests; integrate with the real agents.
4. Phase 6: implement and verify generalized datasets, experiment specifications, model families, approved Podman execution and real metrics.
5. Phase 7: implement and verify benchmarks, PostgreSQL migrations, security, observability and dashboards.

No Phase 5, 6 or 7 implementation or acceptance is claimed in this checkpoint. Preserve existing SQLite data and graph records during any migration.

## Additional Phase 3 verification — 2026-10-30

Canonical entity keys now participate in reviewed graph retrieval, so a CNN query can retrieve both abbreviated and expanded architecture mentions across papers. Added a real Neo4j test with two synthetic papers verifying one canonical Model, source-backed paths for both papers, owner isolation and removal of the old evidence link after human review correction. Live Neo4j suite: **3 passed**. The initial new fixture failed validation because its quote was shorter than five characters; corrected the fixture to use the full literal sentence without weakening validation. Default suite before that fixture-only correction: **33 passed, 4 opt-in skips**.

Podman runner, approval handling and experiment code were unchanged. Phase 3 remains partial: semantic ambiguity resolution and review UI, broader independent-paper evaluation and full browser acceptance still require implementation/verification. Phase 4 has not begun; no completion is claimed.
