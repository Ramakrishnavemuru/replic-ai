# Optuna study

```mermaid
flowchart LR
  B[Measured baseline] --> D[Development training rows]
  D --> F[Freeze validation split and search space]
  F --> G[Approve study]
  G --> C[Validation control]
  C --> A[Optuna candidate]
  A --> X[Isolated trial]
  X --> J[Journal result and cost]
  J -->|budget remains| A
  J -->|finished| S[Select by validation and tie-break]
  S --> H[Separate final authorization]
  H --> T[Exploratory reused test]
```

The final test rows are excluded from selection. Prior use limits interpretation.

[Diagram index](README.md)
