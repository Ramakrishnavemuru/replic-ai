# Bounded code repair

The worker stores the real exit code, bounded progress and exception classes. Only allowlisted diagnostic tags can supplement the log. Raw traces might contain record values or machine paths. The classifier handles syntax, parameter, dependency, type, dimension, schema, configuration, integrity, metric, memory, timeout and infrastructure signals. A kill exit code alone is inconclusive.

The executable repair rule addresses KNN after training-only undersampling. The service recomputes each fold's effective training count from the stored split. It requires a matching worker diagnostic and an excessive neighborhood. It proposes the smaller of five neighbors and the minimum available count. The value five is the adapter default. A different neighborhood is a new experiment configuration.

The old program and run stay intact. A new snapshot includes the same features, dataset, target, algorithm, seeds, split, required metrics, tolerances, preprocessing, dependencies and limits. The program body is static. The configuration digest in its header changes. The UI exposes original, proposed, unified settings diff, diagnosis, AST and Ruff results, and two isolated pytest contract checks over JSON. Those tests inspect data only. They never run experiment code. A separate reviewer action precedes the rootless retry.

The default ceiling is three proposals per workflow. Unknown causes, unsupported changes, failed contracts and missing infrastructure stop for review. No repair can relax the sandbox or revise a tolerance. A failed study arm remains in the trial ledger without repair or automatic replacement.

