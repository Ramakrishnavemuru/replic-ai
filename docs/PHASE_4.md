# ReplicAI Lab • Phase 4 implementation and results

**The synthetic workflow ran end to end.** It recovered one deliberately induced training failure, completed a controlled Optuna study and evaluated a paired hypothesis. All validation scores tied. Removing scaling produced no measured gain. Scientific verification is **inconclusive**.

[Three-page PDF](phase-4/cycle.pdf) · [Markdown report](phase-4/cycle.markdown) · [JSON, log excerpts and artifact hashes](phase-4/cycle.json) · [Activity events](phase-4/events.json) · [Audit](phase-4/audit.json) · [Evidence archive](phase-4-evidence.zip)

These are software acceptance results on synthetic data. The test suite used authenticated synthetic reviewer accounts. No person reviewed these new fixture decisions. The existing [public Iris and Wine results](BENCHMARK_RESULTS.md) remain separate and unchanged.

## 1. Repository audit

The existing application already handled ownership, ingestion, claim review, scoped retrieval, provider configuration, datasets, immutable experiments, a SQL worker queue and a rootless sandbox. The earlier Iris graph uses integer claims. The later paper laboratory uses UUIDs. Neither offered a review scope for a multi-trial protocol or an altered program. Full-data clustering also lacked an independent validation partition. The API dependency set needed a compatible FastAPI version for MCP. A PDF can be ready before its index. The scheduler now waits up to two minutes for an active index before requesting intervention.

## 2. Preserved features

Authentication, owner checks, projects, paper and OCR services, source citations, knowledge graph, comparison, gap review, discovery, dataset profiling, legacy Iris, verification and earlier reports remain available. The existing React shell, themes, hashes, proxies and laboratory worker remain in use. Checksum verification passed for all 51 listed Phase 3 files. No public run was repeated or used to authorize another action.

## 3. New workflows

An owner can investigate a question, reproduce a claim, investigate a discrepancy, plan an optimization, develop a hypothesis or combine the stages. A separate repair action starts from a failed run. Activity, memory, reports and approvals persist across sessions. The complete-cycle path pauses at experiment review, modified-code review when applicable, study review and final evaluation. A reviewed hypothesis can reopen the workflow for a registered comparison.

## 4. File map

| Location | Changes |
|---|---|
| [Agent package](../backend/app/intelligence/agents/) | New `__init__`, `api`, `approval`, `bridge`, `contract_checks`, `core`, `graph`, `hypotheses`, `optimization`, `projection`, `records`, `repair`, `reports` and `services` Python modules |
| [Existing intelligence services](../backend/app/intelligence/) | Integration in `__init__`, `pipeline`, `config`, `lab_api`, `execution_state`, `planning`, `protocol`, `security`, `datasets`, `verification`, `worker`, `sandbox`, `chunking`, `indexing`, `network`, `research_search` and `collection` |
| [Database](../backend/migrations/) and dependencies | Alembic environment, revision 0004, backend requirements and both locks, frontend npm lock, `.env.example` |
| [UI](../frontend/src/lab/) | New `Autonomous.tsx`, `Investigations.tsx` and `autonomous.css`, navigation through `context.tsx` and `src/main.tsx` |
| [Tests](../backend/tests/) | `test_agents.py`, `agent_benchmark.py`, `test_research.py`, [export consistency check](../scripts/check_agent_evidence.py), [Chromium scenario](../frontend/acceptance/autonomous.spec.ts), Playwright phase config and frontend unit tests |
| Documentation | [README](../README.md), [AGENTS](../AGENTS.md), [project status](PROJECT_STATUS.md), [architecture](ARCHITECTURE.md), API, database, security, testing, evaluation, ten linked design guides and [saved evidence](phase-4/) |

## 5. Database migration

[0004_agents](../backend/migrations/versions/0004_agents_agents.py) follows `0003_lab`. Thirteen additive tables cover workflows, sources, checkpoints, events, memory, requests, reviews, operations, repairs, studies, trials, hypotheses and reports. Existing experiments and artifacts remain authoritative. SQLite and PostgreSQL 14 fresh and populated upgrades passed. PostgreSQL retained a seeded dataset and created no spurious workflows. Back up SQL and private storage together. See [Database](DATABASE.md).

## 6. LangGraph architecture

A supervisor dispatches to 16 stage subgraphs with action and assessment nodes. The owner-driven cancellation operation stays outside this route. A typed state carries IDs, plan, progress, retries and remaining budgets. The application commits SQL checkpoints at stage boundaries. Each graph invocation resumes from a validated cursor. The workflow uses SQL interruptions for human decisions and worker waits. It has no dependency on serialized Python graph objects. [Workflow transitions](LANGGRAPH_WORKFLOWS.md)

