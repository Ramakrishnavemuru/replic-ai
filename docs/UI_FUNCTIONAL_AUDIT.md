# ReplicAI Lab UI and functional verification

Audit and implementation: 2026-10-30 (Asia/Kolkata). This report supplements the earlier phase audits; earlier successful service runs do not establish current availability.

## Outcome and boundaries

The existing React/Vite, FastAPI, SQLAlchemy/SQLite, LangGraph, Chroma, Neo4j and rootless Podman architecture was retained. The interface now has focused navigation, real account totals, project-scoped claims and saved experiment/run/report history, source inspection, environment diagnostics, accessible graph inspection, and responsive light/dark styling. Existing research verification semantics, generated Iris baseline, exact-code approval, container limits, retrieval, and report logic were preserved.

This is a stronger demonstration interface, not a claim of complete production readiness. Planning remains restricted to the included synthetic Iris fixture. Fixed LangGraph handoffs are explicitly labeled deterministic. Autonomous agents, MCP, OCR and general paper reproduction are not implemented. No research metrics or dashboard totals were fabricated.

## Architecture and initial audit checklist

- [x] Inventoried frontend, routes, backend adapters, database models, workflow, runner, retrieval/graph modules, scripts, existing tests, deployment configuration and earlier audit evidence before edits.
- [x] Mapped existing user actions to authenticated endpoints (table below).
- [x] Retained backend ownership checks, database persistence, retrieval/index implementations and approval-bound Podman execution.
- [x] Found missing connections: dashboard endpoint unused; saved experiments/runs/reports not discoverable from the UI.
- [x] Found stale project-response risk, lingering workflow state, generic validation errors and missing client request timeouts.
- [x] Found silent vector/graph indexing warnings on upload/review and silent graph-sync failure after execution.
- [x] Found source/graph controls without loading guards, graph controls operating on empty graphs, no keyboard route to inspect graph nodes.
- [x] Found no dedicated frontend test or lint commands and an oversized single frontend bundle.
- [x] Found deployment mismatch: Nginx default request limit below the API's 20 MB PDF allowance.
- [x] Exercised real local API, SQLite persistence, PDF upload/parser, retrieval, Neo4j, Ollama, and browser flows.
- [x] Attempted secure Podman integration; current environment blocker retained honestly.
- [x] Inspected desktop/mobile screenshots, console/runtime errors, and server logs.
- [ ] Exhaustive success/failure testing of every possible input/control combination, independent research-paper accuracy, production penetration/accessibility testing, and high-volume performance acceptance.

## UI/UX changes

- Nine focused views: Dashboard, Research Papers, Research Assistant, Claim Verification, Experiments, Agent Workflow, Knowledge Graph, Research Reports, Settings. URL hash navigation supports browser history. Page navigation preserves the current paper, experiment/code/run, and assistant conversation while staying in a project.
- Sidebar project selection and creation, real account totals, source library with clear synthetic labels, extracted-claim review, saved plan/run/archive tables and recorded workflow events.
- Restrained blue/neutral design tokens, compact borders, consistent controls, responsive tables with internal scrolling, readable logs/code, light/dark theme persisted locally.
- Labeled forms, native email/password validation, keyboard focus, skip link, aria-current navigation, live status/error messages, graph entity dropdown for keyboard users, reduced-motion handling.
- Indeterminate pending indicators (not fabricated upload percentages), disabled pending actions, empty states, client PDF limits plus server validation, project deletion confirmation and unsaved-code confirmation when switching projects.
- Backend readiness/errors remain visible. LLM-dependent answer/extraction controls disable if the provider is unconfigured/unreachable. General reproduction is visibly unavailable. No fake cancel/stop/MCP controls were added.
- Graph explorer loaded on demand; initial JS is about 259 kB, graph chunk about 451 kB, versus the earlier combined bundle over 500 kB. Graph rendering limits remain explicitly disclosed.

## Bugs fixed

