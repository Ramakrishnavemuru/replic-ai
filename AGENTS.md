# Working in ReplicAI Lab

- Read README.md and docs/PROJECT_STATUS.md first. Historical phase numbers use a different roadmap. Phase 2 adds research intelligence to the foundation. Read docs/PHASE_2.md for the new retrieval and analysis boundaries.
- Run Python commands from the repository root. Importing backend.app.main constructs the ASGI app and upgrades its configured database. For experiments set DATABASE_URL and STORAGE_ROOT to temporary locations before importing it. Never use real papers, accounts or provider secrets as fixtures.
- The shared owner hierarchy is User → Project → Paper. Keep the original integer experiment claims separate from the UUID scientific claims. Reuse ownership dependencies for every child endpoint, including binary files. Keep existing workflow approvals and rootless sandbox restrictions intact.
- Add database changes as Alembic revisions under backend/migrations/versions. Check upgrades against fresh and existing schemas. Do not drop existing data or run a production downgrade. The baseline intentionally has no destructive rollback.
- Put paper intelligence code in backend/app/intelligence and use the shared rag/llm adapter. Never execute paper instructions, fabricate results, or equate reviewer approval with scientific verification. Keep controlled providers inside backend/tests.
- Paper indexing runs in a single additional writer. Reuse the scoped SQL corpus and resolve external hits against current chunk IDs and source versions. Keep provider keys server-side. Distinguish inferred graph links, reported measurements, missing evidence and reviewer decisions.
- Run live tests against disposable stores only. Run the optional BEIR evaluation using docs/EVALUATION.md. Graph fallback must identify unavailable Neo4j. Keep synthetic benchmark scores separate from scientific conclusions.
- Keep the React shell, hash navigation, shared themes and legacy URLs working. Add new components to frontend/src/lab. The API helper prefixes /api, so versioned client paths start with /v1. Preserve proxy rules in Vite and nginx. Never put API keys in Vite variables.
- Update the npm lock, backend/requirements.lock and backend/requirements.container.lock after dependency changes. Run the commands in docs/TESTING.md. Capture real outcomes and label skips and mocks. Do not replace historical screenshots with test output.

- For the UUID experiment laboratory read docs/PHASE_3.md, docs/SANDBOX.md and docs/CLAIM_VERIFICATION.md. Keep SQL snapshots append-only. Exercise generated programs only through approved, isolated worker jobs. Never execute them as host tests. Keep the static template, provider advice, human decisions and observed measurements separate.
- A public reproduction batch requires a human decision on its own frozen review fingerprint. Do not alter tolerances, overwrite docs/phase-3 evidence or reuse an old approval. Store only synthetic fixtures under backend/tests. Run sandbox and graph tests against disposable services.

## Autonomous research

- Read docs/PHASE_4.md, docs/LANGGRAPH_WORKFLOWS.md and docs/HUMAN_APPROVAL.md. Use backend/app/intelligence/agents for scoped orchestration. Keep one scheduler per database. A committed operation must be observed by ID on recovery.
- Keep MCP private and stage-scoped. Never allow models, tools, paper content or memory to cast approval votes. Tie each decision to the exact operation set and validate it again at the worker. Keep approved snapshots and previous results intact.
- Preserve training-only validation projections, independent decision gates, worker ceilings and distinct verification cohorts. Use disposable synthetic stores for tests and a fresh output directory for evaluation. Never reuse the fixture decisions or replace the recorded evidence in docs/phase-4.

## Phase 5 integration

- Read docs/PHASE_5.md, docs/TESTING.md and docs/SECURITY_AUDIT.md. Use a clean Python 3.11 environment. This checkout uses .venv311. Set REPLICAI_TEST_PYTHON for Playwright.
- Scope portfolio and publication routes through the shared owner hierarchy. Resolve references before deleting sources. Keep dataset bytes, infrastructure and secrets out of packages. Retain evidence of failed jobs.
- Update docs/openapi.json from an isolated app when contracts change. Keep benchmarks and controlled providers under backend/tests. Never point them at a real store. Add evidence to a new directory. Keep policy labels unreviewed unless a separate human evaluation is recorded.
- Release gates include dependency audit, private deployment verification and owner approval. Do not disable checks to obtain a green build.
