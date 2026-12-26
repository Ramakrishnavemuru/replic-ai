# Experiment reproduction

K\-Means Scientific Reproduction Test Laboratory · 4e8650ed-1415-45d8-8dd3-0bae111b2a73 · 2026-12-22T09:25:00.206396+00:00 · v1

| Section | Item | Evidence and findings |
|---|---|---|
| Execution | completed | B\-Iris\-2 |
| Method | Role | baseline |
| Reported | 826fe546\-96ce\-41aa\-aee8\-d4c05819d0dc | claim text = Iris at k=2 achieves silhouette 0\.581750 / claim type = performance / algorithm = KMeans / dataset = Iris / metric = silhouette / reported value = 0\.58175 / unit = Not reported / experimental settings = init = k\-means\+\+ / n init = 10 / random state = 42 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / metric = euclidean / split = full / n clusters = 2 / testable = True / missing information = None recorded / basis = reported |
| Approved | dataset version | 1 |
| Approved | algorithm | kmeans |
| Approved | hyperparameters | n clusters = 2 / init = k\-means\+\+ / n init = 10 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd |
| Approved | features | sepal length \(cm\) · sepal width \(cm\) · petal length \(cm\) · petal width \(cm\) |
| Approved | preprocessing | missing values = median / scaling = standard / encoding = one\_hot / categorical = None recorded / numeric = sepal length \(cm\) · sepal width \(cm\) · petal length \(cm\) · petal width \(cm\) / balance = none / outliers = none / remove constants = False / pca = Not reported |
| Approved | split configuration | strategy = full / test size = 0\.2 / validation size = 0\.15 / folds = 5 / random seed = 42 / group column = Not reported / time column = Not reported |
| Approved | verification tolerance | silhouette = 0\.02 |
| Approved | methodology deviations | Software versions differ from fixture\. The worker pins Python 3\.11, NumPy 2\.2\.6 and scikit\-learn 1\.5\.2\. |
| Approved | limitations | Floating point libraries, CPU and thread scheduling can affect repeatability\. · Classification reports pool held\-out predictions\. Scalar metrics use the unweighted fold mean\. |
| Dataset | Iris | 9e9a173037b493d682c174f608f9bbeb86787eb5484c3d917f50a0fefa2231f8 |
| Code | Version 1 | a3ef46e830a344b4f5d784128145f16e6c0230d0e466144dbfa17ee067cac174 |
| Execution | Environment | python = 3\.11\.18 / machine = aarch64 / versions = numpy = 2\.2\.6 / pandas = 2\.3\.3 / scikit\-learn = 1\.5\.2 / scipy = 1\.13\.1 |
| Measured | silhouette | 0\.5817500491982808 |
| Comparison | silhouette | published = 0\.58175 / observed = 0\.5817500491982808 / signed = 4\.9198e\-08 / absolute = 4\.9198e\-08 / relative = 8\.456897292651483e\-08 / unit = native / tolerance = 0\.02 / within = True / direction = higher |
| Conditions | incompatible\_experimental\_setup | Different metric\_definition · Different preprocessing · Different software\_dependencies · Different split · Missing or ambiguous dataset · Missing or ambiguous dataset\_version · Missing or ambiguous features · Missing or ambiguous hardware · Missing or ambiguous hyperparameters · Missing or ambiguous protocol · Missing or ambiguous samples · Missing or ambiguous statistics · Missing or ambiguous target\_column · Missing or ambiguous task · Metric needs an accepted, literal source citation |
| Limits | Interpretation | Floating point libraries, CPU and thread scheduling can affect repeatability\. · Classification reports pool held\-out predictions\. Scalar metrics use the unweighted fold mean\. · No causal attribution\. Repeated runs on shared data are dependent\. No population confidence interval is inferred\. · A dataset name alone does not establish identity\. Missing evidence and unreviewed claims limit conclusions\. |
| Citation | Source · p\. 2 | Iris at k=2 achieves silhouette 0\.581750 |
| Citation | Source · p\. 1 | KMeans: init=k\-means\+\+, n\_init=10, random\_state=42, max\_iter=300, tol=0\.0001, algorithm=lloyd\. Fit |
| Citation | Source · p\. 1 | Apply StandardScaler \(with\_mean=True, with\_std=True\) to the entire unlabeled feature matrix before clustering\. |
| Citation | Source · p\. 1 | silhouette\_score\(X, predicted\_labels, metric=euclidean\) |
| Citation | Source · p\. 1 | Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers\. |
| Citation | Source · p\. 1 | Target labels are excluded from all computations\. |
| Citation | Source · p\. 1 | Runtime: Python 3\.12\.16, scikit\-learn 1\.8\.0, NumPy 2\.3\.5\. One CPU thread requested\. |
| Interpretation | Limits | Verification snapshot · inconclusive |
