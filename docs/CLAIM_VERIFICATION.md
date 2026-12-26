# How scientific verification works

Open a completed run and choose Verify claim. Only a validated, zero-exit run can be evaluated. A review decision alone cannot verify a claim. The server checks current source revisions and integrity of the frozen configuration, code and measurement artifact. A saved report is a point-in-time result. Verify a later run to include later measurements. Edited source claims do not inherit the old status.

## Numerical comparison

The comparison service reuses the Phase 2 normalization and comparability logic. Published units remain visible. Supported classification rates use [0, 1] internally and convert to percentage points for differences. A tolerance of 0.02 is two points. Other supported metrics use native units. Unknown or incompatible units, missing measurements and undefined scores cannot establish agreement. For each metric record the signed observed minus reported value, absolute gap, relative signed gap divided by the absolute published value when nonzero, direction and the prespecified tolerance. Agreement is inclusive and symmetric. Better performance alone cannot establish reproduction.

A snapshot needs an absolute tolerance for every evaluated metric. Queued, active and completed configurations lock matching claim and metric tolerances across versions. A new seed needs a new approval. Aggregation includes comparable completed runs up to the selected run with matching data, methods, environment policy, evidence, tolerance and declared deviations. The engine reports number of runs, distinct seeds, mean, sample standard deviation, minimum and maximum. Shared examples and overlapping folds do not justify a population confidence interval. No confidence percentage is assigned.

## Evidence and decisions

The Phase 2 comparison engine checks datasets, task, split, protocol, preprocessing, metric definition and hyperparameters. Phase 3 adds version, feature list, sample count, target, architecture when applicable, model, seed, software, hardware and the actual run. Comparisons use literal normalized settings and reported values from indexed passages. Free-form descriptions can remain unmatched. Dataset names and versions can be user supplied. They cannot prove source-file provenance.

- Incompatible tasks, protocols, targets, metric definitions, splits or versions prevent a direct conclusion. Different datasets, algorithms, architectures, sample sizes, features or derived tables limit the grade to approximate replication. Missing essential methods or source evidence yield insufficient information.
- Fully checked conditions yield a close match. Documented deviations, unresolved warnings or other missing secondary details qualify the comparison. Acceptance of the source and a cited reported metric are required for a positive or negative conclusion.
- **Reproduced** requires close conditions, a compatible numeric result and every observed value within the locked tolerance. **Partially reproduced** covers agreement with documented deviations or mixed metric outcomes with at least one agreement.
- **Contradicted** requires close conditions, at least three distinct documented seeds, all measured values strictly outside the same side of the interval and range at most twice the tolerance. The source has to support those seeds. A lone miss cannot cause this status. This conservative operational rule does not replace scientific review.
- **Inconclusive** covers insufficient comparability, missing evidence, absent or incompatible measurements, excessive spread and all unresolved disagreements. **Not verified** is the initial state and applies when no verification record exists. Invalid or failed executions are ineligible.
- The report separates observed measurements from citations, missing fields, documented mismatches and hypothetical causes. The paper page is the source of the original claim. The experiment manifest and predictions support the independent result. The deterministic engine writes the explanations and status. No model can overwrite measurements or choose the conclusion.

Optional model assistance ranks existing discrepancies and selects source excerpts. Unknown indices are rejected. This separate view sends the provider issue labels, metric differences and cited passages only on request. It cannot modify the saved report.

Exports are available in JSON, CSV, Markdown and PDF. Check method equivalence manually, especially ambiguous metric averages, preprocessing fit boundaries, repeated entities, alternative releases, hardware and software. The system cannot infer misconduct or general scientific validity.
