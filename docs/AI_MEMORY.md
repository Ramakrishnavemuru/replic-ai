# Research memory

The owner can inspect, accept, reject or delete memory in **Research Memory** or under `/api/v1/memory`. Disable memory for a new workflow to suppress recall and new memory records. Source records, immutable reviews and operational checkpoints have independent retention.

| Category | Saved data |
|---|---|
| Working | Workflow reference, selected sources, type and current plan. The operational cursor also references the objective and completed steps. |
| Episodic | Outcome, reviewer actions and activity references. The review ledger holds the actual note. |
| Semantic | Cited chunk IDs with source versions, topics, claim and verification references. |
| Procedural | Successful configuration and run IDs, template version and role, including successful repair attempts. |

Each record carries the workflow, workspace, paper references, artifact references, origin, stage, UTC timestamps, review status and validity. Working memory expires for reuse after 30 days. Other records expire after 180 days. Expiry disables reuse. Delete removes the selected memory row.

Only accepted, unexpired memories from another workflow in the same workspace are eligible. The engine considers up to 100 recent entries and returns at most six overlaps with the current retrieved chunks and exact source versions. Retrieval therefore uses existing keyword, vector and graph sources and their owner filters. No separate embedding of raw notes or secrets is created. A changed index can cause no matches. Configuration and procedural references require fresh validation and never authorize execution. This conservative implementation makes those references inspectable without replaying procedures automatically.

