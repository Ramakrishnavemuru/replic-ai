## Case 15c · one new raw Iris reproduction

The prior workflow is pinned to an image that was removed. This new request uses the same broad objective and selected claim in a disposable copy of the QA database. The old record stays unchanged. Only the full-data raw Iris k = 2 baseline may run. No repair, optimization, hypothesis or further action is approved by this request. The Iris duplicate can prevent a later validation split. If it does, stop at review.

[Batch](batch.json) · SHA-256 `ed6de1cae00f40f918a326b3dba590e2403a8475b3c3ed7d0f6ddd6ca32a13a8`

[Workflow](workflow.json) · [Approval request](gate.json) · digest `7a0338a7d42e91abc2bcb3d2285d18bfc46475191dd46b9cad2b03ffdd1fa1da`

One run per approved entry, no retries. Rootless pinned image `7640f4bbc5baa2e8c8381bfa7af94cd8028c0f09ce7449533f44a6f95e311b50`, 1 CPU, 768 MiB, 64 processes, 90 seconds, no network, 8 MiB output, UID 65534. Expected seconds per fit plus orchestration. All plans passed validation. Software versions differ from the source PDFs.

All feature columns, no targets, version 1, no row deletions. The unpartitioned Iris matrix retains one repeated row. Wine has no duplicate rows. Euclidean silhouette, unchanged absolute tolerance 0.02. KMeans with k-means++, n_init 10, max_iter 300, Lloyd, tol 0.0001. No deployment or permission to execute PDF code.

| Source | Plan | Dataset | k | Scale | Seed | Split |
| --- | --- | --- | --- | --- | --- | --- |
| [Python](0.py.txt) | [0](0.json) | Iris | 2 | none | 42 | full |
