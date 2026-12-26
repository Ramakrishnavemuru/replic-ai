# Completion status — 2026-10-28

| Module | Status | Evidence / limit |
|---|---|---|
| Auth, owner isolation, projects, SQLite | IMPLEMENTED AND TESTED | Backend API tests, browser registration/project |
| PDF text, regex claims, page BM25, graph | IMPLEMENTED AND TESTED | Synthetic upload and API/browser checks; OCR unavailable |
| LangGraph plan/checkpoint, approval | IMPLEMENTED AND TESTED | Restart, owner/hash/single-use tests; sample-only plan |
| Podman runner integration | IMPLEMENTED BUT UNVERIFIED | CLI process tests; VM socket unavailable |
| Podman real metrics and sandbox enforcement | PARTIALLY IMPLEMENTED | No live container acceptance; no accuracy claimed |
| Scientific verification and report | IMPLEMENTED AND TESTED | Classification and no-run PDF tests; completed-run path only with process double |
| React experiment workflow | IMPLEMENTED BUT UNVERIFIED | Build and prior browser flow; no live Podman result |
| LLM provider adapters | IMPLEMENTED AND TESTED | Mock transport tests and real Ollama structured call; full chat failed citation validation |
| Scientific LLM extraction and review | IMPLEMENTED AND TESTED | Provenance validation test and real Ollama extraction smoke |
| Sentence Transformer and Chroma | IMPLEMENTED AND TESTED | Real embedding, persisted Chroma index/restart/query, browser index |
| BM25/vector/hybrid RRF retrieval | IMPLEMENTED AND TESTED | Unit mode tests, actual Chroma smoke, measured toy evaluation |
| Cross-encoder reranking | IMPLEMENTED AND TESTED | Real model evaluation and text-pair unit test |
| Corrective retrieval | PARTIALLY IMPLEMENTED | Bounded retry tests; real provider workflow incomplete |
| Grounded answer and citation validation | IMPLEMENTED AND TESTED | Invalid cites rejected; alias repair yielded real Ollama cited answer on synthetic sample |
| React research assistant | IMPLEMENTED AND TESTED | Build, browser indexing/status and live cited answer with conversation selector |
| Retrieval evaluation | PARTIALLY IMPLEMENTED | Three-question single-page smoke; faithfulness and corrective results unmeasured |
| OCR, arbitrary ML paper reproduction, full agent autonomy, MCP, Neo4j, LoRA | NOT IMPLEMENTED | Later phases |

## Phase 3 and 4 extension

| Module | Status | Evidence / limit |
|---|---|---|
| Neo4j driver, schema templates, parameterized graph APIs | IMPLEMENTED AND TESTED | Native Community service, live integration, scoped API demo |
| Source-backed graph indexing and deletion | IMPLEMENTED AND TESTED | Live duplicate index, traversal, reviewed entity, owner isolation and cleanup test |
| GraphRAG retrieval and citations | PARTIALLY IMPLEMENTED | Two synthetic PDFs retrieved through BM25 + Chroma + Neo4j; real Ollama cited answer; broad accuracy evaluation absent |
| Cytoscape graph explorer | IMPLEMENTED BUT UNVERIFIED | TypeScript/Vite build and real API data; browser interaction not checked |
| Reviewed extraction to source-backed graph entities | IMPLEMENTED AND TESTED | Live synthetic curated extraction with literal quote; real LLM extraction produced unreviewed claim/objective candidates only |
| Entity resolution, graph evaluation and broad multi-hop retrieval | PARTIALLY IMPLEMENTED | Conservative aliases, intent-aware fixed traversal; no broad measured graph benchmark |
| Phase 4 autonomous multi-agent supervisor, six specialists, memory and evaluation | NOT IMPLEMENTED | Phase 3 live acceptance gate pending; prior fixed Iris LangGraph path remains |
