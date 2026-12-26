# Acceptance and release checklist

**29/31 acceptance criteria verified** within the private demonstration scope. **41/46 feature rows verified** in the [feature matrix](FEATURE_MATRIX.md). Section 45 criteria and section 41 features overlap. Neither denominator is a production readiness score. “Open” includes implementation that lacks the required live evidence. See [test runs](TESTING.md), [measured evaluations](EVALUATION.md) and [audit](FINAL_AUDIT.md).

| # | Requested acceptance criterion | Status | Evidence or open condition |
|---:|---|---|---|
| 1 | All essential Phase 1–4 functionality is integrated. | Open | End-to-end local paths pass. External import, vision and discovery integrations lack complete live verification |
| 2 | The application starts successfully using documented commands. | Verified | Clean native launch, seeded restart, frontend and private image smoke |
| 3 | Users can securely authenticate. | Verified | Local rotation, expiry, logout and cross-owner tests. External TLS is a separate release gate |
| 4 | Research workspaces function correctly. | Verified | CRUD, IDOR, workspace list and selection checks |
| 5 | Research papers can be processed and analyzed. | Verified | PDF and OCR tests plus [live local extraction](phase-5/local-extraction.json) on two synthetic papers. Browser suite used a controlled provider |
| 6 | Advanced RAG retrieves evidence with valid citations. | Verified | Six search methods with checked references. Retrieval relevance is imperfect |
| 7 | Scientific knowledge graphs are functional. | Verified | Disposable real Neo4j subset and fallback handling |
| 8 | Multiple research papers can be compared. | Verified | Two-paper comparison, edit and report checks |
| 9 | Research gaps include supporting evidence. | Verified | Gap findings contain referenced supporting passages |
| 10 | Dataset intelligence uses actual calculated statistics. | Verified | Versioned 40-row dataset with calculated profile |
| 11 | Experiment plans are valid and reproducible. | Verified | Registered settings and split manifests in the tested template scope |
| 12 | Generated code is validated. | Verified | Template validation, contracts, recorded code hash and static checks |
| 13 | Human approval is enforced. | Verified | Reject stale, absent and reused grants. Synthetic owner decisions exercise the gate |
| 14 | Approved experiments execute securely. | Verified | Rootless live jobs with approved static templates in a private environment |
| 15 | Actual experiment metrics are recorded. | Verified | Measured metrics, logs and checksummed artifacts |
| 16 | Scientific verification follows documented rules. | Verified | Documented rule behavior on 13 unreviewed cases and a real synthetic workflow. No human accuracy assessment |
| 17 | Multi-agent workflows execute correctly. | Verified | 37 checkpoints per complete cycle |
| 18 | MCP tools enforce permission boundaries. | Verified | 74/74 allowed operations per cycle plus negative authorization tests |
| 19 | Persistent memory is isolated and provenance-aware. | Verified | Scoped reviewed references and isolation tests |
| 20 | Code repair attempts are bounded. | Verified | Repair budget, explicit new approval and unrecoverable-stop tests |
| 21 | Optimization studies record actual measured results. | Verified | Control and three measured trials per sampler in the archived studies |
| 22 | Hypotheses are scientifically testable. | Verified | One explicit contrast with variables, controls, metric, seeds and threshold |
| 23 | Reports can be generated and exported. | Verified | Seven report types × four formats plus ZIP |
| 24 | Frontend uses real backend data. | Verified | Real FastAPI browser suite, owner records and empty benchmark fallback |
| 25 | Security tests have been executed. | Verified | Negative controls and dependency audits executed. Findings remain |
| 26 | Essential automated tests pass. | Verified | Default, live worker and graph, frontend and browser tests passed after fixes |
| 27 | Actual academic benchmark results are recorded. | Verified | Raw records and evaluation protocols. General scientific performance remains unknown |
| 28 | Deployment instructions are complete. | Open | Native and private runbooks written. Full Compose stores, reverse proxy TLS and recovery walkthrough remain unverified |
| 29 | Academic documentation reflects the real implementation. | Verified | 17 chapters, measured CSV, 20-slide outline and 18 Mermaid diagrams |
| 30 | Remaining limitations are explicitly documented. | Verified | Security, sampling, approvals, timing and unresolved release gates disclosed |
| 31 | A reproducible end-to-end demonstration is available. | Verified | Seeded temporary workspace and recorded cycle, separate rootless test and offline verifier |

## Before sharing outside a local demonstration

- [x] Clean install, compatibility check, local application startup, typed frontend build and route checks.
- [x] Test private object access, review scope, stale grants, template integrity, resource controls and restricted job execution.
- [x] Verify SQL upgrade and backup restore on temporary stores. Verify earlier evidence hashes.
- [x] Lint configuration and build both images. Probe the private nginx path after backend startup.
- [ ] Resolve or formally assess remaining dependency findings and obtain a passing release audit. Rebuild and verify supply-chain metadata.
- [ ] Run hosted CI, exercise full private Compose with target store versions and a native worker, and restore all persistent data together.
- [ ] Validate private gateway access, TLS, secure cookies, quotas, alerting, rate limiting, key rotation, logging and recovery under load.
- [ ] Verify provider behavior with authorized non-sensitive data and review model-transfer terms. Perform accessibility and cross-browser checks.
- [ ] Obtain an independent security review before broader exposure. No public release is authorized by this checklist.

An independent scientific evaluation is a separate research milestone. Retain the 13 current cases as unreviewed policy tests. Future public executions need their own human decision on frozen configurations.
