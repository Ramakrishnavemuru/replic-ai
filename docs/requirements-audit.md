# Master requirements audit

The supplied workspace was empty at the start of this review. This audit describes the implementation created in this pass. A file or UI element is not counted as a working feature unless its behavior was exercised.

| Major module | Status | Evidence and remaining work |
| --- | --- | --- |
| 1. Authentication and workspace | Partial | Registration, login, bearer sessions, project ownership, PDF ownership, report access, dashboard counts, and deletion were API-tested. No profile, session management UI, research history, PostgreSQL, or Alembic migrations. |
| 2. Document intelligence | Partial | Text PDF upload, page extraction, candidate metric claims, source page, and PDF download tested. No OCR, figures, tables, authors, references, detailed methodology, or validated structured extraction. |
| 3. Advanced RAG | Partial | Local BM25 and literal page citations tested. No embeddings, Chroma, Hybrid RAG, reranking, Agentic RAG, Corrective RAG, Neo4j, or grounded generated answers. Graph endpoint derives SQL relationships only. |
| 4. Six agents and supervisor | Partial | Six named LangGraph nodes, a bounded supervisor, persistent checkpoints, and an approval interrupt are API-tested for the deterministic sample. No general LLM reasoning, external research tools, autonomous retries, or full recovery policy. |
| 5. Agent memory | Partial | Current workflow state and events survive application restart in SQLite checkpoints. No reusable long-term plans, validated observations, or episodic memory API. |
| 6. MCP | Not Implemented | No protocol server or client. |
| 7. Experiment generation | Partial | A deterministic Iris plan and executable scikit-learn script are generated for the exact synthetic fixture. Code can be inspected and edited. General claim planning, LLM code generation, and dependency manifests per run are absent. |
| 8. Secure execution | Partial | Single-use code-hash approval and Docker-only runner implemented; fail-closed behavior API-tested. Docker daemon and image unavailable in this environment, so actual isolation, resource limits, metrics, and artifacts remain unverified. |
| 9. Scientific verification | Partial | Percentage point calculation, dataset mismatch, tolerance, and inconclusive handling unit-tested. No uncertainty model, multiple runs, protocol matching, confidence estimation, or counterfactual engine. |
| 10. Evaluation framework | Not Implemented | No SciFact/BEIR benchmark, ablations, comparative runs, or genuine benchmark charts. |
| 11. Optional fine-tuning | Not Implemented | No LoRA training pipeline. |
| 12. React dashboard | Partial | React production build passed. Browser interaction verified registration, project creation, sample PDF import, cited search, graph records, LangGraph events, approval, and the Docker-unavailable error. File chooser upload, report download, and a real run were not browser-tested. Most requested pages, Tailwind, shadcn/ui, charts, router, and accessibility review are absent. |
| 13. PDF reports | Partial | A report with real stored source data and an explicit unexecuted state was generated and visually inspected. A report containing genuine execution metrics could not be tested without Docker. Charts, detailed citations, and polished scientific narrative remain absent. |
| Database, migrations, deployment | Partial | SQLite schema and tenant scoping tested; Docker Compose syntax validated. PostgreSQL, Alembic, Chroma, Neo4j, and full Compose experiment execution are absent. |

## Checks run

```text
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests
9 passed, 1 deprecation warning

python3 -m compileall -q backend scripts sample-data
Python syntax OK

docker compose config --quiet
Passed

./.venv/bin/python scripts/demo.py --in-process
Passed through PDF report; Docker run skipped as unavailable

npm run build
Passed (TypeScript and Vite production build)

./.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
Passed with local port access; browser UI exercised through Vite

docker info
Failed: Docker daemon socket unavailable
```

The global pytest installation also contains an unrelated broken Web3 plugin. Disabling plugin autoload allows the repository tests to run.

The [browser verification screenshot](browser-verification.jpg) captures the UI's explicit Docker-unavailable error after code approval. The browser test also displayed the real LangGraph handoff list and a literal PDF page citation.

## Priority backlog

1. Run the Docker image on a real daemon and add an end-to-end sandbox isolation test that verifies non-root identity, network denial, read-only root, timeout, memory/process limits, and real scikit-learn metrics.
2. Install frontend dependencies, run the build, test the browser flow, and fix any UI integration errors.
3. Add formal Alembic migrations and PostgreSQL, then move PDF parsing to an isolated worker.
4. Add genuine LangGraph orchestration and six nodes with persisted checkpoints, then MCP protocol tools.
5. Add distinct vector, Hybrid, Corrective, Agentic, and graph retrieval modes with citation-quality evaluation.
6. Add curated reproduction benchmarks, multiple-run verification, and richer reports.
