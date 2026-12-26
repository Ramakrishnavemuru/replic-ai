# Test results and supporting evidence

## Counting and duration

[52 acceptance scenarios](TEST_CASES.md) cover all 25 areas. **50 executed, 50 passed, 0 failed, 1 skipped and 1 blocked.** The executed rate is 50 / (50 + 0), or 100%. Accessibility across physical devices and screen readers remains skipped. Independent security assessment remains blocked. The [initial register](records/cases-initial.json) recorded 47 passes, three skips and two blocks. See [retests and release limits](follow-up/RESULTS.md).

**196 distinct automated tests passed across the recorded runs.** No remaining automated failures, skips or blocks. The 196 / 196 executed rate uses the latest recorded outcome per name. The scenarios overlap those checks. The [consolidated test record](follow-up/automated.json) includes the earlier browser selector failure and successful retests. [Defects and original symptoms](DEFECT_REPORT.md).

### Follow-up invocations

| Suite | Passed | Failed | Skipped | JUnit seconds |
| --- | --- | --- | --- | --- |
| worker | 25 | 0 | 0 | 116.880 |
| cycle | 1 | 0 | 0 | 46.450 |
| ai | 2 | 0 | 0 | 18.262 |
| ui-phase | 3 | 1 | 0 | 37.252 |
| ui-recheck | 4 | 0 | 0 | 33.018 |
| final-ui | 4 | 0 | 0 | 35.968 |
| verify-ui | 4 | 0 | 0 | 33.043 |

The worker, cycle and ai suites resolved all 28 distinct skips. The four subsequent runs covered the same four UI checks. A strict locator initially matched multiple gap cards. The retests used the intended card. The final UI run included histogram semantics, focus restoration, named tables and graph alternatives. The later unit repeat passed all 26 tests. Lint, typecheck and the build succeeded.

### Original invocations

The [original suite ledger](records/automated.json) preserves initial skip reasons and timing.

| Suite | Collected | Passed | Failed | Skipped | JUnit seconds |
| --- | --- | --- | --- | --- | --- |
| backend | 155 | 126 | 0 | 29 | 76.827 |
| livegraph | 4 | 4 | 0 | 0 | 12.875 |
| unit | 26 | 26 | 0 | 0 | 0.372 |
| compat | 9 | 5 | 0 | 4 | 6.818 |
| phase | 8 | 7 | 0 | 1 | 54.096 |

The five reports contain 202 invocations with 168 passes and 34 skipped invocations. Four Neo4j checks skipped in the default run passed in livegraph. Two real-API cases skipped in compat passed in phase. For each class or spec and name, a completed run supersedes its skip. Suite-reported times sum to 150.988 seconds. They exclude setup and include repeated coverage. Vitest reports the test sum in XML, while its full process time is below.

* **backend** used synthetic database and file fixtures. Tests include migrations, API ownership, ingestion, comparisons, RAG, graph fallback, approval lifecycle, verification rules, agent recovery, tool scope, budgets, memory and controlled failure handling. The new [16 focused cases](../../backend/tests/test_clustering_evidence.py) also cover negative and variant protocols. Five SWIG deprecation warnings remained.
* **livegraph** used the temporary Neo4j service. **unit** ran Vitest and React Testing Library with controlled responses. A Node localstorage-file warning remained. The duplicate key warning disappeared after fixing the incomplete fixture.
* **compat** covers API helpers and mocked UI flows. **phase** used Chromium, a disposable FastAPI server, real locally cached embeddings and controlled provider transports. It covered the two real-API cases, live navigation, documents, research, the lab and agent views. The separate manual browser series used the supplied fixtures and local model.
* The **28 initial distinct skips** consisted of 25 optional worker cases, including the extended model matrix and autonomous execution tests, two legacy live-AI browser tests and the opt-in worker browser cycle. The legacy tests reported missing configured live backends in their own harness. The follow-up used new decisions for the optional worker cases and dedicated temporary services for the live browser tests.