1. Dashboard existed but was unused. Connected actual persisted counts and added an owner-scoped claim count.
2. Reloading lost access to saved experiments and reports. Added owner-scoped `GET /projects/{id}/activity` with claims, experiments, latest run IDs, measured run records and downloadable reports; UI can reopen persisted plans and runs.
3. Switching projects could accept late responses from the previous project and retain old workflow data. Guarded project/effect results and reset project-scoped state.
4. Completed run state could leave experiment controls misleadingly approved/running. Polling updates completion state; checkpoints with a run cannot be edited/reapproved/reexecuted through this UI.
5. Invalid API input displayed only a generic status. Request helper now formats Pydantic validation details, preserves timeout causes, handles 204 responses, includes authentication and expires invalid authenticated sessions.
6. Upload/review responses could hide indexing failures. Graph/vector status is displayed after confirmed writes; graph index retry is available.
7. Loading a saved extraction could overwrite edits made while it was pending. Browser tests exposed this race; source selection/editing is now disabled during requests and duplicate operations are guarded.
8. Graph refresh/source actions lacked progress states; empty graph controls appeared actionable. Added loading/error/empty states, cancellation on unmount, resize handling and disabled controls. Zoom clamps to supported bounds.
9. Graph inspection depended on pointer interaction. Added a keyboard-accessible entity selector with relationship/properties/source details.
10. Blank project names could pass validation and become empty after stripping. Backend now rejects whitespace-only names and consistently trims valid names.
11. Nginx's default 1 MB request limit conflicted with the API's 20 MB upload limit. Set 21 MB transport allowance and 300-second upstream read timeout. Actual Nginx runtime is not installed here, so this configuration was inspected but not exercised through Nginx.
12. Failed post-run graph synchronization was silently ignored. Persisted run logs now disclose the failed sync while preserving authoritative SQL results; regression tested with a failing graph double.
13. Visual QA found cramped mobile table columns and checkbox spacing. Tables scroll inside their containers and assistant checkboxes no longer inherit text-field minimum widths.
14. Aligned the assistant question length with the backend's 2,000-character limit and corrected skip-link handling so it does not change the active page.

## Interaction inventory and API map

“Mocked browser” establishes UI wiring/rendering only. “Real” below is restricted to the specific fixture and service described. Code inspection is not runtime verification.

