# Test record

## End-to-end QA · 23 December 2026

[Final report](final-testing/FINAL_APPLICATION_TEST_REPORT.md) · [Test cases](final-testing/TEST_CASES.md) · [Consolidated automated outcomes](final-testing/follow-up/automated.json) · [Follow-up and scope limits](final-testing/follow-up/RESULTS.md) · [Scientific results](final-testing/SCIENTIFIC_VERIFICATION_RESULTS.md). Reconcile the saved files without launching any experiments using `.venv311/bin/python scripts/check_final_testing.py`.

The [frontend redesign checks](redesign/checks.md) cover the current Chromium, Vitest and build results. See the [capture gallery](redesign/README.md) for the updated interface.

## Phase 5 execution record

[Captured test summaries](phase-5/validation.txt) · [Evaluation methods](EVALUATION.md) · [Release checklist](RELEASE_CHECKLIST.md). Earlier sections below are historical. Use Python 3.11 for current work.

```sh
check_root="$(mktemp -d)"
export DATABASE_URL="sqlite:///$check_root/test.db" STORAGE_ROOT="$check_root/storage"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 REPLICAI_TEST_PYTHON="$PWD/.venv311/bin/python"
p="$REPLICAI_TEST_PYTHON"
"$p" -m ruff check backend scripts
"$p" -m ruff format --check backend/app/intelligence/{portfolio,publication}.py backend/tests/{demo_workspace,final_benchmark,test_portfolio,workspace_benchmark,answer_benchmark,local_extraction_benchmark,test_contract}.py scripts/export_evaluation.py
"$p" -m pytest -q backend/tests -rs
"$p" -m backend.tests.demo_workspace --check
"$p" -m backend.tests.final_benchmark | diff docs/phase-5/policy.json -
npm --prefix frontend run lint
npm --prefix frontend run build
npm --prefix frontend run test:unit
(cd frontend && npx playwright install chromium)
LAB_ISOLATED=1 npm --prefix frontend run test:e2e
docker compose config -q
```

| Check | Actual outcome |
|---|---|
| Clean Python 3.11 default suite, including two new contract checks | 110 passed, 29 opt-in skips, 5 SWIG deprecation warnings in 120.01 s |
| Extended and legacy rootless suite before the two final contract tests | 133 passed, 4 graph skips, 5 warnings in 227.88 s. Original run failed a comparison deletion expectation. The updated test verifies 409, retained study, explicit owner deletion and successful cleanup |
| Live graph subset | 5 passed in 15.81 s, including the four skipped above and one overlapping worker test. Do not add these suite totals |
| Separate agent comparison | 4 passed in 29.32 s. Authenticated test reviewer, real jobs |
| Frontend | ESLint and TypeScript/Vite production build passed. 21 Vitest checks passed |
| Mocked and legacy Chromium | 5 passed, 4 opted out in 5.6 s. Fixed a missing-catalog fallback found on the initial run. Two API cases ran with the next suite. Two optional live AI cases stayed skipped |
| Phase Chromium | 6 passed in 55.1 s. FastAPI, SQLite, Chromium, local MiniLM, Chroma and worker. Controlled extraction and discovery. Includes mobile, timeline, report and package checks |
| Live compact extraction | Two synthetic uploads with local Ollama. Both expected accuracy claims matched the cited page. [Raw output](phase-5/local-extraction.json) |
| Navigation supplement | Initial expected count of 31 was incorrect. After matching the 32 defined pages, 1 passed in 8.7 s, with a real API and no worker. Checks headings, hash, selected state, reload and response errors |
| Deployment | Compose base and store/worker configuration checks passed. Built both images with Podman. TestClient readiness and private nginx-to-API checks passed after startup. No full Compose or hosted CI run |
| Data | SQLite integrity and PostgreSQL upgrade/restore passed. See [database](DATABASE.md) |
| Exports | Four formats for each of seven types plus run ZIP. All 14 final PDF pages rendered and inspected at thumbnail scale. Automated PDF page-label checks. No full accessibility review |

Use a dedicated disposable rootless service and private scratch area for native commands in the older test instructions. Use the extended and legacy images. Substitute the current interpreter throughout. Set RUN_PODMAN_INTEGRATION=1 and RUN_LAB_INTEGRATION=1 for the extended suite. For the phase browser use TEST_VECTORS=true and RUN_LAB_INTEGRATION=1 only when models and a rootless engine are available. Use a disposable Neo4j database for the graph subset. Do not use production credentials. The default test bootstrap overrides database and storage before import.

