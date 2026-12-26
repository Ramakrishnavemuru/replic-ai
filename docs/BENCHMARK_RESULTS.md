# Exploratory reproduction results · 20 December 2026

**Four approved runs completed. All four silhouette scores fell within the predefined ±0.02 absolute tolerance. All four scientific evaluations remain inconclusive.** The comparisons test numerical agreement at a fixed number of clusters. The source reports leave settings unresolved.

| Dataset | k | Published | Observed | Observed − published | Absolute gap | Wall time | Cluster sizes | Files |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Iris | 3 | 0.55 | 0.551192 | +0.001192 | 0.001192 | 1.899 s | 39, 50, 61 | [Manifest](phase-3/a2153b27-af55-4dd2-9199-fe872344744b/execution_manifest.json) · [Predictions](phase-3/a2153b27-af55-4dd2-9199-fe872344744b/predictions.csv) |
| Wine | 3 | 0.57 | 0.559582 | −0.010418 | 0.010418 | 2.097 s | 102, 49, 27 | [Manifest](phase-3/7e75b543-e4c2-46c7-95a1-2bb2aa4f0124/execution_manifest.json) · [Predictions](phase-3/7e75b543-e4c2-46c7-95a1-2bb2aa4f0124/predictions.csv) |
| Iris | 2 | 0.68 | 0.681046 | +0.001046 | 0.001046 | 1.417 s | 97, 53 | [Manifest](phase-3/95351f3d-7fce-45cc-a03f-6115edd144d6/execution_manifest.json) · [Predictions](phase-3/95351f3d-7fce-45cc-a03f-6115edd144d6/predictions.csv) |
| Wine | 2 | 0.66 | 0.656854 | −0.003146 | 0.003146 | 1.407 s | 123, 55 | [Manifest](phase-3/a5e4f96b-e5cc-4971-a284-01c6b722a137/execution_manifest.json) · [Predictions](phase-3/a5e4f96b-e5cc-4971-a284-01c6b722a137/predictions.csv) |

The first two references are K-means baseline rows in [IJCI, April 2016, Table 2, PDF page 8](https://aircconline.com/ijci/V5N2/5216ijci06.pdf#page=8). The two-cluster references are the silhouette-selected configurations in [Chaimontree, Atkinson and Coenen, Table 5, PDF page 10](https://cgi.csc.liv.ac.uk/~frans/PostScriptFiles/adma2010chaimontree.pdf#page=10). Those numbers were recorded before execution. Only the reported K-means configurations were evaluated. Neither paper’s cluster-count search or alternative algorithms were replicated.

## What ran

- [Frozen review](phase-3/review.json) · [Full-precision measurements and comparisons](phase-3/results.json) · [Checksums](phase-3/checksums.sha256). Each manifest directory includes the reviewed Python, configuration, quality report, indices, training diagnostics, prediction rows, metrics, resource usage, validation and execution log.
- Batch SHA-256 `f24b996acb490d619b802b4429f9fdbed37f014ae642577a8cb93987124e2dcb`. The four plan fingerprints matched the approved batch. All four code hashes, template bodies, configuration bytes and split hashes were checked after execution. All exit codes were zero.
- Public scikit-learn 1.5.2 Iris and Wine tables, 150 × 4 and 178 × 13 inputs respectively. Every feature was numeric. The labeled target column was excluded from fitting and silhouette calculation. Label values remain in the diagnostic prediction files. Cluster numbers have no ordinal or class meaning.
- Full-data Euclidean silhouette, K-means with a fixed k of two or three, one run per configuration, random state 42, other estimator defaults from the pinned image. No feature scaling, row removal, PCA, resampling or outlier transformation. Median imputation was configured but there were no missing values. No test-set generalization estimate follows from fitting and scoring on the same unlabeled observations.
- Rootless Podman with cgroups v2 and seccomp on Linux aarch64. Python 3.11.18, NumPy 2.2.6, pandas 2.3.3, SciPy 1.13.1 and scikit-learn 1.5.2. Image `ad0365a53947bd289b10b412a4a8f4f3710aa1d5d82bfd1aa155412929f89526`. Each run used UID 65534, one CPU, 768 MiB, 64 processes, a 90-second timeout, 8 MiB output ceiling, no external network, dropped capabilities, no new privileges, read-only root and read-only inputs. Peak process RSS ranged from 157,884 to 158,044 KiB. Worker wall time includes preflight and container setup. Fit time ranged from 8.57 to 9.85 ms.
- The harness used a synthetic test account and paper solely for the application’s workflow. The published references are external to that fixture. The unrelated synthetic classification claim in the frozen configuration supplies no scientific evidence for these clustering results. Numerical differences were computed separately against the cited table entries. The exploratory inconclusive label follows the prespecified requirement for unknown methods. This is not a test of automatic paper extraction accuracy.

## Review and interpretation

Before launch the [Iris profile](phase-3/a2153b27-af55-4dd2-9199-fe872344744b/quality.json) showed one duplicate record, strong correlation between petal measurements and a correlation of 0.9565 between petal width and encoded species. Petal width is an original measurement. The labels were not features. No train/test overlap is possible in this full-data descriptive analysis. Retaining the duplicate gives that observation extra weight. Redundancy may also weight similar measurements twice. There was no unresolved critical finding. [Wine](phase-3/7e75b543-e4c2-46c7-95a1-2bb2aa4f0124/quality.json) had no flagged quality or leakage issues.

The mean absolute gap was 0.003950 and mean worker duration was 1.705 seconds. The largest difference was Wine at k = 3. Unscaled Euclidean distances can be sensitive to different measurement ranges, especially on Wine. Initialization, implementation defaults, dataset corrections and rounding of the two-decimal paper values are other plausible influences. No one cause was established. Exact dataset releases, feature treatment, initialization, seed and dependency equivalence remain unconfirmed. The runs cannot establish equivalence of the original procedures. One observation per configuration cannot estimate seed variability or support confidence intervals.

Four of four cases had an explicit dataset, algorithm, k, seed, protocol, metric and tolerance. Four local dataset names matched the manually selected sources. This measures coverage of a curated list only. Four validations and four executions succeeded. There were zero confirmed reproductions, four inconclusive comparisons and zero contradictions. A general scientific accuracy rate cannot be estimated. Deterministic synthetic status checks are reported separately in [Testing](TESTING.md).

## Operational record

The first run committed before a missing import stopped result collection in the benchmark driver. Export resumed from the existing record and the other three jobs ran once. No approved experiment was repeated or changed. A separate indexing bug shadowed the embedding settings. After repair all four run records were read from SQL, indexed and retrieved without rerunning any model. The temporary benchmark index used local keyword and graph support. Full Neo4j testing used a separate synthetic workspace.

Run `(cd docs/phase-3 && shasum -a 256 -c checksums.sha256)` to verify the preserved files. For another batch use the [review procedure](EVALUATION.md). A new batch needs its own approval.
