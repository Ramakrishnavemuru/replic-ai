# Human review requested for eight synthetic fixture runs

[Exact manifest](batch.json) · SHA-256 `5ae4f93639ff5fc7e1f9d2dc83f8d1c4e261bad89224d0a31aaef1bf765e0ed2`

Only the eight version 1 plans below. Each runs once. No study, retry, hypothesis, repair or public benchmark is included. The supplied PDFs are synthetic. Every score comes from its page 2 claim and serves as a reference only. The application has no measured scores for this batch yet.

All plans fit scikit-learn KMeans with k-means++, seed 42, n_init 10, max_iter 300, tol 0.0001 and Lloyd iterations. They score the fitted matrix using Euclidean silhouette. The absolute tolerance is fixed at 0.02. A uses raw features. B fits StandardScaler with centering and variance scaling. Every feature row is used once with no holdout. The dataset loaders provided only the feature matrices. Storage is CSV converted to the worker's frozen table. The template contains a median imputer, which changes no values on these complete matrices. There are no categorical columns, target labels, outlier filters, PCA or balancing.

## Dataset checks

**Iris** · version 1 · 150 rows × 4 numeric features. All persisted values and their order match the bundled matrix.

- Version ID `65de1234-7c92-4707-99ee-3b20cb4db65a`
- CSV SHA-256 `9e9a173037b493d682c174f608f9bbeb86787eb5484c3d917f50a0fefa2231f8`
- Table SHA-256 `39d616cb483f706f6bd3386f2dd6535f84c17cb16db0125b7a2aafce740ec280`

**Wine** · version 1 · 178 rows × 13 numeric features. All persisted values and their order match the bundled matrix.

- Version ID `1c413fd4-01f9-4d06-9508-0bd0a451ae78`
- CSV SHA-256 `380c9275f43fdaeada5c66ef9c7a6e70bb36b6516570c81622e4ab99546366af`
- Table SHA-256 `69a4028f7f7ac97997dede9bc4c472ae2fd6106f95e0da608b43acfcfc21ba62`

[Iris profile](../../records/quality-Iris.json) shows one repeated row and strongly associated petal measurements. The protocol explicitly retains duplicates and all features. No holdout leakage is possible in this descriptive full-data calculation. [Wine profile](../../records/quality-Wine.json) has no duplicates. Neither has missing values or a critical finding.

## Plan and code review

Each link opens the entire configuration or generated source. All plans passed typed validation, split integrity, AST, imports, exact template and Ruff checks. Each script differs by the configuration digest in its first line.

| Plan and inputs | Code | Reference | Code SHA-256 |
|---|---|---:|---|
| [A-Iris-2](A-Iris-2.json) | [Python](A-Iris-2.py.txt) | 0.681046 | `3509911c1aab7335aed12c09072872293137e21114fd2f997f27f37124a52326` |
| [A-Iris-3](A-Iris-3.json) | [Python](A-Iris-3.py.txt) | 0.552819 | `0949689035701a4e247bffbd6b1b1ad6cdcf7424caf715c9726ffaaec2ad45df` |
| [A-Wine-2](A-Wine-2.json) | [Python](A-Wine-2.py.txt) | 0.656854 | `cc8caa60055d26809582323d4583f559150a6a3ccf3df8c2afb5f25786ef732c` |
| [A-Wine-3](A-Wine-3.json) | [Python](A-Wine-3.py.txt) | 0.571138 | `152edfdbd206dc87f57d619a3e5982c6300d066eefa8773ad7150f76c3f64be6` |
| [B-Iris-2](B-Iris-2.json) | [Python](B-Iris-2.py.txt) | 0.581750 | `a3ef46e830a344b4f5d784128145f16e6c0230d0e466144dbfa17ee067cac174` |
| [B-Iris-3](B-Iris-3.json) | [Python](B-Iris-3.py.txt) | 0.459948 | `a88ef4ff5abcd89ed6620f1ed6076e068eb0da5ac2b862679a0bca6e95604ecc` |
| [B-Wine-2](B-Wine-2.json) | [Python](B-Wine-2.py.txt) | 0.259317 | `f90c7345336bb237d2e0a2643d9d8e48e818de51ef40fddc067f475891bccb2c` |
| [B-Wine-3](B-Wine-3.json) | [Python](B-Wine-3.py.txt) | 0.284859 | `16ec5a3dffeba49a616bb56a057ee588dc9c5f722525370abcc2ea2531381c17` |

## Execution boundary

Rootless Podman with seccomp and cgroups v2 verified. Each job uses 1 CPU, 768 MiB, 64 processes, a 90 second timeout, no network, unprivileged UID 65534, no new privileges or capabilities, read-only root and input, 48 MiB temporary storage, 9 MiB private output tmpfs and an 8 MiB result limit. Expect seconds per small job once warm, up to 12 minutes for eight serial job timeouts plus orchestration and startup. No guarantees of success.

Image ID `58664acb780406952b52c2dd9ad0ec4f72df7e35135dce0d99e16cd5ef8ad8c7`.

The runner uses Python 3.11, NumPy 2.2.6 and scikit-learn 1.5.2. The fixtures report Python 3.12.16, NumPy 2.3.5 and scikit-learn 1.8.0. Any match is scoped to the fixture acceptance rule. Version differences and the application's independent verdict will be reported separately. These are in-sample scores in different representations.