An earlier intermediate migration test still expected revision 0004 and failed. It was updated to assert 0005 and passed on rerun. Five dependency warnings remain. CI checks scoped formatting to avoid unrelated legacy reformatting. The dependency gate is intentionally blocking while findings remain. A follow-up clean Alembic upgrade and check passed, as did all five contract and portfolio tests in 6.80 s.

# Phase 4 validation

All experiments in this phase used synthetic inputs, temporary stores and dedicated test-owner decisions. The public Phase 3 batch was left intact. Only the checksum check read its archived artifacts. Run Python from the repository root. For a new test shell use a temporary directory and keep the same exported settings in subprocesses.

```sh
check_root="$(mktemp -d)"
export DATABASE_URL="sqlite:///$check_root/tests.db" STORAGE_ROOT="$check_root/storage"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
.venv/bin/python -m pytest -q backend/tests
.venv/bin/ruff check backend scripts/check_agent_evidence.py
npm --prefix frontend run lint
npm --prefix frontend run build
npm --prefix frontend run test:unit
LAB_ISOLATED=1 npm --prefix frontend run test:e2e
docker compose config -q
```

For live jobs prepare the disposable [extended image, image ID, scratch path and legacy image](SANDBOX.md) as described in the Phase 3 test section below. Use the local cached retrieval models. The opt-in tests invoke the worker themselves. Keep production databases, tokens and services out of this shell.

```sh
export HF_HOME="$PWD/data/models" HF_HUB_OFFLINE=1 USE_TF=0 TOKENIZERS_PARALLELISM=false
export LAB_EXTENDED=true RUN_LAB_INTEGRATION=1
RUN_PODMAN_INTEGRATION=1 .venv/bin/python -m pytest -q backend/tests
AGENT_EVAL_OUTPUT="$check_root/arms" .venv/bin/python -m pytest -q backend/tests/agent_benchmark.py
AGENT_DEMO_OUTPUT="$check_root/verified" .venv/bin/python -m pytest -q backend/tests/test_agents.py::test_full_cycle
.venv/bin/python scripts/check_agent_evidence.py "$check_root/verified"
TEST_VECTORS=true npm --prefix frontend run test:phase
```

| Check | Observed outcome |
|---|---|
| Final default Python suite | 105 passed, 29 opted out, 6 dependency warnings in 78.34 s |
| Extended rootless suite, including legacy runner | 128 passed, 4 live graph cases skipped, 6 dependency warnings in 207.40 s. Run before the final two non-sandbox regression tests were added |
| Pending-index wait and controlled focus / token tests | 2 passed in 7.30 s and also included in the final default suite |
| Private Neo4j subset, command in Phase 3 section | 5 passed in 15.85 s. Includes the four graph skips and one overlapping worker case. Phase 4 graph link construction was tested locally |
| Four comparison arms | 4 passed in 38.07 s. This opt-in file runs separately. [Methods and JSON](EVALUATION.md) |
| Full acceptance cycle | 11 jobs, 10 completions, 1 intended failure, 5 fixture decisions, 317 events, 37 checkpoints, 74 completed MCP calls. [Export audit](phase-4/audit.json) |
| Standalone K-means optimization and discrepancy | Passed with synthetic data in the isolated worker |
| Frontend | 20 unit tests passed. ESLint, TypeScript and Vite production build passed |
| Default Chromium | 5 passed, 4 opt-in skips in 7.1 s. Two real API cases also ran in the phase suite. The two legacy live AI cases stayed skipped |
| Phase Chromium | 6 passed in 50.8 s. FastAPI, local MiniLM, Chroma and rootless worker were live. Extraction and discovery used controlled transports. [Mobile view](phase-4/activity.png) |
| SQLite / PostgreSQL | Fresh and populated upgrades to `0004_agents`. Alembic check clean. PostgreSQL 14 on a private Unix socket retained a seeded Phase 3 dataset with zero agent workflows. The existing upgrade regression also verifies prior paper data |
| Optional retrieval benchmark | Five modes checked with BEIR against synthetic judgments. [New result](phase-4/retrieval.json) |
| Static and packaging | Ruff and Compose configuration validation passed. No Compose deployment. Visually inspected all three rendered pages of the [demo PDF](phase-4/cycle.pdf) |
| Historical evidence | All 51 files listed by the Phase 3 checksum manifest passed |

