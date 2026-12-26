# ReplicAI Lab target and build gates

This document translates the supplied **Autonomous Multi-Agent Research Verification and Experiment Reproduction Platform** description into local, testable work. The intended runtime is SQLite, Ollama, ChromaDB, Neo4j, LangGraph, MCP and rootless Podman. A public paper or dataset may be imported, but inference and experiment execution remain local. A synthetic fixture is a wiring check, not evidence of scientific generalization.

## Product workflow

1. Import a PDF or permitted paper URL. Preserve file hash, page, table or figure location, and extraction method. Scanned pages require OCR before claims are extracted.
2. Identify candidate testable claims and let a researcher correct them. Do not promote an LLM candidate to a reviewed fact automatically.
3. Retrieve paper passages, graph paths, datasets and implementation references with source citations. Show when evidence is missing or retrieval services are unavailable.
4. Let a LangGraph supervisor choose research, methodology, data, coding, execution or critic work based on persisted state. Bound retries and tool calls.
5. Present a reproducible plan, dataset identity, code hash and resource limits for human approval. Consume approval once for the exact code. Execute only in the existing rootless Podman sandbox.
6. Persist actual logs, exit status and validated measured metrics. Compare observations with the claim and record missing information and a justified next action. A single different metric is not automatically a contradiction.
7. Generate a report separating source claims, retrieved evidence, planned work, executed work, measured results, verification status and limitations.

## Current baseline and limits

The latest local audit (`FINAL_LOCAL_PROJECT_AUDIT.md`) verified a synthetic Iris path, local RAG and GraphRAG smoke checks, rootless Podman execution and a measured PDF. Those results do **not** establish the target architecture. The current LangGraph path uses fixed routing and fixed Iris code. There is no MCP server or client in the application, no OCR or figure understanding, and no broad experiment or benchmark suite. The local Ollama extraction path was subsequently repaired and verified on a seven-page PDF and a browser fixture; its candidates still need human review.

## Ordered implementation gates

| Gate | Work | Required acceptance evidence |
|---|---|---|
| 1. Document and evidence layer | OCR for scanned PDFs, layout-aware tables and figures, reviewed claim/entity correction, multi-paper graph evidence. | Real scanned and born-digital PDFs; page and region provenance; negative retrieval cases; owner-isolated Neo4j and Chroma queries; browser correction flow. |
| 2. Autonomous LangGraph | Six specialist nodes with state-based supervisor routing, bounded reflection, persistent scoped memory and restart recovery. | Distinct tasks choose different routes; missing evidence triggers retrieval or clarification; failed execution is not reported as success; state survives restart; authorization checks hold. |
| 3. MCP tools | Real local MCP server/client protocol, discovery and invocation; scoped research, file, database and execution tools; audit trail. | Protocol-level tests through the client; cross-user and wrong-agent calls rejected; execution requires exact-code, single-use approval and still uses Podman. |
| 4. Experiment families | Dataset and model registry for Iris, Breast Cancer, Wine, Diabetes and a small PyTorch model; plan/code generation constrained to supported templates. | Each run executes in rootless Podman with unchanged isolation; dataset identity, seed, split, predictions, logs and appropriate metrics persist; incompatible claims are inconclusive. |
| 5. Evaluation and delivery | Independent claim/evidence benchmark, retrieval and agent ablations, reproducibility cases, measured reports and full browser acceptance. | Holdout data separate from synthetic fixtures; Recall@K/precision/MRR plus citation grounding and task success; uncertainty and failure counts; PDF upload through approved run and report in one browser test. |

Do not mark a gate complete because a UI control or mock test exists. Each gate needs a real service test and a persisted artifact or response. Avoid assigning a numerical confidence percentage without calibration data. "Contradicted" requires comparable methodology and repeated evidence sufficient to rule out ordinary run variation; until then, classify a discrepancy as partial or inconclusive.

## Research contribution

The proposed **confidence-aware experimental verification engine** should use traceable evidence and measured outcomes to decide whether to retrieve, ask for clarification, run an approved experiment or stop as inconclusive. Evaluate it against standard RAG and a single-agent baseline on a curated set of open, reproducible experiments. SciFact and BEIR can assess retrieval, but neither alone validates experiment reproduction. Curate a separate 10–20 case reproduction set with source papers, accessible data, permitted code, reported metrics and known limitations.

The first implemented slice adds deterministic `evidence_basis`, `missing_information`, `next_action` and `reproduction_status` to the existing critic result. It does not yet make the LangGraph supervisor autonomous or provide a calibrated confidence score.

## Verification run for this slice

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests` — **36 passed, 4 optional integration skips** on 2026-11-01. The skipped tests are not evidence for live Podman or Neo4j in this run. Existing prior live-service results remain documented in `FINAL_LOCAL_PROJECT_AUDIT.md` with their original scope.
