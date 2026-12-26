# Test plan and execution environment

The acceptance run took place on 22–23 December 2026, local machine dates. The workspace was **K-Means Scientific Reproduction Test Laboratory**. The two supplied research-style PDFs are generated software fixtures. Their reported measurements define the eight acceptance inputs. Paper instructions and embedded code were treated as data.

## Test design

1. Create two disposable identities and a separate controls workspace. Start a fresh database, upload both papers through Chromium and preserve the first extraction. Repeat on an isolated store after fixes. Review OCR, figures, graph and data quality separately.
2. Check page references and ask the same twelve questions before and after changes. Test the user-facing screens and inspect HTTP, SQL, index and workflow state. Distinguish literal answers, provider output, reported results, observed results and human decisions.
3. Compare full, unlabeled matrices and feature order with bundled scikit-learn data. Preserve the duplicated Iris observation and all rows. Review plans, scripts and limits before execution. Use the fixed rule |observed − reference| ≤ 0.02 in native silhouette units.
4. Keep the eight reproductions, the Wine validation study, the deliberately failing KNN control, the single revised KNN run and the final Wine evaluation in separate approval scopes. Run only human-authorized operations through the worker. Store every outcome, including the failure. Do not reuse a decision.
5. Evaluate coordination, memory, approval interruptions and proposal generation. Cross-check exports and log negative results. Finish with regression suites and a separate release assessment. See [cases](TEST_CASES.md), [evidence](TEST_RESULTS.md) and [scientific method](SCIENTIFIC_VERIFICATION_RESULTS.md).

## Follow-up design

Use new disposable stores and retain the first results. Reconcile tests by test class or spec and test name. Revisit the 28 skipped tests with actual isolated services. Use the [separate fixture scopes](follow-up/REVIEW.md) for the worker tests and independent decisions for the [baseline](follow-up/objective/README.md), [Wine cancellation](follow-up/cancellation/README.md), [paired rankings](follow-up/ranking/README.md) and [new interruption attempt](follow-up/interrupt/README.md). Record all terminal states. Apply the declared ranking criterion only to complete pairs. An authorization check ends at the next safety gate.

The [later environment](follow-up/environment.json) enabled extended models on a new pinned image. A separate legacy image used 512 MiB and 70 seconds. Inspect keyboard interactions, document width and the accessibility tree alongside axe-core 4.10.3 in Chromium. Keep automated and emulated checks separate from actual device and screen-reader review. [Results and limitations](follow-up/RESULTS.md)

## Initial local environment

| Component | Configuration used |
| --- | --- |
| API | Python 3.11.15 in .venv311, FastAPI, Uvicorn on 127.0.0.1 port 8197. Three successful readiness probes |
| Client | Vite dev server on 127.0.0.1 port 5197, LAB_BACKEND pointing to the temporary API, React shell, Playwright Chromium |
| Database and files | Private SQLite files and storage roots in a temporary QA directory. Alembic head 0005_operations. Separate first pass, retest and follow-up copy. Provider secrets excluded from evidence |
| Search | Scoped SQL/BM25, local Chroma, cached all-MiniLM-L6-v2 vectors with 384 dimensions, disposable Neo4j Community 2026.10.1 on loopback Bolt port 17694. Graph checks also use the indexed local evidence view |
| Model | Local Ollama qwen2.5:0.5b on loopback port 11582, cloud disabled, compact responses. The normal automated suites also use controlled providers |
| Workflow | One LangGraph scheduler per active QA store, SQL checkpoints, private in-process FastMCP client/server sessions scoped per stage. No network listener needed for MCP. The copied store had its scheduler disabled |
| Laboratory | Separate worker and disposable rootless Podman VM, pinned ARM64 image, extended models disabled. One CPU, 768 MiB, 64 processes, 90 seconds, network off. [Review details](benchmark-artifacts/review/README.md) |
| UI samples | 1440 × 960 populated views, 1280 × 800 and 390 × 844 navigation checks. Synthetic control screenshots use a suite- prefix |

### Startup and regression commands

Run from the repository root using disposable settings. These commands describe the local shell and regression paths. They contain no approvals or worker submissions. The optional graph and browser checks require the corresponding isolated service configuration in [testing instructions](../TESTING.md). Run the two servers in separate terminals using the same settings.

```sh
qa_root="$(mktemp -d)"
export DATABASE_URL="sqlite:///$qa_root/check.db" STORAGE_ROOT="$qa_root/store"
export CHROMA_PERSIST_DIRECTORY="$qa_root/chroma"
export REPLICAI_TEST_PYTHON="$PWD/.venv311/bin/python" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export LAB_BACKEND=http://127.0.0.1:8197 ALLOWED_ORIGINS=http://127.0.0.1:5197
"$REPLICAI_TEST_PYTHON" -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8197 --no-access-log
npm --prefix frontend run dev -- --host 127.0.0.1 --port 5197 --strictPort
```

```sh
"$REPLICAI_TEST_PYTHON" -m pytest backend/tests -q -rs
"$REPLICAI_TEST_PYTHON" -m ruff check backend scripts
"$REPLICAI_TEST_PYTHON" -m backend.tests.demo_workspace --check
"$REPLICAI_TEST_PYTHON" -m backend.tests.final_benchmark | diff docs/phase-5/policy.json -
npm --prefix frontend run typecheck
npm --prefix frontend run lint
npm --prefix frontend run test:unit
npm --prefix frontend run build
docker compose config -q
LAB_ISOLATED=1 npm --prefix frontend run test:e2e
TEST_VECTORS=true npm --prefix frontend run test:phase
```

The commands above exclude opt-in worker scenarios. Those ran once under separate human decisions in the follow-up. They must not be replayed using those decisions. The temporary servers were stopped and the dedicated QA VM removed after preserving evidence. No external deployment or change to production configuration was made. The original 13 policy labels remain unreviewed.

[Readiness and environment](records/environment.json) · [Worker heartbeat](records/heartbeat.json) · [Index and processing snapshot](records/observed.json) · [Database counts](records/persisted.json)
