# Final audit

The initial review covered the React route map, API dependencies, SQL ownership and migrations, indexing and retrieval, model configuration, experiment boundaries, pre-existing evidence, deployment configuration and tests. The checkout had no Git metadata. The audit covers the files present. Earlier historical reports remain as dated records. Severity reflects the effect of leaving the issue unresolved. Verified means the scoped demonstration or check passed.

[Feature-level source and test links](FEATURE_MATRIX.md) · [Test runs](TESTING.md) · [Dependency findings](SECURITY_AUDIT.md) · [Remaining gates](RELEASE_CHECKLIST.md)

| Module | Area | Status | Severity | Initial issue | Correction or required test | Outcome |
|---:|---|---|---|---|---|---|
| 1 | Repository audit | Implemented and verified | High | Historical phase labels and fragmented evidence | Inspect real modules, routes, locks and migrations | 65 application Python files, 17 TSX files and 229 operations inventoried. See feature matrix |
| 2 | Integration | Implemented and verified | High | Source to observation path spread across modules | Run complete cycle | Two papers, one dataset and 11 jobs linked in one trace |
| 3 | UI and accessibility | Implemented but not fully verified | Medium | Scattered status, responsive layout and legacy empty state | Mobile and keyboard checks | Fallback fixed, viewport checks passed. Formal accessibility assessment pending |
| 4 | Navigation | Implemented and verified | High | New and old links must coexist | Exercise every sidebar route | 32 distinct names, headings and hashes. Reload passed |
| 5 | Dashboard | Implemented and verified | High | Counts dispersed and stale verdicts possible | Check owner scope and current claim revision | Scoped SQL summaries and operational panels |
| 6 | Workspace | Implemented and verified | High | Source to result links fragmented | Trace a claim through history and downloads | Catalogue filters and page links tested |
| 7 | Reports | Implemented and verified | High | No common report contract | Generate all seven families | Shared publication model and complete workflow report |
| 8 | Export | Implemented and verified | High | Binary and table access needs ownership | Check files, second owner and page labels | 28 sample representations, rendered PDF checks |
| 9 | Reproduction package | Implemented and verified | High | No single guarded archive | Verify hashes, missing files and scope | ZIP contains approved program and aggregate artifacts, no dataset rows |
| 10 | Contribution | Implemented and verified | Medium | Claims could exceed measured evidence | Define falsifiable question and limitations | Evaluation and academic synopsis state scope |
| 11 | RAG evaluation | Implemented and verified | High | Missing no-context and lexical benchmarks | Compare common questions and BEIR metrics | Seven conditions with generation, six retrieval methods |
| 12 | Evaluation UI | Implemented and verified | Medium | No measured comparison page | Test empty state and CSV | Recorded data and sample counts available |
| 13 | Agent evaluation | Implemented and verified | High | Specialization and memory confounded | Compare four matched conditions | Service control and three supervisor arms. No learned single-agent comparison |
| 14 | Reproduction benchmark | Implemented but not fully verified | High | Original methods incomplete | Check public manifests and differences | 4/4 observations retained. No new public repetitions or method equivalence |
| 15 | Scientific evaluation | Partially implemented | High | No independently reviewed labels | Test method, threshold and abstention | 13 unreviewed policy tests by user choice. Human accuracy unavailable |
| 16 | Self-healing | Partially implemented | Medium | One supported correction, several generic diagnoses | Inject 12 messages and run actual fault | 8 specific categories and one approved retried fault. Four unknowns |
| 17 | Optimization | Implemented and verified | Medium | No matched sampler comparison | Compare grid, random and TPE | All tied, CPU tie-break changed in regression |
| 18 | Hypothesis evaluation | Implemented and verified | Medium | Proposal could be mistaken for evidence | Inspect citations and complete pairs | Six matching references from two sources, two pairs, no observed gain |
| 19 | Ablations | Partially implemented | Medium | Several components change together | Compare matched arms and offline policy | Reranking, graph, memory and comparability comparisons. Critic-only and correction-only effects unresolved |
| 20 | Optional LoRA | Not implemented | Low | No independent labeled training set | Defer until licensed data and holdout exist | Future work only |
| 21 | Security review | Implemented but not fully verified | High | Residual advisories and deployment uncertainty | Check dependency records and negative tests | Eight distinct Python advisory IDs open. Independent review pending |
| 22 | Hardening | Partially implemented | High | Health detail, headers, input and access boundaries | Anonymous and cross-owner tests | Local controls passed. Shared perimeter unverified |
| 23 | Performance | Implemented and verified | Medium | Repeated workspace queries | Compare matched samples | 62 to 2 median selected reads |
| 24 | Operations | Implemented but not fully verified | Medium | Worker state invisible to API | Check health, status and queue views | Pulse and operational summaries implemented. No long-running alert test |
| 25 | Automated testing | Implemented and verified | High | Missing contract and export regression checks | Run default, engine, graph, unit and browser suites | Results and earlier failures in TESTING |
| 26 | End-to-end flow | Implemented and verified | High | No single full chain | Trace controlled intake through paired evaluation | Integrated backend path and separate browser scenarios |
| 27 | Data integrity | Implemented and verified | High | Schema drift and referenced paper deletion | Upgrade populated schemas and restore | 0005 preserved prior data. Explicit report removal tested |
| 28 | Container configuration | Implemented but not fully verified | High | No private store overrides | Build both images, check proxy and Compose | Passed individually. Full stack startup pending |
| 29 | Configuration | Implemented and verified | High | Scattered settings and credentials | Group environment, validate production values | Server secrets only. Per-workflow budgets remain typed request fields |
| 30 | CI | Implemented but not fully verified | High | Missing release jobs | Define installation, tests, audit, image builds | Local commands verified. Hosted workflow unexecuted and audit remains blocking |
| 31 | Production | Blocked by external dependency | High | Shared deployment controls unverified | Require remediation and operator sign-off | Private only. No public rollout |
| 32 | Academic documentation | Implemented and verified | Medium | No consolidated manuscript | Check requested sections against measurements | 17 chapters with references |
| 33 | Diagrams | Implemented and verified | Medium | Distributed architecture descriptions | Parse Mermaid syntax | 18 diagrams plus README parsed |
| 34 | Presentation | Implemented and verified | Low | No coherent slide data | Connect each result to source | 20-slide outline with CSV |
| 35 | Demonstration | Implemented and verified | High | Live model dependency and job duration | Seed temporary data and replay complete cycle | Seed and restart passed. Live execution remains separate |
| 36 | Developer setup | Implemented and verified | High | Mixed local Python packages | Install isolated runtime and test | Clean Python 3.11 compatible. Original environment preserved |
| 37 | Organization | Implemented but not fully verified | Medium | Generated assets and sensitive directories | Check ignores and package boundaries | Ignore lists expanded. No Git metadata to audit tracked files or history |
| 38 | Feature validation | Implemented and verified | High | Uneven evidence | Document each required row | 46 rows, 41 verified within scope |
| 39 | API verification | Implemented but not fully verified | High | Flexible old contracts and missing snapshot | Compare schema, exercise key client requests | 229 operations tracked. Exhaustive runtime validation pending |
| 40 | Scientific integrity | Implemented and verified | High | Possible confusion of fixture and public work | Check preserved artifacts, approval gates and tolerance | Original public records unchanged. Synthetic decisions explicitly separated |

## Issues discovered while verifying

The first populated-schema assertion still named revision 0004. The migrated database correctly reported 0005. The comparison regression expected implicit deletion and now checks explicit removal. The older report mock omitted the new catalogue and exposed an unguarded read. The UI now retains the legacy archive with an unavailable state. The first route-count test omitted one entry in its expected total. The corrected inventory was checked against all 32 entries. The private proxy smoke returned transient 502s before backend readiness, then succeeded. Keep readiness ordering in deployment. Successful reruns and scope are documented in [Testing](TESTING.md).
