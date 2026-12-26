# Database and migration

## Current revision 0005_operations

Revision 0001 establishes the baseline, 0002 adds the research index and studies, 0003 adds dataset versions and runs, 0004 adds agent operations and 0005 adds an independent worker status table. No existing evidence is rewritten. The pulse conveys a worker check time, readiness and image identity. It cannot authorize an operation. Report queries read existing records.

On temporary SQLite, the backup API produced a 60-table copy at head with integrity_check ok and zero foreign-key violations. Fresh and populated upgrade paths ran. On private PostgreSQL 14, upgrade from 0003 retained a seeded dataset. A dump restored into a different database, and overview, portfolio and dashboard returned HTTP 200. Schema checks found no further upgrade operations. Use [the backup runbook](DEPLOYMENT.md) before upgrades. Do not use the baseline for destructive rollback.

## Revision 0004_agents

This additive revision follows `0003_lab`. Run the backup and upgrade procedure below. The revision has no destructive downgrade. Rehearse recovery against a consistent copy of SQL and storage. Existing Iris and UUID experiment records retain their identities. See [records.py](../backend/app/intelligence/agents/records.py) and [the migration](../backend/migrations/versions/0004_agents_agents.py).

| Tables | Purpose |
|---|---|
| `agent_workflows`, `agent_sources` | Owner and workspace, unique request key within workspace, selected paper joins, inputs, optional baseline, progress, status, limits, consumption and optimistic revision |
| `agent_checkpoints`, `agent_events` | Numbered stage outcomes, task, reflection, tool audit, timing, failure and replay records |
| `agent_memories` | Provenance, review state, reuse window and typed reference payloads |
| `agent_requests`, `agent_reviews`, `agent_operations` | Digest-bound request, single owner decision and operation links to the Phase 3 records |
| `agent_repairs` | Numbered attempts, diagnosis, changes and validation outcome |
| `agent_studies`, `agent_trials` | Frozen search protocol, control, Optuna journal segments, candidate and trial outcomes, selected configuration and final reference |
| `agent_hypotheses`, `agent_reports` | Source-backed proposals, registered pairs, observed outcomes and numbered report snapshots |

Child access resolves the parent workflow and owner. Mutable status and counters stay separate from the audit of completed steps. Deleting a memory has no effect on an approved scientific record. Use application lifecycle controls for workspace removal. There is no API for rewriting an earlier measurement. [Migration tests](TESTING.md) cover populated and empty stores.

Set `DATABASE_URL` and `STORAGE_ROOT` in the root environment. The local default uses SQLite with foreign keys enabled. PostgreSQL uses psycopg 3 and UTC connections. A URL such as `postgresql+psycopg://localhost/replicai` expects an existing database and credentials from your environment. The legacy workflow checkpointer still uses a separate SQLite file under storage.

## Upgrade

Stop other writers and take a backup of the database and matching private storage. For SQLite, use the SQLite backup facility and a new destination, for example `sqlite3 data/replicai.db ".backup 'data/pre-phase1-$(date +%s).db'"`. For PostgreSQL use a consistent pg_dump and preserve storage paths. Run from the repository root.

```sh
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m alembic current
.venv/bin/python -m alembic check
```

Revision `0001_foundation` uses conditional table and index creation, adopts the original schema, and adds the previously supported missing `runs.code_sha256` column if needed. No tables are dropped. The baseline refuses destructive downgrade because it cannot distinguish a user's original tables from new ones. Restore the matched backup to a separate location to roll back. Future revisions should provide reversible migrations where safe.

| Owning record | Data |
|---|---|
| users | Existing users and hashed sessions, user_preferences, audit_logs |
| projects | Name, owner, timestamps and workspace_details for topic, description and tags |
| papers | Existing ID, project, title, original filename, private path, SHA-256 and page count |
| paper_metadata | Scoped checksum and normalized DOI constraints, publication data, editable tags, edit provenance, extraction warnings, analysis, usage and readiness |
| paper_authors | Ordered author names per paper |
| paper_pages, paper_sections | Page text and ordered native or OCR elements with heading, location, warnings and confidence |
| paper_tables, paper_figures | Structured cells and private image references with captions and page locations |
| processing_jobs, processing_events | One durable job per paper, attempts, stages, timestamps, safe errors and duration |
| scientific_claims | UUID, immutable original, current fields, review state, version and unique fingerprint per paper |
| claim_evidence, claim_revisions | Literal source passages and user-attributed correction or review snapshots |

