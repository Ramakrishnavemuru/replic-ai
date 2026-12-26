# Presentation · 20 slides

| Slide | Point to make | Visual or demonstration |
|---|---|---|
| 1 | ReplicAI Lab and the reliability question | Show one claim with its source |
| 2 | A matching score can hide different methods | Wine k = 3, 0.559582 against 0.57 |
| 3 | Evidence becomes hard to follow across tools | Trace one source page to a run |
| 4 | Existing retrieval and verification work | Contrast the tasks in the literature survey |
| 5 | One workspace holds independent records | [Overview](../phase-5/overview.png) |
| 6 | Evaluate retrieval, decisions, completion and cost separately | Research objectives table |
| 7 | Keep SQL authoritative and jobs isolated | [Architecture](../diagrams/01-system-architecture.md) |
| 8 | Compare six search methods and a no-context answer | Reranked recall .9167 against .7500 hybrid |
| 9 | Graph evidence must resolve to a page | [Graph schema](../diagrams/08-scientific-graph-schema.md) |
| 10 | Conflicting numbers prompt a methods review | Synthetic reports of 94% and 87% |
| 11 | Inspect the dataset before proposing any work | 40 rows, class counts 30 and 10 |
| 12 | Freeze the split, code, image and tolerance | [Example archive](../phase-5/reports/run.zip) |
| 13 | Numerical tolerance cannot settle missing methodology | Four inconclusive public comparisons |
| 14 | Supervisor, nine roles and private MCP sessions | 37 stages and 74 calls in one cycle |
| 15 | A failed job stays visible | 20 neighbors, 16 training rows, fresh review for five |
| 16 | Validation ties and paired tests | All 6/7, zero paired gain |
| 17 | Compare completion and cost | 1/2 in three controls and 2/2 with retry |
| 18 | Show the audit and reproducibility boundary | Eight distinct outstanding Python advisory IDs |
| 19 | Identify what still needs independent evidence | Unreviewed labels, reused test, no external release |
| 20 | Close with the decision the evidence supports | Traceable software demonstration, reliability still open |

Use the [measured chart data](chart-data.csv), [retrieval results](../phase-5/retrieval.json), [cycle](../phase-5/grid/cycle.json) and [public table](../BENCHMARK_RESULTS.md). Label the fixture and recorded timestamp. The speaker should identify controlled model responses and reviewer fixtures. Human agreement, fresh independent test scores, significance and production capacity are unavailable.
