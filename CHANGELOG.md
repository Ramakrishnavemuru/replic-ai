# Changelog

## Phase 5 · private academic candidate

- Added the overview, workspace history, operational status, measured evaluation viewer, seven report families, downloads and guarded reproduction archive.
- Batched workspace aggregates. Added a worker health signal in additive migration 0005. Changed deletion of referenced papers to a conflict. Owners should explicitly resolve references first.
- Reduced public health detail, restricted origins in production, added response headers and tightened log handling. Updated client and Python dependency locks. Recreate the environment with Python 3.11.
- Added Compose overrides, a CI release gate, OpenAPI snapshot, demo fixture, evidence checks, browser coverage and academic material. [Open limitations](docs/SECURITY_AUDIT.md).

## Earlier milestones

[Phase 4](docs/PHASE_4.md) added the supervisor and bounded studies. [Phase 3](docs/PHASE_3.md) added the UUID laboratory. [Phase 2](docs/PHASE_2.md) added evidence retrieval and comparison. [Phase 1](docs/PHASE_1.md) established ingestion and paper review. The original integer Iris workflow remains accessible.
