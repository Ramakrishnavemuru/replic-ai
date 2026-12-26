# Follow-up testing · 23 December 2026

**All 28 previously skipped automated tests passed.** Three previously open scenarios now have results. The [case register](../TEST_CASES.md) has 50 passes, no failures, one skip and one block. Accessibility testing on physical devices with spoken screen-reader output remains incomplete. Independent security assessment remains blocked. The [original records](../records/cases-initial.json) retain the earlier dispositions.

[Final report](../FINAL_APPLICATION_TEST_REPORT.md) · [Automated outcomes](automated.json) · [Job ledger](execution-ledger.json) · [Measurements and logs for all 65 jobs](JOBS.md) · [Runtime](environment.json)

## Previously skipped automated tests

| Run | Passed | Seconds | Coverage |
| --- | ---: | ---: | --- |
| Worker tests | 25 | 116.880 | 20 model cases, fold isolation, legacy worker, two agent tests and runtime controls |
| Browser workflow | 1 | 46.450 | KNN failure, repair review, study, final evaluation and rejection of a paired evaluation |
| Local AI browser | 2 | 18.262 | Ollama source-linked extraction, GraphRAG response, citation and graph inspection with Neo4j |

The initial [automated report](../records/automated.json) has 168 passes and 28 distinct skips. The [consolidated report](automated.json) matches each test class or spec and test name to its last recorded outcome. It retains the follow-up worker, live-service and browser test attempts, including a failing browser locator. The last four relevant acceptance checks passed in 33.043 seconds. Vitest passed 26 cases on the last repeat. Frontend lint, typechecking, production build and Python lint passed. Repeats, accessibility probes and the number of worker jobs do not increase the 196-test denominator.

The two live browser cases used temporary local services and test accounts. The [browser tests](../../../frontend/tests/workspace.spec.ts) now expand the semantic sections before inspection and write new captures to the invocation’s output directory. [Graph capture](live-knowledge-graph.png) · [Research answer](live-research-answer.png). The agent fixtures used controlled inputs and actual isolated workers.

## Decisions and worker outcomes

Each row had a separate human decision. Groups A and B share a [review document](REVIEW.md) with distinct scopes. Fixture users exercised application approvals within those scopes. Job approval IDs are individual application records. They do not represent 65 separate conversations.

| Scope | Completed | Planned KNN failure | Cancelled | Decision evidence |
| --- | ---: | ---: | ---: | --- |
| A · model matrix, fold isolation and legacy | 22 | 0 | 0 | [Definitions and limits](review.json) |
| B · backend and browser workflows | 20 | 2 | 0 | [Fixture scope](REVIEW.md) |
| 15c · raw Iris baseline | 1 | 0 | 0 | [Review](objective/README.md) · [Decision](objective/decision.json) |
| 19d · first Wine pair | 2 | 0 | 0 | [Review](cancellation/README.md) · [Decision](cancellation/decision.json) |
| 20b · paired rankings | 16 | 0 | 0 | [Batch](ranking/batch.json) · [Submitted IDs](ranking/submitted.json) |
| 19d · separately approved Wine pair | 1 | 0 | 1 | [Review](interrupt/README.md) · [Decision](interrupt/decision.json) |
| **Follow-up** | **62** | **2** | **1** | **65 distinct job and approval IDs** |

The 16 earlier jobs bring the combined count to **81 jobs, 77 completed, 3 deliberate failures and 1 cancellation**. All reviewed scopes are consumed. There was no automatic resubmission. The three non-training runtime checks are separate from the job counts. One inspected isolation settings and two fixed sleep probes exercised timeout and cancellation.

The disposable rootless Podman worker used one CPU, no network, 64 processes and UID 65534. The 64 laboratory manifests record a 768 MiB limit, a 90-second ceiling and 8 MiB output. The [legacy fixture](artifacts/legacy/metrics.json) used its own 512 MiB and 70-second configuration. It retains a source file, log, metrics and verification in place of a laboratory manifest. Its Iris classifier scored 0.9666667 accuracy on 30 held-out rows. The 669 follow-up artifact hashes include the two deliberate failures and interrupted job. Temporary services were stopped and the dedicated VM removed.

## 15c · authorization boundary and leakage check

The [original pending flow](../records/workflow-complete.json) pointed to an image that had been removed. A fresh copy used the same objective and selected claim with a newly reviewed baseline. The full unscaled Iris matrix retained the duplicate and excluded labels. Its [silhouette](objective/runs/0/metrics.json) was 0.6810461692117464 for k = 2, seed 42. Scientific verification remained inconclusive.

The workflow reached optimization, where the split guard returned critical leakage and [needs_review](objective/outcome.json). The repeated feature row presents an overlap risk when split across partitions. There was no optimization job. This passes the authorization test through the next decision point. The broad objective did not run to completion. A revised split would require a new protocol and approval.

