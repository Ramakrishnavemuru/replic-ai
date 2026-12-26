# Verification decision

```mermaid
flowchart TD
  R{Eligible successful run}
  R -->|no| N[No verification record]
  R -->|yes| C[Align evidence metric units and protocol]
  C --> G{Supported and comparable}
  G -->|no| I[Inconclusive]
  G -->|yes| S{Spread at most twice tolerance}
  S -->|no| I
  S -->|yes| T{All values within tolerance}
  T -->|yes| M{Closely matched}
  M -->|yes| P[Reproduced]
  M -->|documented deviations| D[Partially reproduced]
  T -->|no| A{Close match and three seeds consistently outside one side}
  A -->|yes| K[Contradicted under protocol]
  A -->|no| I
```

Tolerance is frozen before execution. See [decision rules](../CLAIM_VERIFICATION.md).

[Diagram index](README.md)
