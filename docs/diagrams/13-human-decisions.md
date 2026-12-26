# Human decisions

```mermaid
flowchart TD
  C[Configuration split and code] --> H[Freeze fingerprint]
  H --> R[Human inspects scope and limitations]
  R -->|reject| X[No execution]
  R -->|revise| C
  R -->|approve| V{Digest current and unused}
  V -->|no| X
  V -->|yes| J[Only registered operations]
  J --> M{Scope changes}
  M -->|yes| C
  M -->|no| O[Preserve observation]
```

Plan approvals and workflow gates have different identities. Neither establishes a scientific conclusion.

[Diagram index](README.md)
