# Hypothesis workflow

```mermaid
flowchart TD
  E[Retrieved evidence and gaps] --> Q[Proposed contrast]
  M[Optional measured baseline] --> Q
  Q --> H[Null and alternative hypotheses]
  H --> C[Variables controls and metric]
  C --> F{Feasible baseline}
  F -->|no| P[Proposal only]
  F -->|yes| D[Register seeds and minimum effect]
  D --> A[Approve paired operations]
  A --> R[Control and treatment within seed]
  R --> V{All pairs valid}
  V -->|no| U[Unresolved]
  V -->|yes| S[Compare mean gain with threshold]
```

A positive result would still require independent validation and a separate novelty review.

[Diagram index](README.md)