Existing historical duplicates stay intact. New uploads check original papers and enforce uniqueness on metadata rows. Missing companion records are supported. An old paper is labeled legacy until explicitly analyzed. Integer IDs remain stable. Owner-linked child rows use foreign-key cascades. Paper deletion also removes project chat history that could contain excerpts. The original cleanup handles graph/vector data and checkpoints. Deleting a workspace removes its papers and dependent experiments, runs and reports. Avoid deletion during active work.

A PostgreSQL connection selects a separate database. Switching the URL does not transfer SQLite records or files. There is no automatic cross-engine data transfer.

## Research intelligence revision

`0002_research` adds eight tables after `0001_foundation`. It adds tables, indexes and foreign keys without rewriting the original tables. Startup queues previously processed Phase 1 papers. The migration itself imports no PDFs and makes no model requests.

| Tables | Purpose |
|---|---|
| research_indexes | One job per paper, generation, source version, model, dimensions, ready flags, status, counts, timing and errors |
| research_chunks | SQL source of truth for UUIDs, owned workspace, per-page evidence, artifact keys, tokens, features and hashes |
| research_retrieval_runs | Scoped question, rankings, selection, evidence and citation snapshots. Optional foreign keys link existing conversations and chat_messages |
| research_studies, study_papers | UUID comparison and gap sessions, ordered paper membership and saved versioned matrices |
| research_findings, finding_history | Conflict and gap details, evidence, review status, bookmarks and attributed snapshots |
| external_research | Workspace-specific metadata identity, source data, exclusion and bookmark flags |

Delete a paper only when prepared to lose comparisons and gap analyses that reference it. The cleanup also removes related standalone traces, the existing workspace conversation history and matching indexed data. Database cascades handle owned children. Chroma and Neo4j writes use independent transactions. Keep matching backups and reindex after an interrupted operation. The new revision refuses destructive rollback.

Tests apply migrations to fresh databases and to a populated synthetic Phase 1 schema. A separate PostgreSQL check used a private Unix socket. See [test evidence](TESTING.md).

## Revision 0003_lab

Ten new tables extend 0002_research. No original rows or columns are rewritten. UUID primary keys and UTC timestamps are used throughout. Ownership always resolves through the existing project owner.

| Table | Stored records |
|---|---|
| lab_datasets | Workspace, metadata, archive flag, latest version counter and optimistic revision |
| lab_data_versions | Unique version per dataset, optional paper and scientific claim links, immutable original and normalized bytes, SHA-256, source, lineage, profile, statistics, issues and leakage diagnostics |
| lab_splits | Version, settings, exact indices, findings and checksum |
| lab_plans | Workspace, scientific claim, data version, current revision and lifecycle status |
| lab_configurations | Unique numbered plan snapshot with split, configuration JSON, published metrics, origins, code, validation and fingerprint |
| lab_decisions | Reviewer, version, decision, note and reviewed fingerprint |
| lab_executions | Plan, approval, unique active reservation, status, timing, exit code, logs, manifest and metrics |
| lab_run_events | Timestamped run transitions and sanitized progress |
| lab_artifacts | Unique named binary per execution with size and hash |
| lab_verifications | Unique run comparison, scientific claim revision, aggregate status, evidence, discrepancies and frozen report |

Many structured details live in JSON snapshots to prevent subsequent edits from changing a reviewed report. Versions hold large binary fields with deferred loading. Workspace deletion cascades. Deleting the associated paper removes its scientific claim plans and clears source associations on dataset versions. Active laboratory runs block deletion. Back up SQL, file storage and engine configuration before upgrading with `.venv/bin/python -m alembic upgrade head`. There is no destructive rollback. Restore a verified backup for recovery.
