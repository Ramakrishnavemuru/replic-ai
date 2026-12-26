# Scientific verification and fixture acceptance

**8 of 8 synthetic measurements matched the predefined threshold.** The maximum absolute difference was 0.0000003495705683 for raw Wine with two clusters. All eight stored scientific verdicts are **inconclusive**. Neither document is a published or peer-reviewed study.

## Independent measurements

A is ReplicAI_Paper_A_Raw_KMeans.pdf. B is ReplicAI_Paper_B_Standardized_KMeans.pdf. The case suffix gives k. Each reference below comes from the supplied acceptance table and a page 2 claim. Each observed value comes from the corresponding worker metrics file. Every row satisfies |observed − reference| ≤ 0.02. The calculations retain the source precision and use absolute, dimensionless differences. The scripts never substituted reference values for measurements.

| Case | Reference | Observed | Absolute error | Worker s | Saved verdict | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| [A-Iris-2](benchmark-artifacts/runs/A-Iris-2/metrics.json) | 0.681046 | 0.6810461692117464 | 1.692117464e-07 | 1.880 | [Inconclusive](exports/verify-A-Iris-2.pdf) | [Log](benchmark-artifacts/runs/A-Iris-2/execution.log) |
| [A-Iris-3](benchmark-artifacts/runs/A-Iris-3/metrics.json) | 0.552819 | 0.5528190123564097 | 1.23564097e-08 | 4.939 | [Inconclusive](exports/verify-A-Iris-3.pdf) | [Log](benchmark-artifacts/runs/A-Iris-3/execution.log) |
| [A-Wine-2](benchmark-artifacts/runs/A-Wine-2/metrics.json) | 0.656854 | 0.6568536504294317 | 3.495705683e-07 | 1.432 | [Inconclusive](exports/verify-A-Wine-2.pdf) | [Log](benchmark-artifacts/runs/A-Wine-2/execution.log) |
| [A-Wine-3](benchmark-artifacts/runs/A-Wine-3/metrics.json) | 0.571138 | 0.571138193786884 | 1.93786884e-07 | 1.454 | [Inconclusive](exports/verify-A-Wine-3.pdf) | [Log](benchmark-artifacts/runs/A-Wine-3/execution.log) |
| [B-Iris-2](benchmark-artifacts/runs/B-Iris-2/metrics.json) | 0.581750 | 0.5817500491982808 | 4.91982808e-08 | 1.434 | [Inconclusive](exports/verify-B-Iris-2.pdf) | [Log](benchmark-artifacts/runs/B-Iris-2/execution.log) |
| [B-Iris-3](benchmark-artifacts/runs/B-Iris-3/metrics.json) | 0.459948 | 0.45994823920518646 | 2.392051865e-07 | 1.444 | [Inconclusive](exports/verify-B-Iris-3.pdf) | [Log](benchmark-artifacts/runs/B-Iris-3/execution.log) |
| [B-Wine-2](benchmark-artifacts/runs/B-Wine-2/metrics.json) | 0.259317 | 0.25931695553182543 | 4.446817457e-08 | 1.441 | [Inconclusive](exports/verify-B-Wine-2.pdf) | [Log](benchmark-artifacts/runs/B-Wine-2/execution.log) |
| [B-Wine-3](benchmark-artifacts/runs/B-Wine-3/metrics.json) | 0.284859 | 0.2848589191898987 | 8.08101013e-08 | 1.433 | [Inconclusive](exports/verify-B-Wine-3.pdf) | [Log](benchmark-artifacts/runs/B-Wine-3/execution.log) |

[All run and verification UUIDs](records/results.json) · [Extracted claims and page references](records/claims.json) · [Frozen code and data hashes](benchmark-artifacts/review/README.md) · [Manifest reconciliation](records/run-audit.json)

## Method and evidence

