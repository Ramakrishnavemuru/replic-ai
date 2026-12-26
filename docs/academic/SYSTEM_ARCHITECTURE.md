# Architecture and requirements

The [system diagram](../diagrams/01-system-architecture.md) places a React client behind a same-origin proxy. FastAPI applies session and ownership checks. SQLAlchemy and Alembic maintain a relational record. SQLite is sufficient for a local demonstration. PostgreSQL is available for a separate native consumer. Private storage retains documents. A single indexing writer builds the text corpus and optional vector and graph projections.

[LangGraph](../diagrams/09-langgraph-supervisor.md) coordinates deterministic stages. [MCP](../diagrams/10-mcp-operations.md) presents fixed, typed operations inside the server. A restricted worker receives registered jobs through SQL. The API has no container-engine socket. Source text and model outputs remain data throughout.

Use CPython 3.11, Node 22.12+, npm, a Unix workstation and writable private disk. Tesseract supports scans. MiniLM and the cross encoder need local weights. Live graph retrieval uses Neo4j. Local generation used Ollama. Execution needs a rootless Linux engine, CPU and memory controllers and seccomp, with a Linux VM on macOS. The lab default is one CPU and 768 MiB per job. This is a job limit, not total system RAM. No GPU was required for the reported experiments. [Deployment](../DEPLOYMENT.md).
