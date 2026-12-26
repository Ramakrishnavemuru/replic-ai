# System architecture

```mermaid
flowchart TB
  UI[React hash routes] --> Proxy[Vite or nginx]
  Proxy --> API[FastAPI owner dependencies]
  API --> DB[(SQL)]
  API --> I[Ingestion queue]
  I --> Files[Confined documents]
  I --> Parse[Text OCR figures and tables]
  Parse --> Index[One index writer]
  Index --> DB
  Index --> C[(Chroma)]
  Index -. optional .-> N[(Neo4j)]
  API --> R[Scoped search]
  R --> DB
  R --> C
  R -. optional .-> N
  R -. optional .-> M[Server model adapter]
  API --> A[Supervisor and MCP services]
  A --> DB
  DB --> W[Native lab worker]
  W --> S[Restricted Podman job]
  S --> W
  W --> DB
  DB --> P[Reports and packages]
  P --> UI
```

SQL remains authoritative when a projection is absent. See [architecture](../ARCHITECTURE.md).

[Diagram index](README.md)