## 7. Routing and recovery

The workflow type limits actions. The objective proposes a focus. Evidence availability, selected sources, registered operations, current execution, resource limits and prior outcomes determine eligibility. Multiple papers enable comparison. Missing coverage can trigger parallel read-only follow-ups. Critical quality failures stop execution. Supported runtime failures can enter repair. A pending vote suspends the route. The supervisor observes an existing job by ID on restart. A pause can leave already submitted work running. Cancellation also contacts the worker through SQL. [Decision records](AGENT_REFLECTION.md) · [Budget limits](AGENT_OBSERVABILITY.md)

## 8. Specialist responsibilities

Research retrieves cited sources. Comparison checks related claims and gaps. Data assesses the frozen version. Methodology translates evidence and supplied assumptions into a plan. Coding assembles and checks a trusted template. Execution queues and observes approved runs. Critic applies verification rules and assesses registered contrasts. Optimization manages trial selection. Hypothesis creates a source-backed candidate and controlled design. The supervisor coordinates and reports. [Detailed boundaries](MULTI_AGENT_ARCHITECTURE.md)

## 9. MCP tools

The [35 named operations](MCP_TOOLS.md) use the Python MCP SDK through private in-process sessions. The server exposes just the active stage's tools. The runtime validates the owner context, scope, role, operation identifier, tool order, JSON result envelope, deadline and size. Domain services apply the scientific rules. Cancellation is reserved for owner control. The demonstration recorded 74 matched requests and completions across repeated stages. The registry has no general execution or voting capability.

## 10. Persistent memory

Working, episodic, semantic and procedural references carry provenance, timestamps, review status and expiry. Only accepted, in-scope references with current source matches can be reused. The owner can disable, reject or delete memory. Existing retrieval supplies the matching chunks. Procedural references support inspection without automatic code replay. [Memory lifecycle](AI_MEMORY.md)

## 11. Human approval

Check the exact dataset version, resource limits, code, proposed parameters, evaluation design and operation set. The owner can approve, reject, seek clarification or request changes. The server and worker validate the review scope. Draft resource increases and catalog acquisition have separate gates. The cycle recorded five authenticated fixture decisions. The [offline audit](phase-4/audit.json) recomputed all five digests and matched all 11 distinct jobs to their plans. A real workspace needs fresh decisions. [Approval rules](HUMAN_APPROVAL.md)

## 12. Code review and recovery

Two synthetic papers report 94% and 87% accuracy. The selected paper describes a synthetic classifier, a seed of 27 and batch size eight. It does not establish the estimator, dataset version and complete protocol for the claim. The demonstration used KNN, seed 42, features x and z, target y excluded, standard scaling, training-only undersampling and stratified 32/8 splitting of 40 records. The seeded fixture has a 30/10 class imbalance. The absolute tolerance stayed 0.02.

1. The approved 20-neighbor configuration exited with code 1. The worker recorded `ValueError` and `neighbors_exceed_training`. Only 16 training rows remained after balancing. There is no baseline accuracy for this failed run.
2. The repair policy proposed five neighbors in a new snapshot. The executable template body stayed fixed. The configuration and its digest changed. The settings diff, AST, Ruff and two JSON contract checks were reviewed through a new test decision before the worker retried.
3. The correction measured 8/8 accuracy and 1.0 balanced accuracy. The reported value was 94%. The absolute gap was six percentage points. The method and data identity remain uncertain, so the verdict is inconclusive. This correction changed the neighborhood and cannot supply a score for the failed original.

[Repair protocol](CODE_SELF_HEALING.md) · [Execution ledger, safe log excerpts and artifact hashes](phase-4/cycle.json)

## 13. Optuna measurements

The corrected five-neighbor experiment provided the reference configuration. Only its 32 original training records were mounted for control and candidates. The worker used an inner stratified 25/7 split with preprocessing fit on the inner training side. The acceptance test checked the mounted table hash and row membership against the original split. Each study arm used the same objective, feature list, scaling and balancing. The grid allowed three candidates within a 600-second study budget. Four 90-second job caps limited total permitted worker time to 360 seconds. The approval covered the control and those candidates.

| Neighbors | Role | Validation accuracy | CPU s | Worker duration s |
|---:|---|---:|---:|---:|
| 5 | Control | 6/7 | 0.769981 | 1.686223 |
| 1 | Candidate 1 | 6/7 | 0.719787 | 1.673749 |
| 3 | Candidate 2 | 6/7 | 0.779216 | 1.650595 |
| 7 | Candidate 3 | 6/7 | 0.737122 | 1.624909 |

