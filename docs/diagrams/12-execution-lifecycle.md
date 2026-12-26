# Execution lifecycle

```mermaid
sequenceDiagram
  participant O as Owner
  participant A as API
  participant Q as SQL
  participant W as Native worker
  participant P as Rootless job
  O->>A: Review, approve and request execution
  A->>Q: Bind decision to snapshot
  W->>Q: Claim queued run
  W->>W: Recheck hashes, limits and image
  W->>P: Read-only inputs and no network
  P-->>W: Exit code, logs and bounded files
  W->>W: Check schema and artifact integrity
  W->>Q: Persist outcome and evidence
  O->>A: Inspect results or failure
```

Missing runtime capability fails closed. See [sandbox](../SANDBOX.md).

[Diagram index](README.md)
