# Evidence data flow

```mermaid
flowchart LR
  P[Paper bytes] --> U[Validated source]
  U --> T[Page text]
  T --> X[Claims and quotations]
  X --> H[Current SQL evidence]
  H --> Q[Answers and comparisons]
  H --> M[Proposed method]
  D[Tabular input] --> V[Dataset version]
  V --> M
  M --> A[Decision bound to snapshot]
  A --> J[Worker observation]
  H --> F[Verification]
  J --> F
  F --> O[Scoped publication]
  Q --> O
```

A measurement reaches verification through the execution record. Extracted statements enter through a separate channel.

[Diagram index](README.md)
