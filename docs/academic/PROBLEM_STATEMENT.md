# Problem statement

A reported accuracy or silhouette score is conditional on data version, preprocessing, model, split, metric and software. Extracting the number alone loses information needed to compare procedures. A correctly repeated number can therefore support a false conclusion.

The [Wine case](../BENCHMARK_RESULTS.md) illustrates the ambiguity. At three clusters the observed silhouette was 0.559582 against a reported 0.57. The absolute difference is smaller than 0.02, but the corresponding feature treatment and initialization are unresolved. The software must show both the small difference and why it is insufficient.

The engineering problem is to preserve that context across ingestion, retrieval, experiment design, execution and publication while preventing untrusted text or plausible model output from acting as authorization. The scientific problem is to measure when the evidence justifies a conclusion, including an explicit decision to abstain.
