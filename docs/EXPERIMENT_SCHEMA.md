# Versioned experiment contract

The application uses integer workspace and paper IDs and UUID strings for scientific claims, plans, data versions, configurations, decisions, runs and verifications. The original integer claim workflow remains independent. Inspect the running OpenAPI schema at `/docs`.

`POST /api/v1/experiments` accepts a workspace, claim, dataset and version with optional name, related claims from the same paper, requirements, AI toggle and complete editable settings. Without settings the service proposes defaults. Unknown properties are rejected. For a selected task a compact editable settings example is

```json
{
  "algorithm": "logistic_regression",
  "features": ["length", "width"],
  "hyperparameters": {"C": 1.0, "max_iter": 500},
  "preprocessing": {"missing_values": "median", "scaling": "standard", "encoding": "one_hot"},
  "split_configuration": {"strategy": "stratified", "test_size": 0.2, "random_seed": 42},
  "evaluation_metrics": ["accuracy", "f1_macro"],
  "verification_tolerance": {"accuracy": 0.02, "f1_macro": 0.02},
  "assumptions": ["The study did not report its seed."],
  "methodology_deviations": []
}
```

Values are illustrative settings. The client cannot provide reported measurements, execution status, source references, an image, a command or verification decisions. The server resolves these from owner-scoped records, current evidence, deployment policy and the worker. A snapshot captures the data checksum, normalized-table hash, quality hash, split ID and hash, objective, evidence, origin map, proposed baseline, policy limits, dependencies, code and validation. The fingerprint hashes canonical JSON of the configuration and validation, which includes the code hash.

`PATCH` uses the full editable settings object. Review requests carry `fingerprint`, `reviewed`, optional `note` and optional `request_changes`. Execute requires the approved fingerprint. Unchanged reruns create new execution IDs. Metric values, fold observations, aggregation, definition and status are stored separately from the published values. The output schema in the bundle comes from `collection.Result`. No executable model serialization is accepted.
