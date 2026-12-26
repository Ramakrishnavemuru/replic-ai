# ReplicAI Lab

A private research workbench for tracing a reported claim to the page that supports it, testing an approved experiment and explaining how closely the methods match. Similar numbers can hide very different methods. This project keeps reported values, reviewer decisions, generated proposals and observed results separate.

**Academic demonstration build · public deployment blocked.** [Final report](docs/FINAL_PROJECT_REPORT.md) · [Demo](docs/DEMO_GUIDE.md) · [Feature evidence](docs/FEATURE_MATRIX.md) · [Security findings](docs/SECURITY_AUDIT.md)

![ReplicAI dashboard with a synthetic paper and one isolated experiment](docs/redesign/dashboard-dark.png)

[Frontend redesign and browser checks](docs/FRONTEND_REDESIGN.md) · [Route and API inventory](docs/FRONTEND_INVENTORY.md) · [Current screenshot gallery](docs/redesign/README.md) · [Historical Phase 5 view](docs/phase-5/overview.png)

## What you can do

- Import papers, inspect OCR, figures, tables and page references, then review versioned scientific claims.
- Search a scoped corpus with BM25, dense retrieval, reciprocal rank fusion, optional reranking and graph traversal. Compare methods, investigate conflicts and follow gaps back to evidence.
- Profile tabular data, inspect leakage warnings, freeze a split and review a supported Python template before running a job. Inspect actual metrics alongside reported results and uncertainty.
- Follow a LangGraph supervisor and nine specialist roles through private MCP operations, approvals, bounded correction, Optuna trials and paired hypothesis tests.
- Filter a workspace by claim and export seven report types as PDF, Markdown, JSON or CSV. Download a checksummed experiment package without source datasets.

## Architecture

```mermaid
flowchart LR
 UI[React 19 + TypeScript] --> API[FastAPI]
 API --> SQL[(SQLite or PostgreSQL)]
 API --> Files[Scoped papers and artifacts]
 API --> Queue[Parsing and index workers]
 Queue --> SQL
 Queue --> Chroma[(Local Chroma)]
 Queue --> Graph[(Optional Neo4j)]
 API --> Search[Hybrid retrieval and evidence checks]
 Search --> SQL
 Search --> Chroma
 Search --> Graph
 Search --> Model[Optional server model]
 API --> Flow[LangGraph and private MCP]
 Flow --> SQL
 SQL --> Worker[Separate native worker]
 Worker --> Podman[Rootless restricted template]
 Worker --> SQL
```

[Detailed architecture](docs/ARCHITECTURE.md) · [18 diagrams](docs/diagrams/README.md) · [API](docs/API.md) · [Database](docs/DATABASE.md)

## Local setup

Use CPython 3.11, Node 22.12+ and npm. Install Tesseract with English data for scans. macOS and Linux are the development targets. Run commands from this directory. Use a fresh data directory or back up an existing deployment before importing the API. Startup runs Alembic through `0005_operations`.

```sh
python3.11 -m venv .venv311
.venv311/bin/python -m pip install -r backend/requirements.lock
npm --prefix frontend ci
test -e .env || cp .env.example .env
.venv311/bin/python -m alembic upgrade head
.venv311/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Run `npm --prefix frontend run dev` in another terminal and open [localhost](http://127.0.0.1:5173). Register a local account. Create a workspace and upload a paper. Check Operations and Settings for unavailable features. The default SQLite database is `data/replicai.db`. Use a private storage root. The Linux CPU install in [Deployment](docs/DEPLOYMENT.md) avoids the large CUDA lock. Use the clean environment already installed on this checkout or create one on a new machine.

### Configuration

- [Example environment](.env.example) groups actual settings. `LLM_PROVIDER=none` leaves deterministic parsing available. Structured claim extraction needs a configured model. For a local model set `LLM_PROVIDER=ollama`, `LLM_MODEL` and `LLM_BASE_URL`. OpenAI-compatible, Gemini and Groq adapters require appropriate server settings and authorized data transfer. Keep keys out of frontend variables.
- MiniLM may need an initial download. Set `RESEARCH_VECTORS=false` for keyword-only operation. [Neo4j](docs/KNOWLEDGE_GRAPH.md) is optional. Configure before indexing. Paper links can fall back to a local projection. External discovery requires network access and may require `OPENALEX_API_KEY`.
- Use [rootless setup](docs/SANDBOX.md) with the trusted image ID in both processes. Start `.venv311/bin/python -m backend.app.intelligence.worker` separately. Never run generated programs directly. The original Iris runner uses its own image.
- For the local container UI and API use `docker compose config -q` then `docker compose up --build`. Stop with `docker compose down`, preserving volumes. [Private stores and worker](docs/DEPLOYMENT.md) are separate. No engine socket is mounted.

## Test and demonstrate

```sh
export REPLICAI_TEST_PYTHON="$PWD/.venv311/bin/python"
"$REPLICAI_TEST_PYTHON" -m pytest -q backend/tests
npm --prefix frontend run test:unit
npm --prefix frontend run build
"$REPLICAI_TEST_PYTHON" -m backend.tests.demo_workspace --check
"$REPLICAI_TEST_PYTHON" -m backend.tests.final_benchmark
"$REPLICAI_TEST_PYTHON" scripts/check_agent_evidence.py docs/phase-5/grid
```

For the classroom server, omit `--check` and follow [the four-part demo](docs/DEMO_GUIDE.md). The workspace uses synthetic teaching material and controlled model responses. The [saved run](docs/phase-5/grid/cycle.pdf) records real isolated jobs. [Testing](docs/TESTING.md) and [evaluation](docs/EVALUATION.md) cover opt-in browser, graph, generation and sandbox commands. [Report example](docs/phase-5/reports/experiment.pdf) · [Study](docs/phase-5/reports/optimization.pdf)

![Report catalogue with real API data](docs/phase-5/reports.png)

## Research contribution and boundaries

The study asks whether evidence-linked retrieval, explicit comparability checks and controlled execution improve the reliability of claim verification. Reranking retrieved more labeled evidence in six synthetic questions. All four earlier [public comparisons](docs/BENCHMARK_RESULTS.md) remain inconclusive. The [academic work](docs/academic/PROJECT_SYNOPSIS.md) explains the limits of that evidence and the next experiments, including independent annotation, untouched holdouts and larger corpora.

![Recorded evaluation results](docs/phase-5/evaluation.png)

Keep private, single-scheduler and template-only. Known dependency advisories, limited workloads and an unverified shared deployment prevent public release. See [release checklist](docs/RELEASE_CHECKLIST.md), [development rules](AGENTS.md) and [change history](CHANGELOG.md).
