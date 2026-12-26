# Implementation

| Component | Implementation choice | Observable contract |
|---|---|---|
| Interface | React, TypeScript, TanStack Query and hash navigation | Same project context across paper, study and report screens |
| API | FastAPI, Pydantic, SQLAlchemy and Alembic | Session checks, owner dependencies and [tracked routes](../openapi.json) |
| Paper and retrieval | PyMuPDF, pdfplumber, Tesseract, local embeddings, Chroma and optional Neo4j | Page citations, chunk version and retrieval trace |
| Laboratory | Versioned SQL records and a native Podman worker | Preflight, reviewed configuration, split and bounded artifacts |
| Multi-agent | LangGraph, private MCP sessions and SQL steps | Task decisions, tool results, budgets and approval gates |
| Optimization | Optuna with finite registered choices | Trial journal and separate final decision |
| Publication | ReportLab, JSON, CSV, Markdown and ZIP | Scoped document keys, page numbers and integrity checks |

A worker pulse adds operational visibility without changing scientific snapshots. Batched workspace counts remove repeated database queries. Reports resolve seven entity types through the original ownership hierarchy. The package rechecks the code, split, fingerprint and saved artifact hashes before writing files. It excludes source rows, per-record predictions and private infrastructure settings. [Feature-by-feature implementation](../FEATURE_MATRIX.md).
