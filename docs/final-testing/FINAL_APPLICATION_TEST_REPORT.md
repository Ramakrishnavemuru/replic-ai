# ReplicAI Lab · Final application test report

**Decision — suitable for a supervised private demonstration. Public release remains on hold.** Testing on 22–23 December 2026 covered the actual browser, API, persistence, indexing services, workflow orchestration and isolated workers. All eight original synthetic measurements matched the predefined numerical criterion. All eight scientific verification records remain inconclusive.

[Plan and environment](TEST_PLAN.md) · [Case register](TEST_CASES.md) · [Detailed test results](TEST_RESULTS.md) · [Defect log](DEFECT_REPORT.md) · [Scientific verification](SCIENTIFIC_VERIFICATION_RESULTS.md) · [Functional safeguards](SECURITY_RESULTS.md) · [Performance](PERFORMANCE_RESULTS.md) · [Screenshots](screenshots/README.md)

## Coverage and outcome

| Register | Total | Executed | Passed | Failed | Skipped | Blocked | Executed pass rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Application scenarios across 25 areas | 52 | 50 | 50 | 0 | 1 | 1 | 100% |
| Distinct automated tests | 196 | 196 | 196 | 0 | 0 | 0 | 100% |

The executed pass rate is passes divided by passes plus failures. Scenario coverage reached **50/52 (96.15%)**. The remaining skip is full assistive-technology and physical-device coverage (22c). The independent security assessment (23b) remains blocked. The registers overlap. These figures consolidate the last recorded outcome of each test across separate runs after corrections.

The [first pass](records/automated.json) recorded 168 automated passes and 28 distinct skips. **All 28 subsequently passed** using 25 backend checks, one browser workflow and two local AI browser cases. Four targeted acceptance checks also passed on the final repeat. [Follow-up attempts and consolidated outcomes](follow-up/automated.json) · [Follow-up findings](follow-up/RESULTS.md) · [Detailed job evidence](follow-up/JOBS.md)

Ruff, frontend typechecking, lint, Vitest and production bundle checks passed. The initial validations also covered Compose configuration, demo restart and the unreviewed policy comparison. The 13 policy labels have no independent human grade.

## What the end user can do

* **Manage a research workspace.** Two synthetic accounts exercised account creation, sign-in, invalid credentials, sign-out, profile, project editing, search, selection and isolation. Dashboard cards agreed with the main project totals. Separate controls and their KNN runs did not inflate the project count.
* **Read and compare papers.** Both PDFs were uploaded together through the frontend. Four scientific tables, eight result claims with page 2 evidence and 86 indexed vectors were recovered. An independent scan and figure tested OCR and caption retrieval. The new comparison aligns four dataset and k pairs and identifies differing preprocessing. The latest gap analysis has 12 scoped candidates. It makes no global novelty claim.
* **Inspect data and run approved plans.** Feature-only Iris and Wine matrices matched their source. The Iris duplicate was retained for the unsplit test. The controlled quality file demonstrated imbalance, duplicate rows, missing data and a copied target. A second control version preserved the first. Logs and artifacts survive restart.
* **Navigate the interface.** Chromium visited all 32 sidebar destinations at laptop and mobile widths. Larger populated screens covered the knowledge graph, search palette, PDF reader and resizing, dataset charts and preview, comparison, experiment history, approval queue, code diff, optimization, hypotheses, evaluation and reports. Captures include [dashboard](screenshots/dashboard-live.png), [reader](screenshots/reader-retest.png), [graph](screenshots/graph.png), [approval](screenshots/approval.png), [repair](screenshots/repair.png) and [mobile evaluation](screenshots/phone-evaluation.png).
* **Export evidence.** 27 report targets across the eight requested families and the matrix and gaps views produced 108 successful JSON, CSV, Markdown and PDF exports. All 325 PDF pages contained text and passed word-boundary checks. Each report family received a visual sample. The [validation ledger](records/export-validation.json) records checksums. Manual review did not cover every printed cell or citation.

## Numerical acceptance and scientific interpretation

| Dataset | k | A reference | A observed | B reference | B observed |
| --- | --- | --- | --- | --- | --- |
| Iris | 2 | 0.681046 | 0.681046169 | 0.581750 | 0.581750049 |
| Iris | 3 | 0.552819 | 0.552819012 | 0.459948 | 0.459948239 |
| Wine | 2 | 0.656854 | 0.656853650 | 0.259317 | 0.259316956 |
| Wine | 3 | 0.571138 | 0.571138194 | 0.284859 | 0.284858919 |

A used unscaled features. B used StandardScaler. Both fitted and scored all rows in their respective feature spaces with no target labels. Observations above are rounded to nine decimals. The [full precision record](records/results.json) has each run ID and absolute difference. The largest difference was **0.0000003495705683** against the fixed **0.02** tolerance.

Iris favored k = 2 in both representations. Wine favored k = 2 with raw features and k = 3 after standardization. Silhouette depends on the geometry of the input, so this does not prove one representation is better. The two PDFs are synthetic test fixtures. The runner used different Python, NumPy and scikit-learn versions. Documented source details remain insufficient for a stronger scientific verdict. The retrospective comparison corrected misleading mismatch explanations while preserving the original saved records.

## Assistant, agents and execution

**Retrieval.** All twelve UI questions returned successfully. Ten answers were traceable to literal excerpts, including the two requested numerical results with one page 2 citation each. Seven answers were labeled partial, three sufficient and two insufficient. The assistant abstained on backpropagation and classification accuracy. Keyword, vector, hybrid, graph, automatic and corrective modes ran. Workflow retrieval and figure/table evidence were checked separately. This is a small fixture review. [Questions, routing, sources and limitations](TEST_RESULTS.md).

