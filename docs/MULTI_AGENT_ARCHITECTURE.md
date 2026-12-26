# Multi-agent architecture

The API owns scheduling, the SQL database owns durable state, and the dedicated Phase 3 worker owns execution. One API process runs the scheduler. Set `AGENT_SCHEDULER=false` on additional API processes. There is no separate agent service, queue broker or public MCP port.

| Agent | Responsibility and boundary |
|---|---|
| Supervisor | Makes a typed route for the selected workflow, objective, available sources, prior results and remaining limits. Writes the final report. Cannot vote. |
| Research | Uses scoped paper and claim services, optional scholarly metadata, source citations, repository references, graph relationships and coverage checks. |
| Comparison | Reuses reported units, setup comparisons, conflicts and gap extraction across selected sources. |
| Data | Lists catalog matches and profiles the exact selected version. Checks missingness, duplicate rows, leakage and target exclusion. Critical findings stop reproduction. |
| Methodology | Resolves claim references and proposed or supplied settings through the Phase 3 planner. Freezes one method and checks the split again. |
| Coding | Regenerates the trusted template for comparison, checks imports, AST and Ruff, diagnoses failures and requests review. |
| Execution | Submits authorized work through the SQL queue. Reads worker logs, status, measurements and artifacts. |
| Critic | Uses the existing verification engine, compares reported and observed conditions, and computes registered paired contrasts. |
| Optimization | Validates a finite candidate list, journals Optuna requests and observations, and requests a separate final evaluation. |
| Hypothesis | Links retrieved references, gaps and measured findings to a controlled contrast and a reviewable design. |

The agents are specialized domain policies and services. They share an application-owned context and validated MCP interface. This deployment does not require ten independent model processes. Optional model use sends the objective and selected paper IDs to the existing server adapter to recommend a focus. Only an enumerated topic and in-scope paper ID are admissible. A provider cannot change the route, approve, introduce code or write measurements. No cloud credentials are required for deterministic operation.

## Data flow

The owner selects papers and, if appropriate, one primary scientific claim, version and baseline. The [supervisor](LANGGRAPH_WORKFLOWS.md) creates a plan. A stage executes its allowlist via [private MCP](MCP_TOOLS.md). The service writes observations, decisions and references. A completed stage advances the SQL cursor in the same transaction. An [approval request](HUMAN_APPROVAL.md) or a queued run suspends scheduling.

After completion the existing index writer attaches workflow, task, trial, selected configuration, repair, hypothesis and evaluation links to matching source chunks. Edges distinguish measured results, proposals, motivation and exploratory tests. The attachment happens after source fingerprinting. This avoids treating bookkeeping as a new scientific text. The projection covers the latest 15 completed workflows per paper. Missing or deleted sources can remove graph links. SQL retains the audit record for the workspace.

