# Phase 5 evidence

All new paper and data fixtures are synthetic. The jobs, faults and measurements are real. Keep human approvals on the earlier [public batch](../BENCHMARK_RESULTS.md) separate.

- [Local extraction](local-extraction.json) records compact Ollama extraction on two synthetic PDFs in a separate disposable store.
- [Retrieval](retrieval.json) includes questions, passages and local answers. [Agent conditions](agents/) contain four comparisons.
- [Grid](grid/cycle.json), [random](random/cycle.json) and [TPE](tpe/cycle.json) each include a sibling event log, PDF and Markdown. [Regression](regression/cycle.json) is a fourth run, with a different tie-break.
- [Sample exports](reports/) include seven types × four formats and one [archive](reports/run.zip) from the regression suite. The experiment, run ZIP and optimization entries correspond to the regression cycle. The workflow and hypothesis entries show a different test case with an unevaluated proposal. Use each cycle's own JSON for a single consistent chain of identifiers, observations and approvals.
- [Rule audit](policy.json) compares unreviewed policy cases and checks the archived traces. [Workspace timings](after.json) have a [before](before.json) series. The pip and npm audit snapshots retain findings before and after dependency changes.
- [Checksums](checksums.sha256) cover the complete Phase 5 evidence directory except the checksum file itself.
- [Verification log](validation.txt) records test summaries. Run `shasum -a 256 -c checksums.sha256` here. Never execute the archived program directly.