## 19d · active cancellation

The first client sent an empty JSON object to the study cancellation endpoint. The API interpreted it as an incomplete decision and [returned 422](cancellation/outcome.json) for the missing digest. Both training-only standardized Wine jobs finished, with [control](cancellation/runs/0/metrics.json) 0.24401634598915029 and [candidate](cancellation/runs/1/metrics.json) 0.22011437293207375. The study was [closed](cancellation/closed.json) after collection. A [request without a body](cancellation/control-client.json) returned 200 on a separate copy without an active job. That check alone could not establish interruption.

After a new decision, the second pair produced the same [control](interrupt/runs/0/metrics.json). During the k = 3 trial the client sent no body. The [response](interrupt/cancel-response.json) took 9.22 ms and returned 200. The [trial and study](interrupt/outcome.json) both recorded cancellation. The [log](interrupt/runs/1/execution.log) and [manifest](interrupt/runs/1/execution_manifest.json) remain available. There is no trial value or metrics file. Neither pair proceeded to a final evaluation.

## 20b · exploratory two-paper ranking

The [predeclared rule](ranking/README.md) compares k = 2 with k = 3 within each feature space, using the sign of the silhouette difference. Opposite nonzero signs indicate a reversal. Ties stay in the denominator. Each seed used both full unlabeled matrices, raw and standardized inputs, and the approved fixed settings. Values below are rounded to nine places.

| Dataset | Seed | Raw k = 2 | Raw k = 3 | Scaled k = 2 | Scaled k = 3 | Reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Iris | 43 | 0.681046169 | 0.552819012 | 0.581750049 | 0.459948239 | No |
| Iris | 44 | 0.681046169 | 0.552819012 | 0.581750049 | 0.459948239 | No |
| Wine | 43 | 0.656853650 | 0.571138194 | 0.259316956 | 0.284858919 | Yes |
| Wine | 44 | 0.656853650 | 0.571138194 | 0.268313410 | 0.284858919 | Yes |

Wine reversed on **2 of 2** paired seeds. Iris reversed on **0 of 2**. No ties or missing measurements occurred. Wine meets the prespecified majority criterion. Two seeds on the same datasets used to propose the question cannot establish generalization, a causal effect or the superiority of a representation. This [external calculation](ranking/analysis.json) leaves the [original application proposal](../records/both-hypothesis.json) unchanged. The built-in two-arm adapter cannot express this four-configuration comparison. All eight original scientific verdicts remain inconclusive.

## Agents and MCP

The [agent report](agent-cycle.json) and [event log](agent-events.json) show the KNN failure, separately gated revision, validation, final and paired evaluation. Both seed pairs returned 1.0 for control and treatment. Mean gain was zero. The application recorded `not_supported_by_available_evidence`. The browser fixture rejected its own paired evaluation. [Repair](cycle-repair.png) · [Study](cycle-optimization.png) · [Hypothesis](cycle-hypothesis.png) · [Report PDF](agent-cycle.pdf).

The [original tool counts](../records/mcp-summary.json) covered 33 of 35 private tools. The later fixture completed `evaluate_registered_hypothesis`, bringing the union to **34 of 35**. The remaining operation is `cancel_authorized_experiment`. The live interruption used the authenticated study endpoint, which exercises a different path.

## 22c · accessibility evidence and limits

The [initial scan](access-before.json) recorded four failures for scroll regions without keyboard focus and one prohibited accessible name on the network canvas. The [next scan](access-after.json) found no violations but left histogram semantics for review. Named regions, an explicit graphic role on the network, a labeled histogram group and accessible bin names were checked in the [final scan](access-final.json).

The 129 axe-core 4.10.3 scans cover 32 destinations in two themes at 1280 × 800 and 390 × 844, plus sign-in once. None recorded a violation, uncaught page error or document overflow. The scan selected the wcag2a, wcag2aa, wcag21a, wcag21aa and wcag22aa rule tags. Color contrast remained indeterminate in 125 scans. This requires manual review.

The [first interaction pass](keyboard-before.json) exposed lost palette focus. All six [repeated checks](keyboard.json) passed after the fix, covering the skip link, command palette with focus restoration, horizontal scrolling by keyboard, graph alternatives, mobile menu Escape and a [320 px forced-colors view](forced-colors.png). Browser accessibility-tree checks and emulation leave spoken screen-reader output and physical devices untested. The full scenario stays skipped.

## 23b · release boundary

The [functional safeguards record](../SECURITY_RESULTS.md) documents application checks and their limits. Independent security assessment, dependency review, target infrastructure verification and release approval remain open. These results support a supervised private demonstration only.

Run `.venv311/bin/python scripts/check_final_testing.py` from the repository root for an offline evidence check. It reads saved records and never starts a worker.
