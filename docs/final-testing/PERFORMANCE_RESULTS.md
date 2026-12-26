# Local performance results

Measurements describe a single local QA installation, small fixtures and single-user browser flows. These observations are unsuitable for a concurrency or production capacity estimate. The before and after stores were separate. Model startup, caches and simultaneous ingestion can affect the comparison. [Timing summary](records/timing.json) · [Readiness](records/environment.json).

## Startup and browser

* API launch to the first successful readiness probe took approximately 6, 4 and 4 seconds. Shell timestamps have whole-second precision. The follow-up Vite process reported ready in 198 ms.
* [First browser entry](records/accounts.json) took 505 ms to the harness checkpoint. The [graph canvas](records/research-ui.json) appeared 842 ms after navigation. These measure visible checkpoints. They do not measure completion of the force layout or browser Core Web Vitals.
* [Upload and analysis](records/upload-data.json) from click to response took 668 ms for Iris, 438 ms for Wine and 421 ms for the 50-row control. Each request returned 201. This includes the request and storage overhead.

## Paper processing

| Run | Paper | Ingestion ms | Claim stage to completion ms | Index ms | Embedding ms | Encoded |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | A | 11730 | 11371.747 | 166 | 97 | 7 |
| baseline | B | 9336 | 8775.006 | 6357 | 4497 | 6 |
| observed | A | 699 | 31.064 | 383 | 298 | 25 |
| observed | B | 567 | 9.979 | 4884 | 4526 | 25 |

Ingestion is the job duration. The claim interval uses extracting_claims and completed event timestamps. Index duration comes from a separate writer and includes embedding. Stages can overlap and should not be summed. Encoded counts refer to actual encoding work, while the corrected index had 43 vectors per document.

The initial model-dependent path recovered one unusable performance claim and no tables across the pair. Larger display text, explicit section aliases, aligned-cell table recovery and a guarded literal protocol parser recovered both titles, four tables and eight measurements. For these explicit documents the parser avoids a lengthy generative extraction. Combined ingestion durations fell from 21,066 to 1,266 ms. The later Wine-paper embedding interval was 4,526 ms versus 4,497 ms earlier. No embedding speedup was established. Investigate encoder startup and batching separately before changing the single-writer policy.

## Assistant round trips

| Question | Mode | Before ms | After ms | Final attempts |
| --- | --- | --- | --- | --- |
| 1 | vector | 8165 | 2219 | 1 |
| 2 | keyword | 10426 | 70 | 1 |
| 3 | hybrid | 4585 | 72 | 1 |
| 4 | hybrid | 104 | 91 | 1 |
| 5 | keyword | 3386 | 65 | 1 |
| 6 | hybrid | 4579 | 99 | 1 |
| 7 | automatic | 525 | 228 | 3 |
| 8 | graph | 4427 | 136 | 1 |
| 9 | corrective | 2905 | 133 | 3 |
| 10 | automatic | 252 | 89 | 1 |
| 11 | corrective | 118 | 100 | 3 |
| 12 | hybrid | 3448 | 124 | 1 |

Median UI latency was 3,417 ms before and 99.5 ms after. The ranges were 104–10,426 and 65–2,219 ms. Each question ran once per series. The baseline made real local model calls. The later supported answers used direct quotations and focused matching. This changes the work done per query. It does not establish faster model inference. Q1 remained a cold-path outlier. Check quality and status alongside speed in the [question-by-question analysis](TEST_RESULTS.md).

## Worker and workflow timings

| Operation | Jobs | Total worker s | Longest job s | Peak observed KiB |
| --- | --- | --- | --- | --- |
| Reproductions | 8 | 15.458 | 4.939 | 157756 |
| Validation | 5 | 7.561 | 1.782 | 157500 |
| Exploratory final | 1 | 1.731 | 1.731 | 157324 |
| Failed control | 1 | 1.428 | 1.428 | Unavailable |
| Repaired KNN | 1 | 1.444 | 1.444 | 157016 |

[Per-operation durations, resources and logs](records/run-audit.json). The eight worker durations ranged from 1.432 to 4.939 seconds, with a median of 1.443 seconds. The first job includes an observable startup penalty. No measured job approached 90 seconds. The failed control lacked a normal per-process memory result.

* The evidence workflow completed in 3.071 s. The broad objective reached approval in 3.614 s. The corrected two-paper candidate took 2.057 s. The blocked Iris study reached review in 1.544 s.
* The Wine workflow took 308.091 s between creation and completion, including separate human review waits. The shared polling interval for the validation phase was about 15.593 s, with 7.561 s of summed validation worker durations and 3.316 s of reported CPU. The final polling interval was 6.469 s. Polling and agent time cover more than the worker time alone.
* The KNN workflow took 228.522 s from creation through completed repair, including approval waits. Its first and second polling intervals were 15.663 s and 6.525 s. The study and repair polling intervals overlapped. They are not independent CPU measurements.

For larger workloads, first measure multiple cold and warm repetitions separately, then quantify the indexing queue, the first vector request and the latency distribution with representative document sizes. The present test supports the targeted literal extraction path only where a complete, explicitly supported protocol is available.

## Follow-up performance

These are [recorded execution durations](follow-up/execution-ledger.json) in seconds for 64 laboratory jobs, including failures and cancellation. The legacy job used separate timestamps and took about 2.73 seconds. Values include execution overhead. They are local observations on small fixtures.

| Group | Jobs | Minimum s | Median s | Maximum s |
| --- | --- | --- | --- | --- |
| matrix | 21 | 1.403 | 1.423 | 2.908 |
| agents | 15 | 1.206 | 1.419 | 1.530 |
| browser | 7 | 1.429 | 1.450 | 1.980 |
| objective | 1 | 1.423 | 1.423 | 1.423 |
| cancellation | 2 | 1.437 | 1.543 | 1.648 |
| interrupt | 2 | 1.132 | 1.292 | 1.453 |
| ranking | 16 | 1.409 | 1.424 | 1.454 |

The [successful live cancellation request](follow-up/interrupt/cancel-response.json) returned in 9.22 ms. This measures the HTTP acknowledgment only. The cancelled trial’s 1.132 s covers its full recorded lifetime. The [worker, browser workflow and live AI tests](follow-up/automated.json) took 116.880, 46.450 and 18.262 seconds respectively. These test durations include orchestration and overlap the job measurements.
