# Security assessment · private candidate

**Release blocker** — the dependency gate remains open. This was a configuration, dependency and application-control review with owned fixtures. No independent penetration assessment, software supply-chain attestation or hostile multi-tenant isolation certification was conducted.

| Boundary | Evidence and change | Remaining risk and decision |
|---|---|---|
| Authentication and origins | Session rotation, expiry, HttpOnly handling, origin checks and access tests in test_intelligence. Production requires a long secret and HTTPS origins. | A proxy must enforce TLS and private access. Registration is available. No central identity assurance was tested. |
| Object access | Owner queries cover portfolio lists, child documents, run files and ZIP downloads. Second-user and anonymous controls exercise the new routes. Referenced paper deletion returns 409. | Workspace deletion still needs careful operator authorization. Revocation cannot retract downloaded copies. |
| Input | Size and page ceilings, parsing timeout, confined paths, URL destination and redirect checks. Controlled OCR, password, import and mixed-DNS tests. | Native PDF and data parsers remain trusted. Use separate processes and private storage. Restrict host egress. |
| Research and models | Re-resolve citations against scoped SQL versions. Untrusted text has no tool credentials. Scoped MCP operations require stage, owner and budget. Stale and repeated approvals fail. | A quotation can still be misleading. Treat external transfer as disclosure. No cloud evaluation. |
| Execution | Static templates, no host evaluation, rootless image ID, network disabled, one CPU, dropped privileges, read-only inputs, capped resources. Tested on a disposable engine. | Host kernel, build provenance and administrators remain trusted. No arbitrary Python or public access. |
| Logs, downloads and API | Public health reduced to status, legacy detail authenticated, workflow errors sanitized. Response policies, CSV escaping, selected fields and archive checksums. | Reports may contain licensed text, sensitive column names, metrics or source quotations. Review before sharing. Checksums alone cannot authenticate a publisher. |
| Availability | Bounded uploads, per-client process limits, workflow quotas, single worker and scheduler, Compose resource limits. | No distributed rate limiter or load test. Behind a proxy, clients may share the same process quota. |
| Supply chain | Fresh Python install and compatibility check. Updated web toolchain, server, parser, model and storage libraries. CI has a blocking audit stage. | Python findings remain unresolved. Recheck each platform and built image before release. |

## Dependency records

[Initial npm](phase-5/npm-audit.json) reported 15 affected entries including four critical. [Final npm](phase-5/npm-final.json) reported zero in the checked lock. [Initial Python](phase-5/pip-audit.json) contained 92 advisory records. [Final Python](phase-5/pip-final.json) contains nine records, eight distinct IDs, on chromadb 1.5.9 and orjson 3.13.0. One Chroma ID occurs twice. No fix was listed in this scan for the remaining entries. Embedded storage has no separately exposed Chroma HTTP server. This narrows exposure without resolving the advisories. Audit counts are tool output, not independent severity or reachability assessments.

Keep access private. Review vendor fixes, rebuild both locks, rerun audit and tests, check images and review risk with the deployment owner. Do not suppress findings simply to pass CI. Keep local environment files, data, secrets, checkpoints and models outside source and build contexts. Rotate exposed secrets and revoke sessions after a suspected disclosure.

Review criteria include the [OWASP authorization guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) and [upload controls](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html). See [deployment checks](RELEASE_CHECKLIST.md).
