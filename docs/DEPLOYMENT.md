# Private deployment and recovery

Use loopback for the demonstration. **Shared and internet-facing use are blocked** pending [release checks](RELEASE_CHECKLIST.md). A deployment operator needs a Unix host, persistent private storage, CPython 3.11, a recent Node 22/npm toolchain and Tesseract for English OCR. Install Linux rootless Podman with cgroups v2 for execution. The macOS path uses a private Linux VM with a shared scratch directory. These experiments use CPU only. Allocate space for package caches and model weights. No minimum sustained capacity was established.

## Native development

Use the [start commands](../README.md). The default path is SQLite, embedded Chroma and filesystem storage. On Linux for CPU-only Python use a new environment and the same wheel and lock as the backend image.

```sh
python3.11 -m venv .venv311
.venv311/bin/python -m pip install --no-deps --index-url https://download.pytorch.org/whl/cpu "$(grep '^torch==.*+cpu' backend/requirements.container.lock | cut -d ' ' -f 1)"
.venv311/bin/python -m pip install -r backend/requirements.container.lock
.venv311/bin/python -m pip check
```

Copy the sample environment only if no private configuration exists. Keep database URLs and storage locations consistent for migrations, API and worker. Export DATABASE_URL explicitly when running Alembic against a non-default database. The SQLAlchemy PostgreSQL driver is `postgresql+psycopg`. Assign a private account scoped to one database. Run a single upgrade before starting one API with one scheduler. Do not auto-scale the API or worker.

## Container options

Recent Compose with optional env-file support is required. The base stack binds the web UI to loopback 5173 and keeps the API private. It stores SQLite, documents and models in replicai-data. Vectors default off without configuration. The frontend health check probes nginx. The backend checks /ready. For the optional stores supply nonempty, high-entropy, URL-safe POSTGRES_PASSWORD and NEO4J_PASSWORD via a private secret mechanism. Never print expanded Compose output to shared logs.

```sh
docker compose config -q
docker compose up -d --build
docker compose ps
curl -fsS http://127.0.0.1:5173/api/ready
```

For a **different fresh project** with internal PostgreSQL 16, Neo4j 5.26 and dedicated file storage, choose this command instead of the base launch.

```sh
docker compose -p labstores -f docker-compose.yml -f compose.stores.yml -f compose.worker.yml up -d --build
```

Omit compose.worker.yml if no worker is needed. The extra override binds PostgreSQL only to host loopback on 55432. The data, stores, PostgreSQL and Neo4j volumes must persist. Changing stacks does not migrate data. Repeat the same project and file flags for ps, logs and down. Never remove persistent volumes during ordinary updates.

The trusted worker runs separately as an unprivileged native account. Provision the [image](SANDBOX.md) before startup. Set the same LAB_IMAGE_ID, LAB_EXTENDED, LAB_MEMORY_MB and LAB_TIMEOUT for API and worker. Use the worker's own private scratch directory and the same database over loopback, with `postgresql+psycopg://replicai:<encoded-password>@127.0.0.1:55432/replicai` supplied privately. Run `.venv311/bin/python -m backend.app.intelligence.worker` and check Operations. Data versions and laboratory artifacts are SQL records. Never mount an engine socket into the API. Use native setup for the separate legacy runner. No arbitrary user programs.

## Private production prerequisites

1. Set APP_ENV=production, a distinct random AUTH_SECRET of at least 32 characters, explicit HTTPS origins and server-only keys. Validate with the same effective configuration as the application. Keep .env private. Use managed secret injection and rotation in shared infrastructure.
2. Place an authenticated TLS proxy before nginx. Permit only authorized researchers on a private network. Strip spoofed forwarding headers, set origin and host correctly, preserve /api/v1 and the legacy rewrite, stream events, enforce upload limits and timeouts, and rate-limit per user and IP. Disable request-body logging. Test secure cookies, redirects, security headers and certificate renewal externally before admitting users.
3. Restrict egress to authorized providers. Isolate the graph and database. The base limits are 2 CPUs and 4 GiB for API, 0.5 CPU and 192 MiB for web. SQL and graph overrides request 1 and 2 GiB. Lab defaults are 1 CPU, 768 MiB and 90 s per job. Set disk quotas and monitor capacity separately.
4. Track /api/health, /api/ready, queue age, rejected requests, worker pulse, failure rates, study state and storage growth. Alert on stale heartbeat, repeated 5xx, failed backups and exhausted quota. Correlate request IDs with owner-scoped activity. No external monitoring service is supplied.

## Consistent backup and rollback

Pause intake, drain jobs and stop writers. Record application versions and image IDs. Use SQLite's online backup API (`sqlite3 "$SOURCE" ".backup '$SNAPSHOT'"` with trusted paths) or `pg_dump -Fc -f "$SNAPSHOT"` with private libpq settings. Copy matching storage, legacy checkpoints, Chroma and configuration metadata at the same boundary. Back up Neo4j with supported offline tools or plan to rebuild from SQL and source documents. Encrypt backups separately from secrets and restrict access. Take a snapshot before every upgrade and maintain tested retention.

Restore to **new** locations only. For PostgreSQL create an empty recovery database and use `pg_restore --exit-on-error --no-owner -d "$EMPTY_DATABASE" "$SNAPSHOT"`. Verify row counts, foreign keys, source hashes, permissions and the Alembic revision before startup. Reindex missing projections. Run authenticated smoke checks with execution disabled. Roll back by switching to the matching prior release and restored stores while preserving the failed deployment for investigation. Never downgrade the baseline or silently replay approvals. Reconcile queued jobs with the owner.

Update direct pins, regenerate both locks and package-lock, audit and rebuild in staging. Retest migrations and recovery before promotion. Compose syntax, individual builds, private proxy smoke, SQLite backup and PostgreSQL 14 restore were checked. Full Compose orchestration, PostgreSQL 16 failover, external TLS, storage disaster recovery and multi-user load remain unverified.
