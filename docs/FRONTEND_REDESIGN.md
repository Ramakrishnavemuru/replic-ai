# ReplicAI — The Intelligent Research Laboratory

[Route audit](FRONTEND_INVENTORY.md) · [Browser gallery](redesign/README.md) · [Test record](redesign/checks.md) · [Deployment boundary](RELEASE_CHECKLIST.md)

## 1. Previous frontend

The original shell combined legacy project screens with a versioned research workspace. Its 32 hash routes were functional, but reviewing a paper, selecting its claim and configuring an experiment involved repeated searches. The dashboard repeated statistics, and the task ledger, code and scientific comparisons depended heavily on text and raw objects. The [route inventory](FRONTEND_INVENTORY.md) identifies the page, module and representative API for each destination.

The redesign keeps the established project ownership model, database, extraction and verification policies and approved worker pipeline. It adds no backend routes, migrations or permissions.

## 2. Visual system

The shared stylesheet defines dark navy and light surfaces, blue actions, teal evidence accents, semantic state colors, spacing, visible focus, shadows and rounded panels. Status is also expressed in text. The interface uses locally bundled Inter and JetBrains Mono fonts. A layered mark, a procedurally drawn torus on the access screen and a line study in the dashboard banner identify the lab. These illustrations represent no measurements. The torus redraws on resize and has no background animation loop. Reduced-motion preferences suppress transitions.

## 3. Architecture

The existing React and TypeScript application retains Vite, TanStack Query, Lucide, the two API proxy forms, hash navigation and the shared theme. The shell owns the command palette, grouped sidebar, workspace selection, notifications, account and navigation controls. A typed navigation intent carries identifiers, a question or a selection to the next view. It does not carry review permission. A project change clears the previous investigation context.

The local component system uses native controls and dialogs, CSS grid and SVG. CodeMirror, the markdown and math renderer, Cytoscape, the workflow area, the experiment area and the portfolio load separately. Small charts use HTML controls and SVG so exact values remain accessible with a keyboard. The agent map derives connections from the sequence of recorded starts. The academic archive is a small generated projection of checked-in evidence.

## 4. Redesigned journeys

| Area | Main interaction |
|---|---|
| Access and dashboard | Sign in or register, show or hide passwords, choose a theme, switch workspaces, open recent sources and follow the research stages. Change the distribution or activity series. |
| Workspaces | Create and edit the objective and scope, inspect the current workflow and decisions, navigate related records and trace a claim. |
| Library and reader | Upload or import, change view, inspect a paper in a side sheet, select a group, search page text, open citations, resize the reader and inspect the extracted interpretation. |
| Research | Ask about a collection, inspect streamed quotations and source pages, explore discovered metadata, review claims, filter graph relationships, compare evidence and follow a gap into a draft. |
| Data | Register and version datasets, inspect profiles, distributions, leakage, missingness, duplicate counts and correlations, then configure a derived version. |
| Experiments | Start from a testable claim, select a version, review quality, configure supported model, preprocessing, split and metric options, generate a plan and inspect the frozen Python before review. |
| Monitoring and verification | Inspect event times, logs, cancellation, available resource readings, artifacts, curves and fold measurements. Compare selected runs and inspect a unit-aligned deviation against a fixed tolerance. |
| Autonomous research | Review the proposed workflow, ten server roles, actual transitions, durations, task decisions, tool events, errors, budget usage and approvals. Follow failed runs into a versioned repair. |
| Optimization and hypotheses | Compare the validation control with trials, switch the horizontal axis and inspect settings. Separate final benchmark values, compare proposals and register paired designs for review. |
| Reports, evaluation and settings | Search the catalog, inspect or print a section, export a record, inspect measured benchmarks, choose appearance and check service availability. |
| Compatibility | The four original project routes, classic assistant and graph tools, experiment history, saved reports, Operations, Research Memory and Autonomous Reports remain accessible. |

## 5. Interaction details

Use **Ctrl K** or **⌘ K**, arrow keys and Enter to open a page or result. Escape dismisses the palette. Workspace-scoped search includes authenticated papers, scientific claims, datasets, runs and the latest 100 plans. Recent page and paper references live in session storage. Theme, rail layout, collapsed groups, graph layout and library view are browser preferences. The library allows up to ten selected papers and supports undoing a cleared selection. Deletions retain confirmation.

The PDF reader combines lazy page previews, searchable extracted text, a section outline and an inspector. Figures and citations use authenticated source endpoints. Markdown rendering drops raw HTML, suppresses external image and link loading and disables trusted KaTeX commands. The graph has keyboard selection, search, zoom, fit, fullscreen where supported, an overview map and server-backed neighbor expansion. The comparison matrix can hide categories, empty rows or agreements. Only current, directly comparable nonnegative values have magnitude bars.

Experiment controls preserve the server schema. Blank algorithm selection requests a proposed draft. Choosing a supported algorithm exposes draft preprocessing and evaluation options. The review view adds conditional parameters and leakage checks. CodeMirror is read-only, with syntax highlighting, line numbers, clipboard and file download. Repairs retain both source versions and the server diff, including configuration changes. A separate reviewer decision is required for changed work.

