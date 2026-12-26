# Experiment reproduction

K\-Means Scientific Reproduction Test Laboratory · 3f6233fb-6daa-4e7a-bd3e-368d7bb7d3f7 · 2026-12-22T09:25:00.660466+00:00 · v1

| Section | Item | Evidence and findings |
|---|---|---|
| Execution | completed | B\-Iris\-3 |
| Method | Role | baseline |
| Reported | b3c951ce\-57e5\-4475\-9c95\-e4b57b2a84e7 | claim text = Iris at k=3 achieves silhouette 0\.459948 / claim type = performance / algorithm = KMeans / dataset = Iris / metric = silhouette / reported value = 0\.459948 / unit = Not reported / experimental settings = init = k\-means\+\+ / n init = 10 / random state = 42 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / metric = euclidean / split = full / n clusters = 3 / testable = True / missing information = None recorded / basis = reported |
| Approved | dataset version | 1 |
| Approved | algorithm | kmeans |
| Approved | hyperparameters | n clusters = 3 / init = k\-means\+\+ / n init = 10 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd |
| Approved | features | sepal length \(cm\) · sepal width \(cm\) · petal length \(cm\) · petal width \(cm\) |
| Approved | preprocessing | missing values = median / scaling = standard / encoding = one\_hot / categorical = None recorded / numeric = sepal length \(cm\) · sepal width \(cm\) · petal length \(cm\) · petal width \(cm\) / balance = none / outliers = none / remove constants = False / pca = Not reported |
| Approved | split configuration | strategy = full / test size = 0\.2 / validation size = 0\.15 / folds = 5 / random seed = 42 / group column = Not reported / time column = Not reported |
| Approved | verification tolerance | silhouette = 0\.02 |
| Approved | methodology deviations | Software versions differ from fixture\. The worker pins Python 3\.11, NumPy 2\.2\.6 and scikit\-learn 1\.5\.2\. |
| Approved | limitations | Floating point libraries, CPU and thread scheduling can affect repeatability\. · Classification reports pool held\-out predictions\. Scalar metrics use the unweighted fold mean\. |
| Dataset | Iris | 9e9a173037b493d682c174f608f9bbeb86787eb5484c3d917f50a0fefa2231f8 |
| Code | Version 1 | a88ef4ff5abcd89ed6620f1ed6076e068eb0da5ac2b862679a0bca6e95604ecc |
| Execution | Environment | python = 3\.11\.18 / machine = aarch64 / versions = numpy = 2\.2\.6 / pandas = 2\.3\.3 / scikit\-learn = 1\.5\.2 / scipy = 1\.13\.1 |
| Measured | silhouette | 0\.45994823920518646 |
| Comparison | silhouette | published = 0\.459948 / observed = 0\.45994823920518646 / signed = 2\.39205e\-07 / absolute = 2\.39205e\-07 / relative = 5\.200696600485272e\-07 / unit = native / tolerance = 0\.02 / within = True / direction = higher |
| Conditions | incompatible\_experimental\_setup | Different metric\_definition · Different preprocessing · Different software\_dependencies · Different split · Missing or ambiguous dataset · Missing or ambiguous dataset\_version · Missing or ambiguous features · Missing or ambiguous hardware · Missing or ambiguous hyperparameters · Missing or ambiguous protocol · Missing or ambiguous samples · Missing or ambiguous statistics · Missing or ambiguous target\_column · Missing or ambiguous task · Metric needs an accepted, literal source citation |
| Limits | Interpretation | Floating point libraries, CPU and thread scheduling can affect repeatability\. · Classification reports pool held\-out predictions\. Scalar metrics use the unweighted fold mean\. · No causal attribution\. Repeated runs on shared data are dependent\. No population confidence interval is inferred\. · A dataset name alone does not establish identity\. Missing evidence and unreviewed claims limit conclusions\. |
| Citation | Source · p\. 2 | Iris at k=3 achieves silhouette 0\.459948 |
| Citation | Source · p\. 1 | KMeans: init=k\-means\+\+, n\_init=10, random\_state=42, max\_iter=300, tol=0\.0001, algorithm=lloyd\. Fit |
| Citation | Source · p\. 1 | Apply StandardScaler \(with\_mean=True, with\_std=True\) to the entire unlabeled feature matrix before clustering\. |
| Citation | Source · p\. 1 | silhouette\_score\(X, predicted\_labels, metric=euclidean\) |
| Citation | Source · p\. 1 | Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers\. |
| Citation | Source · p\. 1 | Target labels are excluded from all computations\. |
| Citation | Source · p\. 1 | Runtime: Python 3\.12\.16, scikit\-learn 1\.8\.0, NumPy 2\.3\.5\. One CPU thread requested\. |
| Interpretation | Limits | Verification snapshot · inconclusive |