| Check | Exit | Elapsed s |
| --- | --- | --- |
| typecheck | 0 | 2.955 |
| lint | 0 | 1.623 |
| unit | 0 | 1.72 |
| build-web | 0 | 5.691 |
| compose | 0 | 0.362 |
| demo | 0 | 5.591 |
| policy | 0 | 1.988 |

The build is a local production bundle. Compose configuration validation does not start a production deployment. The demo check verified a synthetic workspace and restart. The policy output matched the stored Phase 5 JSON byte for byte. Its 13 labels remain unreviewed. Ruff passed across backend and scripts and formatting passed for the touched modules. Builds and static checks are excluded from case counts.

## Application and data

Three readiness probes succeeded. The [SQL snapshot](records/persisted.json) shows schema head 0005_operations, five indexes including the separate controls, 59 checkpoints and 28 memory rows across workspaces. The [main dashboard](screenshots/dashboard-live.png) showed two papers, eight claims, three datasets, 14 completed jobs, zero reproduced claims and one waiting workflow. The two KNN jobs belong to the other workspace. The dashboard count of 25 gap records on the copy includes the first 13 and the later 12. Each analysis has its own ID. No claim review was promoted automatically.

Drag and drop ingestion produced four tables and eight page 2 measurements. The [first run](records/baseline.json) and [retest](records/observed.json) preserve job status, sections, checksum, metadata, content and index counts. Both papers have 43 chunks and 43 vectors each. The two [controlled figure records and OCR text](records/controls.json) are separate. The page 2 viewer decoded an image of 1273 × 1800 pixels on the repeat check.

The [initial graph](records/observed.json) reported 129 nodes and 326 edges. Its default response is a limited view. Subsequent [typed queries](records/graph-checks.json) found both papers and datasets, eight scientific claims, one K-means node, silhouette, two preprocessing nodes, experimental settings, reported results and limitations. Node counts include multiple source mentions. An inferred link is a candidate association. Reported results and worker measurements have separate provenance. Search, zoom, fit, pan, node selection, neighbor expansion, relationship and type filters, and fullscreen were exercised in the [browser](records/research-ui.json).

The [comparison](exports/comparison.pdf) now shows both research objectives and implementations, matching datasets and methods, and four configuration-specific preprocessing differences. [Twelve research gaps](records/gaps-retest.json) contain supporting evidence, scope, limitations and follow-ups. Seven arose from reported limitations, four from coverage checks and one from the method difference. A missing field prompts a literature check. No global novelty is established.

[Iris](records/quality-Iris.json) and [Wine](records/quality-Wine.json) show 4 and 21 feature-level IQR outlier flags respectively. These are counts across features and can overlap by row. No values were removed. The [50-row control](records/quality-issues.json) exposed missingness, duplication, class imbalance and a target-copy indicator. A separate data version retained the original hash and added one row only to the control. [Versions](records/panel-check.json) · [Preview](screenshots/version-preview.png) · [Wine profile](screenshots/wine-profile.png).

## Research Assistant

