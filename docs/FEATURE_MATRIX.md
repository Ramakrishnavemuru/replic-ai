# Feature matrix · Phase 5

One row for each requested feature in section 41. **V** means implemented and verified under the stated conditions. **U** means implemented but not fully verified. Manual status **A** means automated verification only, no independent human sign-off. **S** adds assistant inspection of captured screens, rendered reports or documents. Neither implies human scientific review.

Paths are relative to [backend/app/intelligence](../backend/app/intelligence/) unless repository-relative. Test prefixes mean [I ingestion](../backend/tests/test_intelligence.py), [R research](../backend/tests/test_research.py), [L laboratory](../backend/tests/test_laboratory.py), [A agents](../backend/tests/test_agents.py) and [P portfolio](../backend/tests/test_portfolio.py). Add `test_` to named test suffixes. Helpers run inside their enclosing tests. See [evidence](phase-5/README.md) and [contract checks](../backend/tests/test_contract.py).

### Paper Intelligence

| Feature | State | Source | Test or record | Manual | Dependencies | Limit |
|---|---|---|---|---|---|---|
| PDF upload | V | `library.py` | I pdf_batch_artifacts_and_access | A | PyMuPDF | Batch and page limits |
| URL import | U | `imports.py` | I import_doi_arxiv_paywall | A | Outbound HTTPS | Controlled redirects and paywalls only |
| OCR | V | `parser.py` | I ocr_fallback_then_retry | A | Tesseract | English test scan |
| Text extraction | V | `parser.py` | I pdf_batch_artifacts_and_access | A | PyMuPDF | Layout dependent |
| Table extraction | V | `parser.py` | I pdf_batch_artifacts_and_access | A | pdfplumber | Ruled fixture only |
| Figure extraction | V | `parser.py` | I pdf_batch_artifacts_and_access | A | PyMuPDF | Embedded image coverage |
| Scientific claim extraction | V | `compact.py` and `claims.py` | I extraction_review_revisions_and_isolation and [local inference](phase-5/local-extraction.json) | S | Ollama and Qwen | Two synthetic PDFs, pending review |

### Advanced AI Retrieval

| Feature | State | Source | Test or record | Manual | Dependencies | Limit |
|---|---|---|---|---|---|---|
| Naive RAG | V | `vectors.py` | retrieval.json vector | A | MiniLM and Chroma | Six questions |
| Hybrid RAG | V | `research_search.py` | retrieval.json hybrid | A | BM25 and vectors | Small corpus |
| GraphRAG | V | `network.py` | R live_research_graph | A | Neo4j | Test server only |
| Corrective RAG | V | `research_search.py` | R retrieval_and_citations | A | Scoped index | Bounded retry |
| Agentic RAG | V | `research_search.py` | R boundaries_routing_metrics | A | Automatic mode | Fixed routing rules |
| Multimodal RAG | U | `indexing.py` | R caption_vision_and_unsupported_model_values | A | Vision adapter | Mock vision, real captions |
| Citation validation | V | `research_search.py` | R retrieval_and_citations | A | SQL chunks | Exact quote is not entailment |

### Research Intelligence

| Feature | State | Source | Test or record | Manual | Dependencies | Limit |
|---|---|---|---|---|---|---|
| Multi-paper comparison | V | `studies.py` | R numeric_conflict_safeguards_and_comparison_edit | A | Two indexed papers | Missing settings common |
| Research conflict detection | V | `comparison.py` | R numeric_conflict_safeguards_and_comparison_edit | A | Compatible units | Candidates need review |
| Research gap identification | V | `comparison.py` | R comparison_gaps_discovery_and_authorization | A | Cited text | No exhaustive novelty search |
| External paper discovery | U | `discovery.py` | R comparison_gaps_discovery_and_authorization | A | Scholarly providers | Controlled HTTP |

### Experimental Research

