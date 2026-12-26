# Results and discussion

Reranking found more relevant chunks and took longer. It did not improve the target phrase metric over hybrid retrieval on this sample. The graph route changed order and costs without increasing recall. This separates ranking gains from downstream answer quality. Six questions cannot identify a universal retrieval strategy.

The approval-gated correction completed one task where the controls stopped. Its extra execution increased cost. The fault also shows that static checks can pass before a data-dependent training constraint fails. CPU-based tie resolution changed the selected k in a repeated grid study without changing validation accuracy. Stability deserves its own evaluation.

## Hypothesis rubric

Qualitative assessment by the assistant against the [registered grid design](../phase-5/grid/cycle.json), with [automated reference checks](../phase-5/policy.json). No human or independent model ratings were collected. Repeated runs of this design are one example.

| Criterion | Assessment | Evidence or qualification |
|---|---|---|
| Scientific relevance | Plausible | Scaling can change neighbor distances. Relevance to the original paper's unspecified model is uncertain |
| Supporting evidence | Partial | Two synthetic sources and a measured KNN baseline motivate inquiry. Neither paper establishes the proposed effect |
| Question clarity | Explicit | Does removing standard scaling increase mean accuracy? |
| Testability | Explicit | Null of no mean gain against positive mean gain on complete paired seeds |
| Feasibility | Demonstrated locally | Four authorized jobs completed under fixture decisions |
| Variables | Defined | Scaling is the intervention and accuracy the outcome |
| Controls | Registered | Same version, features, within-pair split, algorithm, other preprocessing and hyperparameters |
| Metrics | Limited | Accuracy is interpretable, but the 30/10 imbalance and ceiling scores reduce sensitivity |
| Method validity | Exploratory | Only two dependent seeds on reused data following selection |
| Citation correctness | Exact trace alignment | Six of six proposal references match retrieved records. No external entailment or novelty review |

Both paired gains were zero. The proposed improvement was unsupported. A ceiling score of 1.0 in both conditions prevents detecting a positive difference on those rows. This does not establish that scaling is irrelevant.

The most actionable scientific result is the distinction between numerical proximity and comparability. Four small public differences coexist with missing paper settings. Stronger claims need independently adjudicated methodology and additional datasets.
