# Phase 2 verification — 2026-10-28

Incremental services under `backend/app/rag`: configuration, LLM providers,
page-preserving chunks, Sentence Transformer embeddings, persistent Chroma,
BM25, RRF fusion, cross-encoder reranking, bounded corrective retrieval,
structured extraction, citation validation, answers and measured evaluation.
Protected API routes, SQLite extraction/conversation/evaluation tables, and
React research assistant added. Existing routes remain.

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests`: 26 passed, 1 skipped at first Phase 2 run; rerun after final changes required.
- `npm run build`: passed, 29 modules, Vite 6.4.5.
- Real `SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')` inference returned shape `(1, 384)`.
- `HF_HOME="$PWD/data/models" USE_TF=0 .venv/bin/python scripts/rag_demo.py --evaluate`: persisted one actual chunk in Chroma and queried BM25, vector and hybrid modes successfully. Results in `data/rag-demo-results.json`.
- On three questions all four measured retrieval modes showed Recall@K, Precision@K and MRR of 1.0 on a single relevant page. This tiny test is a wiring smoke check, not a quality claim. Corrective answer mode had zero measured cases because no LLM was configured at the time. Citation validity and faithfulness were null.
- OpenAI-compatible and Ollama HTTP formats, retry, validation and error paths covered by deterministic transport tests. Live Ollama smoke pending.
- Podman Machine VM startup remained stuck at Fedora CoreOS `ignition-fetch-offline.service` for more than two minutes; no actual experiment metrics claimed.

Final checks on resumed turn: `27 passed, 1 skipped` backend tests; TypeScript/Vite
build passed. Ollama 0.40.11 served downloaded `qwen2.5:0.5b`; `/ai/status`
reported connected in the browser. A direct real model structured-output call returned
an answer with a matching evidence ID. The complete `scripts/rag_demo.py
--require-llm --evaluate` workflow returned HTTP 503 because the model produced
invalid citations twice, which the application withheld. Therefore a full live
RAG answer is **not verified**; the small model is unreliable with the full
schema/context. Browser registration, project creation, synthetic sample import,
model status and real semantic indexing were observed. Browser chat was submitted,
but a complete rendered cited answer was not established.

Podman machine retry remained unable to connect to the engine socket (`ssh:
handshake failed ... connection reset by peer`). No real container execution,
security flag enforcement, measured accuracy or completed report was claimed.

A targeted repair passed a second **real** `rag_demo.py --require-llm` run:
Ollama generated a fact statement citing the exact ingested Chroma chunk ID; the
LLM extraction saved one item with literal page evidence. Output is
`data/rag-live-results.json`. The prior rejected output remains recorded above.
Short citation aliases are mapped only to the evidence supplied to the model
and validated against actual retrieved IDs before storage/display. This is a
local one-paper smoke result, not a faithfulness benchmark.

Final regression after citation repair: 27 passed, 1 skipped. The live smoke
answer has a valid source ID and extraction saved one literal quoted item.

Connected browser after backend restart: POST `/projects/13/chat` returned HTTP 200;
React rendered the measured live statement “The synthetic fixture reports that
Logistic Regression achieves 95% accuracy on the Iris dataset” with clickable
`Paper 14 · p. 1` citation, retrieval trace and persisted conversation selector.
The question, citation and source paper were observed in the accessibility tree.
