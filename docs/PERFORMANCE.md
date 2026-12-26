# Performance and observational limits

## Workspace list

[TestClient harness](../backend/tests/workspace_benchmark.py) creates 30 empty projects for one synthetic owner and records 20 list calls after warm-up. It counts matching project, workspace and paper SELECT statements. Identical setup before the Python upgrade, on the original local Python 3.10 environment. This isolates the change in query structure.

| Median | [Original](phase-5/before.json) | [Batched](phase-5/after.json) |
|---|---:|---:|
| Selected statements | 62 | 2 |
| Endpoint ms | 48.5324 | 3.4068 |

The list now groups counts instead of issuing two extra reads for every row. No distributed load, cold filesystem or large populated database was measured. SQL catalog results are owner-scoped and paginated. Lazy browser modules defer graph, experiment, workflow and portfolio code. Further work should examine slow offset pages, concurrent report memory and query plans on large PostgreSQL stores.

## Measured cost

On six fixed questions hybrid retrieval averaged 6.46 ms and cross-encoder reranking 51.53 ms. Recall@3 increased from 0.7500 to 0.9167. Mean local answer time including retrieval increased from 196.85 to 248.01 ms. Increased retrieval recall did not increase the answer phrase metric in this pair. Small samples, fixed ordering and cache warming matter. [Raw timings](phase-5/retrieval.json).

Two synthetic tasks took 3.27 s with direct services and 5.92 s including bounded recovery. The latter executed one extra job. Per-job CPU and elapsed time have different meanings. See [Evaluation](EVALUATION.md). No sustained capacity, availability target or production speedup is claimed.

## Monitoring

Inspect Operations for processing, runs, indexing and worker signal. Compare recent error counts and durations with workflow events, SQL job status and the per-request ID. A missing pulse may mean the worker is stopped or a job is long. Check the private worker before authorizing new work. A heartbeat older than LAB_TIMEOUT + 65 seconds expires. Require a matching image and preflight at execution. Scheduler enabled and model configured are configuration indicators. Use Settings for capability diagnostics. Central metrics and external alerts have not been commissioned.
