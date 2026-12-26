# Database relationships

```mermaid
erDiagram
  User ||--o{ Project : owns
  Project ||--o{ Paper : contains
  Paper ||--o{ ScientificClaim : states
  Paper ||--o{ Chunk : indexes
  Paper ||--o{ Member : participates
  Study ||--o{ Member : selects
  Project ||--o{ Dataset : holds
  Dataset ||--o{ Version : snapshots
  Version ||--o{ Split : partitions
  ScientificClaim ||--o{ Plan : motivates
  Plan ||--o{ Snapshot : freezes
  Snapshot ||--o{ Decision : reviewed
  Plan ||--o{ Execution : queues
  Execution ||--o{ Artifact : captures
  Execution ||--o{ Verification : assesses
  Project ||--o{ Flow : hosts
  Flow ||--o{ Step : checkpoints
  Flow ||--o{ Memory : records
  Flow ||--o{ Gate : requests
  Gate ||--o| Vote : receives
  Flow ||--o{ AgentStudy : optimizes
  AgentStudy ||--o{ Trial : measures
  Flow ||--o{ Hypothesis : proposes
```

Logical subset. Study means paper comparison and AgentStudy means optimization. See [database](../DATABASE.md) for physical names. The older integer Claim is separate.

[Diagram index](README.md)
