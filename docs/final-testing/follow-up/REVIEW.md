# Requested scope for isolated acceptance tests

Only the named automated fixture tests below, once each, in fresh disposable accounts and stores. The [source hashes and limits](review.json) bind the test definitions. Each test builds its synthetic plans dynamically with fresh IDs. The existing automated fixture owners exercise the application's normal reviews for these test operations, including separate gates for modified code, validation, final evaluation and paired evaluation. This is advance authorization for automated test fixtures only. No user workspace decisions, public reproduction, broad objective, new research hypothesis, extra attempt or deployment is included.

Each job gets one CPU, 64 processes, no network, no additional privileges, a read-only root and UID 65534 in a disposable rootless Podman VM. The laboratory has 768 MiB and 90 s per job. The legacy image has 512 MiB and 70 s. No code from papers or models is executed.

## Group A · at most 22 model jobs plus three non-training checks

* [Laboratory tests](../../../backend/tests/test_laboratory.py) include 20 test_live cases using 40 synthetic rows with one feature, seed 42 and tolerance 0.02. Classification accuracy covers decision tree, logistic regression, random forest, SVM, KNN, Gaussian NB, gradient boosting, ANN and XGBoost. Regression RMSE covers linear, ridge, lasso, random forest, decision tree, gradient boosting, SVR and ANN. Clustering silhouette covers K-means, DBSCAN and agglomerative. ANN uses a validation split. Clustering uses all rows. Other classification uses stratified folds and other regression uses a random split.
* One 60-row synthetic logistic regression fold-isolation test with three stratified folds, missingness, scaling, one-hot encoding and training-only undersampling. Accuracy, PR AUC and macro F1 tolerance 0.01.
* One [legacy classifier test](../../../backend/tests/test_podman.py) on bundled Iris using the fixed logistic regression template for the synthetic example. The test checks approval invalidation after a comment edit and only runs the reviewed version once.
* The fixed runtime test inspects the configured limits and tests cancellation and timeout with two sleepers. It fits no models.

## Group B · at most 22 synthetic jobs

* [Backend complete cycle](../../../backend/tests/test_agents.py) uses a 40-row KNN fixture, an intended failure at 20 neighbors followed by five neighbors, one validation control and three neighbor candidates (1, 3, 7), one exploratory final evaluation and a paired hypothesis control and treatment at seeds 42 and 43. Eleven jobs including the planned failure.
* The standalone K-means test uses 80 synthetic rows with two features, no scaling, k = 2, silhouette tolerance 0.02. The study uses a validation control, one k = 3 random-initialized candidate (three initializations and max_iter 100) and one final evaluation. Four jobs.
* [Browser cycle](../../../frontend/acceptance/cycle.spec.ts) uses a separate 40-row KNN fixture with the intended failure and revision, one control, the three fixed neighbor candidates and one final evaluation. It rejects the paired hypothesis gate. Seven jobs.

These are software acceptance fixtures. Neither group evaluates the two-paper scaling hypothesis. No previous approval transfers to this run.
