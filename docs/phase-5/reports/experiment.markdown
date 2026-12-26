# Experiment reproduction

Reproduction tests · ff76aa2e-c069-4bb4-b9b3-60af8d7a85e7 · 2026-12-21T11:28:01.955345+00:00 · v1

| Section | Item | Evidence and findings |
|---|---|---|
| Execution | completed | Research · repair 1 |
| Method | Role | repair |
| Reported | 96653e31\-7cb7\-4e9d\-b0be\-cdf8ae4b79be | claim text = The synthetic classifier achieved 94% accuracy on Example Set\. / claim type = performance / algorithm = Synthetic classifier / dataset = Example Set / metric = accuracy / reported value = 94\.0 / unit = percent / experimental settings = None recorded / testable = True / missing information = Dataset version / basis = reported |
| Approved | dataset version | 1 |
| Approved | algorithm | knn |
| Approved | hyperparameters | n neighbors = 5 |
| Approved | features | x · z |
| Approved | preprocessing | missing values = median / scaling = standard / encoding = one\_hot / categorical = None recorded / numeric = x · z / balance = under / outliers = none / remove constants = False / pca = Not reported |
| Approved | split configuration | strategy = stratified / test size = 0\.2 / validation size = 0\.15 / folds = 5 / random seed = 42 / group column = Not reported / time column = Not reported |
| Approved | verification tolerance | accuracy = 0\.02 / balanced accuracy = 0\.02 |
| Approved | methodology deviations | Algorithm differs or is not reported\. Treat as an approximation\. · KNN neighborhood changed after failed training\. New experimental configuration\. |
| Approved | limitations | Floating point libraries, CPU and thread scheduling can affect repeatability\. · Classification reports pool held\-out predictions\. Scalar metrics use the unweighted fold mean\. |
| Dataset | Example Set | be3ba23b6bd134667d9bb35b93833d6c1c77efd669a7733aa9d6eea7282d77ff |
| Code | Version 1 | e309c9d094c1a608bba5ca4e7e3018f0238e683b94050a3fb58c13c71ebb8df5 |
| Execution | Environment | python = 3\.11\.18 / machine = aarch64 / versions = numpy = 2\.2\.6 / pandas = 2\.3\.3 / scikit\-learn = 1\.5\.2 / scipy = 1\.13\.1 |
| Measured | accuracy | 1\.0 |
| Measured | balanced\_accuracy | 1\.0 |
| Comparison | accuracy | published = 94\.0 / observed = 100\.0 / signed = 6\.0 / absolute = 6\.0 / relative = 0\.06382978723404255 / unit = percentage points / tolerance = 2\.0 / within = False / direction = higher |
| Conditions | insufficient\_information | Different random\_seed · Missing or ambiguous algorithm · Missing or ambiguous dataset\_version · Missing or ambiguous features · Missing or ambiguous hardware · Missing or ambiguous hyperparameters · Missing or ambiguous metric\_definition · Missing or ambiguous preprocessing · Missing or ambiguous protocol · Missing or ambiguous samples · Missing or ambiguous software\_dependencies · Missing or ambiguous split · Missing or ambiguous statistics · Missing or ambiguous target\_column · Missing or ambiguous task · Metric needs an accepted, literal source citation · Outside the predefined absolute tolerance\. One run cannot establish contradiction\. |
| Limits | Interpretation | Floating point libraries, CPU and thread scheduling can affect repeatability\. · Classification reports pool held\-out predictions\. Scalar metrics use the unweighted fold mean\. · No causal attribution\. Repeated runs on shared data are dependent\. No population confidence interval is inferred\. · A dataset name alone does not establish identity\. Missing evidence and unreviewed claims limit conclusions\. |
| Citation | Source · p\. 2 | The synthetic classifier achieved 94% accuracy on Example Set\. |
| Interpretation | Limits | Verification snapshot · inconclusive |
