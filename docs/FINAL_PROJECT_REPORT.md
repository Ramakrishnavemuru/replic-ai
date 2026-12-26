# ReplicAI Lab · final integration and evaluation

**Ready for a private academic demonstration with controlled providers and labeled replay. Full release remains open.** The [matrix](FEATURE_MATRIX.md) verifies **41 of 46 mandatory feature rows** under documented conditions. The [acceptance checklist](RELEASE_CHECKLIST.md) verifies **29 of 31 criteria**. These are counts of distinct lists. Public exposure remains blocked.

[Demo guide](DEMO_GUIDE.md) · [Recorded workflow PDF](phase-5/grid/cycle.pdf) · [Academic synopsis](academic/PROJECT_SYNOPSIS.md) · [Evidence directory](phase-5/README.md) · [Academic handoff ZIP](phase-5-delivery.zip)

## 1. Repository audit

The [40-module audit](FINAL_AUDIT.md) covers the existing frontend, backend, provider interfaces, database revisions, researcher controls, tests and artifacts. The checkout had no Git metadata. No history or tracked-file audit was possible.

## 2. Existing functionality preserved

Owner-scoped workspaces, PDF processing, scientific claim review, retrieval, graph projection, comparison, datasets, signed-in decisions, native jobs and autonomous research share the existing application. Integer Iris experiments remain separate. All 51 earlier public evidence files and 11 Phase 4 files listed in their manifests passed checksum verification.

## 3. Bugs found and corrected

Batched workspace reads removed repeated queries. Referenced paper deletion now fails with 409. An empty legacy report response no longer breaks the archive. Public health exposes less information. Migration, deletion and route inventory expectations were updated and retested. The work also found a timing-dependent study tie-break. It remains documented for future pre-registration.

## 4. Newly integrated features

A scoped dashboard, workspace history, claim links, operations view, measured evaluation page, report catalogue, worker pulse, seven report families and an integrity-checked ZIP now connect the main research stages. [Integration notes](PHASE_5.md).

## 5. Architecture

The same-origin client calls FastAPI. SQL records control evidence versions, operations and decisions. Background writers create derived text, vector and graph indexes. A separate native process checks authorized jobs and captures observations. [Architecture](ARCHITECTURE.md) and [diagrams](diagrams/README.md).

## 6. Technology stack

React 19, TypeScript, TanStack Query, Cytoscape and Vite. Python 3.11, FastAPI, Pydantic, SQLAlchemy, Alembic, SQLite or PostgreSQL, PyMuPDF, pdfplumber, Tesseract, MiniLM, Chroma, optional Neo4j and Ollama, LangGraph, MCP, pandas, scikit-learn, Optuna, ReportLab and rootless Podman. See the [direct pins](../backend/requirements.txt) and [frontend dependencies](../frontend/package.json).

## 7. Feature matrix

[All 46 features](FEATURE_MATRIX.md) identify source, test, manual status, dependencies and limitations. Five open rows concern URL import, multimodal retrieval, external discovery, security controls and deployment configuration.

## 8. Frontend page inventory

| Group | Pages |
|---|---|
| Workspace | Dashboard, Research Workspaces, Workspace overview, Paper Library, Paper Analysis, Dataset Library |
| Research intelligence | Research Assistant, Research Discovery, Scientific Claims, Knowledge Graph, Paper Comparison, Research Gaps |
| Experimentation | Dataset Intelligence, Experiment Studio, Experiment History, Verification Reports |
| Autonomous research | Autonomous Research, Agent Activity, Approval Center, Code Repair Lab, Optimization Lab, Hypothesis Lab |
| System | Research Reports, Research Memory, Autonomous Reports, Evaluation, Operations, Settings |
| Legacy tools | Research Papers, Claim Verification, Experiments, Agent Workflow |

All 32 sidebar buttons passed a real-API route and heading smoke test. This check does not exercise every form in each view.

## 9. API summary

[OpenAPI](openapi.json) contains 229 operations on 203 paths, with 182 versioned operations. New calls cover overview, portfolio listing, report and package downloads, retrieval evaluation and authenticated legacy capability detail. [API notes](API.md) describe flexible response contracts and scope.

## 10. Database migration

Revision 0005_operations adds a worker pulse without rewriting scientific records. SQLite backup integrity and foreign keys passed. PostgreSQL 14 retained a seeded record through upgrade and restore into a different database. [Recovery details](DATABASE.md).

## 11. Security findings

[The audit](SECURITY_AUDIT.md) reports nine remaining Python records across eight distinct advisory IDs in chromadb and orjson. The local environment, kernel and image supply chain remain trusted. External isolation and shared access remain unverified.

## 12. Security changes

The production configuration requires HTTPS origins. Health detail moved behind authentication. Scoped downloads, guarded deletion, selected archive fields, security headers, safer logging, private Compose bindings, build exclusions and refreshed dependency pins reduce exposure. npm audit fell from 15 affected entries to zero. Python advisory records fell from 92 to nine. These are scan snapshots.

## 13. Backend results

[Default tests](TESTING.md) passed 110 with 29 optional skips. The rootless run passed 133 with four Neo4j skips before two final contract checks were added. A separate live graph subset passed five including those four and one overlap. Five dependency warnings remained. Agent comparison passed four separately. These overlapping runs must not be summed.

