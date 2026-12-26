# Dataset intelligence

K\-Means Scientific Reproduction Test Laboratory · 65de1234-7c92-4707-99ee-3b20cb4db65a · 2026-12-22T09:24:57.948398+00:00 · v1

| Section | Item | Evidence and findings |
|---|---|---|
| Dataset | Iris | Version 1 |
| Source | SHA\-256 | 9e9a173037b493d682c174f608f9bbeb86787eb5484c3d917f50a0fefa2231f8 |
| Profile | rows | 150 |
| Profile | features | 4 |
| Profile | missing rows | 0 |
| Profile | duplicates | 1 |
| Profile | distribution | None recorded |
| Profile | quality | Redundant features may include petal width \(cm\) and petal length \(cm\) |
| Profile | leakage | title = Repeated features / columns = None recorded / records = 1 / evidence = Multiple records have identical inputs / recommendation = Check source independence before splitting / basis = potential / severity = warning / review status = pending |
| Profile | recommendations | Verify the unit of observation and any preprocessing done before upload\. · Investigate duplicate records before removal\. · Inspect outliers before choosing robust scaling or training\-only clipping\. |
| Feature | sepal length \(cm\) | type = numeric / unique = 35 / missing = 0 / mean = 5\.843333333333334 / std = 0\.828066127977863 / min = 4\.3 / max = 7\.9 / iqr outliers = 0 |
| Feature | sepal width \(cm\) | type = numeric / unique = 23 / missing = 0 / mean = 3\.0573333333333337 / std = 0\.4358662849366982 / min = 2\.0 / max = 4\.4 / iqr outliers = 4 |
| Feature | petal length \(cm\) | type = numeric / unique = 43 / missing = 0 / mean = 3\.7580000000000005 / std = 1\.7652982332594662 / min = 1\.0 / max = 6\.9 / iqr outliers = 0 |
| Feature | petal width \(cm\) | type = numeric / unique = 22 / missing = 0 / mean = 1\.1993333333333336 / std = 0\.7622376689603465 / min = 0\.1 / max = 2\.5 / iqr outliers = 0 |
| Interpretation | Limits | Missing values by feature are percentages\. Check leakage and sampling before fitting\. |