| Interactive elements | Intended handler / backend | Verification and remaining boundary |
|---|---|---|
| Sign in / create account; email/password fields | POST `/auth/login`, `/auth/register`; hashed bearer session | Real browser sign-in and real API registration. Unit/API tests cover invalid access and logout. Every auth failure variant is not browser tested. |
| Sign out | POST `/auth/logout`, clear local session only on success | Existing real API logout-revocation test; UI handler inspected. Sign-out network failure not separately browser tested. |
| Sidebar navigation; browser back/forward; skip link | Local hash/page and focus state | All major views visited by real browser test; browser history and skip link inspected, not exhaustively automated. |
| Active project selector / create project / name | GET/POST `/projects`; project-specific effects | Real browser creation/selection; cross-owner backend regression; whitespace rejection; unsaved-switch confirmation inspected. |
| Refresh data | GET `/dashboard`, `/projects`, project papers/activity | Used by all real mutations; manual button wiring inspected. |
| Theme button / settings theme select | Local theme state and localStorage | Theme button and responsive state automated; select handler inspected. Dark screenshot captured. |
| Delete project | Confirmation then DELETE `/projects/{id}` | Real browser confirm/delete; existing backend record/file cleanup and ownership tests. Rejection/cancel branch inspected. |
| File chooser | Client PDF validation then multipart POST `/projects/{id}/papers` | Wrong type mocked browser; size/empty/type helper tests; real PDF browser upload and server parser. Same-file reselection enabled by clearing input. |
| Add synthetic sample | POST `/projects/{id}/sample` | Existing real API tests and retrieval demos; browser button code inspected. |
| Paper rows / Download PDF | GET `/papers/{id}`, authenticated `/file` blob | Real API details/file tests, real citation preview; paper row handler and filename inspected. |
| Search field / submit | GET `/projects/{id}/search?q=...` | Mocked no-results UI; real BM25 API smoke and literal page citation tests. |
| Plan experiment | POST `/claims/{id}/experiments` | Real browser/API on trusted fixture; unsupported fixture rejection covered by backend test and disabled UI. |
| Open experiment history | GET `/experiments/{id}`, optional GET `/runs/{id}` | Real browser reopen after reload; latest-run association backend test uses explicitly mocked metrics. |
| Source editor / Save code | PUT `/experiments/{id}/code` | Existing backend code-save and approval invalidation tests; UI pending/dirty restrictions inspected. Editor disabled after execution. |
| Approve this code | POST `/experiments/{id}/approve` | Real browser/API; hash, ownership, superseded approval and claim-change API tests. |
| Run in Podman / polling | POST `/experiments/{id}/runs`, GET `/runs/{id}` | Mocked browser HTTP 503 handling; backend mocked outcome/single-use tests. Real engine attempt failed before launch. No new measured result is claimed. |
| Generate report | POST `/experiments/{id}/reports`, authenticated download | Real browser download; existing PDF parser test confirms unexecuted wording. Post-run report blocked by live runner availability. |
| Saved report download | GET `/reports/{id}/file` | Mocked archive UI, real authenticated PDF download and history persistence tests. |
| Agent workflow view | GET `/experiments/{id}/workflow` | Real checkpoint creation/reopen, deterministic events in UI. No autonomous execution claim. |
| Assistant source / retrieval / rerank / corrective controls | Chat request payload / index selection | Mocked UI and real GraphRAG selection; reranking enablement follows backend setting. Every retrieval-mode/UI combination is not browser tested. |
| Index selected papers | POST `/papers/{id}/index` | Mocked browser confirmed success; real local Chroma/MiniLM smoke in BM25/vector/hybrid modes. Partial multi-paper failure stays visible. |
| Extract scientific information | POST `/papers/{id}/extract` | Mocked browser plus real local Ollama extraction smoke; result remains an unreviewed candidate. Scientific correctness unproven. |
| Review saved extraction / structured editor / Save review | GET `/papers/{id}/extractions`, PUT `/extractions/{id}` | Mocked browser load/edit/review, invalid JSON and pending race; existing backend quote/schema tests. |
| Conversation dropdown / new conversation | GET conversations/history, chat conversation ID | Mocked browser selection; real chat persistence via existing backend tests and live browser answer. |
| Question / Ask with evidence | POST `/projects/{id}/chat` | Mocked pending state plus real browser GraphRAG→Ollama→cited answer. No faithfulness benchmark. |
| Citation buttons / evidence trace / preview close | Authenticated PDF blob, native details, revoke URL | Mocked browser and real browser PDF preview; retrieved source paths tested live. |
| Run comparison / Load last evaluation | POST/GET `/projects/{id}/evaluations` | Mocked table/load UI and real synthetic retrieval evaluation script. Small fixture smoke only. |
| Refresh graph / Index project papers | GET knowledge graph, POST graph-index for project papers | Mocked browser including failure; real graph backend tests and real browser initial graph. Partial indexing is not transactional across papers. |
| Entity filter/search / Fit / zoom / node select / neighbor focus | Cytoscape state and camera | Mocked browser interaction; real graph UI initial data. Direct pointer node clicks/pan behavior not separately automated. |
| Graph source / Close source / original PDF link | GET `/papers/{id}/pages/{page}` and `/file` | Mocked browser source inspection. Original link handler inspected; actual source preview verified separately through live assistant citation. |
| Check services | GET `/health`, `/ai/status?probe=true`, `/graph/health` with settled outcomes | Real browser diagnostics; no editing of server secrets in browser. |

There are no existing pagination, stop/cancel, MCP permission, autonomous-agent start, or account deletion controls to test. Unsupported features were not represented with dead buttons.

## Feature verification matrix