## 6. Files

All UI paths below are relative to `frontend/src`.

- New modules in `lab/` include `Identity.tsx`, `Shell.tsx`, `CommandCenter.tsx`, `Visuals.tsx`, `ScientificText.tsx`, `CodeView.tsx`, `AgentMap.tsx`, `StudiesArchive.tsx`, `benchmarks.json` and `system.css`.
- Updated modules include `main.tsx` and the lab files `context.tsx`, `Home.tsx`, `Library.tsx`, `Analysis.tsx`, `Claims.tsx`, `Discovery.tsx`, `Research.tsx`, `Studies.tsx`, `Network.tsx`, `Laboratory.tsx`, `Experiments.tsx`, `Autonomous.tsx`, `Investigations.tsx` and `Portfolio.tsx`.
- Frontend configuration and verification include `package.json`, `package-lock.json`, `tsconfig.json`, `vite.config.ts`, `playwright.phase.config.ts`, the six specs in `acceptance/` and `unit/redesign.test.tsx`.
- The repository also contains `scripts/export_ui_benchmarks.py`, updates to the README, project status and testing guides, the inventory, this report and the new `docs/redesign/` evidence directory. Existing screenshots and recorded scientific evidence remain intact.

## 7. API integration

The shared API client attaches the session or existing bearer credentials, preserves multipart payloads and handles expired sessions. Query reads use AbortSignal, scoped keys, a short freshness window and a limited retry for transient network errors. Search input is debounced where it triggers repeated reads. Large lists are paginated. The report service filters on category and claim. A text search reads the remaining scoped catalog pages on demand and filters locally. Uploads retain byte progress. Assistant progress comes from the NDJSON stream. The agent timeline merges observed event IDs with the fallback event endpoint, retaining the most recent 600 in the UI. The run monitor uses two-second polling and shows elapsed time since submission while waiting. It exposes only recorded telemetry and available result types.

## 8. Scientific and authorization boundaries

Integer project claims and UUID scientific claims remain separate. Extraction acceptance, execution permission, numeric closeness and scientific verification have distinct meanings. The Approval Center lists pending decisions from the latest 100 loaded workflows. Selecting another workflow resets the note and confirmation and opens its own request. The UI preserves the code fingerprint, exact request digest, review checklist, operation list, approval history and separate validation, final-evaluation and hypothesis gates. Approval remains an authenticated reviewer action. The worker and backend enforce decisions. No executable code, credentials, dataset bytes or privileged tool transport are embedded in the benchmark archive.

Retrieval uses the evaluation endpoint. Other panels are generated from the recorded [agent arms](phase-5/agents/), [grid](phase-5/grid/cycle.json), [random](phase-5/random/cycle.json), [TPE](phase-5/tpe/cycle.json), [public-data runs](phase-3/results.json) and [policy cases](phase-5/policy.json). The agent comparator is the single-service baseline. Each arm contains two synthetic cases and one injected fault. Study counts are trial budgets. Hypothesis counts refer to paired seeds. The original four K-means explorations remain inconclusive. No public experiment was rerun for this redesign. The **13 policy tests are unreviewed** and do not measure agreement with a human reference. Refresh the projection from the repository root with `.venv311/bin/python scripts/export_ui_benchmarks.py`.

## 9–12. Verification, performance and screenshots

See the [test record](redesign/checks.md) for browser conditions, executed commands, passes, skips, bundle sizes and findings. The [screenshot gallery](redesign/README.md) contains actual Chromium captures of disposable workflows. Screenshots show the synthetic fixtures and recorded evidence views. Results in different runs can differ.

## 13. Limits

- The UI uses the existing page-image renderer and extracted text. A scan without usable OCR cannot support reliable section search. The graph exposes the entities present in the scoped index. A separate status identifies Neo4j availability.
- Large tables use bounded scrolling, sticky headings and pagination. The report text filter fetches metadata pages and may take longer in very large workspaces. The gap text filter acts on the current result page.
- The private MCP transport exposes capabilities and event summaries. The UI does not reconstruct raw tool inputs, hidden reasoning, progress percentages, unsupported telemetry or parameter importance. Trials are exploratory and distinct from independent evaluation.
- The hypothesis API accepts review decisions and registered designs. A revised question starts a new draft, preserving the original candidate. Only recorded measurements and available chart types appear.
- This work verifies a local academic build. The existing private deployment, dependency and owner approval gates remain in force.

## 14. Start the application

Use the repository root and the installed Python 3.11 environment. Follow the [project setup](../README.md) for a clean installation. Starting the API runs migrations against the configured store. Back up an existing installation or choose a fresh development database and storage directory first.

```sh
.venv311/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

In another terminal run the frontend.

```sh
npm --prefix frontend run dev
```

Open [ReplicAI Lab](http://127.0.0.1:5173). For isolated execution, follow [the rootless worker setup](SANDBOX.md). Start a single worker in another terminal with the same database, storage, image ID and scratch configuration as the API.

```sh
.venv311/bin/python -m backend.app.intelligence.worker
```

