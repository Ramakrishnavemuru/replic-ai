# Scientific graph schema

```mermaid
flowchart LR
  P[Paper] -->|AUTHORED_BY| A[Author]
  P -->|CONTAINS| C[Scientific claim]
  P -->|USES| D[Dataset]
  P -->|USES| M[Algorithm]
  C -->|SUPPORTED_BY| E[Source evidence]
  C -->|CONCERNS| D
  M -->|EVALUATED_USING| K[Metric]
  P -->|REPORTS| R[Reported result]
  R -->|MEASURED_ON| D
  R -->|SOURCED_FROM| E
  G[Research gap] -->|DERIVED_FROM| E
```

Representative typed relations. Retain inferred-edge provenance and the source version. See [schema](../KNOWLEDGE_GRAPH.md).

[Diagram index](README.md)
