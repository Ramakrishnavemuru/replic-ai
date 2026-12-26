# ReplicAI Lab · Phase 3 completion report

[Benchmark results](BENCHMARK_RESULTS.md) · [Test record](TESTING.md) · [API](API.md) · [Schema](EXPERIMENT_SCHEMA.md) · [Sandbox](SANDBOX.md) · [Verification rules](CLAIM_VERIFICATION.md)

## Audit and preserved behavior

The starting project had FastAPI, Alembic, SQLAlchemy, SQLite/PostgreSQL, session and bearer authentication, paper ingestion, OCR, UUID scientific claims, an evidence graph, local vectors, comparisons, gap analysis and discovery. Its older Iris workflow used integer claims, a fixed code path, LangGraph checkpoints and a single accuracy result. That contract could not support general datasets, immutable scientific experiment versions or independent verification.

The existing workflow, routes, project ownership, parser, approval checks, graph isolation, themes, hash navigation and Vite/nginx routing remain. The new laboratory has its own SQL records, state transitions and worker. Historical screenshots and evaluation files remain. No user database, account, provider credential or paper was used in tests. The test harness created a separate rootless Podman Machine. No existing machine was reset.

## Run the application

Use the [native setup](../README.md#local-setup). Install or refresh the Python environment from `backend/requirements.lock` and use `npm --prefix frontend ci` for a fresh frontend installation. A Unix-like host and rootless Podman with delegated cgroups v2 and seccomp are required for execution. Build, inspect and configure the [approved image](SANDBOX.md) first. Share the same database URL, LAB_IMAGE_ID and limits with the API and worker. Back up your intended database and storage before upgrading.

```sh
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Run `.venv/bin/python -m backend.app.intelligence.worker` and `npm --prefix frontend run dev` in separate terminals from the repository root. Open [the workspace](http://127.0.0.1:5173) and [API schema](http://127.0.0.1:8000/docs). No API secret belongs in a Vite variable. Lack of an approved image permits preparation, review and analysis but blocks approval. A queue needs a running worker. The sample benchmark image ID identifies a temporary build. Use the ID of the image installed on your own engine.

## User workflow

| Screen | Action and evidence |
|---|---|
| Scientific Claims | Inspect and review a testable UUID claim. Acceptance is separate from scientific verification |
| Dataset Library | Associate a paper or claim, upload CSV, TSV, JSON, JSONL or primitive Parquet, or review an approved catalog source. Search, archive, restore and delete unused records |
| Dataset Intelligence | Review missing data, duplicates, types, imbalance, correlations, outliers, distributions, preview, quality and leakage. Save a derived version, download originals and export quality reports |
| Experiment Studio | Select evidence and data, propose a plan, configure features and estimator, review partition checks and assumptions, generate Python, inspect validation and policy, request changes, reject, approve or enqueue |
| Experiment History | Inspect progress events, bounded logs, duration, status, configuration, artifacts, actual metrics, curves, matrices and previous failures. Cancel, compare or rerun |
| Verification Reports | Compare cited results with measured values and locked tolerances. Inspect method differences, evidence gaps and hypotheses. Export JSON, CSV, Markdown or PDF |
| Dashboard and research tools | Inspect real totals and current claim outcomes. Find completed runs and their evidence in the existing research index and graph |

## Architecture and implementation inventory

- [Data](DATASET_INTELLIGENCE.md) and [preprocessing](DATA_PREPROCESSING.md) live in `backend/app/intelligence/datasets.py`, `tabular.py` and `protocol.py`. Bounded ingestion preserves bytes and checksums. Material derivations preserve lineage. Training transformations fit only on training records.
- [Engine](EXPERIMENT_ENGINE.md) and [tracking](REPRODUCIBILITY.md) use `planning.py`, `experiment.py.txt`, `execution_state.py`, `worker.py`, `sandbox.py` and `collection.py`. SQL approval binds the reviewed configuration, code, split, dataset and limits to a full image ID. `experiment-runner/Containerfile` supports a classical build and an extended CPU build.
- Classification supports logistic regression, decision trees, random forests, SVM, nearest neighbors, Gaussian naive Bayes, gradient boosting, XGBoost and a dense ANN. Regression supports linear, Ridge, Lasso, decision tree, random forest, SVR, gradient boosting and a dense ANN. Clustering supports K-means, DBSCAN and agglomerative clustering.
- `verification.py` extends comparison with units, metric direction, precommitted tolerances, conditions, repeated-run statistics and conservative evidence rules. The optional provider can only rank existing hypotheses and citations. No provider owns a measurement or verdict.
- `lab_models.py`, `backend/migrations/env.py` and `backend/migrations/versions/0003_lab_reproduction.py` add [ten tables](DATABASE.md) after 0002_research. No destructive downgrade is provided.
- `lab_api.py` and `datasets.py` install authenticated [REST endpoints](API.md) for datasets, snapshots, decisions, runs, artifacts and verification. Integration updates include intelligence `__init__`, config, security, claims, chunking, entities, network and research_search, plus `main.py` and `rag/routes.py` for deletion guards.
- UI changes live in `frontend/src/main.tsx` and `frontend/src/lab` under Laboratory, Experiments, laboratory.css, context and Claims. Native SVG, tables and CSS reuse the existing shell. Frontend dependencies did not change. Both backend dependency locks were refreshed for pandas and PyArrow.
- Validation includes `backend/tests/test_laboratory.py`, `reproduction_benchmark.py`, `browser_server.py`, `test_workflow.py`, `test_research.py`, `research_benchmark.py`, `frontend/acceptance/laboratory.spec.ts`, `frontend/playwright.phase.config.ts` and `frontend/unit/lab.test.tsx`. The checkout has no Git metadata. The inventory describes the files edited for this phase.
- See README, AGENTS, `.env.example`, `.gitignore` and the updated architecture, dataset, protocol, engine, API, evaluation, testing, security and operational guides. [Saved benchmark artifacts](phase-3/results.json) include four independent job records and logs.

## Validation summary

The [recorded commands](TESTING.md) produced 108 backend passes and four opt-in graph skips in the extended run. Five separate live Neo4j checks passed including those four skips. The standalone backend suite passed 85 with 27 optional skips. Frontend checks passed 17 unit tests, five default browser cases with four optional skips and five isolated real-API cases. Ruff, eslint, TypeScript, Vite, Compose configuration, BEIR and migration checks passed.

[Download the benchmark archive](reproduction-artifacts.zip). Four of four curated cases ran. Mean duration was 1.705 seconds. Mean absolute silhouette difference was 0.003950. All four were within the predefined 0.02 threshold and remained scientifically inconclusive. The archive contains 51 checksummed files, their checksum list and the detailed report.

## Acceptance checklist

| Criterion | Observed result |
|---|---|
| Preserve Phase 1 and Phase 2 | Passed synthetic browser paths, legacy API and Podman tests, live retrieval regression and graph checks |
| Manage immutable data versions and real profiles | Passed five file formats, limits, archive, download, derivation, duplicate, missing value, imbalance, outlier and ownership checks |
| Prevent identified leakage and reproduce partitions | Passed target, ID, group, chronological and reproducible partition tests. Live fold means matched training-only calculations |
| Use evidence and validate plans | Passed typed proposals, cited suggestion checks, invalid algorithms and parameters, metric mismatch and tolerance checks |
| Generate, validate and approve code | Passed immutable snapshots, Ruff and AST, pre-approval refusal, version invalidation and tamper checks |
| Execute isolated jobs with limits, cancellation and timeouts | Passed live Podman checks of identity, cgroups, network interfaces, capabilities, mounts, secret isolation and cleanup |
| Collect and retain results | All 20 registered task/model pairs produced actual metrics in the extended test image. Regression on an exact synthetic line matched zero error to numerical precision |
| Scientific comparison and reports | Passed deterministic status cases, guarded units, incompatible protocols, missing evidence, repeated observations, protected artifacts and four report formats |
| Graph and RAG | Live Neo4j and keyword checks found the independent execution and verification evidence. Stored IDs anchor the links |
| UI backed by real application state | Passed authenticated Chromium workflow through upload, approval, execution, findings and PDF export. Controlled paper extraction was used |
| Actual tests and benchmark | See [test results](TESTING.md). Four manually curated K-means cases completed, four within tolerance, zero confirmed reproductions and four inconclusive scientific evaluations |
| Phase 4 interfaces | Typed inputs, registry, comparison, snapshots, execution events, failed-run diagnostics and manifests are available for future adapters |

## Remaining limitations

The scientific evaluation is exploratory. It uses two papers' reference tables, two datasets and one seed per configuration. Exact methods remain unresolved. There is no independent human-labeled scientific accuracy estimate. Eight constructed verdict cases are software checks. The app cannot prove upstream preprocessing independence, validate all possible dataset identities or guarantee numeric equivalence across machines.

Provider choices are restricted to local uploads, built-in sklearn data and one approved UCI source. The public benchmark used the built-ins. UCI download and live cloud planning were not tested here. Optional image/CNN ingestion, SMOTE, GPU training, private third-party dataset accounts, distributed scheduling, predictive job progress and model serialization are absent. The studio picks a primary claim. The API accepts additional same-paper metric claims. Large datasets and reports are bounded. The native worker uses a Unix file lock and runs one job at a time. The existing Compose services do not start that worker. No production migration or deployment was performed.

Future integrations may call the typed analysis, planning, validation, collection and verification services under the same ownership checks. Keep optimization trials distinct from reproduction snapshots. Agents, MCP, automatic repair, hypothesis generation and autonomous optimization remain outside this phase.