The browser once reached the retrieval stage between PDF processing and index publication. The scheduler now records a bounded index wait before spending another step. A regression verifies that waiting preserves work. The final browser run passed. Warnings were from Starlette / AnyIO and SWIG dependencies. Do not add counts across overlapping suites. The private Podman machine was stopped and removed. Temporary Neo4j and PostgreSQL were stopped.

The [offline audit](../scripts/check_agent_evidence.py) needs only the Python standard library. It verifies link consistency, request digests, trial selection and pair arithmetic. It cannot authenticate the author of an export. It does not rerun experiments.

```sh
.venv/bin/python scripts/check_agent_evidence.py
(cd docs/phase-4 && shasum -a 256 -c checksums.sha256)
(cd docs/phase-3 && shasum -a 256 -c checksums.sha256)
```

# Phase 3 validation · 20 December 2026

All Python commands ran from the repository root. The API used temporary stores and synthetic credentials, test documents and controlled provider transports. The approved external-data comparisons are [reported separately](BENCHMARK_RESULTS.md). No public benchmark was repeated to change the outcome.

| Check | Actual outcome |
|---|---|
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests` | 85 passed, 27 optional skips in 46.75 s. Six dependency warnings |
| `RUN_LAB_INTEGRATION=1 RUN_PODMAN_INTEGRATION=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests` | 108 passed, 4 graph skips in 136.61 s. All 20 task/model pairs ran on the extended rootless image. Includes the legacy Iris worker |
| Private live graph subset below | 5 passed in 17.83 s, including the four tests skipped above and one overlapping sandbox case. Do not add these totals |
| `.venv/bin/ruff check backend` and `docker compose config -q` | Passed. This validates Compose configuration only |
| `npm --prefix frontend run lint`, `npm --prefix frontend run build`, `npm --prefix frontend run test:unit` | ESLint, TypeScript and Vite passed. 17 Vitest/RTL passes |
| `LAB_ISOLATED=1 npm --prefix frontend run test:e2e` | 5 passed and 4 opt-in skips. The real API pair ran in the next suite. Two legacy live AI cases stayed skipped |
| `HF_HOME="$PWD/data/models" HF_HUB_OFFLINE=1 RUN_LAB_INTEGRATION=1 TEST_VECTORS=true npm --prefix frontend run test:phase` | 5 passed in 32.5 s. Real Chromium, FastAPI, rootless worker, local MiniLM and Chroma. Controlled extraction and scholarly providers. Includes claim, data, code review, approval, decision-tree execution, metrics, verification, PDF export and [mobile rendering](phase-3/verification-mobile.png) |
| Fresh SQLite and populated upgrades, Alembic current and check | 0003_lab, no pending schema operations. The prior populated upgrade test rechecks paper content and foreign keys |
| Temporary PostgreSQL 14, Unix socket only | Fresh and populated 0002 → 0003 upgrades passed. Reopened both DBs and checked the seeded owner and new dataset version. No pending operations |
| Optional BEIR 2.2.0 plus pytrec-eval-terrier 0.5.11 | All five retrieval modes passed the independent checks against the synthetic judgments. Reranked hybrid Recall@3 was 0.9167. Historical output was preserved |

For live checks use a disposable rootless machine and a separate disposable Neo4j store only. Build the [extended image and export its actual ID](SANDBOX.md). Also build the legacy `podman build -f experiment-runner/Dockerfile -t localhost/replicai-sklearn:local experiment-runner`. Set `LAB_EXTENDED=true` and the shared scratch path in the test shell. The tests launch or invoke their own worker on disposable SQL stores. Do not point a production worker at them. Test browser ports are 5186 and 8016.

With temporary Neo4j credentials and `ENABLE_GRAPHRAG=true`, the live graph subset was

```sh
RUN_LAB_INTEGRATION=1 LAB_GRAPH_TEST=1 RUN_NEO4J_INTEGRATION=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests/test_graph_live.py backend/tests/test_research.py::test_live_research_graph 'backend/tests/test_laboratory.py::test_live[classification-decision_tree-accuracy]'
```

The controlled runtime probe verified nonroot UID, read-only mounts, absent management sockets and canary credentials, loopback-only networking, no capabilities, no-new-privileges, seccomp, actual cgroup limits, cancellation, timeout and cleanup. The worker rechecked approval tampering before contacting the engine. Synthetic linear regression yielded RMSE 2.51 × 10⁻¹⁵ on an exact line. Training-fold means matched independently calculated means. Eight prespecified status cases passed. These checks are software validation, with no estimate of real-world scientific classification accuracy.

The initial workflow test expected a stopped engine. It now explicitly simulates an offline preflight and still requires 503. The live success test runs separately. A conflicting variable name caused post-execution index failures and was corrected. Replay from saved SQL records retrieved all four benchmark measurements without training again. Temporary VM, Neo4j and PostgreSQL services were stopped. Both temporary Podman machines were removed.

# Phase 2 validation • 20 December 2026

All new application checks used synthetic data in temporary storage. Run from the repository root. The commands below preserve the historical captures.

| Command | Result |
|---|---|
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests` | **73 passed, 5 skipped** on Python 3.10.12. Six dependency deprecation warnings. The skipped tests were four live Neo4j checks and the rootless Podman experiment |
| `RUN_NEO4J_INTEGRATION=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests/test_graph_live.py backend/tests/test_research.py::test_live_research_graph` | **4 passed** against private Neo4j Community 2026.10.1. Set ENABLE_GRAPHRAG and the test database credentials first |
| `.venv/bin/ruff check backend` | Passed |
| `npm --prefix frontend run lint` and `npm --prefix frontend run build` | ESLint, TypeScript and Vite production build passed |
| `npm --prefix frontend run test:unit` | **13 passed** |
| `LAB_ISOLATED=1 npm --prefix frontend run test:e2e` | **5 passed, 4 opt-in skips**. The real-API pair runs below. The legacy live AI browser pair remained skipped |
| `HF_HOME="$PWD/data/models" HF_HUB_OFFLINE=1 TEST_VECTORS=true npm --prefix frontend run test:phase` | **4 passed** with temporary API, real local MiniLM and Chroma, controlled model and scholarly transports. The browser uses the local evidence graph. A second run of `npm --prefix frontend run test:phase` without TEST_VECTORS passed all four tests with keyword fallback |
| `docker compose config -q` | Passed. No new container build or runtime test |
| `.venv/bin/python -m alembic upgrade head`, `current` and `check` | Temporary SQLite and PostgreSQL reached 0002_research with no pending schema operations |

