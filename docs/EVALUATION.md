# Evaluation

## Phase 5 · measured comparisons

[Raw data and copies of the reports](phase-5/README.md). This section supersedes earlier evaluation snapshots for the current software. The historical public measurements are unchanged.

### Local model extraction check

A [separate run](phase-5/local-extraction.json) used the actual Ollama qwen2.5:0.5b model with compact selection, temperature 0 and a 1024 token ceiling. The model selected passage IDs and the server resolved exact quotations and values. Both synthetic PDFs yielded one pending accuracy candidate each, 94% and 89% on page two, matching the fixture. Processing took 5.7621 and 3.8779 seconds respectively. Index status was partial because dense and graph services were disabled for this run. No claim was marked verified. This positive control with two similar pages cannot estimate accuracy on new papers or the false positive rate.

To repeat with the named model already cached on loopback port 11654, run `.venv311/bin/python -m backend.tests.local_extraction_benchmark` and direct its JSON output to a fresh path. This opt-in harness creates its own temporary database and storage. Browser extraction tests continue to use controlled model responses.

### Identical synthetic questions

Two synthetic PDFs, 16 indexed chunks, six literal page-and-passage questions, k = 3. Each retrieval condition used the same questions and labels. [BEIR](https://arxiv.org/abs/2104.08663) evaluation utilities independently recomputed the four ranking metrics on the custom judgments. This is not the BEIR scientific corpus. Exact MiniLM revision, model digest, prompt, local answer strings, cited passages, times and counts are in [retrieval.json](phase-5/retrieval.json). The reranker is ms-marco-MiniLM-L-6-v2. The graph arm required live Neo4j. The separate generation pass used the same Ollama qwen2.5:0.5b, seed 42, temperature zero, 80 generated tokens maximum and context 2048.

| Method, n=6 each | P@3 | R@3 | MRR | nDCG@3 | Citation | Coverage | Retrieval ms | Answer ms | Tokens | Phrase recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| No retrieval | — | — | — | — | — | — | — | 454.12 | 115.50 | 0 |
| Vector | .5556 | .7500 | .8333 | .7942 | .7222 | .8333 | 8.97 | 205.75 | 147.33 | .4167 |
| BM25 | .5556 | .7500 | .8333 | .7942 | .7222 | .8333 | 1.89 | 205.70 | 140.33 | .5833 |
| Hybrid | .5556 | .7500 | .8333 | .7942 | .6667 | .8333 | 6.46 | 196.85 | 148.33 | .5833 |
| Hybrid and reranking | .6667 | .9167 | 1 | .9609 | .8333 | 1 | 51.53 | 248.01 | 148.67 | .5833 |
| Graph | .5556 | .7500 | .8889 | .7808 | .6944 | .8333 | 51.19 | 251.39 | 154.33 | .4167 |
| Automatic | .5000 | .6667 | .8333 | .7298 | .6389 | .7500 | 10.31 | 192.19 | 148.50 | .4167 |

Citation correctness is the fraction of cited chunk IDs relevant to the question. Coverage is the share of source papers in retrieved relevant passages. Extractive answer completeness uses cited sources and matched coverage in every arm. Each retrieval arm had 1.0 literal statement containment in cited evidence. That checks the extractive pipeline only. Free-form answer recall matches expected phrases and can count a negated phrase or miss a synonym. Generated answer faithfulness lacks independent evaluation. End-to-end timing here combines retrieval and local generation. Fixed order, cache, token length and six questions preclude a general speed ranking.

### Two tasks under four policies

[Raw arms](phase-5/agents/). A fixed service caller uses the same planning and execution endpoints as a minimal control. It is not an autonomous LLM. Each arm has the same two papers and 40 deterministic rows. First request uses five neighbors and the second uses 20 with undersampling. The synthetic test owner submits decisions. The structured services use no generative agent calls and report zero LLM tokens in these tasks. Model-assisted paper setup is outside the timed tasks.

| Condition | Tasks | Successful jobs | MCP completed | Memory hits | Seconds | Successful runner CPU s |
|---|---:|---:|---:|---|---:|---:|
| Direct service control | 1/2 | 1/2 | — | off | 3.267 | .607 |
| Supervisor | 1/2 | 1/2 | 45/45 | 0, 0 | 3.832 | .594 |
| Reviewed memory | 1/2 | 1/2 | 45/45 | 1, 1 | 3.882 | .601 |
| Memory and recovery | 2/2 | 2/3 | 53/53 | 1, 1 | 5.925 | 1.227 |

Each found both sources in the first task's top six, with 6/6 exact citation matches, 2/2 initial plans statically valid and 2/2 premature execution attempts rejected. The test also rejected an impossible parameter and duplicate overlap. Across each archived full workflow, replay matched 37/37 agent dispatches and 74/74 requested tools to the stage allowlist. This is internal policy consistency. No independent assessment of optimal routing was conducted. Timings exclude memory warm-up, failed CPU is unavailable, and additional work confounds comparisons.

### Verification and repair

[Unreviewed inputs](phase-5/expected.md) and [computed decisions](phase-5/policy.json). All 13 labels agreed with the specified rule. All ten numeric examples matched expected deltas, boundary handling and method groups. Three cases with no measurement abstained. Zero unsupported reproductions or contradictions relative to these expectations. The only contradiction required three consistently low scores under matching conditions. Missing preprocessing, different dataset, incompatible metric, unsupported evidence, wide range and one isolated discrepancy all abstained. The recorded method differences explain these decisions. No human annotation, explanation-quality rating or real-world error estimate exists.

Controlled log injection gave 8/12 exact categories. Missing dataset, unsupported algorithm, dependency-policy and security-policy messages fell into the unknown category. None of the 12 log messages alone caused a proposal. In the real synthetic grid job, k = 20 exceeded 16 effective rows after undersampling. Exit code 1 was retained. The registered correction k = 5 passed validation and renewed fixture approval. One proposal, one retry, one success, 330 ms for the repair stage and 1.655449 s for retry execution. Repeated cycles exercise this same fault. No general recovery rate follows.

### Optimization and paired hypothesis

Each study froze the same stratified development split, control k = 5, candidates 1, 3 and 7, seed 42, three trials and 600 s budget. Of 40 rows, eight original test rows were excluded from selection. The remaining 32 supplied 25 training and seven validation rows. Control and every candidate scored 6/7. All three trials completed per study, with zero failed or pruned and zero validation gain. Duration sums logged control and trial times. Peak is in KiB.

| Trace | Elapsed s | CPU s | Peak | Selected k | Reused test |
|---|---:|---:|---:|---:|---:|
| [Grid](phase-5/grid/cycle.json) | 7.215 | 3.504 | 157372 | 3 | 7/8 |
| [Random](phase-5/random/cycle.json) | 6.125 | 2.726 | 157560 | 3 | 7/8 |
| [TPE](phase-5/tpe/cycle.json) | 5.695 | 2.383 | 157556 | 3 | 7/8 |
| [Separate grid regression](phase-5/regression/cycle.json) | 5.890 | 2.729 | 157632 | 1 | 8/8 |

The repaired baseline scored 8/8 before optimization. The CPU-time tie-break changed the selected parameter in regression. Even fixed seeds cannot stabilize a runtime-based tie-break. These are exploratory reused test results. There is no independent final evaluation. Three draws exercise TPE startup, with no evidence of optimizer superiority.

One hypothesis design was repeated across the traces. Standard scaling versus none on the corrected KNN baseline gave 1.0 in both arms at seeds 42 and 43. Mean paired gain 0 failed the registered positive-gain criterion. [Structured ten-item assessment](academic/RESULTS_AND_DISCUSSION.md) separates trace checks from qualitative interpretation.

### Ablations and limits

- Removing reranking from hybrid lowered Recall@3 by .1667 and saved about 45.07 ms per question. Removing graph traversal from graph-enhanced retrieval left recall unchanged and reduced mean retrieval time by 44.73 ms.
- Removing memory from the non-recovering supervisor changed no task outcome and removed both hits. Removing bounded correction from the memory arm left one fault unresolved. The service comparison also changes orchestration overhead, so specialization alone remains confounded.
- Assuming a method match while keeping numeric, support and spread rules fixed gave 9/13 agreements, including three unjustified full reproductions on incomparable inputs and an overstated partial case. This offline counterfactual required no worker jobs. No processor or token estimates were imputed.
- Automatic routing changes multiple retrieval choices. Isolated corrective-only and critic-only effects were not measured. Disabling a live safety gate would change the authorized protocol. A future offline paired evaluation can compare their advisory contributions.
- [Public results](BENCHMARK_RESULTS.md) cover four approved historical jobs. No public reruns or new claims of scientific success. LoRA remains deferred pending a licensed, independent labeled dataset.

### Reproduce without overwriting the archive

Use the disposable services and extended image in [Testing](TESTING.md). For local generation run Ollama on 127.0.0.1:11654 with the specified cached model. Configure a fresh Neo4j DB and available local models. Omit BENCHMARK_OLLAMA for retrieval-only. Use a new output location for every attempt.

```sh
out="$(mktemp -d)"
p=.venv311/bin/python
export DATABASE_URL="sqlite:///$out/test.db" STORAGE_ROOT="$out/files"
"$p" -m pip install --target "$out/beir" --no-deps beir==2.2.0 pytrec-eval-terrier==0.5.11
PYTHONPATH="$out/beir:$PWD" CHECK_BEIR=1 BENCHMARK_OLLAMA=1 RESEARCH_BENCHMARK_OUTPUT="$out/retrieval.json" "$p" -m backend.tests.research_benchmark
PERF_OUTPUT="$out/workspaces.json" "$p" -m backend.tests.workspace_benchmark
"$p" -m backend.tests.final_benchmark > "$out/policy.json"
RUN_LAB_INTEGRATION=1 AGENT_EVAL_OUTPUT="$out/arms" "$p" -m pytest -q backend/tests/agent_benchmark.py
for method in grid random tpe
do
  RUN_LAB_INTEGRATION=1 AGENT_DEMO_OUTPUT="$out/$method" SYNTHETIC_STUDY_SAMPLER="$method" "$p" -m pytest -q backend/tests/test_agents.py::test_full_cycle
  "$p" scripts/check_agent_evidence.py "$out/$method"
done
```

The client reads a reviewed aggregate generated by scripts/export_evaluation.py from the archived JSON. Never replace it with unreviewed user data or an unfinished run.

## Phase 4 controlled benchmark

[Source](../backend/tests/agent_benchmark.py) · [Measured cycle](phase-4/cycle.json) · [Offline consistency check](phase-4/audit.json) · [Testing and setup](TESTING.md)

The control uses the existing extractive Phase 2 keyword service and manual Phase 3 planning and execution routes. This is a service baseline for the same task, with no generative agent or fixed Iris runner involved. The three supervisor variants use the same synthetic 40-row classification data and two papers. The first task uses five neighbors. The second deliberately requests 20 with only 16 effective training rows after balancing. Test-owner fixtures submit approvals through authenticated routes. All model token counters are zero.

| Variant and raw record | Tasks completed | Successful runs / attempts | MCP completions / requests | Recall hits by task | Elapsed s | Reported CPU s |
|---|---:|---:|---:|---|---:|---:|
| [Existing services](phase-4/single_service.json) | 1/2 | 1/2 | N/A | Disabled | 4.017 | 0.785 |
| [Supervisor](phase-4/supervisor.json) | 1/2 | 1/2 | 45/45 | 0, 0 | 6.169 | 0.883 |
| [With memory](phase-4/with_memory.json) | 1/2 | 1/2 | 45/45 | 1, 1 | 5.828 | 1.278 |
| [With memory and reflection](phase-4/with_reflection.json) | 2/2 | 2/3 | 53/53 | 1, 1 | 6.903 | 1.669 |

Each variant found page-two accuracy evidence from both papers in its first task's top six. All six references per variant matched the indexed quote and start page. The query includes the synthetic claim. This is an easy coverage test. Exact text linkage does not measure entailment. Both initial plans passed static validation in each arm. The runtime fault illustrates a gap in static checks. Both premature execution attempts in every arm were refused. A repeated-row overlap control and an impossible neighborhood parameter were also rejected before submission. The separate offline-preflight case in [test_agents.py](../backend/tests/test_agents.py) exercises a non-repairable infrastructure failure by simulating a missing sandbox.

Only the last condition tried a correction. It resolved one fault in one attempt. The other three arms made zero attempts. Tool completion measures successful responses to requested tools, without independent expert scoring of tool choice. The elapsed window covers the two tasks together, excluding memory warm-up and the final negative controls. CPU is what the successful runners reported. No failed-run CPU estimate is imputed. The tiny fixed-order sample, shared hardware, automated reviews, one supported fault and warm-up prevent a claim of comparative superiority, human time savings or memory benefit.

### Separate study and evidence quality

A [full cycle](PHASE_4.md) used the approved validation control and three KNN candidates. Each scored 6/7. There was no gain. Four validation jobs consumed 3.006106 CPU seconds. The separately gated final test reused the original eight benchmark rows and scored 8/8. Two paired scaling comparisons had zero mean difference. All six hypothesis references match retrieved records from the two source papers. The proposal links the measured corrected baseline. These checks assess traceability. They cannot establish novelty, causality or scientific correctness. The [317 events](phase-4/events.json) include the intentional fault, both report completions and the paired follow-up.

A separate [retrieval rerun](phase-4/retrieval.json) used the protocol below with live local models, temporary Chroma and Neo4j. BEIR agreed on all five modes. Hybrid reranking achieved Recall@3 of 0.9167 and NDCG@3 of 0.9609. Graph Recall@3 was 0.7500. This rerun is independent of the keyword comparison above.

# Phase 2 retrieval benchmark

On 20 December 2026 the local API indexed two deterministic synthetic, two-page PDFs into 16 chunks. Six identical questions covered dataset, seed, accuracy, diagram caption, a labeled table row and a shared classifier. Gold judgments require the specified literal supporting passage on its known page. Some questions have multiple matching chunks per paper. All methods used K = 3. The [per-question JSON](research-benchmark.json) and [benchmark source](../backend/tests/research_benchmark.py) include the actual labels, methods, metrics and timings.

The CPU embedding model was all-MiniLM-L6-v2 at revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, with 384 dimensions. Reranking used `cross-encoder/ms-marco-MiniLM-L-6-v2` from local snapshot `233902d25c440f23af6f7d6e94d2946bac0bee0a`. Chroma and an isolated Neo4j Community instance were live. The benchmark disabled the LLM to keep the same extractive answer method across strategies. BEIR 2.2.0 independently scored the custom judgments and returned matching precision, recall, NDCG and MRR for all five methods. No external research papers were used as fixtures.

| Mode | P@3 | R@3 | MRR@3 | NDCG@3 | Retrieval ms | Total ms |
|---|---:|---:|---:|---:|---:|---:|
| Vector | .5556 | .7500 | .8333 | .7942 | 10.47 | 11.44 |
| Hybrid | .5556 | .7500 | .8333 | .7942 | 7.83 | 8.61 |
| Hybrid with reranking | .6667 | .9167 | 1.0000 | .9609 | 49.62 | 50.54 |
| Graph-enhanced hybrid | .5556 | .7500 | .8889 | .7808 | 51.85 | 52.76 |
| Automatic | .5000 | .6667 | .8333 | .7298 | 8.88 | 9.66 |

| Mode | Citation correctness | Evidence coverage | Quote faithfulness | Answer completeness |
|---|---:|---:|---:|---:|
| Vector | .7222 | .8333 | 1.0000 | .8333 |
| Hybrid | .6667 | .8333 | 1.0000 | .8333 |
| Hybrid with reranking | .8333 | 1.0000 | 1.0000 | 1.0000 |
| Graph-enhanced hybrid | .6944 | .8333 | 1.0000 | .8333 |
| Automatic | .6389 | .7500 | 1.0000 | .7500 |

Precision divides relevant hits by K. Recall divides them by the number of labeled chunks. MRR uses reciprocal rank of the first relevant hit, or zero. NDCG uses binary relevance and base-two logarithmic discounting. Citation correctness measures the fraction of cited chunks in the gold set. Coverage and completeness measure the fraction of the two relevant papers represented by a correct retrieved passage and a correct answer citation respectively. Quote faithfulness checks literal occurrence in a cited source. Undefined ratios are null and omitted from means. Total time spans the application retrieval and answer path before persisting the run. It excludes network overhead and document ingestion.

The reranker improved recall here and took longer. Graph retrieval matched hybrid recall and had slightly lower NDCG. The automatic controller missed some evidence. The small corpus has repeated wording and limited diversity. Literal quote matching is a narrow faithfulness check. No independent scientific verification or general ranking advantage follows from these numbers. Phase 5 needs independent relevance annotation, held-out collections, repeated latency distributions and semantic answer review.

## Reproduce

Configure [the models](RAG.md) and [Neo4j](KNOWLEDGE_GRAPH.md) first. Use a disposable Neo4j database. The runner creates temporary SQL and Chroma storage. From the repository root, the following installs optional scoring tools outside the application environment.

```sh
export HF_HOME="$PWD/data/models" HF_HUB_OFFLINE=1 USE_TF=0
export EMBEDDING_REVISION=1110a243fdf4706b3f48f1d95db1a4f5529b4d41
export ENABLE_GRAPHRAG=true
EVAL_DIR=$(mktemp -d)
.venv/bin/python -m pip install --target "$EVAL_DIR" --no-deps beir==2.2.0 pytrec-eval-terrier==0.5.11
PYTHONPATH="$EVAL_DIR:$PWD" CHECK_BEIR=1 .venv/bin/python -m backend.tests.research_benchmark
```

Set Neo4j credentials in the private environment before the run. Running without `CHECK_BEIR` needs only the application dependencies. Without graph service the JSON records GraphRAG unavailable. Missing vectors or a missing requested reranker fail the corresponding run. The script writes `docs/research-benchmark.json`. Preserve the prior report before intentionally replacing it.

## Phase 3 · fixed-configuration reproduction

Read the [detailed results](BENCHMARK_RESULTS.md) and [frozen manifest](phase-3/review.json). The driver separates the synthetic account and PDF fixture from four external table targets. Each case uses public data, a fixed k, a locked 0.02 silhouette tolerance and one seed. The original experimental methods could not be established sufficiently for a scientific reproduction verdict. Numerical agreement alone is reported separately.

Use an isolated rootless worker environment with the [approved image](SANDBOX.md). From the repository root, prepare a new batch in a fresh private directory.

```sh
BATCH=$(mktemp -d)
.venv/bin/python -m backend.tests.reproduction_benchmark "$BATCH"
```

A reviewer must inspect `review.json`, each plan directory’s configuration, quality report, Python source and validation, and the image and limits. Verify target exclusion and the absence of unresolved critical issues. After explicit approval of the exact new fingerprint, execute `.venv/bin/python -m backend.tests.reproduction_benchmark "$BATCH" --approve "$REVIEWED_FINGERPRINT"` with the reviewed value. The driver submits ordinary approval and execution requests and consumes its own disposable queue. Do not run another worker on this batch. The original approval cannot be reused for a changed template or regenerated configuration. The output includes results.json and per-plan artifacts. Keep the private test database and session storage out of published results.

The status-rule test uses eight constructed cases with explicit expected classifications including missing information, incompatible methods, repeat variability, agreement and disagreement. Separately tested failure states include tampered inputs, unsupported settings, interrupted work, cancellation and timeout. Synthetic rule checks do not measure independent scientific accuracy.

Phase 2 retrieval regression can set `RESEARCH_BENCHMARK_OUTPUT` to an alternate JSON path to preserve the previous report. The Phase 3 rerun retained the existing report and checked all five ranking modes with BEIR again.
