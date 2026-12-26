# Experiment reproduction

K\-Means Scientific Reproduction Test Laboratory · 4e0c5590-c4be-412e-9e6b-eb2c67d4d595 · 2026-12-22T09:25:01.117521+00:00 · v1

| Section | Item | Evidence and findings |
|---|---|---|
| Execution | completed | B\-Wine\-2 |
| Method | Role | baseline |
| Reported | aab0a3da\-b92b\-447d\-874a\-b7b8bce1d320 | claim text = Wine at k=2 achieves silhouette 0\.259317 / claim type = performance / algorithm = KMeans / dataset = Wine / metric = silhouette / reported value = 0\.259317 / unit = Not reported / experimental settings = init = k\-means\+\+ / n init = 10 / random state = 42 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd / scaling = standard / metric = euclidean / split = full / n clusters = 2 / testable = True / missing information = None recorded / basis = reported |
| Approved | dataset version | 1 |
| Approved | algorithm | kmeans |
| Approved | hyperparameters | n clusters = 2 / init = k\-means\+\+ / n init = 10 / max iter = 300 / tol = 0\.0001 / algorithm = lloyd |
| Approved | features | alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline |
| Approved | preprocessing | missing values = median / scaling = standard / encoding = one\_hot / categorical = None recorded / numeric = alcohol · malic\_acid · ash · alcalinity\_of\_ash · magnesium · total\_phenols · flavanoids · nonflavanoid\_phenols · proanthocyanins · color\_intensity · hue · od280/od315\_of\_diluted\_wines · proline / balance = none / outliers = none / remove constants = False / pca = Not reported |
| Approved | split configuration | strategy = full / test size = 0\.2 / validation size = 0\.15 / folds = 5 / random seed = 42 / group column = Not reported / time column = Not reported |
| Approved | verification tolerance | silhouette = 0\.02 |
| Approved | methodology deviations | Software versions differ from fixture\. The worker pins Python 3\.11, NumPy 2\.2\.6 and scikit\-learn 1\.5\.2\. |
| Approved | limitations | Floating point libraries, CPU and thread scheduling can affect repeatability\. · Classification reports pool held\-out predictions\. Scalar metrics use the unweighted fold mean\. |
| Dataset | Wine | 380c9275f43fdaeada5c66ef9c7a6e70bb36b6516570c81622e4ab99546366af |
| Code | Version 1 | f90c7345336bb237d2e0a2643d9d8e48e818de51ef40fddc067f475891bccb2c |
| Execution | Environment | python = 3\.11\.18 / machine = aarch64 / versions = numpy = 2\.2\.6 / pandas = 2\.3\.3 / scikit\-learn = 1\.5\.2 / scipy = 1\.13\.1 |
| Measured | silhouette | 0\.25931695553182543 |
| Comparison | silhouette | published = 0\.259317 / observed = 0\.25931695553182543 / signed = \-4\.4468e\-08 / absolute = 4\.4468e\-08 / relative = \-1\.7148123725016098e\-07 / unit = native / tolerance = 0\.02 / within = True / direction = higher |
| Conditions | incompatible\_experimental\_setup | Different metric\_definition · Different preprocessing · Different software\_dependencies · Different split · Missing or ambiguous dataset · Missing or ambiguous dataset\_version · Missing or ambiguous features · Missing or ambiguous hardware · Missing or ambiguous hyperparameters · Missing or ambiguous protocol · Missing or ambiguous samples · Missing or ambiguous statistics · Missing or ambiguous target\_column · Missing or ambiguous task · Metric needs an accepted, literal source citation |
| Limits | Interpretation | Floating point libraries, CPU and thread scheduling can affect repeatability\. · Classification reports pool held\-out predictions\. Scalar metrics use the unweighted fold mean\. · No causal attribution\. Repeated runs on shared data are dependent\. No population confidence interval is inferred\. · A dataset name alone does not establish identity\. Missing evidence and unreviewed claims limit conclusions\. |
| Citation | Source · p\. 2 | Wine at k=2 achieves silhouette 0\.259317 |
| Citation | Source · p\. 1 | KMeans: init=k\-means\+\+, n\_init=10, random\_state=42, max\_iter=300, tol=0\.0001, algorithm=lloyd\. Fit |
| Citation | Source · p\. 1 | Apply StandardScaler \(with\_mean=True, with\_std=True\) to the entire unlabeled feature matrix before clustering\. |
| Citation | Source · p\. 1 | silhouette\_score\(X, predicted\_labels, metric=euclidean\) |
| Citation | Source · p\. 1 | Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers\. |
| Citation | Source · p\. 1 | Target labels are excluded from all computations\. |
| Citation | Source · p\. 1 | Runtime: Python 3\.12\.16, scikit\-learn 1\.8\.0, NumPy 2\.3\.5\. One CPU thread requested\. |
| Interpretation | Limits | Verification snapshot · inconclusive |