| # | Question | Mode → route | Attempts | UI ms | Evidence | Citations | Assessment |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Which datasets are used in both papers? | vector → vector | 1 | 2219 | sufficient | 2 | Both Iris and Wine appear in each abstract. |
| 2 | Which clustering algorithm is used? | keyword → keyword | 1 | 70 | sufficient | 2 | Both use K-means. |
| 3 | What random seed is specified? | hybrid → hybrid | 1 | 72 | partial | 4 | random_state = 42. |
| 4 | What are the differences in preprocessing between the papers? | hybrid → hybrid | 1 | 91 | partial | 2 | A leaves features raw. B applies StandardScaler. |
| 5 | What silhouette score does Paper A report for Iris with two clusters? | keyword → keyword | 1 | 65 | partial | 1 | A, Iris, k = 2 gives 0.681046. |
| 6 | What silhouette score does Paper B report for Wine with three clusters? | hybrid → hybrid | 1 | 99 | partial | 1 | B, Wine, k = 3 gives 0.284859. |
| 7 | Which hyperparameters are shared between both papers? | automatic → graph | 3 | 228 | partial | 4 | Matching initialization, seed, restarts, iteration limit, tolerance and Lloyd updates. |
| 8 | What limitations are reported? | graph → graph | 1 | 136 | partial | 2 | One seed, two k values, internal scores and unit sensitivity. |
| 9 | Why are raw-space and standardized-space silhouette scores not directly interchangeable? | corrective → hybrid | 3 | 133 | sufficient | 2 | Scaling changes relative distances. The passages explicitly caution against interchangeability. |
| 10 | What additional experiments could be performed? | automatic → vector | 1 | 89 | partial | 2 | Repeated seeds, other clustering methods and external evaluation. |
| 11 | Which optimizer is used for backpropagation? | corrective → hybrid | 3 | 100 | insufficient | 0 | Abstained. No backpropagation optimizer cited. |
| 12 | What classification accuracy is reported? | hybrid → hybrid | 1 | 124 | insufficient | 0 | Abstained. No classification accuracy cited. |

[Previous answers](records/ragBefore.json) · [Final browser answers, traces and cited text](records/ragAfter.json) · [Literal citation checks](records/citation-check.json) · [Focused API retest](records/assistant-checks.json)

All 12 UI requests returned HTTP 200. Every line in the ten evidence-bearing responses was located in a returned source excerpt. Questions 5 and 6 each linked one page 2 source. Three responses were labeled sufficient, seven partial and two insufficient. The partial labels matter. Matching a passage alone cannot establish completeness. The two negative questions received the generic insufficient-evidence message. This was an evidence review of these questions, with no independent human quality grade.

The keyword mode uses BM25. Automatic routing chose graph on Q7 and vector on Q10. Corrective retrieval retried Q9 and Q11. Agentic retrieval was observed in the workflow logs. Multimodal coverage used table cells, figure text and captions, including a control query returning Figure 1. The implementation exposes six modes. No separate image-embedding or vision reasoning score was measured. The baseline used real Ollama responses. The ten later supported answers were extractive. An earlier trace label for empty answers was corrected to no_evidence and confirmed through the API.

## Orchestration, MCP and memory

During the first pass the exact requested objective was submitted to the [broad workflow](records/workflow-complete.json). It progressed through discovery, retrieval, comparison, dataset review, methodology and coding. It reached submission after 17 tool calls and left a new approval pending. The earlier eight runs did not authorize another operation. A [research-only flow](records/workflow-first.json) finished. [Pause](records/control-pause.json), [resume](records/control-resume.json) and [cancel](records/control-cancel.json) were recorded on a different flow.

| Specialist | Completed events | Distinct completed / available | Completed tools |
| --- | --- | --- | --- |
| coding | 7 | 4 / 4 | generate_experiment_code, validate_experiment_code, request_experiment_approval, analyze_failure |
| comparison | 14 | 2 / 2 | compare_research_papers, identify_research_gaps |
| critic | 3 | 3 / 4 | compare_published_and_observed_metrics, verify_scientific_claim, generate_discrepancy_report |
| data | 12 | 6 / 6 | search_datasets, get_dataset_metadata, analyze_dataset_quality, detect_data_leakage, recommend_preprocessing, validate_dataset_compatibility |
| execution | 27 | 4 / 5 | submit_approved_experiment, get_experiment_status, get_execution_logs, get_experiment_results |
| hypothesis | 9 | 3 / 3 | retrieve_hypothesis_evidence, generate_hypothesis_candidates, design_hypothesis_experiment |
| methodology | 4 | 2 / 2 | generate_experiment_plan, validate_experiment_plan |
| optimization | 10 | 5 / 5 | create_optimization_plan, validate_search_space, request_optimization_approval, run_approved_optimization_study, get_optimization_results |
| research | 32 | 4 / 4 | search_research_papers, get_paper_claims, retrieve_research_evidence, search_knowledge_graph |

