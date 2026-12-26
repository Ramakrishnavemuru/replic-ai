# Separate review for exploratory Wine validation

[Complete request and hashes](gate.json) · digest `3f65f6f29a3c90d7f30a142fbe3923d0660bd45f866b9fa9882a59074db171bc`

Five isolated jobs total. One validation control and four Optuna grid trials. The 178-row Wine dataset has no labels, repeated rows or missing cells. The existing B-Wine-2 full-data result remains unchanged. Each proposal uses the same development subset of 142 rows, a seed-42 inner 80/20 split, training-only StandardScaler, K-means with Lloyd iterations, max_iter 300 and tol 0.0001. The metric is Euclidean silhouette of predictions in the transformed validation space. This exploratory study is separate from the original full-data reproduction. It reserves at most 450 worker seconds over five jobs within a 480-second study budget. Each job retains the reviewed image, 90 seconds, 768 MiB, one CPU, 64 PIDs and no network. No final evaluation or retry is included.

| Operation | k | Initialization | n_init | Plan | Source | SHA-256 |
|---|---:|---|---:|---|---|---|
| validation control | 2 | k-means++ | 10 | [Settings](0.json) | [Code](0.py.txt) | `c93553cec2ae688568dcf6f2e60726c02b88e3f534e1d0b8f9f644df942f7b72` |
| candidate 1 | 3 | k-means++ | 10 | [Settings](1.json) | [Code](1.py.txt) | `42b68dda5028a944007351682c89c2fe6bc475dcd8c4554644c0f0e292b1fb9f` |
| candidate 2 | 4 | k-means++ | 5 | [Settings](2.json) | [Code](2.py.txt) | `1210f3e49c8ccac1853852444cbe700bed049ccc55bfca5849bf402519b66724` |
| candidate 3 | 5 | k-means++ | 20 | [Settings](3.json) | [Code](3.py.txt) | `45ad5a004df82c995ada886af3fed649751ccbf3cec668c3805fc0eca4b76eee` |
| candidate 4 | 2 | random | 5 | [Settings](4.json) | [Code](4.py.txt) | `767c23464a1781e75f24cab7f5f38b62f58444fbf28a45609ed8053368a3e51d` |
