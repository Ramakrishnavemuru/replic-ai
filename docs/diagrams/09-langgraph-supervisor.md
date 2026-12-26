# LangGraph supervisor

```mermaid
flowchart TD
  Draft --> S[Supervisor checks stage and budget]
  S --> R[Research and comparison]
  S --> D[Data and methodology]
  S --> C[Coding or repair]
  S --> X[Execution and observation]
  S --> K[Critic and verification]
  S --> O[Optimization or hypothesis]
  R & D & C & X & K & O --> SQL[Commit event and checkpoint]
  SQL -->|next stage| S
  SQL -->|decision required| G[Await approval]
  G -->|approved| S
  SQL -->|worker active| W[Wait for observation]
  W --> S
  SQL --> E[Report or terminal status]
```

Grouped boxes represent stage choices on separate committed steps. The supervisor is deterministic.

[Diagram index](README.md)