## 14. Frontend results

21 Vitest tests, ESLint, TypeScript and production build passed. The original mocked report case failed until a guarded fallback was added.

## 15. End-to-end results

Six real API browser scenarios passed, including real local retrieval and sandbox execution with controlled extraction and discovery. The additional 32-route navigation test passed separately. Five legacy browser tests passed with four opt-in skips. Two of the skipped API cases ran in the phase suite. Two optional live model cases remained skipped. [Captured summaries](phase-5/validation.txt).

## 16. Retrieval benchmark

In a separate [local extraction run](phase-5/local-extraction.json) the compact Ollama pipeline found the two expected page-two accuracy claims, 94% and 89%. Both remained pending review and unverified. Optional dense and graph services were disabled in this check.

On two synthetic papers and six questions, hybrid Recall@3 was .7500, reranked .9167, graph .7500 and automatic .6667. Hybrid and reranked generation both reached .5833 phrase recall. Without retrieval the same local model scored zero on that specific metric. Literal extractive quote alignment does not establish free-form correctness. [Full table and ablations](EVALUATION.md).

## 17. Multi-agent benchmark

Two tasks per condition. The fixed service control, supervisor and memory variants completed one each. Recovery completed both using one extra job. Elapsed time ranged from 3.27 to 5.92 seconds. All four arms located both sources. No general superiority follows. [Records](phase-5/agents/).

## 18. Reproduction results

Earlier human-approved K-means runs excluded targets, used all original features without scaling and held seed 42 and ±0.02 fixed. Iris scored .551192 at k=3 and .681046 at k=2. Wine scored .559582 and .656854 respectively. **All four remain inconclusive** because original methods are uncertain. No reruns. [Source comparison, Iris warnings and logs](BENCHMARK_RESULTS.md). The separate 13 unreviewed policy cases agreed with the implemented rules. They provide no human accuracy estimate.

## 19. Self-healing

Eight of 12 injected messages received the expected specific label. Four remained unknown. The real synthetic failure had 16 training rows for 20 neighbors. One approved correction to five neighbors completed in 1.655 seconds after a 330 ms repair stage in the grid trace. The scientific verdict stayed inconclusive. [Complete record](phase-5/grid/cycle.json).

## 20. Optimization

Grid, random and TPE each completed three trials, all tying control at 6/7. Selected k = 3 scored 7/8 on a previously used test split. A separate regression selected k = 1 by CPU tie-break and scored 8/8. No demonstrated improvement or independent test. [Study details](EVALUATION.md).

## 21. Hypotheses

All six cited evidence references matched the proposal trace. Removing standard scaling gave zero mean gain over paired seeds 42 and 43. No support for improvement. [Ten-item rubric](academic/RESULTS_AND_DISCUSSION.md).

## 22. Performance

Thirty workspaces, 20 measured calls. Median matching database reads changed from 62 to 2 and endpoint time from 48.53 to 3.41 ms. These measurements used the original Python environment before repinning. [Performance scope](PERFORMANCE.md).

## 23. Deployment

Use the [native setup](../README.md) for a private demonstration. Base and optional Compose configuration checks passed. Both images built and communicated over a private Podman network. The complete Compose stack and external TLS deployment were not run. [Deployment and rollback](DEPLOYMENT.md).

## 24. Dependencies and keys

The clean .venv311 installation passed compatibility checks. The preexisting Python 3.10 environment remains untouched. The classroom demo needs no provider key. Real structured extraction needs a model. Optional cloud, graph, database and discovery credentials stay server-side. See [configuration](../.env.example). No production instance was started.

## 25. Demonstration

Run `.venv311/bin/python -m backend.tests.demo_workspace` from the repository root. Start Vite on the matching port as explained in [the guide](DEMO_GUIDE.md). Distinguish preseeded synthetic data, new local actions and the timestamped saved jobs. The temporary test VM has been removed.

## 26. Academic inventory

[17 chapters and reading guide](academic/PROJECT_SYNOPSIS.md), [18 diagrams](diagrams/README.md), [20-slide presentation outline](academic/PRESENTATION_OUTLINE.md) and [chart data](academic/chart-data.csv). All Mermaid sources including the README diagram passed syntax parsing.

## 27. Known limitations

Small synthetic tasks, controlled browser extraction, no independent human labels, no fresh final holdout, limited repair rules, timing-dependent selection, one scheduler and native worker, incomplete isolation of individual ablations and no multi-user capacity test. Fine-tuning remains optional future work.

## 28. Outstanding blockers

Unresolved Python advisory findings, incomplete live provider validation, hosted CI, private gateway and full-stack recovery verification prevent a full release. The classroom demo does not require any of these external services. No paid service was deployed.

## 29. Acceptance checklist

[All 31 criteria and release controls](RELEASE_CHECKLIST.md). The two held open concern complete integration of external paths and full deployment validation.

## 30. Evidence-based status

**41/46 mandatory feature rows and 29/31 acceptance criteria verified for the stated scope.** The result supports an academic demonstration of traceability, authorization, bounded recovery and scientific abstention. It does not establish general verification reliability or production security.
