# Bounded code repair

```mermaid
flowchart TD
  E[Preserve failure and logs] --> D[Classify symptoms]
  D --> B{KNN undersampling fault proved}
  B -->|no| U[Stop and request review]
  B -->|yes| T{Repair budget remains}
  T -->|no| U
  T -->|yes| C[Propose smaller neighborhood]
  C --> V[Template and contract checks]
  V --> G[New scope and approval]
  G -->|authorized| J[New isolated job]
  G -->|declined| U
  J -->|failed| E
  J -->|completed| R[Compare separately]
```

The code change is a constrained parameter revision. No open-ended patch generation runs.

[Diagram index](README.md)
