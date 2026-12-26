# Frontend verification

[Completion report](../FRONTEND_REDESIGN.md) · [Browser captures](README.md) · [Results and image checksums](results.json) · [Repository test instructions](../TESTING.md)

## Outcomes

| Check | Result |
|---|---|
| TypeScript, ESLint and production build | Passed. Vite finished in 3.34 s in the recorded build. |
| Vitest | 26 passed across two files. Five new tests cover repair line numbers, scientific text rendering, event filters, policy provenance and keyboard access to zero-valued measurements. Node reported a local storage path warning under jsdom. |
| Chromium compatibility and errors | 5 passed, 4 opted out in 6.5 s. Includes mocked assistant and graph states, typed upload errors, authentication headers and mobile navigation. Two opted-out API cases ran with the next suite. Live Ollama and GraphRAG remained off. |
| Chromium with the API and worker | 8 passed in 1.7 min. The route test checked 32 distinct hash destinations at 1280 × 800 and 390 × 844. The default desktop viewport was 1440 × 960. |
| Approval and navigation rerun | Both tests passed in 32.9 s after the final dashboard and approval changes. Switching between two pending requests cleared the reviewer note and confirmation. Rejecting the second left the first available for separate review. The navigation badge changed from two to one. These tests overlap the full suite. |
| Python 3.11 | 110 passed, 29 skipped, 5 SWIG deprecation warnings in 83.41 s. The default suite skips 25 opt-in worker tests and four graph cases. The browser suite separately exercised the real worker. |
| Python quality and archive | Ruff lint passed. The scoped format check passed for 11 files. The synthetic workspace restart check passed. Policy output matched the checked-in record. Regenerating the UI projection in memory matched the JSON shipped in the application. |
| Frontend dependencies | Full npm audit reported zero findings after updating the lock and using the direct KaTeX version for nested consumers. This check covers the JavaScript dependency tree only. |
| Compose | Base and combined store and worker configuration validation passed. The overlay check used disposable placeholder values for mandatory password variables. No services were deployed. |

## What ran

Playwright opened the Vite application with a real FastAPI test server, temporary SQLite database, file store and Chroma index. The server loaded the local MiniLM model in offline mode. Text generation, extraction and external scholarly responses used controlled providers in the backend tests. Graph interaction used the scoped fallback with Neo4j unavailable. Only test accounts, generated papers and synthetic tables were used. No prior public approval was applied.

The full browser pass covered authentication and persistence, dark and light themes, workspace selection, PDF processing, source navigation, paper comparison, graph filtering, the command palette, reports and CSV, PDF and ZIP downloads. The mobile navigation sweep checked for page-level overflow, uncaught browser exceptions, HTTP 404s and server errors. Individual large tables and diagrams can scroll inside their panels.

The worker ran in a disposable rootless Podman VM. Code execution went through the existing operation review and isolation checks. The repair scenario intentionally used more neighbors than training rows. The test exercised separate decisions for execution, changed code, validation trials with a control, and final evaluation. It rejected a new hypothesis design before execution. Synthetic results have no bearing on the four archived public benchmark conclusions. The 13 policy expectations remain unreviewed.

## Findings and fixes

- Browser inspection exposed oversized graph controls, overlapping labels and narrow-screen layout issues. The fixes scoped SVG sizing, adjusted graph labels and constrained scrolling to the appropriate panels.
- The reader now bounds outline pagination when a response lacks a total. Development dependency prebundling keeps React and lazy modules consistent. Tests use scoped locators for repeated navigation and review controls.
- The dashboard distinguishes quick project totals from laboratory runs. One observation is shown as a value instead of drawing a trend. A pending request must belong to the selected workflow and match its current gate before the decision controls appear.
- The first two-request inspection showed that the sidebar could display a previous count until its next ten-second poll. The workflow view now refreshes the shared workspace overview when the pending count changes.
- The initial frontend audit flagged four low-severity findings in the math dependency tree. The new lock deduplicates KaTeX. Rendering tests passed with raw HTML, images and external links disabled.
- The dedicated test VM initially failed to reconnect to its forwarding socket on restart. Retrying startup restored connectivity. The worker and browser server used the same isolated test session.

## Measured bundle sizes

| Vite output | Uncompressed kB | Gzip kB |
|---|---:|---:|
| Main JavaScript | 412.23 | 125.75 |
| Main stylesheet | 62.41 | 15.13 |
| Code editor | 337.92 | 114.91 |
| Graph engine | 443.96 | 141.80 |
| Scientific text JavaScript | 445.83 | 133.52 |

The last three modules are separate dynamic imports. Sizes come from build output. They exclude fonts, other chunks, transport overhead and API payloads. No field latency, cross-browser compatibility, manual screen-reader certification or deployment claim follows from these measurements.

## Reproduction

From the repository root, use the isolated environment described in [Testing](../TESTING.md). The default frontend checks are independent of the worker.

```sh
export REPLICAI_TEST_PYTHON="$PWD/.venv311/bin/python"
npm --prefix frontend run typecheck
npm --prefix frontend run lint
npm --prefix frontend run test:unit
npm --prefix frontend run build
npm --prefix frontend audit --json
LAB_ISOLATED=1 npm --prefix frontend run test:e2e
```

For the worker-backed suite, first configure a disposable rootless engine, the reviewed image ID and scratch directory as described in [Sandbox](../SANDBOX.md). Use the locally cached embedding model. The test server creates fresh stores. Save captures in a new output directory.

```sh
export HF_HOME="$PWD/data/models" HF_HUB_OFFLINE=1
export TEST_VECTORS=true LAB_ISOLATED=1 RUN_LAB_INTEGRATION=1 LAB_EXTENDED=false
npm --prefix frontend run test:phase -- --output="$(mktemp -d)"
```