| Feature | State | Source | Test or record | Manual | Dependencies | Limit |
|---|---|---|---|---|---|---|
| Dataset intelligence | V | `tabular.py` | L dataset_intelligence | A | pandas and pyarrow | Bounded tabular data |
| Leakage detection | V | `protocol.py` | L partition_issues_and_validation | A | Registered split | Heuristic flags |
| Preprocessing | V | `experiment.py.txt` | L fold_isolation | A | Trusted runner | Supported transformations |
| Experiment planning | V | `planning.py` | L approval | A | Claim and dataset | Finite methods |
| Code generation | V | `planning.py` | L regression_eligibility_and_template_security | A | AST and Ruff | Trusted templates only |
| Secure execution | V | `sandbox.py` | L live and runtime_boundaries | A | Rootless Podman | Local authorized fixtures |
| Experiment tracking | V | `worker.py` | L recovery_and_invalid_artifacts | A | SQL and worker | Single consumer |
| Scientific verification | V | `verification.py` | L verdict_cases_and_ranges and policy.json | A | Structured evidence | Rules tested, labels unreviewed |

### Autonomous AI

| Feature | State | Source | Test or record | Manual | Dependencies | Limit |
|---|---|---|---|---|---|---|
| Supervisor Agent | V | `agents/graph.py` | A research | A | LangGraph | Fixed supervisor |
| Nine specialized agents | V | `agents/services.py` | A full_cycle | A | Private operations | Nine specialist roles |
| LangGraph | V | `agents/graph.py` | A restart_and_budget | A | SQL checkpoints | Single scheduler |
| MCP | V | `agents/bridge.py` | A tools_and_injection | A | MCP SDK | In-process sessions |
| Persistent memory | V | `agents/core.py` | A memory_and_authorization | A | SQL references | Scope and review limits |
| Agent reflection | V | `agents/services.py` | A full_cycle | A | Critic rules | Bounded actions |
| Human approval | V | `agents/approval.py` | A cannot_change_grant | A | Authenticated decision | Fixture reviewer in automated tests |
| Workflow persistence | V | `agents/records.py` | A restart_and_budget | A | SQL | No distributed failover |

### Advanced Experimental Features

| Feature | State | Source | Test or record | Manual | Dependencies | Limit |
|---|---|---|---|---|---|---|
| AI code review | V | `agents/repair.py` | A full_cycle | A | Contract tests and static checks | Deterministic review, no unconstrained model edits |
| Code self-healing | V | `agents/repair.py` | A full_cycle | A | Verified failure and new grant | One repair family |
| Optuna optimization | V | `agents/optimization.py` | A full_cycle and study traces | A | Optuna | Three trials per method |
| Hypothesis generation | V | `agents/hypotheses.py` | A two_sources | A | Evidence links | Proposal only until measured |
| Hypothesis evaluation where supported | V | `agents/hypotheses.py` | A full_cycle | A | Approved paired jobs | One synthetic contrast |

### Final Application

| Feature | State | Source | Test or record | Manual | Dependencies | Limit |
|---|---|---|---|---|---|---|
| Integrated dashboard | V | `portfolio.py` | P portfolio_and_scoping | S | SQL and React | Latest active claim revision |
| Research reports | V | `publication.py` | P portfolio_and_scoping and A full_cycle | S | ReportLab | Generated on demand |
| Export functionality | V | `publication.py` | P check_exports and check_cycle | S | Python ZIP and CSV | No raw dataset included |
| Security controls | U | `security.py` | I workspace_crud_and_idor and contract | A | Private host | Open dependency issues |
| Automated tests | V | `backend/tests/` | validation.txt | A | pytest and Playwright | Live options require separate setup |
| Deployment configuration | U | `docker-compose.yml` | Compose config and image smoke | A | Container engine | Full Compose unverified |
| Academic documentation | V | `docs/academic/` | Links and diagram syntax | S | Markdown and Mermaid | Editorial work, no external peer review |

**41/46 feature rows verified within scope.** The other 5 have incomplete provider, deployment or security evidence. The independent section 45 acceptance checklist uses different units. Do not combine these denominators.
