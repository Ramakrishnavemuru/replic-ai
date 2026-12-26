# Dataset intelligence

In Dataset Library choose a workspace, optionally select a paper and testable claim, then register a file or review an approved source. New versions preserve the original bytes. Archive hides data from active selection and blocks new approval. Restore before rerunning a referenced plan. Delete removes unused versions together. Plans referencing a version protect the entire dataset. Deleting a workspace cascades to all its records after active executions finish.

## Input and storage

- Upload UTF-8 CSV or TSV with headers, JSON arrays of flat objects, one flat object per JSONL line or supported primitive Parquet tables. Use consistent unique printable headers, one target name for supervised work and no nested fields. Parquet supports scalar numeric, boolean and string fields. Extension objects, complex schemas, binary payloads, large row-group metadata and executable serialization are outside the supported contract. Images and archives are unsupported.
- Two parser slots, 12 MB per file, 30,000 rows, 100 columns, 600,000 cells and 35 seconds by default. See `.env.example`. Parsing runs in a fixed isolated Python subprocess with a restricted environment and time limit. It is not a hardened container. Run the ingestion service in a resource-constrained environment when handling untrusted tenants. Compressed and complex inputs still pose parser and resource risks.
- Original bytes and a normalized JSON table live in deferred SQL binary columns behind authenticated endpoints. The profile, source and checksums travel with each immutable version. SQL storage is suitable for bounded tables. Large data would require external object storage. The original download is byte-preserving and may contain spreadsheet formulas. Treat it as untrusted.
- Approved catalog entries cover local sklearn Iris, Wine, breast cancer, diabetes and digits, and UCI red wine quality via the existing public-address-only downloader. UCI semicolons are normalized to CSV during acquisition. Catalog matches show name similarity, source versions, descriptions and reported references. Check availability, terms and exact dataset release before import. The library version of sklearn alone does not establish the source dataset edition. No automatic substitution, authenticated third-party account, OpenML, Kaggle or Hugging Face download path is enabled.

## Diagnostics

The profile includes row and feature counts, inferred types, memory, distinct and missing values, missing patterns, duplicate records, repeated features, numeric summaries, quartiles, variance, skewness, histograms, IQR and three-standard-deviation outlier counts, Pearson correlation, class counts and imbalance. Empty, question mark, null, NA, N/A, NaN, none, missing and double dash tokens are interpreted as missing without regard to case. Confirm these semantics before using coded categories. Select columns for detail. The heatmap shows up to 25 numeric columns at a time. Use the filter or JSON for the rest.

Warnings cover empty, near-constant, high-cardinality and redundant fields, case variations, mixed values, implausible negative measurements and inconsistent dates. Numeric and categorical inference can be wrong. Outliers remain unless the reviewer chooses a training-only treatment. Source aliases and similarity scores do not certify identity.

## Leakage review

The profile checks exact copies of the label, possible categorical proxies, identifier names, possible temporal or future fields, repeated features and strong target correlations. A correlation magnitude of at least 0.95 is a warning. The split service also checks whole rows and identifier values across training, validation and test partitions for every fold. Direct target input, exact target copies, exact cross-partition rows and repeated detected entity IDs block generation. Remove affected features, derive an explicitly deduplicated table or split by group. Identical input combinations can be legitimate and are highlighted for review.

Approval acknowledges the frozen warnings. It cannot override a critical finding. Prior preprocessing, hidden dependencies, target availability and future information often require a person to inspect the data collection process. A clean profile cannot prove independence. Download JSON, CSV, Markdown or PDF. Very large reports can exceed the PDF row limit.
