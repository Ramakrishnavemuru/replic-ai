# Private deployment

```mermaid
flowchart TB
  Browser --> L[Loopback nginx]
  TLS[Optional private TLS gateway] -.-> L
  L --> A[API container and single scheduler]
  A --> V[(Persistent files and Chroma)]
  A --> S[(Default SQLite)]
  A -. store override .-> P[(Private PostgreSQL)]
  A -. store override .-> N[(Private Neo4j)]
  W[Dedicated native worker] -. loopback worker override .-> P
  W --> J[Rootless isolated job]
  J --> X[Bounded scratch]
```

Use a native API for the local SQLite worker path. The Compose worker override exposes only the database to host loopback. No engine socket reaches the web stack.

[Diagram index](README.md)
