# Dataset intelligence

K\-Means Scientific Reproduction Test Laboratory · 25c14bbf-5a3c-414b-af44-0a7b0e7072d0 · 2026-12-22T09:24:57.859758+00:00 · v1

| Section | Item | Evidence and findings |
|---|---|---|
| Dataset | issues | Version 1 |
| Source | SHA\-256 | 8e63ac839707f772b146999dc909f46f70a473d1c8596ac2e3e7803022ea634c |
| Profile | rows | 50 |
| Profile | features | 2 |
| Profile | missing rows | 1 |
| Profile | duplicates | 42 |
| Profile | distribution | counts = label = 0 / count = 48 / percent = 96\.0 · label = 1 / count = 2 / percent = 4\.0 / majority = 0 / minority = 1 / imbalance ratio = 24\.0 / classes = 2 |
| Profile | quality | None recorded |
| Profile | leakage | title = Identical to target / columns = copy / records = 50 / evidence = Every value matches the target / recommendation = Exclude before modeling / basis = confirmed / severity = critical / review status = pending · title = Strong target association / columns = label · copy / records = 50 / evidence = Pearson r = 1\.0000 / recommendation = Check for proxies\. Correlation alone does not prove leakage / basis = potential / severity = warning / review status = pending · title = Repeated features / columns = None recorded / records = 42 / evidence = Multiple records have identical inputs / recommendation = Check source independence before splitting / basis = potential / severity = warning / review status = pending |
| Profile | recommendations | Verify the unit of observation and any preprocessing done before upload\. · Fit imputation on training rows only\. Resolve missing labels before splitting\. · Investigate duplicate records before removal\. · Consider balanced accuracy, macro F1 and stratified splitting\. · Inspect outliers before choosing robust scaling or training\-only clipping\. |
| Feature | value | type = numeric / unique = 5 / missing = 1 / mean = 1\.8979591836734695 / std = 1\.432435250997168 / min = 0\.0 / max = 4\.0 / iqr outliers = 0 |
| Feature | copy | type = numeric / unique = 2 / missing = 0 / mean = 0\.04 / std = 0\.1979486637221574 / min = 0\.0 / max = 1\.0 / iqr outliers = 2 |
| Feature | label | type = numeric / unique = 2 / missing = 0 / mean = 0\.04 / std = 0\.1979486637221574 / min = 0\.0 / max = 1\.0 / iqr outliers = 2 |
| Interpretation | Limits | Missing values by feature are percentages\. Check leakage and sampling before fitting\. |
