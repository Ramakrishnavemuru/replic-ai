# Optimization protocol

Select a completed reproduction in **Optimization Lab**. Choose a registered metric, trial and worker-second limits, seed and sampler. The optional editor takes a list of candidates. Each entry can select a compatible algorithm, bounded hyperparameters, a subset of the baseline features, scaling and class balance. The service validates the full candidate before offering it for approval. For example, a tree study can use the following list.

```json
[{"hyperparameters":{"max_depth":3}},{"hyperparameters":{"max_depth":7},"scaling":"robust"}]
```

The default is at most ten trials plus a separate validation control. Adapter definitions cover logistic solver and penalty compatibility, SVM kernel and degree, tree and forest controls, neighbors, XGBoost on the extended image, linear models and K-means. The explicit search space supports up to 40 distinct candidate entries. The smallest applicable limit wins. ANN, DBSCAN, agglomerative clustering and grouped, temporal or cross-validation baselines need additional validation protocols and are refused.

## Selection integrity

For independent supervised holdouts, validation mounts only the original training rows. The original validation and test partitions are omitted. An inner seeded split uses 80 percent for fitting and 20 percent for validation, stratifying classification. Preprocessing fits on training rows only. The worker recomputes the projected bytes and checks their hash. Trial bundles contain the same development rows. An inductive K-means adapter reserves a new outer 20 percent for exploratory evaluation and predicts on held-out rows. The original full-data run saw those records. Cluster labels cannot be selected as features and adjusted Rand is excluded as an optimization target.

Each candidate and the control get an immutable snapshot, with a single digest over the study scope. One job runs at a time. The predeclared objective uses the metric's natural direction. Optuna JournalStorage reads and appends JSON journal segments in the SQL trial records, atomically with the workflow. Grid, seeded random and TPE use categorical indices over the frozen configurations. Repeated proposals use an unused registered entry. A trial is never silently resubmitted. Single-fit adapters have no intermediate reports, so no pruning is performed. Per-parameter importance would be misleading with a single categorical arm variable. The UI exposes configurations, the complete trial ledger and validation, runtime and memory plots.

The best observed candidate is selected on validation. The tie-break uses lowest measured CPU time, which can vary between runs. A separate approval gates final evaluation. No validation gain is reported as such. Relative improvement is omitted for a zero control. The original test set was used for baseline evaluation and is unavailable to the optimization objective. Subsequent final performance remains exploratory. Trials, final results and hypothesis arms cannot enter reproduction cohorts.

