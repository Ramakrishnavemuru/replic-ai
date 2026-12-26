# Research hypothesis

K\-Means Scientific Reproduction Test Laboratory · 030aa041-669e-4efe-a04d-275693af3d16 · 2026-12-22T09:24:57.233379+00:00 · v1

| Section | Item | Evidence and findings |
|---|---|---|
| Workflow | completed | Investigate how changing feature scaling changes the rank of K\-means cluster counts on Iris and Wine\. |
| Proposed | title | Effect of scaling on silhouette |
| Proposed | research question | Does scaling change the ranking of cluster counts by within\-space silhouette for KMeans on Iris, Wine? |
| Proposed | research gap ids | None recorded |
| Proposed | supporting paper ids | 1 · 2 |
| Proposed | supporting experiment ids | None recorded |
| Proposed | null hypothesis | The ordering of the prespecified cluster counts is unchanged by scaling for each dataset\. |
| Proposed | alternative hypothesis | At least one dataset shows a reversal of the within\-space ranking under scaling\. |
| Proposed | independent variables | scaling · cluster count |
| Proposed | dependent variables | within\-representation silhouette rank |
| Proposed | control variables | dataset version · feature columns · rows · initialization rule · paired seeds · other K\-means settings |
| Proposed | required resources | Two isolated single\-CPU jobs per seed · Compatible dataset and a completed baseline |
| Proposed | proposed experiment | baseline id = Not reported / algorithm = KMeans / variable = scaling / control = none / treatment = standard / metric = silhouette / direction = rank reversal / protocol = Compare prespecified cluster counts within each representation on the same rows\. Repeat over paired seeds\. Proposed only\. |
| Proposed | success criteria | Register cluster counts and new paired seeds before testing\. Require a rank reversal in a majority of paired seeds for at least one dataset\. Record ties separately\. |
| Proposed | novelty status | not\_independently\_verified |
| Proposed | limitations | This is a proposed contrast\. Sources motivate investigation only\. · Shared data, post\-selection and dependent seeds limit inference\. No significance or novelty claim\. · Silhouette values from different feature spaces cannot establish model superiority\. Confirmatory testing requires new observations and a separately reviewed multi\-arm design\. |
| Proposed | feasibility | low |
| Registered | Design | None recorded |
| Observed | Evaluation | Not evaluated |
| Citation | K\-Means Clustering on Raw Iris and Wine Features · p\. 2 | Iris at k=2 achieves silhouette 0\.681046 |
| Citation | K\-Means Clustering on Raw Iris and Wine Features · p\. 2 | Wine at k=3 achieves silhouette 0\.571138 |
| Citation | Feature Standardization and K\-Means Clustering on Iris and Wine · p\. 2 | Iris at k=2 achieves silhouette 0\.581750 |
| Citation | Feature Standardization and K\-Means Clustering on Iris and Wine · p\. 2 | Wine at k=3 achieves silhouette 0\.284859 |
| Citation | K\-Means Clustering on Raw Iris and Wine Features · p\. 1 | 2\. Data and preparation Use the feature matrix returned by scikit\-learn loaders load\_iris\(\) and load\_wine\(\)\. Target labels are excluded from all computations\. Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers\. Dataset Rows Features Duplicate feature rows Missing cells Iris 150 4 1 0 Wine 178 13 0 0 Do not apply scaling, normalization or any other transformation\. Compute Euclidean distances in the original feature space\. Different feature units may dominate distance calculations, especially on Wine\. |
| Citation | Feature Standardization and K\-Means Clustering on Iris and Wine · p\. 1 | 2\. Data and preparation Use the feature matrix returned by scikit\-learn loaders load\_iris\(\) and load\_wine\(\)\. Target labels are excluded from all computations\. Use all rows and all feature columns; do not shuffle, split, deduplicate, impute or remove outliers\. Dataset Rows Features Duplicate feature rows Missing cells Iris 150 4 1 0 Wine 178 13 0 0 Apply StandardScaler \(with\_mean=True, with\_std=True\) to the entire unlabeled feature matrix before clustering\. Compute silhouette in this same transformed space\. |
| Citation | K\-Means Clustering on Raw Iris and Wine Features · p\. 1 | Abstract This controlled software benchmark investigates K\-means clustering on the bundled Iris and Wine datasets using raw feature space\. Two cluster counts \(k = 2 and k = 3\) are evaluated with the Euclidean silhouette coefficient\. The experiment uses deterministic initialization settings and excludes ground\-truth class labels\. Iris: k = 2 yields the higher silhouette score \(0\.681046\) among the two settings tested\. Wine: k = 2 yields the higher silhouette score \(0\.656854\) among the two settings tested\. |
| Citation | Feature Standardization and K\-Means Clustering on Iris and Wine · p\. 1 | Abstract This controlled software benchmark investigates K\-means clustering on the bundled Iris and Wine datasets using standardized feature space\. Two cluster counts \(k = 2 and k = 3\) are evaluated with the Euclidean silhouette coefficient\. The experiment uses deterministic initialization settings and excludes ground\-truth class labels\. Iris: k = 2 yields the higher silhouette score \(0\.581750\) among the two settings tested\. Wine: k = 3 yields the higher silhouette score \(0\.284859\) among the two settings tested\. |
| Citation | Feature Standardization and K\-Means Clustering on Iris and Wine · p\. 1 | REPLICAI LAB / TEST FIXTURE B Feature Standardization and K\-Means Clustering on Iris and Wine RESEARCH\-STYLE TEST FIXTURE B \| Standardized feature space \| 22 December 2026 Status: Generated specifically to test ReplicAI Lab\. This is not a published or peer\-reviewed paper\. Results below were computed for this fixture, not taken from external literature\. |
| Citation | K\-Means Clustering on Raw Iris and Wine Features · p\. 1 | REPLICAI LAB / TEST FIXTURE A K\-Means Clustering on Raw Iris and Wine Features RESEARCH\-STYLE TEST FIXTURE A \| Raw feature space \| 22 December 2026 Status: Generated specifically to test ReplicAI Lab\. This is not a published or peer\-reviewed paper\. Results below were computed for this fixture, not taken from external literature\. |
| Interpretation | Limits | Proposals are exploratory\. Source references establish motivation only\. |