The isolated browser suite covers signup, sign-in, workspace selection, batch PDF upload, indexing, hybrid question, streamed citation, page image, graph filtering and relationship selection, two-paper comparison, candidate conflicts, gap analysis and review, discovery, saving and a narrow viewport. The [screenshots](phase-2) use controlled synthetic data. The API tests cover owner isolation, malformed model citations, stale indexes, reindex caching, claim rejection, disabled services, structured table and figure retrieval, optional mocked vision, category filtering, edit history and protected import. Deterministic fixture generation exposed an old mock that returned the same PDF for two distinct imports. The mock now returns distinct synthetic documents and keeps the duplicate DOI assertion.

## Additional checks

- The populated SQLite test applies 0001, inserts synthetic owner, workspace, paper and page records, upgrades twice and checks the source and foreign keys. A private PostgreSQL 14 cluster with no TCP listener retained a seeded account across the upgrade. Login, upload, processing, indexing, keyword retrieval, comparison, gaps and workspace cleanup passed there.
- The isolated Neo4j tests verified live graph storage, persistence, alias handling, authorized and rejected traversal and both paper and project deletion. The temporary services were stopped after testing.
- Live CPU MiniLM, Chroma and cross-encoder runs produced [the five-mode benchmark](EVALUATION.md). BEIR independently confirmed four ranking metrics on the custom judgments. A separate local Ollama qwen2.5:0.5b compact-mode hybrid request selected one valid quotation from the controlled fixture, with 435 prompt and 62 generated tokens reported.
- Live unauthenticated keyword probes returned two metadata records per service for Crossref, arXiv and OpenAlex. No live cloud LLM, vision, rate-limit or publisher-access claim follows. The import, throttling and unavailable-service tests used controlled responses. No private papers, credentials or production database were used.