* The [bundled feature matrices](records/datasets-source.json) used all 150 × 4 Iris values and 178 × 13 Wine values in the original order, with no target column. Both have zero missing cells. [Iris](records/quality-Iris.json) has one repeated feature row. Retaining that row is consistent with the stated full-data procedure. No critical problem remained for the unsplit reproduction. [Wine](records/quality-Wine.json) has no duplicates. No outlier removal or deduplication occurred.
* Both used scikit-learn KMeans, k-means++ initialization, n_init 10, seed 42, max_iter 300, tol 0.0001 and Lloyd updates. Each source used k = 2 and 3. The split strategy was full. The configuration schema also stores inactive split defaults. The fitting records show the full count. No label was used to cluster or score.
* A used the original numeric features. B used StandardScaler with mean centering and standard deviation scaling. Each silhouette used Euclidean distances in the same representation used for fitting, with predicted cluster labels. The generic numeric pipeline has a median missing-value step. With zero missing cells it replaced no observations. The worker reads a frozen uploaded table derived from the bundled loader, while the papers describe calling the loader directly.
* The PDFs cite Python 3.12.16, NumPy 2.3.5 and scikit-learn 1.8.0. The approved [worker manifest](benchmark-artifacts/runs/A-Iris-2/execution_manifest.json) records Python 3.11.18, NumPy 2.2.6 and scikit-learn 1.5.2 on aarch64. The PDF sources do not establish a byte-identical dataset version or complete runtime. Approval authorized execution only.

### Why the scientific status remains open

The initial comparison treated some equivalent protocol sentences as documented differences. The [retrospective check](records/verification-retest.json) uses the same immutable configurations and manifests. It recognizes the explicit full split, Euclidean silhouette and scaling declarations. Software remains different. Several paper-wide fields remain ambiguous, including dataset version, exact feature list, detailed preprocessing and per-result hyperparameters. All eight revised condition grades are insufficient_information. No saved verdict, threshold, code or prior job was rewritten. The [original verification](benchmark-artifacts/runs/A-Iris-2/verification.json) preserves the earlier discrepancy explanations.

In Iris, k = 2 ranks above k = 3 in both spaces. Wine ranks k = 2 first on raw features and k = 3 first after standardization. A change in units changes the relative weights of features in Euclidean distances. Subtracting these scores across spaces does not establish a superior model. The [four matched comparisons](records/comparison-retest.json) describe methodological differences. A single seed and two small datasets cannot establish generality.

## Exploratory Wine study

The initial [Iris study](records/workflow-study.json) stopped for critical overlap in the validation split. That issue matters for held-out validation even though the supplied unsplit Iris benchmark explicitly retains all observations. No Iris optimization job ran.

The approved [Wine design](benchmark-artifacts/study/README.md) used a standardized representation with scaling fitted on training data only, an inner 80/20 projection of the 142 development rows, seed 42, one control and a fixed four-trial Optuna grid. The table follows the recorded trial order. This is a bounded sample of the parameter combinations.

| Validation run | k | Initialization | n_init | Silhouette |
| --- | --- | --- | --- | --- |
| [Control](benchmark-artifacts/study-next/ce05976b-6e3b-4788-a741-4b4d6febff61/metrics.json) | 2 | k-means++ | 10 | 0.24401634598915029 |
| [1](benchmark-artifacts/study-next/12616a7e-ca5a-48ec-8d05-c65aa96e35bb/metrics.json) | 4 | k-means++ | 5 | 0.19686050445506897 |
| [2](benchmark-artifacts/study-next/08a54879-a955-447f-ae6f-8beda5d0d939/metrics.json) | 2 | random | 5 | 0.24401634598915029 |
| [3](benchmark-artifacts/study-next/2be80059-d8e9-47cf-9c5b-0ca432af00b0/metrics.json) | 3 | k-means++ | 10 | 0.22011437293207375 |
| [4](benchmark-artifacts/study-next/81633690-eff5-44db-b0bf-09281ea8d400/metrics.json) | 5 | k-means++ | 20 | 0.18188000444529162 |

Trial 2 tied the control at 0.24401634598915029. Validation gain was zero. The selected candidate used k = 2, random initialization and n_init = 5. A separate decision authorized [one final fit](benchmark-artifacts/study-next/526109f1-1245-4ad7-8e90-9d54613349f2/metrics.json) on 142 rows and scoring on 36 rows, yielding **0.2693448175890718**. Those observations had already appeared in the full-data fixture. The final score cannot support a claim of independent improvement. [Journal, baseline and costs](records/after-study-next.json) · [Chart](screenshots/optimization.png)

## Hypothesis and repair controls

The [candidate](records/both-hypothesis.json) asks whether scaling changes the within-space ranking of cluster counts by dataset. The null preserves the ranking in each dataset. The alternative predicts a reversal on at least one. Vary scaling and k with dataset version, features, rows, initialization, other parameters and paired seeds held fixed. The proposed criterion requires a reversal for a majority of new paired seeds on at least one dataset. Record ties separately. The application retains the proposal in its original unevaluated state. The [baseline-linked proposal](records/hypothesis.json) is also separate from confirmation. The scalar two-arm adapter cannot measure a multi-arm rank reversal. The later approved measurements were evaluated externally as described below.

