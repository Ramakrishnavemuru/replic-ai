# API reference

## Phase 5 contract

[Machine-readable OpenAPI](openapi.json) lists 203 paths with 229 operations. There are 182 versioned operations. Method totals are 133 GET, 74 POST, 10 PATCH, 9 DELETE and 3 PUT. The [contract tests](../backend/tests/test_contract.py) compare the full schema and require unique operation IDs. Some historical handlers return flexible objects or files with underspecified response schemas. Browser and API tests cover representative calls, without exhaustive response-shape validation.

All rows below are authenticated GETs relative to `/api/v1`. The frontend helper adds /api. Use the full prefix for raw downloads.

| Path | Input and output |
|---|---|
| `/overview` | Optional workspace_id. Owner totals, recent measurements, activity and status |
| `/portfolio` | Optional workspace_id, kind and claim_id with limit and offset. Returns total and items in time order |
| `/portfolio/{workspace_id}/reports/{kind}/{key}` | kind is paper, comparison, dataset, experiment, optimization, hypothesis or workflow. Use the catalogue key, including dataset **version** and execution ID. format accepts json, pdf, markdown and csv |
| `/portfolio/{workspace_id}/packages/{run_id}` | Checksummed ZIP for a completed run with valid artifacts |
| `/evaluations/retrieval` | Recorded fixture aggregates only, with sample counts and model metadata |
| `/system/legacy-execution` | Authenticated capability detail moved from public health |

Missing authentication returns 401. Out-of-scope resources generally return 404. Invalid inputs produce 422 and stale approvals, referenced paper removal or invalid packages can return 409. Honor 429 and request IDs. Paths `/health` and `/ready` are shallow operational probes. Original unversioned APIs are retained for compatibility with the integer claim workflow. Prefer versioned routes for new integrations. No removal date is set.

## Phase 4 REST and streaming

All paths in this section use `/api/v1`. Use the signed-in session or existing bearer authentication. Every workflow and child is resolved through its owner and workspace. See **Autonomous research** in `/docs` for typed inputs. Workspace collections take `workspace_id` with `limit` and `offset` where applicable. Invalid state and stale decisions generally return 409. Out-of-scope objects return 404. Existing origin, body and rate controls apply. Activity reads share a per-client allowance of 900 per minute per process. Ordinary writes share 90 per minute.

| Method | Path or suffix | Use |
|---|---|---|
| GET | `/agents`, `/agents/{id}/capabilities`, `/system/agent-capabilities`, `/system/mcp-capabilities`, `/system/agent-catalog` | Roles, tools, policies and catalog options |
| POST, GET | `/workflows` | Create an idempotent draft or list drafts and runs |
| GET | `/workflows/{id}` and suffixes `/status`, `/tasks`, `/agent-runs`, `/tool-calls`, `/events`, `/stream`, `/report` | State, stage decisions, tool records, event replay, SSE and report |
| POST | `/workflows/{id}/start`, `/pause`, `/resume`, `/cancel`, `/resources/request` | Control the workflow or request draft resources |
| GET | `/approvals`, `/approvals/{id}` | Inspect frozen requests and review evidence |
| POST | `/approvals/{id}/approve`, `/reject`, `/request-changes`, `/clarify` | Record one decision |
| GET | `/memory`, `/memory/{id}` | Retrieve references and provenance |
| PATCH, DELETE | `/memory/{id}` | Change review status or forget an entry |
| POST | `/runs/{id}/analyze-failure`, `/runs/{id}/repair` | Diagnose or start a separate repair workflow |
| GET | `/repairs`, `/repairs/{id}`, `/repairs/{id}/attempts`, `/repairs/{id}/diff` | Review the original and proposal |
| POST | `/repairs/{id}/validate`, `/repairs/{id}/retry` | Check contracts or submit a decision for the proposed change |
| POST, GET | `/optimization/studies` | Start planning from a baseline or list studies |
| GET | `/optimization/studies/{id}` and suffixes `/trials`, `/results`, `/best-configuration`, `/export` | Frozen space, validation, costs, selection and export |
| POST | `/optimization/studies/{id}/start`, `/pause`, `/resume`, `/cancel` | Decide on study scope or control the underlying workflow |
| POST | `/hypotheses/generate` | Start evidence gathering for a proposal |
| GET | `/hypotheses`, `/hypotheses/{id}`, `/hypotheses/{id}/evidence`, `/hypotheses/{id}/results` | List proposals and inspect evidence or outcomes |
| PATCH, POST | `PATCH /hypotheses/{id}` or `POST /hypotheses/{id}/review` | Register reviewer disposition |
| POST | `/hypotheses/{id}/design-experiment`, `/hypotheses/{id}/evaluate` | Register a paired design or submit an execution decision |

