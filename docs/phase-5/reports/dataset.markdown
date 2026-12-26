# Dataset intelligence

Reproduction tests · 97c7d4ca-430d-4fdf-b9e2-1ff63c435405 · 2026-12-21T11:30:53.729589+00:00 · v1

| Section | Item | Evidence and findings |
|---|---|---|
| Dataset | Example Set | Version 1 |
| Source | SHA\-256 | be3ba23b6bd134667d9bb35b93833d6c1c77efd669a7733aa9d6eea7282d77ff |
| Profile | rows | 40 |
| Profile | features | 2 |
| Profile | missing rows | 0 |
| Profile | duplicates | 0 |
| Profile | distribution | counts = label = 0 / count = 30 / percent = 75\.0 · label = 1 / count = 10 / percent = 25\.0 / majority = 0 / minority = 1 / imbalance ratio = 3\.0 / classes = 2 |
| Profile | quality | None recorded |
| Profile | leakage | None recorded |
| Profile | recommendations | Verify the unit of observation and any preprocessing done before upload\. · Consider balanced accuracy, macro F1 and stratified splitting\. · Inspect outliers before choosing robust scaling or training\-only clipping\. |
| Feature | x | type = numeric / unique = 40 / missing = 0 / mean = 19\.5 / std = 11\.69045194450012 / min = 0\.0 / max = 39\.0 / iqr outliers = 0 |
| Feature | z | type = numeric / unique = 23 / missing = 0 / mean = 11\.225 / std = 6\.844378190932527 / min = 0\.0 / max = 22\.0 / iqr outliers = 0 |
| Feature | y | type = numeric / unique = 2 / missing = 0 / mean = 0\.25 / std = 0\.4385290096535146 / min = 0\.0 / max = 1\.0 / iqr outliers = 10 |
| Interpretation | Limits | Missing values by feature are percentages\. Check leakage and sampling before fitting\. |
