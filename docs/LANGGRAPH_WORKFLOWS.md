# Workflow state and recovery

Use **Autonomous Research** to create a draft. Choose the paper that owns the claim first. Additional papers feed the comparison. An objective suggests the evidence focus. A workflow type delimits its actions. Review the plan in **Agent Activity**, then start it. Keep the API and, for approved jobs, its dedicated worker running against the same database.

| Selection | Path |
|---|---|
| Investigation | Discover, retrieve, compare when at least two papers are selected, report. |
| Reproduction | Retrieve methodology, check data, plan, validate, review, submit, observe, verify and report. |
| Discrepancy | Load a completed run, check data and evidence, compare methods and measurements, suggest follow-ups. |
| Optimization | Start from a completed baseline, validate space, interrupt for study authorization, run validation jobs and interrupt again for final evaluation. |
| Hypothesis | Gather sources and gaps, generate a candidate, report. A reviewer can reopen an eligible workflow for paired evaluation. |
| Complete cycle | Compose investigation, reproduction, verification, optimization and hypothesis generation. |
| Repair | From a failed run, diagnose and stop for review or propose a new configuration. |

## Checkpoint contract

`agents/core.py` defines validated requests, progress, route, budget and shared graph state. `agents/graph.py` compiles the supervisor and conditional edges into reusable LangGraph stage subgraphs. A subgraph invokes its services, assesses the outcome and returns control. SQL checkpoints are at stage boundaries. The application reconstructs the next invocation from the committed cursor and typed progress. It does not deserialize pickled graph state. The original Iris graph and its SQLite checkpoint connection stay separate.

The unique key for creation is (workspace, request key). Reusing the same key and payload returns the prior workflow. Conflicting payloads fail. Each successful step, tool completion and workflow operation has a unique identifier. A transaction includes the cursor, tool results, any execution reference, authorized queue entry and checkpoint. A process failure before commit rolls back SQL effects. A committed worker job is observed by ID. An interrupted worker marks active jobs failed or cancelled on recovery. A separate human decision is required to run any proposed change.

Pause stops further scheduling after the current transaction. It can leave a previously submitted job running. Cancel also requests termination through the worker. Resume accepts only paused workflows. Rejections and clarification requests close a frozen review. A changed proposal requires another draft. Missing sources, invalid review data and unrecoverable failures stop for review. Transient retrieval and queue failures can retry once. Check the recorded reason before creating another workflow. Deadlines exclude reviewer wait. External read requests interrupted before commit may be repeated. Exactly-once delivery to third-party providers is unavailable.

