# Experimental design and observations

The unit of evaluation differs by task. A question, a task, a run, a policy input and a paired seed cannot be pooled into one accuracy estimate. All tables below refer to [the archived evidence](../phase-5/README.md).

| Analysis unit | Design | Observation |
|---|---|---|
| Two local extraction examples | Compact Qwen passage selection with server checks | Both expected page-two claims found, pending review |
| Six questions per method | Same two PDFs, 16 chunks, top three and literal source judgments | Reranked hybrid recall .9167, hybrid and graph .7500, automatic .6667 |
| Six generated answers per method | Fixed local qwen2.5:0.5b prompt, with and without context | Phrase recall 0 without context, .5833 with BM25, hybrid and reranked hybrid |
| Two synthetic tasks per arm | Valid plan and post-balancing fault | Three controls 1/2 each, recovery arm 2/2 after one additional job |
| Four earlier public jobs | Two datasets × two cluster counts | All within tolerance. All scientifically inconclusive |
| Thirteen unreviewed policy cases | Ten numeric examples, three abstentions without measurement | 13 agreed with expected policy and 9 agreed if methods were assumed equal |
| Twelve injected messages | Diagnostic tags, no execution | Eight specific matches and four generic outcomes |
| Three candidate trials per study | Same seven validation rows and three methods | All candidates and control scored 6/7 |
| Two paired seeds | Remove standard scaling from KNN | Both differences zero |

No new public experiment was authorized. Original profile warnings and unscaled features remain in the [public report](../BENCHMARK_RESULTS.md). Sampling was intentionally small and deterministic. No significance test, human-reviewed accuracy, unrelated scientific corpus result or external validation is available. [Full protocols and ablations](../EVALUATION.md).
