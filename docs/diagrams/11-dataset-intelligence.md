# Dataset intelligence

```mermaid
flowchart LR
  U[Upload or supported dataset] --> B[Format and resource bounds]
  B --> V[Version and checksum]
  V --> T[Types and feature statistics]
  V --> Q[Missingness duplicates imbalance outliers]
  V --> L[Potential leakage and target checks]
  T & Q & L --> R[Recommendations]
  R --> P[Validate task and proposed split]
  P -->|eligible| F[Fit transforms on training fold]
  P -->|blocking| E[Explain rejection]
```

A warning requires interpretation. Full-data clustering has a different protocol from supervised folds.

[Diagram index](README.md)
