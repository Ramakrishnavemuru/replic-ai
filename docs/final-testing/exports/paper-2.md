# Paper analysis

K\-Means Scientific Reproduction Test Laboratory · 2 · 2026-12-22T09:24:58.000787+00:00 · v1

| Section | Item | Evidence and findings |
|---|---|---|
| Source | Title | Feature Standardization and K\-Means Clustering on Iris and Wine |
| Source | doi | Not reported |
| Source | abstract | This controlled software benchmark investigates K\-means clustering on the bundled Iris and Wine datasets using standardized feature space\. Two cluster counts \(k = 2 and k = 3\) are evaluated with the Euclidean silhouette coefficient\. The experiment uses deterministic initialization settings and excludes ground\-truth class labels\. Iris: k = 2 yields the higher silhouette score \(0\.581750\) among the two settings tested\. Wine: k = 3 yields the higher silhouette score \(0\.284859\) among the two settings tested\. |
| Source | venue | Not reported |
| Source | year | Not reported |
| Extraction | proposed\_algorithm | KMeans |
| Extraction | hyperparameters | init=k\-means\+\+, n\_init=10, random\_state=42, max\_iter=300, tol=0\.0001, algorithm=lloyd\. Fit |
| Extraction | random\_seed | 42 |
| Extraction | preprocessing | Apply StandardScaler \(with\_mean=True, with\_std=True\) to the entire unlabeled feature matrix before clustering\. |
| Extraction | metric\_definition | silhouette\_score\(X, predicted\_labels, metric=euclidean\) |
| Extraction | split | Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers\. |
| Extraction | training | Target labels are excluded from all computations\. |
| Extraction | software\_dependencies | Runtime: Python 3\.12\.16, scikit\-learn 1\.8\.0, NumPy 2\.3\.5\. One CPU thread requested\. |
| Extraction | dataset | Iris |
| Extraction | dataset | Iris |
| Extraction | dataset | Wine |
| Extraction | dataset | Wine |
| Reported | performance | Iris at k=2 achieves silhouette 0\.581750 |
| Review | pending | inconclusive |
| Reported | performance | Wine at k=2 achieves silhouette 0\.259317 |
| Review | pending | inconclusive |
| Reported | performance | Iris at k=3 achieves silhouette 0\.459948 |
| Review | pending | inconclusive |
| Reported | performance | Wine at k=3 achieves silhouette 0\.284859 |
| Review | pending | inconclusive |
| Indexed passage | preprocessing · p\. 1 | Apply StandardScaler \(with\_mean=True, with\_std=True\) to the entire unlabeled feature matrix before clustering |
| Indexed passage | split · p\. 1 | Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers |
| Indexed passage | training · p\. 1 | Target labels are excluded from all computations |
| Indexed passage | proposed algorithm · p\. 1 | KMeans |
| Indexed passage | hyperparameters · p\. 1 | init=k\-means\+\+, n\_init=10, random\_state=42, max\_iter=300, tol=0\.0001, algorithm=lloyd\. Fit |
| Indexed passage | random seed · p\. 1 | 42 |
| Indexed passage | metric definition · p\. 1 | silhouette\_score\(X, predicted\_labels, metric=euclidean\) |
| Indexed passage | software dependencies · p\. 1 | Runtime: Python 3\.12\.16, scikit\-learn 1\.8\.0, NumPy 2\.3\.5\. One CPU thread requested |
| Indexed passage | dataset · p\. 2 | Iris |
| Indexed passage | dataset · p\. 2 | Wine |
| Indexed passage | metric · p\. 2 | silhouette |
| Indexed passage | hyperparameters · p\. 2 | k=2 |
| Indexed passage | measurement · p\. 2 | Iris at k=2 achieves silhouette 0\.581750 |
| Indexed passage | hyperparameters · p\. 2 | k=3 |
| Indexed passage | measurement · p\. 2 | Iris at k=3 achieves silhouette 0\.459948 |
| Indexed passage | measurement · p\. 2 | Wine at k=2 achieves silhouette 0\.259317 |
| Indexed passage | measurement · p\. 2 | Wine at k=3 achieves silhouette 0\.284859 |
| Indexed passage | limitation · p\. 2 | Limitations and research gap Standardization weights each feature by its observed variability |
| Indexed passage | limitation · p\. 2 | Its effect may differ across datasets, and standardized\-space silhouettes are not directly interchangeable with raw\-space silhouettes |
| Indexed passage | limitation · p\. 2 | The analysis uses only one random seed, two cluster counts, and internal scores on the fitting data |
| Indexed passage | limitation · p\. 2 | Repeated seeds, alternative clustering methods and external evaluation remain unexplored |
| Indexed passage | limitation · p\. 2 | Duplicate rows are retained and should be flagged by dataset profiling |
| Indexed passage | algorithm · p\. 1 | KMeans |
| Coverage | objective | No separate extracted fact\. Check the paper and claim evidence\. |
| Coverage | methodology | No separate extracted fact\. Check the paper and claim evidence\. |
| Coverage | limitations | No separate extracted fact\. Check the paper and claim evidence\. |
| Citation | Source · p\. 1 | KMeans: init=k\-means\+\+, n\_init=10, random\_state=42, max\_iter=300, tol=0\.0001, algorithm=lloyd\. Fit |
| Citation | Source · p\. 1 | Apply StandardScaler \(with\_mean=True, with\_std=True\) to the entire unlabeled feature matrix before clustering\. |
| Citation | Source · p\. 1 | silhouette\_score\(X, predicted\_labels, metric=euclidean\) |
| Citation | Source · p\. 1 | Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers\. |
| Citation | Source · p\. 1 | Target labels are excluded from all computations\. |
| Citation | Source · p\. 1 | Runtime: Python 3\.12\.16, scikit\-learn 1\.8\.0, NumPy 2\.3\.5\. One CPU thread requested\. |
| Citation | Source · p\. 2 | Iris at k=2 achieves silhouette 0\.581750 |
| Citation | Source · p\. 2 | Iris at k=3 achieves silhouette 0\.459948 |
| Citation | Source · p\. 2 | Wine at k=2 achieves silhouette 0\.259317 |
| Citation | Source · p\. 2 | Wine at k=3 achieves silhouette 0\.284859 |
| Citation | Source · p\. 2 | Iris at k=2 achieves silhouette 0\.581750 |
| Citation | Source · p\. 1 | KMeans: init=k\-means\+\+, n\_init=10, random\_state=42, max\_iter=300, tol=0\.0001, algorithm=lloyd\. Fit |
| Citation | Source · p\. 1 | Apply StandardScaler \(with\_mean=True, with\_std=True\) to the entire unlabeled feature matrix before clustering\. |
| Citation | Source · p\. 1 | silhouette\_score\(X, predicted\_labels, metric=euclidean\) |
| Citation | Source · p\. 1 | Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers\. |
| Citation | Source · p\. 1 | Target labels are excluded from all computations\. |
| Citation | Source · p\. 1 | Runtime: Python 3\.12\.16, scikit\-learn 1\.8\.0, NumPy 2\.3\.5\. One CPU thread requested\. |
| Citation | Source · p\. 2 | Wine at k=2 achieves silhouette 0\.259317 |
| Citation | Source · p\. 2 | Iris at k=3 achieves silhouette 0\.459948 |
| Citation | Source · p\. 2 | Wine at k=3 achieves silhouette 0\.284859 |
| Citation | Source · p\. 1 | 2\. Data and preparation Use the feature matrix returned by scikit\-learn loaders load\_iris\(\) and load\_wine\(\)\. Target labels are excluded from all computations\. Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers\. Dataset Rows Features Duplicate feature rows Missing cells Iris 150 4 1 0 Wine 178 13 0 0 Apply StandardScaler \(with\_mean=True, with\_std=True\) to the entire unlabeled feature matrix before clustering\. Compute silhouette in this same transformed space\. |
| Citation | Source · p\. 1 | 3\. Experimental configuration KMeans: init=k\-means\+\+, n\_init=10, random\_state=42, max\_iter=300, tol=0\.0001, algorithm=lloyd\. Fit independently for k=2 and k=3\. Compute silhouette\_score\(X, predicted\_labels, metric=euclidean\) on the fitted feature matrix\. No supervised labels or train/test split are used\. Runtime: Python 3\.12\.16, scikit\-learn 1\.8\.0, NumPy 2\.3\.5\. One CPU thread requested\. Synthetic research\-style test document \| Not peer\-reviewed or published 1 |
| Citation | Source · p\. 2 | 4\. Measured experimental results Table 2 reports actual results obtained using the supplied protocol\. Silhouette is unitless; higher values indicate better internal separation under the specified representation\. Inertia is the within\-cluster sum of squared distances\. Dataset k Silhouette Inertia Iterations Iris 2 0\.581750 222\.3617 7 Iris 3 0\.459948 139\.8205 4 Wine 2 0\.259317 1658\.7589 4 Wine 3 0\.284859 1277\.9285 7 5\. Testable claims Iris\-2: Under the stated protocol, Iris at k=2 achieves silhouette 0\.581750\. Iris\-3: Under the stated protocol, Iris at k=3 achieves silhouette 0\.459948\. Wine\-2: Under the stated protocol, Wine at k=2 achieves silhouette 0\.259317\. Wine\-3: Under the stated protocol, Wine at k=3 achieves silhouette 0\.284859\. Iris: k = 2 yields the higher silhouette score \(0\.58175 |
| Citation | Source · p\. 2 | 6\. Limitations and research gap Standardization weights each feature by its observed variability\. Its effect may differ across datasets, and standardized\-space silhouettes are not directly interchangeable with raw\-space silhouettes\. The analysis uses only one random seed, two cluster counts, and internal scores on the fitting data\. Repeated seeds, alternative clustering methods and external evaluation remain unexplored\. Duplicate rows are retained and should be flagged by dataset profiling\. |
| Citation | Source · p\. 1 | KMeans: init=k\-means\+\+, n\_init=10, random\_state=42, max\_iter=300, tol=0\.0001, algorithm=lloyd\. Fit |
| Interpretation | Limits | Extracted claims require source and methodological review\. |
