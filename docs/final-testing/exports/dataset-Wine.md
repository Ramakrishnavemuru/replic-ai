# Dataset intelligence

K\-Means Scientific Reproduction Test Laboratory · 1c413fd4-01f9-4d06-9508-0bd0a451ae78 · 2026-12-22T09:24:57.898515+00:00 · v1

| Section | Item | Evidence and findings |
|---|---|---|
| Dataset | Wine | Version 1 |
| Source | SHA\-256 | 380c9275f43fdaeada5c66ef9c7a6e70bb36b6516570c81622e4ab99546366af |
| Profile | rows | 178 |
| Profile | features | 13 |
| Profile | missing rows | 0 |
| Profile | duplicates | 0 |
| Profile | distribution | None recorded |
| Profile | quality | None recorded |
| Profile | leakage | None recorded |
| Profile | recommendations | Verify the unit of observation and any preprocessing done before upload\. · Inspect outliers before choosing robust scaling or training\-only clipping\. |
| Feature | alcohol | type = numeric / unique = 126 / missing = 0 / mean = 13\.00061797752809 / std = 0\.8118265380058575 / min = 11\.03 / max = 14\.83 / iqr outliers = 0 |
| Feature | malic\_acid | type = numeric / unique = 133 / missing = 0 / mean = 2\.3363483146067416 / std = 1\.1171460976144627 / min = 0\.74 / max = 5\.8 / iqr outliers = 3 |
| Feature | ash | type = numeric / unique = 79 / missing = 0 / mean = 2\.3665168539325845 / std = 0\.27434400906081485 / min = 1\.36 / max = 3\.23 / iqr outliers = 3 |
| Feature | alcalinity\_of\_ash | type = numeric / unique = 63 / missing = 0 / mean = 19\.49494382022472 / std = 3\.339563767173505 / min = 10\.6 / max = 30\.0 / iqr outliers = 4 |
| Feature | magnesium | type = numeric / unique = 53 / missing = 0 / mean = 99\.74157303370787 / std = 14\.282483515295665 / min = 70\.0 / max = 162\.0 / iqr outliers = 4 |
| Feature | total\_phenols | type = numeric / unique = 97 / missing = 0 / mean = 2\.295112359550562 / std = 0\.6258510488339893 / min = 0\.98 / max = 3\.88 / iqr outliers = 0 |
| Feature | flavanoids | type = numeric / unique = 132 / missing = 0 / mean = 2\.0292696629213487 / std = 0\.9988586850169467 / min = 0\.34 / max = 5\.08 / iqr outliers = 0 |
| Feature | nonflavanoid\_phenols | type = numeric / unique = 39 / missing = 0 / mean = 0\.3618539325842696 / std = 0\.12445334029667937 / min = 0\.13 / max = 0\.66 / iqr outliers = 0 |
| Feature | proanthocyanins | type = numeric / unique = 101 / missing = 0 / mean = 1\.5908988764044945 / std = 0\.5723588626747613 / min = 0\.41 / max = 3\.58 / iqr outliers = 2 |
| Feature | color\_intensity | type = numeric / unique = 132 / missing = 0 / mean = 5\.058089882022472 / std = 2\.318285871822413 / min = 1\.28 / max = 13\.0 / iqr outliers = 4 |
| Feature | hue | type = numeric / unique = 78 / missing = 0 / mean = 0\.9574494382022471 / std = 0\.22857156582982338 / min = 0\.48 / max = 1\.71 / iqr outliers = 1 |
| Feature | od280/od315\_of\_diluted\_wines | type = numeric / unique = 122 / missing = 0 / mean = 2\.6116853932584267 / std = 0\.7099904287650504 / min = 1\.27 / max = 4\.0 / iqr outliers = 0 |
| Feature | proline | type = numeric / unique = 121 / missing = 0 / mean = 746\.8932584269663 / std = 314\.9074742768491 / min = 278\.0 / max = 1680\.0 / iqr outliers = 0 |
| Interpretation | Limits | Missing values by feature are percentages\. Check leakage and sampling before fitting\. |