[Tool inventory](records/agents.json) · [Deduplicated event counts](records/mcp-summary.json) · [Wine study](records/after-study-next.json) · [KNN recovery](records/after-repair-next.json)

The table above covers the first pass. The supervisor coordinates the nine specialists. Across those initial flows, the logs contain 118 tool_requested events, 118 tool_completed events and one tool_failed event, the Iris split refusal. Event types are counted independently. 33 of 35 advertised tools have completion events. The two without completions were cancel_authorized_experiment and evaluate_registered_hypothesis. Pausing a workflow did not exercise cancellation inside the worker. Approval requests did not cast votes.

The [subsequent agent events](follow-up/agent-events.json) include 74 completed calls and a successful evaluate_registered_hypothesis. Across both phases **34 of 35** private tools completed at least once. The remaining cancel_authorized_experiment tool is distinct from the [study cancellation API](follow-up/interrupt/cancel-response.json). The [fresh objective](follow-up/objective/outcome.json) reached review after its only authorized baseline. The split guard stopped optimization.

The [memory records](records/memoryAfter.json) include artifact provenance, type, stage and review state. Pending live entries did not enter the related flow as trusted context. The synthetic test_memory_and_authorization exercises explicit acceptance, matching source versions, subsequent recall, expiration and deletion. On the isolated copy, removing one entry decreased the workspace count from 21 to 20 and the subsequent read returned 404. [Deletion check](records/follow-memory.json).

The [KNN review](records/after-repair-next.json) diagnosed invalid_parameter. It records the proposed source diff, frozen snapshot IDs, AST and Ruff checks, and two passing JSON contract tests. The controlled retry completed at the one-repair ceiling. The [original failure](records/after-repair.json) remains visible. Non-recoverable stop handling was checked by existing controlled diagnostics and sandbox-unavailable tests. See [scientific results](SCIENTIFIC_VERIFICATION_RESULTS.md) for trial order, the tied control, the exploratory final score and the external paired ranking analysis.

## Exports and UI

The [export ledger](records/export-validation.json) contains 27 report targets in JSON, CSV, Markdown and PDF. All 108 requests returned 200. The targets include two paper analyses, a comparison, a matrix, gaps, three datasets, eight reproductions, eight verification reports, one optimization, one hypothesis and one autonomous report. All JSON and CSV files parsed. All 64 reproduction and verification files contain the run ID, metric and reference and observed values at display precision. Full-precision verification JSON was checked against the measured values. Each comparison and matrix format includes all eight reported scores. Each paper format includes its four scores. Source IDs and page excerpts were sampled against the claims. The original [checks](records/export-checks.json) precede the [16 refreshed exports](records/export-refresh.json).

All 325 PDF pages contained extractable text. No extracted word box exceeded the page rectangle. First pages for all eight report types were visually sampled. This does not certify every rendered cell, citation, line break or reading order. A [sample package](records/package.json) passed ZIP integrity and excluded the source table. The source of record for the original discrepancy labels remains the immutable verification snapshot.

[Route test source](../../frontend/acceptance/navigation.spec.ts) · [Browser response log summary](records/network-summary.json) · [Screenshot gallery](screenshots/README.md). All 32 sidebar destinations passed at laptop and mobile widths. The suite checked headings, active routes, mobile document width, dark theme and reload. Sampled populated screens also fit their viewports. Narrow layouts have horizontal scrolling inside the navigation and tab strips. Device-specific accessibility and full screen-reader coverage remain open.

See the [follow-up accessibility checks](follow-up/RESULTS.md) for the 129 final scans and six keyboard and accessibility-tree checks, including the [forced-colors capture](follow-up/forced-colors.png).
