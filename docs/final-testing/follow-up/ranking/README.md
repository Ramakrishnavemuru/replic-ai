## Case 20b · exploratory within-representation ranking

Two new paired seeds (43 and 44), each with Iris and Wine, raw and standardized inputs, k = 2 and 3. All 16 measurement jobs are ordinary frozen plans. The existing two-arm adapter can measure scalar gains only. This is an external analysis of the observed outputs for the [prior candidate](../../records/both-hypothesis.json). The original record will remain unchanged.

For each dataset and seed calculate the sign of silhouette(k = 2) minus silhouette(k = 3) separately within each representation. Opposite nonzero signs count as a reversal. Record exact ties separately and include them in the denominator. The prespecified majority rule requires a reversal on both seeds for at least one dataset. A missing or unsuccessful run leaves this test inconclusive. The seeds differ from the supplied fixtures. These data were used in formulating the question. This is an exploratory software check with no independent generalization, model superiority, novelty or significance claim. Do not use the reported fixture values to grade these new measurements.

[Batch](batch.json) · SHA-256 `e8c2e2787af3ddc1a4db8f20dee062698c2ca176a40d4f019f6012768b2322be`

One run per approved entry, no retries. Rootless pinned image `7640f4bbc5baa2e8c8381bfa7af94cd8028c0f09ce7449533f44a6f95e311b50`, 1 CPU, 768 MiB, 64 processes, 90 seconds, no network, 8 MiB output, UID 65534. Expected seconds per fit plus orchestration. All plans passed validation. Software versions differ from the source PDFs.

All feature columns, no targets, version 1, no row deletions. The unpartitioned Iris matrix retains one repeated row. Wine has no duplicate rows. Euclidean silhouette, unchanged absolute tolerance 0.02. KMeans with k-means++, n_init 10, max_iter 300, Lloyd, tol 0.0001. No deployment or permission to execute PDF code.

| Source | Plan | Dataset | k | Scale | Seed | Split |
| --- | --- | --- | --- | --- | --- | --- |
| [Python](A-Iris-2-s43.py.txt) | [A-Iris-2-s43](A-Iris-2-s43.json) | Iris | 2 | none | 43 | full |
| [Python](A-Iris-3-s43.py.txt) | [A-Iris-3-s43](A-Iris-3-s43.json) | Iris | 3 | none | 43 | full |
| [Python](A-Wine-2-s43.py.txt) | [A-Wine-2-s43](A-Wine-2-s43.json) | Wine | 2 | none | 43 | full |
| [Python](A-Wine-3-s43.py.txt) | [A-Wine-3-s43](A-Wine-3-s43.json) | Wine | 3 | none | 43 | full |
| [Python](B-Iris-2-s43.py.txt) | [B-Iris-2-s43](B-Iris-2-s43.json) | Iris | 2 | standard | 43 | full |
| [Python](B-Iris-3-s43.py.txt) | [B-Iris-3-s43](B-Iris-3-s43.json) | Iris | 3 | standard | 43 | full |
| [Python](B-Wine-2-s43.py.txt) | [B-Wine-2-s43](B-Wine-2-s43.json) | Wine | 2 | standard | 43 | full |
| [Python](B-Wine-3-s43.py.txt) | [B-Wine-3-s43](B-Wine-3-s43.json) | Wine | 3 | standard | 43 | full |
| [Python](A-Iris-2-s44.py.txt) | [A-Iris-2-s44](A-Iris-2-s44.json) | Iris | 2 | none | 44 | full |
| [Python](A-Iris-3-s44.py.txt) | [A-Iris-3-s44](A-Iris-3-s44.json) | Iris | 3 | none | 44 | full |
| [Python](A-Wine-2-s44.py.txt) | [A-Wine-2-s44](A-Wine-2-s44.json) | Wine | 2 | none | 44 | full |
| [Python](A-Wine-3-s44.py.txt) | [A-Wine-3-s44](A-Wine-3-s44.json) | Wine | 3 | none | 44 | full |
| [Python](B-Iris-2-s44.py.txt) | [B-Iris-2-s44](B-Iris-2-s44.json) | Iris | 2 | standard | 44 | full |
| [Python](B-Iris-3-s44.py.txt) | [B-Iris-3-s44](B-Iris-3-s44.json) | Iris | 3 | standard | 44 | full |
| [Python](B-Wine-2-s44.py.txt) | [B-Wine-2-s44](B-Wine-2-s44.json) | Wine | 2 | standard | 44 | full |
| [Python](B-Wine-3-s44.py.txt) | [B-Wine-3-s44](B-Wine-3-s44.json) | Wine | 3 | standard | 44 | full |