The synthetic classification control deliberately requested 20 neighbors after undersampling left 16 training rows. The [failure log](benchmark-artifacts/repair-next/d567451f-db68-451d-90b2-edcde3902bdb/execution.log) is retained. The reviewed diff reduced neighbors to 5. A separately approved [single retry](benchmark-artifacts/repair-next/4b692bc4-42cc-455f-89bf-c16c006ce511/metrics.json) scored 1.0 for accuracy and balanced accuracy. These are controlled diagnostic values. They have no bearing on the clustering conclusions.

## Initial decision ledger

| Review scope | Jobs | Frozen digest |
| --- | --- | --- |
| [Synthetic reproductions](benchmark-artifacts/review/batch.json) | 8 | `5ae4f93639ff5fc7e1f9d2dc83f8d1c4e261bad89224d0a31aaef1bf765e0ed2` |
| [Wine validation](benchmark-artifacts/study/gate.json) | 5 | `3f65f6f29a3c90d7f30a142fbe3923d0660bd45f866b9fa9882a59074db171bc` |
| [KNN control](benchmark-artifacts/repair/gate.json) | 1 | `0d00c4ce6d017837741a5f119c808ba08867f13cb9a7226eb149aba7e8815a32` |
| [KNN retry](benchmark-artifacts/repair-next/gate.json) | 1 | `1cbce4eb822f78fc344e114c552d2b8b1578514d9e21bfe77f4a6d219a82950a` |
| [Wine final](benchmark-artifacts/study-next/gate.json) | 1 | `9f39b61963143e9961b7683e5e831ab647451dc465058cc7d99e1f8b4a03e830` |

Gate JSON files are pre-decision snapshots. The [post-run SQL record](records/persisted.json) and [per-run audit](records/run-audit.json) reconcile 16 unique approved operations, 15 completions and one expected failure. Each stored program and configuration matched its review. Per-run directories retain execution logs, configuration, manifests and outputs. The failed job has no successful metrics. No earlier phase decision was reused.

## Additional decisions and scientific interpretation

The [follow-up decision record](follow-up/RESULTS.md) covers 65 more jobs, including synthetic controls. The [baseline on the copied objective](follow-up/objective/outcome.json) gave 0.6810461692117464 on raw Iris, k = 2, seed 42. It remained inconclusive. The duplicate was retained for full-data scoring. The partitioned study stopped at critical leakage review. The two Wine interruption checks used training-only scaling and validation scores. The first control and candidate scored 0.24401634598915029 and 0.22011437293207375. The second control repeated the first. The cancelled candidate produced no measurement. No missing value was imputed.

### Paired exploration of the two-paper question

The [16 frozen plans](follow-up/ranking/README.md) used the original feature sets, no labels, two additional seeds and full-data Euclidean silhouette. A used unscaled features. B fitted StandardScaler to the complete matrix for this unsplit protocol. The original 0.02 tolerance did not change. Ranking uses only the signs of k = 2 minus k = 3 within each representation. No comparison to a seed 42 reference determined these ranks.

| Dataset | Seed | Raw k = 2 | Raw k = 3 | Standard k = 2 | Standard k = 3 | Reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Iris | 43 | 0.6810461692117464 | 0.5528190123564097 | 0.5817500491982808 | 0.45994823920518646 | No |
| Iris | 44 | 0.6810461692117464 | 0.5528190123564097 | 0.5817500491982808 | 0.45994823920518646 | No |
| Wine | 43 | 0.6568536504294317 | 0.571138193786884 | 0.25931695553182543 | 0.2848589191898987 | Yes |
| Wine | 44 | 0.6568536504294317 | 0.571138193786884 | 0.26831340971052126 | 0.2848589191898987 | Yes |

The [rank calculation](follow-up/ranking/analysis.json) found two reversals in two Wine pairs and none in two Iris pairs. There were no ties. Wine met the declared majority criterion. Both datasets helped form the question. The result is exploratory and supplies no independent replication or significance test. The eight saved scientific verdicts remain inconclusive. [All logs and exact metrics](follow-up/JOBS.md)

A separate [two-arm KNN control](follow-up/agent-cycle.json) recorded equal scores for both arms at seeds 42 and 43. Mean gain was zero. Its outcome of insufficient support concerns only the synthetic classification fixture.