| Feature | Frontend | Backend | Test | Status |
|---|---|---|---|---|
| Auth/projects/navigation | Redesigned, real browser | Real SQLite/auth | Browser + API | Passed for described paths |
| PDF upload → candidate claims | Real browser file chooser | Real parser + SQL | Browser + backend | Passed on synthetic PDF |
| Keyword evidence search | Mocked no-results UI | Real BM25/pages | Browser + real smoke | Passed narrowly |
| Semantic / hybrid retrieval | Existing controls retained | Real cached MiniLM + Chroma | Real persisted smoke | Passed on synthetic source |
| Question → GraphRAG answer → PDF citation | Real browser | Real Neo4j + Ollama | Live browser + two-PDF script | Passed narrowly |
| Scientific extraction/review | Mocked editor/review | Live LLM candidate + isolated validation tests | Mocked browser + live extraction script | Partial; scientific accuracy unmeasured |
| Claim → plan → approval | Real browser | Real deterministic checkpoint/approval | Browser + API | Passed for trusted Iris fixture |
| Approved execution → metrics → measured report | Error state tested with mock | Real Podman attempted | Live test failed with 503 | Blocked by engine forwarding |
| Run history / metrics association | History UI + mocked metrics | SQL reads | Mocked execution + persistence assertions | Passed wiring; no new live run |
| Agent workflow | Actual saved events | Fixed LangGraph sequence | Real checkpoint tests | Passed within deterministic scope |
| Graph rendering/controls/source | Mocked controls + real initial graph | Live persistence/traversal/owner isolation | 3 live tests + browser | Passed narrow fixture scope |
| Unexecuted report → archive/download | Real browser download | Actual generated PDF and persisted report | Browser + PDF parse | Passed |
| Responsive layout / themes | Desktop, tablet and mobile checks | N/A | Screenshots and overflow assertions | Passed checked views; no formal a11y audit |
| Settings/availability | Real diagnostics and theme | Real service probes | Browser + source inspection | Passed described paths |
| Autonomous agents / MCP / general experiment registry | Honestly absent | Not implemented | Not tested | Outside existing supported scope |

## Test results

Earlier failed browser runs identified selector errors, a real pending-extraction edit race, and too short a cold-index wait; failures were corrected and retested rather than hidden.

- Final frontend run: `RUN_REAL_E2E=1 RUN_AI_E2E=1 npm run test:e2e` — **7 passed** in 17.6 seconds: two helper tests, three mocked browser workflows, two real browser workflows. Both the basic API flow and GraphRAG/cited-PDF flow used the running backend and actual storage/services.
- `npm run lint` — **passed**, no warnings/errors. `npm run build` — **passed**, including TypeScript checks. Final output: initial JS 258.92 kB (79.84 kB gzip), separately loaded graph 450.52 kB (144.31 kB gzip). No chunk-size warning.

- Backend default suite: **34 passed, 4 skipped**. Skips are three opt-in Neo4j checks and one live Podman check. One existing Starlette/AnyIO deprecation warning remains. Most tests isolate services or mock execution; they do not prove real ML results.
- Live Neo4j: **3 passed** after starting the existing native service in the foreground. Initial background startup attempts left Bolt unreachable. Tests exercise persistence, idempotence, reviewed source paths, aliases, corrections, and owner/project/database isolation.
- Real local retrieval evaluation: **passed** using cached models and the synthetic Iris sample; BM25/vector/hybrid all returned source evidence. Evidence: `data/ui-audit-rag.json`.
- Real local Ollama answer/extraction: **passed**. Evidence: `data/ui-audit-live-answer.json`.
- Two-paper GraphRAG + Ollama: **passed**, 9 nodes, 12 relationships, both papers retrieved, cited answer. Evidence: `data/ui-audit-graph-answer.json`. Neo4j emitted a nonfatal warning about an unused `USES_METHOD` relationship type in this small fixture; warnings were not suppressed.
- Live Podman: **1 failed, 5 passed** on the runner suite. Five passing cases mock subprocess/engine. Actual run request returned HTTP 503 before launch. Starting the existing machine reported success, but its forwarded TCP socket refused connections afterward; restart then failed connecting to the gvproxy socket. No host fallback or sandbox weakening was introduced.
- Nginx runtime: **not tested**; no Nginx executable available. Configuration change inspected only.
- No independently labeled research faithfulness/accuracy benchmark, full keyboard/screen-reader audit, destructive concurrency stress, high-volume pagination/load test, or broad real-paper reproduction acceptance was performed.

