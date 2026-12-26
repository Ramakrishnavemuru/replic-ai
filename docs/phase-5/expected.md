# Unreviewed policy tests

These proposed expectations have no human review. They exercise software rules only.

These are controlled inputs to the decision rule, separate from actual experiment results. The hypothetical claim is 94% accuracy with an absolute tolerance of two percentage points. Each value represents one seed. Assume the source and all methods match except where a change is stated.

| Case | Inputs | Expected disposition |
|---|---|---|
| Agreement | 93% | Reproduced |
| Boundary | 92% | Reproduced |
| Documented seed deviation | 94% | Partially reproduced |
| Different dataset | 94% | Inconclusive |
| Incompatible metric definition | 94% | Inconclusive |
| Missing preprocessing | 94% | Inconclusive |
| Unsupported algorithm | No measurement | Inconclusive, no eligible verification |
| Failed execution | No measurement | Inconclusive, no eligible verification |
| Insufficient memory | No measurement | Inconclusive, no eligible verification |
| Conflicting reports without reliable support | 94% | Inconclusive |
| High variation | 88%, 94%, 100% | Inconclusive |
| One discrepancy | 80% | Inconclusive |
| Persistent discrepancy | 79%, 80%, 81% | Contradicted under the matched test protocol only |

A no-measurement input is a policy check of the abstention rule. The application refuses to create a verification from an unsuccessful run. A single high score does not establish comparability.