**Orchestration.** The supervisor and all nine specialists appeared across the workflows. [Initial tool counts](records/mcp-summary.json) and [later events](follow-up/agent-events.json) show successful completions for **34 of 35** private MCP tools. The authenticated study cancellation endpoint is separate from the unexercised agent tool `cancel_authorized_experiment`. Pause, resume, persistence and recovery were checked. Pending memory had no automatic authority. Controlled tests covered accepted and expired recall.

**Broad objective.** The original pending workflow was preserved after its worker image was removed. An approved copy ran one raw Iris baseline at k = 2, with silhouette 0.6810461692117464. The [split guard stopped optimization](follow-up/objective/outcome.json) for critical leakage. The full matrix retains a duplicate that risks overlap between partitions. Case 15c passes for respecting the decision boundary. The broad workflow remains incomplete.

**Approved execution.** The [first 16 jobs](records/run-audit.json) and [65 follow-up jobs](follow-up/execution-ledger.json) yielded **77 completions, three planned KNN failures and one intentional cancellation**. The checker reconciled 143 original and 669 additional artifact hashes. The later checks included 20 model cases, fold isolation, legacy Iris classification, two backend workflows, a browser workflow and the individually reviewed experiments. The runtime inspection and two fixed sleep probes used no models. No approval remains available for further runs. The temporary services and dedicated VMs were removed or stopped after collection.

**Repair.** The KNN control failed because 20 neighbors exceeded 16 retained training rows. A separate gate covered the reduction to 5. The validated retry succeeded with 1.0 accuracy and balanced accuracy on these synthetic controls. The [failure and recovery history](records/after-repair-next.json) retains both operations. Non-recoverable stop behavior was tested through controlled automated cases.

**Optimization.** The Wine study retained training-only standardization, a control and four fixed Optuna trials. The best validation silhouette tied the control at 0.24401634598915029. The [exploratory final](records/after-study-next.json) scored 0.2693448175890718 on 36 rows after fitting 142. The rows were previously used in the full benchmark, so independent improvement was not established.

**Live cancellation.** The first test client sent an empty JSON object and received [HTTP 422](follow-up/cancellation/outcome.json). Both Wine jobs finished. A separately authorized pair tested a request without a body during the k = 3 trial. The [API returned 200](follow-up/interrupt/cancel-response.json). The control remained available at 0.24401634598915029, the trial was [cancelled with no score](follow-up/interrupt/outcome.json) and there was no final evaluation.

**Hypotheses.** The [two-paper proposal](records/both-hypothesis.json) asks whether standardization changes the preferred k. A separate [analysis of 16 approved measurements](follow-up/ranking/analysis.json) found a reversal on Wine at both seeds 43 and 44, and none on Iris. The exploratory criterion was met. The datasets helped define the hypothesis and provide no independent confirmation. The application proposal remains unevaluated by its two-arm adapter. That adapter did complete a separate [synthetic KNN evaluation](follow-up/agent-cycle.json). Both pairs tied, yielding zero mean gain and no support for improvement.

## Defects and performance

The initial ten corrections covered document identity, numerical extraction, methodology matching, assistant relevance and abstention, gaps, verification wording, clustering hypotheses, a reader fixture and misleading publication language. Further UI corrections made table regions keyboard accessible, labeled the network and histogram, and restored command-palette focus. The [defect log](DEFECT_REPORT.md) also preserves the cancellation client error and the failed browser selector. No critical application defect was confirmed in the exercised paths. Older reports retain earlier discrepancy labels. Repeated analyses may count similar gaps more than once.

[All 129 final automated accessibility scans](follow-up/access-final.json) recorded zero violations, page errors or document overflow. They covered the 32 destinations in both themes at desktop and mobile widths, plus sign-in. The tool left contrast unresolved in 125 scans. [Six interaction checks](follow-up/keyboard.json) passed. Physical devices, actual spoken output and manual contrast validation remain open.

Ingestion fell from 11,730 to 699 ms for A and 9,336 to 567 ms for B. Median assistant time changed from 3,417 to 99.5 ms after shifting supported questions to quoted evidence. Model warmup, cache state and the changed answer path prevent a general performance claim. The slowest observed embedding stage still took about 4.5 seconds. The graph canvas appeared in 842 ms. [Stage measurements](PERFORMANCE_RESULTS.md).

## Remaining release gates

1. **Security and deployment.** Functional ownership, validation and approval checks passed. There is no confirmed vulnerability finding from this QA work. Active vulnerability testing was not performed. Existing dependency advisories still require resolution or formal disposition and a passing release audit. Validate the intended private infrastructure, isolation and recovery, then obtain owner approval under the [release checklist](../RELEASE_CHECKLIST.md).
2. **Interface and workflow coverage.** Complete independent assistive-technology and contrast review. The remaining MCP cancellation path and broad objective beyond the leakage guard lack end-to-end evidence. Preserve the duplicate in the approved full-data protocol. A different study split requires a separate decision. Any further experiment requires explicit new approval.
3. **Scientific and product review.** Obtain independent human labels before claiming verification accuracy. Review historical explanations and check the narrow literal parser against more layouts, ambiguous methods and languages. Collect repeated performance samples with realistic collections. Keep synthetic measurements separate from any public research claim.

## Recheck without execution

From the repository root, run `.venv311/bin/python scripts/check_final_testing.py`. The [read-only checker](../../scripts/check_final_testing.py) reads the reviewed plans, recorded manifests, logs, artifact hashes, measurements, export digests and case links. It imports no worker or generated code. The [initial review](benchmark-artifacts/review/README.md), [decision ledger](SCIENTIFIC_VERIFICATION_RESULTS.md) and [follow-up evidence](follow-up/RESULTS.md) document the review scopes and the comparison of ranks.