## Changed files

| File | Purpose |
|---|---|
| [frontend/src/main.tsx](../frontend/src/main.tsx) | Workspace shell/pages, dashboard, claims/history/report wiring, state, approval UX, diagnostics, error boundary |
| [frontend/src/style.css](../frontend/src/style.css) | Shared tokens, themes, responsive layouts and accessible controls |
| [frontend/src/api.ts](../frontend/src/api.ts) | Authenticated requests, timeout/error formatting, PDF selection validation |
| [frontend/src/ResearchAssistant.tsx](../frontend/src/ResearchAssistant.tsx) | Types, provider availability, pending guards, extraction race fix, indexing notices |
| [frontend/src/KnowledgeGraph.tsx](../frontend/src/KnowledgeGraph.tsx) | Load/cancel/error states, index retry, keyboard inspection, empty controls, resize/zoom |
| [backend/app/main.py](../backend/app/main.py) | Owner-scoped activity/history, claim counts, blank-name validation, persisted graph-sync warning |
| [backend/tests/test_workflow.py](../backend/tests/test_workflow.py) | History/ownership/restart, blank name, latest run and graph-sync failure regression |
| [frontend/package.json](../frontend/package.json), [lockfile](../frontend/package-lock.json) | Playwright/ESLint dev tooling and test/typecheck/lint scripts |
| [frontend/eslint.config.js](../frontend/eslint.config.js) | TypeScript lint and hook rules |
| [frontend/playwright.config.ts](../frontend/playwright.config.ts) | Chromium/local webserver test setup |
| [frontend/tests/api.spec.ts](../frontend/tests/api.spec.ts) | Request/validation helper tests |
| [frontend/tests/workspace.spec.ts](../frontend/tests/workspace.spec.ts) | Mocked browser workflows and opt-in real API/AI browser checks |
| [frontend/nginx.conf](../frontend/nginx.conf) | Upload-size allowance and upstream timeout |
| [.gitignore](../.gitignore) | Ignore browser test runtime output |
| [This audit](./UI_FUNCTIONAL_AUDIT.md), [screenshots](./ui-screenshots/) | Handoff evidence |

No commit/diff claim is made; this checkout lacks usable Git metadata/tooling in the session. Generated browser traces, fixture databases, local retrieval results, and build output are runtime evidence, not source deliverables. Test accounts are synthetic; the browser tests delete their successful fixture projects, but there is no account deletion API and failed runs may leave clearly named fixture projects. Existing user records were not intentionally deleted.

## Exact run and verification commands

From the repository root, using the already installed project environment:

```sh
cd /Users/ramakrishnavemuru/Desktop/replicai-lab
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

In another terminal:

```sh
cd /Users/ramakrishnavemuru/Desktop/replicai-lab/frontend
npm ci
npm run dev
# http://127.0.0.1:5173/
```

For the optional verified local AI services, start `neo4j console` in a dedicated terminal and `OLLAMA_MODELS="$PWD/data/ollama-models" ollama serve` from the repository root in another. Configure backend `ENABLE_GRAPHRAG=true`, `NEO4J_URI=bolt://127.0.0.1:7687`, `NEO4J_USERNAME=neo4j`, `NEO4J_PASSWORD` to your existing local password, `LLM_PROVIDER=ollama`, `LLM_MODEL=qwen2.5:0.5b`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, and `TOKENIZERS_PARALLELISM=false`, then start/restart the backend. Do not put the password in browser code. These variables can be supplied via the existing server settings. Password setup is described in the main README. The session's configured backend uses process-local environment variables; no credential was added to source.

