# Scoped MCP tools

The application creates an SDK FastMCP server and ClientSession connected through private in-process streams for one stage. Discovery must exactly match the embedded tool names. The public capability API describes the fixed registry. There is no public endpoint for general tool execution.

Every invocation contains the workflow UUID, workspace ID and a server-generated operation ID. A trusted runtime binds the signed-in owner, workspace and selected resources, the SQL session and active stage. Arguments cannot override these values. The server requires the expected role, stage, operation and order. Domain adapters resolve their own inputs from scoped records. The result envelope permits bounded JSON values, validates the operation ID and rejects errors before committing. The stage output ceiling is four million bytes per tool. Calls are charged against the workflow budget.

| Stage | Agent | Allowlist |
|---|---|---|
| discovery | research | `search_research_papers`, `get_paper_claims` |
| retrieval | research | `retrieve_research_evidence`, `search_knowledge_graph` |
| comparison | comparison | `compare_research_papers`, `identify_research_gaps` |
| data | data | `search_datasets`, `get_dataset_metadata`, `analyze_dataset_quality`, `detect_data_leakage`, `recommend_preprocessing`, `validate_dataset_compatibility` |
| methodology | methodology | `generate_experiment_plan`, `validate_experiment_plan` |
| coding | coding | `generate_experiment_code`, `validate_experiment_code`, `request_experiment_approval` |
| submission | execution | `submit_approved_experiment` |
| observation | execution | `get_experiment_status`, `get_execution_logs`, `get_experiment_results` |
| cancellation | execution | `cancel_authorized_experiment` |
| verification | critic | `compare_published_and_observed_metrics`, `verify_scientific_claim`, `generate_discrepancy_report` |
| repair | coding | `analyze_failure` |
| optimization | optimization | `create_optimization_plan`, `validate_search_space`, `request_optimization_approval` |
| trials | optimization | `run_approved_optimization_study` |
| selection | optimization | `get_optimization_results` |
| hypothesis | hypothesis | `retrieve_hypothesis_evidence`, `generate_hypothesis_candidates`, `design_hypothesis_experiment` |
| evaluation | critic | `evaluate_registered_hypothesis` |

The server never exposes votes, shell, raw files, unbounded SQL, network destinations, container controls or tool registration. Cancellation is owner initiated. The cancellation adapter is reserved for that control path and is excluded from autonomous supervisor routing. Design generation drafts a proposed contrast. Only reviewer endpoints can register a runnable paired design. A failed call rolls back its stage and records a sanitized failure. The deadline is 90 seconds, with shorter individual service limits. See [Security](SECURITY.md) for remaining trust assumptions.
