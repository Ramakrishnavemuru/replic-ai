# Interface audit and integration map

The pre-redesign application has 32 hash routes in one authenticated shell. The four integer Iris views share project ownership with the versioned lab. Preserve session-cookie and older bearer clients, the two proxy prefixes, history, citations, supervised decisions and the separate rootless runner. Query invalidation currently spans the lab after writes. Cytoscape, the lab, workflows and portfolio are already split.

The audit found a long flat sidebar, duplicated dashboard panels, a paper-only search, raw JSON and code blocks, limited cross-view selection, and no keyboard palette. The PDF page renderer, streaming adapter, comparison services, worker outputs, activity ledger, approval digests, exports and scoped permissions are useful existing contracts. Unsupported controls include password reset, arbitrary execution and live resource telemetry before collection. A reviewer can change the hypothesis review state and register an experimental design. The API has no endpoint for rewriting the original scientific statement. The UI can carry a revised question into a new workflow.

Paths below are representative backend routes. Browser helpers add /api before /v1. Unversioned compatibility paths are rewritten at the proxy. See [the full schema](openapi.json). The source area is under frontend/src/lab except main.tsx.

| Page | Source | API |
|---|---|---|
| Dashboard | CommandCenter | `/api/v1/dashboard`, `/api/v1/overview`, `/api/v1/portfolio` |
| Research Workspaces | Home | `/api/v1/workspaces`, `/api/v1/workspaces/{project_id}` |
| Workspace overview | Portfolio | `/api/v1/portfolio`, `/api/v1/claims`, `/api/v1/overview` |
| Paper Library | Library | `/api/v1/papers`, `/api/v1/workspaces/{project_id}/papers/upload` |
| Paper Analysis | Analysis | `/api/v1/papers/{paper_id}`, `/api/v1/papers/{paper_id}/analysis` |
| Dataset Library | Laboratory | `/api/v1/datasets`, `/api/v1/datasets/sources` |
| Research Assistant | Research | `/api/v1/research/conversations`, `/api/v1/retrieval/automatic` |
| Research Discovery | Discovery | `/api/v1/discovery/search` |
| Scientific Claims | Claims | `/api/v1/claims`, `/api/v1/claims/{id}/evidence` |
| Knowledge Graph | Network | `/api/v1/workspaces/{workspace_id}/graph` |
| Paper Comparison | Studies | `/api/v1/comparisons`, `/api/v1/comparisons/{id}/run` |
| Research Gaps | Studies | `/api/v1/research-gaps`, `/api/v1/research-gaps/analyze` |
| Dataset Intelligence | Laboratory | `/api/v1/datasets/{dataset_id}/profile`, `/api/v1/datasets/{dataset_id}/preview` |
| Experiment Studio | Experiments | `/api/v1/experiments`, `/api/v1/experiments/{experiment_id}/approve` |
| Experiment History | Experiments | `/api/v1/runs`, `/api/v1/runs/{run_id}/artifacts/{name}` |
| Verification Reports | Experiments | `/api/v1/verifications`, `/api/v1/runs/{run_id}/verify` |
| Autonomous Research | Autonomous | `/api/v1/workflows`, `/api/v1/workflows/{id}/{action}` |
| Agent Activity | Autonomous, AgentMap | `/api/v1/workflows/{id}/stream`, `/api/v1/workflows/{id}/events`, `/api/v1/system/mcp-capabilities` |
| Approval Center | Autonomous | `/api/v1/approvals`, `/api/v1/approvals/{id}/{action}` |
| Code Repair Lab | Investigations | `/api/v1/repairs`, `/api/v1/repairs/{id}/diff` |
| Optimization Lab | Investigations | `/api/v1/optimization/studies` |
| Hypothesis Lab | Investigations, Autonomous | `/api/v1/hypotheses`, `/api/v1/hypotheses/{id}/design-experiment` |
| Research Reports | Portfolio | `/api/v1/portfolio`, `/api/v1/portfolio/{workspace_id}/reports/{kind}/{key}` |
| Research Memory | Autonomous | `/api/v1/memory`, `/api/v1/memory/{id}` |
| Autonomous Reports | Autonomous | `/api/v1/workflows/{id}/report` |
| Evaluation | Portfolio, StudiesArchive | `/api/v1/evaluations/retrieval` |
| Operations | Portfolio | `/api/v1/overview` |
| Settings | Home, Research, main | `/api/v1/auth/me`, `/api/v1/system/legacy-execution` |
| Research Papers | main | `/projects/{project_id}/papers` |
| Claim Verification | main | `/projects/{project_id}/activity` |
| Experiments | main | `/experiments/{experiment_id}` |
| Agent Workflow | main | `/experiments/{experiment_id}/workflow` |


The shared shell uses `/api/v1/auth/me`, `/api/v1/overview` and authenticated workspace lookups. `/api/v1/auth/register`, `/api/v1/auth/login` and `/api/v1/auth/logout` manage the HTTP-only session. Password resets and third-party login are unavailable. The palette reads papers, claims, datasets, runs and the latest 100 plans in the active workspace. Search results use the same owner checks as their destinations.

The paper reader uses the existing server-rendered PDF page images and OCR text. The graph shows the scoped evidence index with a separate availability check for Neo4j. Agent monitoring uses the workflow stream, task records and the event endpoint on reconnect. The UI only presents MCP capabilities and recorded calls. The browser cannot invoke an unrestricted tool. The individual experiment monitor polls the run endpoint. Unsupported measurements are left out.

The academic dashboard also uses a projection of the recorded, non-private benchmark archives. See [the implementation report](FRONTEND_REDESIGN.md) for sources, test conditions, screenshots and limits.