For Podman, use the existing [recovery instructions](./PODMAN_RECOVERY.md) in a normal terminal. Backend and Podman commands must share project-local `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, and `CONTAINER_CONNECTION=replicai-live`; do not relax rootless/network/read-only/approval constraints.

```sh
# repository root
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv/bin/python scripts/rag_demo.py --evaluate --output data/ui-audit-rag.json
# Requires running local Ollama:
LLM_PROVIDER=ollama LLM_MODEL=qwen2.5:0.5b HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv/bin/python scripts/rag_demo.py --require-llm --output data/ui-audit-live-answer.json
# Requires Neo4j credentials exported in this shell:
RUN_NEO4J_INTEGRATION=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests/test_graph_live.py
# Requires a working configured rootless Podman machine/image:
RUN_PODMAN_INTEGRATION=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests/test_podman.py
```

```sh
cd /Users/ramakrishnavemuru/Desktop/replicai-lab/frontend
npx playwright install chromium
npm run typecheck
npm run lint
npm run build
npm test
npm run test:e2e
# Opt-in real API browser flow; backend must already run on :8000:
RUN_REAL_E2E=1 npm run test:e2e
# Both real API and real AI flows, requiring configured Neo4j/Ollama backend:
RUN_REAL_E2E=1 RUN_AI_E2E=1 npm run test:e2e
```

Default browser tests skip the two opt-in real flows. Playwright starts/reuses Vite on port 5173. Real browser tests use the actual local database with unique synthetic accounts and fixture projects; they are not routed through mocks. The three mocked browser tests intercept APIs deliberately. Two helper tests exercise validation/request handling without a browser. Screenshot capture is part of the real browser checks.

## Screenshots

Captured from the actual local app, with synthetic source data clearly identified:

- [Dashboard desktop](./ui-screenshots/dashboard-desktop.png), [dark](./ui-screenshots/dashboard-dark.png), [mobile](./ui-screenshots/dashboard-mobile.png)
- [Paper library](./ui-screenshots/research-papers-desktop.png), [claims](./ui-screenshots/claim-verification-desktop.png)
- [Experiments desktop](./ui-screenshots/experiments-desktop.png), [mobile](./ui-screenshots/experiments-mobile.png), [workflow](./ui-screenshots/agent-workflow-desktop.png)
- [Real GraphRAG answer](./ui-screenshots/live-research-answer.png), [real graph](./ui-screenshots/live-knowledge-graph.png)
- [Assistant](./ui-screenshots/research-assistant-desktop.png), [graph availability](./ui-screenshots/knowledge-graph-desktop.png), [reports](./ui-screenshots/research-reports-desktop.png), [settings](./ui-screenshots/settings-desktop.png)

Account totals in these screenshots belong to the temporary browser fixture account. Zero completed runs is intentional. A displayed synthetic 95% claim is source text, not a reproduced result.

## Remaining production-readiness work

1. Restore stable host Podman forwarding and rerun the real runner/metrics/PDF acceptance in a normal persistent terminal. Existing prior-run evidence remains historical; this session did not reproduce it.
2. Add bounded pagination/cursor APIs for papers, activity, conversations and reports; current history loads all project records. Move expensive PDF parsing/indexing to durable workers and add cross-store reconciliation/retry jobs. Graph node rendering remains bounded and truncation is disclosed.
3. Formally audit keyboard/screen-reader behavior, contrast and touch targets; add axe coverage, browsers beyond Chromium, and richer mobile assistant/source-preview scenarios. This is not a WCAG conformance claim.
4. Add production migrations, backups, rate limits, security headers, deployment/runtime integration tests, traces and operational monitoring. Validate the Nginx changes through an actual deployment.
5. Expand independent-paper extraction and retrieval/faithfulness evaluation; inspect reviewed scientific claims and source provenance. Tiny synthetic retrieval scores are not general research quality evidence.
6. Treat autonomous agents, MCP permission enforcement, general experiment types and model comparisons as separate bounded engineering work. The existing deterministic workflow must not be marketed as autonomous research reproduction.
7. Reduce broad API return typing further with shared response schemas/generated clients and split the main workspace component into smaller page modules. Core domain types are explicit, but response validation and complete UI component isolation remain future work.
