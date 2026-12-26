# Phase 5 · integration and academic evaluation

[Completion report](FINAL_PROJECT_REPORT.md) · [Audit](FINAL_AUDIT.md) · [Feature matrix](FEATURE_MATRIX.md) · [Evidence](phase-5/README.md)

## Research question

Can a provenance-aware multi-agent research architecture combining hybrid retrieval, scientific knowledge graphs and controlled experiment execution improve the reliability of automated scientific-claim verification?

The primary contribution is **Confidence-Aware Multi-Agent Scientific Claim Verification using Hybrid RAG, GraphRAG and Secure Experimental Reproduction**. Here confidence describes evidence and comparability rules. It is neither a learned probability nor a reviewer score. This implementation demonstrates traceability and abstention on bounded tasks. It leaves the general research question open.

## Integration

1. The existing owner hierarchy scopes each workspace, source, chunk and claim. PDF text and checked quotations anchor the index. Retrieval may fall back when optional services are missing. The local graph and live Neo4j paths remain distinguishable.
2. Comparison and gaps share evidence. The new history unifies papers, comparisons, dataset versions, runs, studies, hypotheses and workflows with links into the specialist views. It is a chronological catalogue, separate from the complete event ledger of an individual workflow.
3. A plan connects one claim to a frozen dataset, preprocessing choices, split and template. A reviewer must authorize the fingerprint. The SQL worker rechecks it, captures process evidence and collects bounded files. A workflow can request another decision, never grant one.
4. A verification compares compatible units, method fields, tolerance and spread. The dashboard counts the latest verification on each current non-rejected claim. A hypothesis count is an inventory. Existing integer experiments and reports retain their own pages.
5. All seven publications have four representations. The versioned document is assembled on request. PDF tables paginate and use chart panels where data support them. CSV is a tabular projection. The package includes a manifest and checksums. A user must obtain the exact authorized dataset separately. Failed jobs cannot become evidence of successful reproduction.

## Validation boundaries

[Testing](TESTING.md) distinguishes controlled model responses, measured retrieval and rootless jobs. The integrated test spans source upload through a second report following paired evaluation. Human decisions on the original four public jobs apply only to their frozen batch. All new runs used synthetic reviewers in test stores. [The thirteen policy inputs](phase-5/expected.md) remain unreviewed by request. No new public benchmark, cloud inference, model fine-tuning or public deployment was performed.