All three candidates completed. None failed or were pruned. Best and control accuracy were both 0.857143. Absolute and relative gains were zero. The four jobs totaled 6.635476 wall seconds, 3.006106 CPU seconds and 157,564 KiB peak RSS. The prespecified CPU-time tie-break selected one neighbor. The separately approved final evaluation scored 8/8 on the previously used outer test partition. This is exploratory and provides no evidence of improvement.

CPU timing is noisy. An earlier development execution also tied on validation but selected three neighbors and scored 7/8 on the reused test. That earlier trace was superseded during development and is unavailable for independent replay. Only the archived cycle supplies the table above. [Optimization protocol](OPTIMIZATION_ENGINE.md)

## 14. Hypothesis and evaluation

The comparison raised uncertainty about methods and coverage. Six references from two papers plus the corrected baseline motivated a question about scaling. The question was whether removing standard scaling improves KNN accuracy. The registered rule required a strictly positive mean paired gain. The same model, five neighbors, feature set, balancing, endpoint and split within each pair were held fixed.

| Seed | Standard scaling | No scaling | Difference |
|---:|---:|---:|---:|
| 42 | 1.000 | 1.000 | 0 |
| 43 | 1.000 | 1.000 | 0 |

Mean gain was zero. **The available evidence does not support the proposed improvement.** Shared records and post-selection make independent replication and significance claims inappropriate. [Hypothesis design](HYPOTHESIS_GENERATION.md)

## 15. API endpoints

OpenAPI exposes 45 method and path combinations in the autonomous research group. The [API reference](API.md) lists the routes and action variants. They cover workflow creation and control, task and tool records, SSE, approvals, memory, failure analysis, repair, study control and export, hypothesis review and evaluation, reports, catalog and capabilities. The write shortcuts use the same decision service.

## 16. Frontend

Use **Autonomous Research** to select the workspace sources, enter the objective and create a draft. **Agent Activity** displays the route, limits, events and decisions. **Approval Center** exposes the frozen request and source. **Code Repair Lab**, **Optimization Lab** and **Hypothesis Lab** inspect and control their respective experiments. **Research Memory** manages references. **Autonomous Reports** separates published, observed and proposed findings and exports JSON, Markdown and PDF. The existing Research Reports screen remains. [Narrow-screen capture](phase-4/activity.png)

## 17. Security

Owner checks protect child records. Model output cannot expand the tool list, submit votes or change permissions. Generated programs run through the dedicated rootless worker. The synthetic cycle used image `0c346e9d3f0d28ff4d7bdbe5eaa1f0d2d3604aa50f159451682910494c5a33d7` with one CPU, 768 MiB, 64 PIDs, a 90-second limit per job, 8 MiB output ceiling, UID 65534, no network, a read-only root and inputs, dropped capabilities and no new privileges. The audited successful jobs reported 8.567701 CPU seconds altogether. Failed-run CPU was unavailable. [Threat model](SECURITY.md) · [Worker restrictions](SANDBOX.md)

## 18. Test results

The final default backend run passed 105 tests with 29 optional skips. The extended rootless run passed 128 with four live graph skips before the last two non-sandbox regression tests were added. Those two tests passed separately. The live graph subset passed five tests including the four skips. Frontend results were 20 unit passes, six real-API browser passes and five default browser passes with four optional skips. These suites overlap. Ruff, ESLint, TypeScript, Vite, Compose configuration, migration checks and the five-mode retrieval evaluation passed. [Commands, warnings, timing and coverage boundaries](TESTING.md)

## 19. Evaluation results

The [four-condition benchmark](EVALUATION.md) used the existing services, supervisor alone, reviewed memory and finally memory with reflection. The first three completed one of two tasks. The last completed both by recovering the designed fault in one attempt. It took 6.903 seconds versus 4.017 for the service control. All conditions retrieved both relevant sources, matched six of six page and quote references and rejected both early executions. No live generative model was used. The tiny controlled sample cannot establish a general performance advantage.

## 20. Dependencies and infrastructure

Use Python 3.11 or the tested 3.10 environment, Node 22.13+ and npm. The pins include FastAPI 0.121.3, LangGraph 1.2.18, MCP 1.30.0 and Optuna 4.9.0. The API needs SQLite or PostgreSQL and private storage. Execution needs rootless Podman, cgroups v2, seccomp, a registered immutable image, shared scratch on macOS and a dedicated worker. The extended image adds XGBoost and CPU neural network support to the existing laboratory. Vector retrieval, reranking, Neo4j, OCR and an external provider are optional. No model key is needed for the deterministic route.

## 21. Run locally

