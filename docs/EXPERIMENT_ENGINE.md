# Experiment engine

## Evidence to proposal

Select a testable UUID scientific claim, a dataset and a version. Review the linked text, extracted settings, cited SQL chunks, deterministic graph relations and data-quality warnings. The planner uses the shared Phase 2 keyword retriever, source labels and optional structured LLM proposal. The model can suggest an algorithm with an existing citation. The server rejects unknown citations and unsupported settings. AI suggestions are optional and require an enabled provider. Free-text requirements are recorded and included in optional advice. Confirm each constraint in the actual settings. The default registry baseline is a proposal. It is not trained unless selected and approved.

Origin labels distinguish reported evidence, retrieved facts, assumptions, user inputs and missing items. Limited patterns can extract split ratios, protocol, seed and selected parameters. Review incomplete reports, particularly preprocessing and architecture. A different model or dataset limits the scientific result. The UI can start with an explicit algorithm and group or time split when a default partition would leak.

## Registry

| Task | Estimators |
|---|---|
| Classification | Logistic regression, decision tree, random forest, SVM, KNN, Gaussian naive Bayes, gradient boosting. Extended image adds XGBoost and a dense ANN |
| Regression | Linear regression, Ridge, Lasso, decision tree, random forest, SVR, gradient boosting. Extended image adds a dense ANN |
| Clustering | K-means, DBSCAN and agglomerative clustering |

See `GET /api/v1/experiments/registry` for parameters, bounds, defaults, input shape, task-specific metrics and availability. Dense tabular input only. Quadratic methods can exceed the limits even for accepted datasets. The optional CPU ANN uses fully connected layers, width, activation, learning rate, optimizer, epochs, patience and batch size with cross entropy or MSE according to task. The worker records training and validation curves. No image ingestion, CNN or GPU support.

## Review to result

[Configuration](EXPERIMENT_SCHEMA.md) and approved dependencies are data. A checked-in Python template receives only a deterministic configuration hash comment and reads fixed JSON inputs. The API parses the AST, checks import roots, unexpected calls and literal paths, matches the full template and runs Ruff in isolated mode. No endpoint accepts executable source. Code download includes the reviewed program, private table, frozen configuration, indices, dependency manifest, README and machine-readable output schema. Keep this archive private.

Explicit review requires the current fingerprint and an acknowledgment. The API logs rejection or a change request. Editing or regenerating creates another immutable version. A second action queues an approved version. The [worker](SANDBOX.md) repeats authorization and integrity checks. A duplicate starts a new review. A queued or active version blocks concurrent runs for that plan.

SQL events record queuing, preparation, running, validation and terminal status. The worker polls cancellation, caps logs, makes one bounded infrastructure preflight retry and never automatically retries training. A local file lock allows one consumer per scratch path. Restart with the same scratch path and database to remove interrupted containers, mark interrupted jobs and resume queued jobs. There is no distributed lease. Keep a single worker per database.

Use Experiment History to view prior versions, inspect failures, rerun, compare selected rows and download artifacts. Select Verify claim after successful measurement. Completed measurements remain distinct from the source paper. The index writer attaches up to 200 recent successful runs per paper when the claim revision still matches. The graph projection includes plans, versions, configurations, preprocessing, quality, measurements, artifacts and verification records with stored record IDs. Keyword and configured vector retrieval can find `experiment_run` chunks. The cited PDF page identifies the original claim only.
