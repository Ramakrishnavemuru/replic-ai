# Hybrid RAG

```mermaid
flowchart LR
  Q[Query] --> S[Owner and selected paper scope]
  S --> B[BM25]
  S --> V[MiniLM and Chroma]
  B --> F[Reciprocal rank fusion]
  V --> F
  F --> C[Resolve SQL versions]
  C --> X[Optional cross encoder]
  X --> D{Evidence adequate}
  D -->|bounded correction| S
  D -->|sufficient| A[Page-linked statements]
  D -->|budget exhausted| U[Report evidence limits]
```

Correction depends on mode. The controller enforces finite attempts.

[Diagram index](README.md)