Follow [local setup](../README.md#local-setup) for a fresh virtual environment and environment file. Stop writers and back up any existing database and storage first. Configure the [worker image and limits](SANDBOX.md) in both shells. Use one scheduler per database with `AGENT_SCHEDULER=true`. Run the following from the repository root.

```sh
.venv/bin/python -m pip install -r backend/requirements.lock
npm --prefix frontend ci
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

In separate terminals run `.venv/bin/python -m backend.app.intelligence.worker` and `npm --prefix frontend run dev`. Visit [the local app](http://127.0.0.1:5173) and [API explorer](http://127.0.0.1:8000/docs). The disposable services used to measure this release have been shut down. The [test guide](TESTING.md) has separate commands for reproducing the acceptance cycle without touching user stores.

## 22. Limits and unresolved work

- The agents are bounded domain policies. An optional model can advise focus. It cannot generate arbitrary executable logic. The demo used controlled paper extraction and local document retrieval with explicit vector and Neo4j fallback warnings. The browser and retrieval suites tested those real services separately. Live cloud-model quality and authenticated third-party catalog acquisition were not evaluated.
- Each workflow centers on one lead claim. Current memory recall requires existing retrieved chunks. The latest 15 completed workflows per paper can contribute graph links. New link construction was tested locally. End-to-end persistence of every new edge in a live graph remains unverified.
- Review changes require a fresh proposal. The only automated executable repair is the demonstrated excessive KNN neighborhood after balancing. Other errors receive diagnosis and can require manual intervention. The MCP result schema validates a shared JSON envelope with domain validation in the services. A stuck native extension requires process supervision.
- Optimization supports registered finite candidates, independent supervised holdouts and an exploratory inductive K-means protocol. Grouped, temporal and cross-validation studies, ANN, DBSCAN and agglomerative tuning need additional validation adapters. Single-fit trials offer no pruning signal. The categorical configuration sampler cannot support meaningful per-parameter importance.
- The worker-seconds budget excludes review and scheduling time. The artifact budget excludes SQL overhead. CPU timing breaks ties inconsistently across runs. No independent confirmatory dataset or independent human review of the synthetic science was supplied. No production deployment, multi-scheduler reliability claim or security certification is implied.

## 23. Acceptance checklist

| Requirement | Evidence and status |
|---|---|
| Preserve Phase 1–3 | Passed exercised regressions and archive verification. Optional live cloud AI cases remain untested |
| Persistent LangGraph, supervisor delegation, nine distinct specialists, service reuse | Implemented through stage subgraphs with SQL recovery and scoped service adapters |
| MCP validation and authorization | Implemented with private typed envelopes, allowlists and domain checks. Native preemption remains limited |
| Pause, resume, cancellation and duplicate prevention | Implemented. Restart, idempotency and controlled pause/resume exercised. Interrupted external reads can repeat |
| Human authorization and invalidation | Enforced. Stale digest, replay, early execution, modified grants and owner isolation tested with fixture identities |
| Memory provenance and workspace boundaries | Implemented. Reuse requires review and compatible source references |
| Failure analysis, versioning, validation, retry ceilings and renewed review | Exercised with an actual failed job and an approved correction. Automated correction coverage is narrow |
| Actual Optuna, immutable scope, trial limits, held-out protection and unchanged baseline | Three measured candidates. Validation bundles checked for row exclusion. Original result checked after study. Final test is exploratory |
| Evidence-backed hypotheses and separate execution approval | Six matched references from two sources, two registered pairs, four completed jobs. No improvement supported |
| Frontend activity and report separation | Eight views connected to API records. Browser verified the approval and report path. Full paired study verified through API |
| Tests, recorded evaluation and security documentation | [Test record](TESTING.md), [benchmark](EVALUATION.md), [security model](SECURITY.md), [checksums](phase-4/checksums.sha256) |
| Phase 5 requirements | Priorities below. Broader scientific and operational assurances remain open |

## 24. Phase 5 preparation

1. Add scheduler leases and isolated service processes with hard deadlines before allowing concurrent schedulers. Stress-test cancellation and recovery during provider interruption and SQL contention.
2. Reserve fresh confirmatory data before the first baseline, add nested and group-aware protocols, and preregister stability and tie handling on larger studies.
3. Expand repair rules with independent fault fixtures and adapter-specific validation. Preserve fresh approval on every material change.
4. Evaluate agent choice, source entailment, novelty, retrieval coverage and live graph replay on a larger reviewed corpus. Compare models with recorded usage, explicit disclosure controls and a blinded human assessment.
5. Add retention policies for reports and storage, a centralized rate limiter and operator alerts before a shared deployment.