A minimal investigation body follows. Replace the IDs with owned resources and supply a fresh client key for each independent draft.

```json
{"workspace_id":1,"objective":"Compare the reported test accuracies","paper_ids":[1,2],"workflow_type":"investigation","request_key":"investigation-001"}
```

The creation key is unique within the workspace. Repeating the same request returns its workflow. The workflow types and transitions are in [LangGraph workflows](LANGGRAPH_WORKFLOWS.md). Reproduction and complete cycles require `claim_id` and `dataset_version_id`. Optimization and discrepancy analysis need `baseline_id`. Study creation and hypothesis generation return the underlying workflow. Follow the workflow state for the eventual resource ID. Use `search`, `budget`, `settings`, `reflection`, `memory` and `use_ai` as documented in [the request schema](../backend/app/intelligence/agents/core.py).

Use `events?after=` with the last observed numeric event ID, or reconnect to the stream with `Last-Event-ID`. Reports and study exports support `format=json`, `format=markdown` and `format=pdf`. A report fetched before completion is provisional.

A decision must reference the exact `digest` from the request, include `reviewed` set to true for approval and can include a `note`. The retry, study start and hypothesis evaluate shortcuts route through the same authorization checks. Resuming a paused workflow cannot approve a pending request. See [Human approval](HUMAN_APPROVAL.md).

