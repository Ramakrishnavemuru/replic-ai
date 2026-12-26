# Architecture

## Integrated research workbench

[Reproducible diagrams](diagrams/README.md) cover the system, deployment and data flows. The React hash router loads the specialist modules inside the same authenticated shell. Vite and nginx preserve the versioned prefix. Backend intelligence extends the existing FastAPI app through owner dependencies. The read side joins projects to evidence and experiment records, without creating a new authentication or data store. The worker updates a shared health record. Publication resolves every key in the selected workspace before serialization.

SQL retains authoritative ownership, workflow status, approvals and scientific findings. Files, vector indexes and graph projections have distinct retention and rebuild needs. One scheduler and one native worker share SQL. The model gateway, scholarly APIs and Neo4j are optional. [Deployment](DEPLOYMENT.md) distinguishes native execution from containerized web services.

## Autonomous research

[Phase 4](PHASE_4.md) extends the existing FastAPI lifespan, SQLAlchemy owner hierarchy, single index writer and versioned experiment protocol. One scheduler processes durable cursors. LangGraph selects an eligible specialist stage. That stage uses scoped MCP calls, validates the result and commits the checkpoint, event records and any new queue entry together. Separate worker processes see only committed entries. Human and worker waits suspend the flow without holding a connection open between ticks. The API checks ownership again on each control operation. SSE supports reconnect and replay.

Read [agent responsibilities](MULTI_AGENT_ARCHITECTURE.md), [routing and recovery](LANGGRAPH_WORKFLOWS.md), [MCP authorization](MCP_TOOLS.md), [memory](AI_MEMORY.md) and [reflection](AGENT_REFLECTION.md). The current execution model requires one active scheduler and a single dedicated worker. Keep the prior Iris graph separate. The React application consumes the same versioned API via the existing proxy. No browser or model communicates with the container engine.

The React 19 application retains its hash-based screens, responsive CSS and original project switcher. The new components live in `frontend/src/lab`. TanStack Query caches owner-scoped lists, invalidates queries after writes and polls active views. The API client clears the cache on session expiry. Vite and nginx preserve `/api/v1` and strip only the browser proxy prefix from older endpoints.

## Request path

1. FastAPI initializes configuration, SQLAlchemy, Alembic and the existing workflow checkpoint store. Middleware attaches a request ID, limits bodies and request frequency, checks origins and logs the route template.
2. Authentication resolves the server-side session. Owner checks traverse paper → project → user. Claim, table, figure, page, event and file endpoints use the same project ownership boundary.
3. Uploads and public imports share byte, signature, checksum, parser preflight and duplicate checks. Original PDFs use random private filenames. Each accepted paper commits metadata, authors, a job and its first events. The API returns 202. The frontend can leave the library while work continues.
4. Bounded worker threads claim queued SQL rows with conditional updates. A separate Python process opens PDFs with PyMuPDF, extracts reading-order blocks, identifies headings, uses pdfplumber for tables and renders embedded image regions. Tesseract receives grayscale page renders for deficient pages only. Native and OCR elements remain separate.
5. Page text, ordered elements, artifacts and deterministic readiness commit before AI work. The configured provider receives numbered text chunks through the shared LLM adapter. Pydantic validates the output. The server checks exact evidence against the supplied chunk and validates reported numbers before saving each batch.
6. A UUID identifies each scientific claim. Original data, current fields, attributed evidence and revision snapshots stay distinct. Reviewer actions cannot change verification. The dashboard aggregates live database records.

## Operational boundaries

Run one Uvicorn process per database. Worker count controls concurrency inside that process. Startup requeues interrupted work and preserves finished jobs. Running several replicas would require leases or a separate queue service. SQL and the filesystem have separate commit boundaries. A process crash can leave an orphaned file. Back up both and reconcile against stored references before cleanup.

The original LangGraph, Chroma, Neo4j, retrieval and Podman paths remain available. Their integer regex claim IDs and approved experiment snapshots remain separate. A new v1 upload shares the paper and page tables with retrieval. Manual indexing remains available in the legacy views. The current research assistant uses the automatic index described below.

## Phase 2 integration

The single API process starts a separate index writer alongside the processing pool. SQL stores durable generation IDs, versioned chunks, extracted entities and citation snapshots. The embedding store is an extension of the existing Chroma service. One database namespace and model revision identify each collection. The local graph projection derives from chunk features. An optional Neo4j projection serves bounded traversal. Reindex and cleanup serialize external writes. No distributed transaction spans these stores.

1. Upload, URL import, metadata edits and claim review queue affected papers. Generation checks keep superseded jobs from publishing. Finished records remain searchable by supported methods when optional services fail.
2. The HTTP controller authorizes project and paper IDs. [Retrieval](RAG.md) limits candidates, fuses rankings, corrects incomplete searches and records evidence. Chat streams retrieved evidence, then checked excerpts and a saved message ID. The existing Vite and nginx prefix rules remain intact.
3. [Comparisons](PAPER_COMPARISON.md) operate on typed evidence with explicit conditions. [Gaps](RESEARCH_GAPS.md) reuse the same matrix and conflict engine. Both retain paper membership and source snapshots. [Discovery](RESEARCH_DISCOVERY.md) stores external metadata separately. The existing secure PDF importer is the only route from discovery metadata into document processing.
4. React uses the existing Lab context, TanStack Query invalidation and hash navigation. New pages are keyed by project. Cytoscape is loaded on demand. Native progress elements render quantitative bars for compatible values. The old experiment and page-based tools retain their original routes.

No agent or experiment tool is callable by the research controller.

## Phase 3 execution boundary

The [lab](PHASE_3.md) reuses the same session, authorized project and paper checks, scientific UUID claims, retrieval corpus, evidence graph and provider preference. Dataset ingestion is synchronous and bounded in a separate parser subprocess. Structured SQL snapshots are the source of truth. The dedicated command-line worker is the only Phase 3 component that invokes Podman. A reviewed fingerprint permits a specific immutable configuration and dataset. The worker validates its own runtime, executes the fixed template inside a rootless container, validates the returned JSON and commits artifacts and metrics.

The result index uses the existing single writer. Its source version changes with stored runs and verifications. Run chunks carry stored IDs and a citation back to the claim. Their measurements bypass paper fact extraction. Graph fallback remains explicit. The assistant can retrieve those results but cannot launch jobs. The React lab screens use existing hash navigation, query invalidation, polling and themes. No new deployment proxy or browser secrets are needed.