---

## Historical Phase 1 checks

Run from the repository root after following the setup guide. The backend suite redirects module startup to temporary storage. Browser acceptance uses loopback ports 5186 and 8016, a temporary database, an in-process mock HTTP transport for the model, and PDFs generated by `backend/tests/phase_fixture.py`. The controlled provider is absent from the production app and Docker build. The default Playwright suite uses port 5173. Its live tests are opt-in.

| Command | Observed result on 20 December 2026 |
|---|---|
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests` | 62 passed, 4 opt-in skips on Python 3.10.12. Repeated on clean Python 3.11.15 with the same totals. Six dependency deprecation warnings from Starlette/AnyIO and SWIG. |
| `.venv/bin/ruff check backend` | Passed |
| `.venv/bin/python -m alembic upgrade head`, `current`, `check` | Fresh temporary SQLite reached 0001_foundation with no pending schema operations |
| `npm --prefix frontend run lint` | Passed |
| `npm --prefix frontend run build` | TypeScript and Vite production build passed |
| `npm --prefix frontend run test:unit` | 7 Vitest/React Testing Library checks passed |
| `npm --prefix frontend run test:e2e` | 5 passed, 4 opt-in skips |
| `npm --prefix frontend run test:phase` | 3 passed against real FastAPI and Chromium. Includes the two legacy real-API tests skipped by the default suite |
| `docker compose config -q` | Passed. Docker daemon socket was unavailable, so no container build or runtime pass is claimed |

Install Chromium once with `cd frontend && npx playwright install chromium`. If a test fails use its screenshot and Playwright trace under `frontend/test-results`. Do not commit traces or credentials. The two optional live AI browser tests require both a configured assistant and working graph services. Backend opt-ins include three Neo4j tests and one Podman test. No new live graph or experiment execution result is claimed.

## Coverage and live checks

- The main acceptance test registers, creates and opens a workspace, uploads a two-page synthetic PDF, waits for the worker, edits metadata, reads the first page, inspects tables and figures, navigates to evidence on page two, corrects and accepts the claim, checks the dashboard and checks the narrow viewport. The legacy tests cover signup and login, reload, sample planning, report download and cleanup.
- API tests include session rotation/expiry, ownership, file access, duplicate batches, malformed and encrypted PDFs, page and byte limits, OCR fallback, retry and interruption recovery, evidence matching, history, failed model calls, imports, redirects and private destinations. A real English Tesseract 5.5.3 run read the scanned fixture after the disabled-OCR path. The conditional real OCR check requires Tesseract on PATH.
- A read-only backup of the existing SQLite file was migrated twice in memory. Counts in all 14 original tables were unchanged. Integrity was ok and foreign-key checks returned no violations. A private PostgreSQL 14 Unix-socket cluster passed migration, login, workspace, upload, worker, dashboard, status, page and readiness smoke checks. A retest confirmed UTC timestamps and nonzero duration.
- Live public checks resolved Crossref DOI `10.1038/nature14539` and converted arXiv abstract `1706.03762` into a 2,215,244-byte PDF that passed 15-page preflight. No extracted paper or provider key is included in the project.
- The cached local Ollama `qwen2.5:0.5b` truncated the full schema at the default output budget. Compact mode on the generated test fixture returned one literal 94% accuracy candidate after filtering headings and isolated cells. That is synthetic test text. Field classifications remain model inferences. Groq and Gemini transport shapes were tested using mocked responses. No live cloud credentials were used.

The lockfile was compiled using `uv pip compile backend/requirements.txt --universal --python-version 3.10 --no-annotate --output-file backend/requirements.lock`. A clean Python 3.11 installation from the lockfile passed `uv pip check` for 151 packages. Prefer a fresh environment because the original checkout inherits unrelated system packages with dependency conflicts.

A second Ollama check used the clean locked Python 3.11 environment and the full API/worker path. The synthetic upload completed in 3,627 ms in that run. The saved record had one candidate with reported value 94, the expected quote on page 2 and verification status `not_verified`. A 60-second attempt to start Docker Desktop timed out before the daemon socket appeared. The container-specific dependency lock uses `uv pip compile backend/requirements.txt --torch-backend cpu --universal --python-version 3.11 --no-annotate -o backend/requirements.container.lock`.