Open [Swagger UI](http://127.0.0.1:8000/docs) or [the generated OpenAPI document](http://127.0.0.1:8000/openapi.json) while the API runs. Routes below use `/api/v1` unless explicitly marked as root. Browser requests go to the same paths through Vite or nginx. Legacy browser URLs such as `/api/projects` map to `/projects` on FastAPI.

Register, then log in. Browser sessions use an HttpOnly cookie. Keep the cookie across requests, including authenticated downloads. Refresh rotates the live session and logout revokes it. Expired sessions require login. API failures return `detail` and `request_id`. The request ID also appears in `X-Request-ID`. Authenticated resources return 404 when owned by someone else.

| Method | Route | Purpose |
|---|---|---|
| GET | `/health`, `/ready` at root | Legacy execution diagnostics and database/storage readiness |
| POST | `/auth/register`, `/auth/login` | JSON email and password, 12–200 characters |
| POST | `/auth/refresh`, `/auth/logout` | Rotate or revoke |
| GET | `/auth/me`, `/dashboard` | Profile or account aggregates and recent papers |
| PATCH | `/auth/preferences` | Set provider to server, none or the configured provider |
| GET | `/system/capabilities` | Public model configuration for the current user, OCR, worker and file limits. Add `probe=true` to check connectivity |
| GET, POST | `/workspaces` | List with optional q or create with name and optional topic, description and tags |
| GET, PATCH, DELETE | `/workspaces/{project_id}` | Details, partial update or cascade delete |
| POST | `/workspaces/{project_id}/papers/upload` | Multipart repeated files fields or a single file field |
| POST | `/workspaces/{project_id}/papers/import` | JSON url with a public URL or DOI |
| GET | `/doi?doi=...` | Crossref metadata without inserting a record |
| GET | `/papers`, `/workspaces/{project_id}/papers` | Global or scoped library. Supports q, exact tag, status and sort of newest, oldest, title or year |
| GET, PATCH, DELETE | `/papers/{paper_id}` | Read, edit publication metadata or remove a paper |
| GET | `/papers/{paper_id}/download`, `/papers/{paper_id}/preview/{number}` | Original PDF attachment or rendered PNG, first page is 1 |
| GET, POST respectively | `/papers/{paper_id}/status`, `/papers/{paper_id}/retry` | Latest job and 100 recent events, or queue failed, partial or legacy ingestion |
| GET | `/papers/{paper_id}/pages`, `/papers/{paper_id}/sections` | Page text and ordered extraction elements |
| GET | `/papers/{paper_id}/tables`, `/papers/{paper_id}/figures` | JSON structures with locations |
| GET | `/papers/{paper_id}/tables/{table_id}/csv`, `/papers/{paper_id}/figures/{figure_id}/image` | Download CSV or a protected PNG |
| GET | `/papers/{paper_id}/analysis`, `/papers/{paper_id}/readiness` | Model facts with evidence and missing fields, or the checklist |
| GET | `/claims`, `/papers/{paper_id}/claims` | Filter by workspace_id, q, kind, review or testable |
| POST | `/papers/{paper_id}/claims/extract` | Queue model extraction on existing text or process a legacy paper |
| GET, PATCH | `/claims/{id}` | Fetch a UUID claim or update allowed fields. Edits return to pending |
| POST | `/claims/{id}/review` | Set review_status to pending, accepted or rejected |
| GET | `/claims/{id}/evidence`, `/claims/{id}/revisions` | Literal references, or immutable original and latest-first snapshots |

Collections use `limit` from 1 through 100 and a zero-based `offset`. Responses contain `items` and `total`. Paper metadata accepts title, authors, abstract, doi, year, venue, language, source_url and tags. Authors and tags are arrays. Identifiers, internal filenames, checksums and job status cannot be edited.

## Example local session

Use an existing test account. Read credentials from the terminal into memory. The following Python snippet expects the backend virtual environment.

```python
from getpass import getpass
from pathlib import Path
import httpx

with httpx.Client(base_url="http://127.0.0.1:8000/api/v1/", timeout=60) as client:
    credentials = {"email": input("Email "), "password": getpass()}
    client.post("auth/login", json=credentials).raise_for_status()
    project = client.post("workspaces", json={"name": "Local test"}).raise_for_status().json()
    with Path("sample-data/synthetic_iris_claim.pdf").open("rb") as handle:
        result = client.post(f"workspaces/{project['id']}/papers/upload",
                             files={"files": ("fixture.pdf", handle, "application/pdf")})
    paper = result.raise_for_status().json()["items"][0]
    print(client.get(f"papers/{paper['id']}/status").raise_for_status().json())
    client.post("auth/logout").raise_for_status()
```

Uploads return 202 with `items` and `errors` per batch. Import returns one paper. Single-file rejections use 409 for duplicates, 413 for size or 422 for unreadable inputs. Other expected errors include 401 for session expiry, 403 for a blocked origin, 408 for preflight timeout, 429 for throttling and 503 for service failures. Jobs can finish partially even after a 202. Inspect status and analysis before assuming an AI result exists.

The original `/auth/login` still returns a bearer token to legacy API clients. Use the versioned cookie login for browser work. The original experiment, retrieval, graph, assistant, report, project and paper paths remain available. The original `/claims/{integer}` experiment candidate and `/api/v1/claims/{uuid}` scientific record serve separate workflows.

## Phase 2 endpoints

These paths share the authenticated `/api/v1` prefix. Workspace and paper IDs remain integers. Use the actual workspace ID in `workspace_id`. An empty `paper_ids` array searches the workspace. Every explicit paper must belong to it. The graph and search services recheck the scope before gathering context.

| Method | Path | Inputs and behavior |
|---|---|---|
| POST | `/papers/{id}/index` or `/papers/{id}/reindex` | Queue work and return 202. Repeated submissions during active work coalesce |
| GET | `/papers/{id}/index-status`, `/papers/{id}/chunks` | Job details or paginated evidence with optional `content_type` |
| GET | `/workspaces/{id}/index-stats`, `/research/settings` | Owner-scoped counts, jobs and recent titles, or service health and safe server settings |
| POST | `/retrieval/vector`, `/retrieval/keyword`, `/retrieval/hybrid`, `/retrieval/graph`, `/retrieval/automatic`, `/retrieval/corrective` | The path selects the strategy. Returns a run ID, answer, cited statements, evidence, trace, warnings and unresolved parts |
| POST, GET | `/research/conversations` | Create with workspace_id and title, or list by workspace_id |
| GET, DELETE | `/research/conversations/{id}` | Newest messages first or delete the thread |
| POST | `/research/conversations/{id}/messages` | Question body includes mode. Workspace comes from the conversation. Add `stream=true` for newline-delimited JSON events named evidence, statement, saved or error |
| GET | `/research/messages/{id}/citations` | Saved source snapshots for this message |
| GET | `/workspaces/{id}/graph`, `/papers/{id}/graph` | Local graph projection. The workspace view supports q, kind, paper_id and limit 2–100 |
| GET | `/graph/entities/{id}`, `/graph/entities/{id}/relationships` | Require workspace_id and optionally paper_id |
| POST | `/graph/search`, `/graph/rebuild` | workspace_id and paper_ids. Search also accepts query, entity_type and limit |
| POST, GET | `/comparisons` | Create a session or list by workspace_id and optional paper_id |
| GET, PATCH, DELETE | `/comparisons/{id}` | Inspect, edit title, paper_ids or categories, or delete |
| POST | `/comparisons/{id}/run` | Refresh saved matrix and potential conflicts |
| GET | `/comparisons/{id}/results`, `/comparisons/{id}/conflicts`, `/comparisons/{id}/export` | Result, differences or report |
| POST | `/research-gaps/analyze` | Same selection as comparisons. Returns analysis ID and candidates |
| GET | `/research-gaps`, `/research-gaps/export` | workspace_id, optional analysis_id, category, strength, saved, status and offset |
| GET, PATCH | `/research-gaps/{id}` | Detail and review history, or change description and saved flag |
| GET, POST respectively | `/research-gaps/{id}/evidence`, `/research-gaps/{id}/review` | View supporting citations or submit status accepted, rejected or pending |
| GET | `/discovery/search`, `/discovery/saved` | workspace_id and, for search, q. Options include provider, field, page, year and open_access |
| GET | `/discovery/papers/{id}`, `/discovery/papers/{id}/related` | External record or recommendations from the workspace pool |
| POST | `/discovery/papers/{id}/save`, `/discovery/papers/{id}/import` | Save accepts action save, remove or exclude. Import queues a reported open PDF |
| GET | `/papers/{id}/related`, `/papers/{id}/search-terms` | Library-based recommendations and suggested query terms |

A request to `POST /api/v1/retrieval/hybrid` can use the following shape. Content filters also support `content_types` and an authorized UUID `claim_id`.

```json
{"workspace_id":1,"paper_ids":[2,3],"query":"Which datasets were used?","include_tables":true,"include_claims":true,"rerank":true,"top_k":5}
```

Create comparisons with the following shape. Use `format=json`, `csv`, `markdown` or `pdf` on export endpoints.

```json
{"workspace_id":1,"title":"Protocol review","paper_ids":[2,3],"categories":["datasets","methodology","settings","results","limitations"]}
```

The legacy page-offset chat, extraction and graph APIs remain at their original root paths. The two assistant views use separate message formats and thread listings.

## Phase 3 · reproduction laboratory

All paths below are relative to `/api/v1`, require a valid session and enforce workspace ownership. The browser uses `/v1` with the existing API helper. See the generated OpenAPI schema and [configuration guide](EXPERIMENT_SCHEMA.md) for constraints. Records with UUID identifiers remain separate from legacy integer experiments.

| Method | Resource | Purpose |
|---|---|---|
| GET | `/lab/stats`, `/experiments/registry` | Owner or workspace totals, model capabilities and image policy |
| POST | `/datasets/upload` | Multipart file, workspace_id, task_type and target_column. Optional name, description, source_version, license, paper_id, claim_id and dataset_id for adding a version |
| GET, POST | `/datasets/sources`, `/datasets/import` respectively | List supported sources and claim references, import selected key with terms_reviewed |
| GET | `/datasets` | Require workspace_id. Filter by q and archived, paginate with limit and offset |
| GET, PATCH, DELETE | `/datasets/{id}` | View, rename, edit description, archive, restore or delete unused data |
| GET | `/datasets/{id}/versions`, `/preview`, `/download`, `/profile`, `/quality`, `/statistics`, `/leakage`, `/correlations`, `/reports` | Append each suffix to the dataset path. Specify version_number for historical versions |
| POST | `/datasets/{id}/analyze`, `/preprocess`, `/split` | Recompute diagnostics, derive a version or persist and inspect partition findings |
| GET, POST | `/experiments` | List by workspace or propose a reviewed configuration |
| GET, PATCH, DELETE | `/experiments/{id}` | Inspect current or version_number, revise settings, delete unreviewed plan |
| POST | `/experiments/{id}/generate-plan`, `/generate-code`, `/validate-code`, `/duplicate` | Rebuild a snapshot, validate template or duplicate into a fresh review |
| GET | `/experiments/{id}/code`, `/runs` | Get source or bundle=true, list runs for plan |
| POST | `/experiments/{id}/approve`, `/reject`, `/execute` | Record review or change request, enqueue an approved fingerprint |
| GET | `/runs` | Workspace history, optional q, status, limit and offset |
| GET | `/runs/{id}`, `/status`, `/logs`, `/metrics`, `/artifacts`, `/artifacts/{name}` | Inspect run, poll, list and download authenticated artifacts |
| POST | `/runs/{id}/cancel`, `/verify` | Request cancellation or save a comparison for a completed run |
| GET | `/verifications`, `/verifications/{id}`, `/comparison`, `/evidence`, `/discrepancies`, `/report`, `/export` | List by workspace or retrieve a saved report and its sections |

The optional `POST /verifications/{id}/explain` ranks existing hypotheses and citations through the configured provider. Its output is separate from the saved scientific verdict.

Reports and exports use `format=json|csv|markdown|pdf`. Invalid configurations return 422, protected conflicts 409, oversized requests 413 and unavailable infrastructure can block approval with 503 or fail a queued job. Never retry a write blindly. Check the recorded state first.
