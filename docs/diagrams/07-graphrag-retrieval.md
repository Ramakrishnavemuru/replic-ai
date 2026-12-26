# GraphRAG retrieval

```mermaid
flowchart TD
  E[Source-linked entities] --> SQL[Local projection]
  SQL -->|when configured| G[(Neo4j scoped nodes)]
  Q[Query and scope] --> R[Relationship intent]
  R --> H[Hybrid candidates]
  R --> T{Graph available}
  T -->|yes| P[Bounded parameterized traversal]
  G --> P
  P --> V[Resolve current chunk IDs]
  H --> V
  T -->|no| W[Unavailable warning and fallback]
  W --> V
  V --> C[Checked citations and path context]
```

The local diagram is not evidence of a live graph connection. A graph benchmark requires actual Neo4j traversal.

[Diagram index](README.md)
