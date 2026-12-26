# Phase 1 verification — 2026-10-28

Incremental migration of the existing app. SQLite records, authentication, routes,
LangGraph checkpoints and report generation retained. Docker run logic replaced
with Podman CLI arrays; no host Python fallback.

## Evidence before Phase 2

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests`: **13 passed, 1 skipped**. Skipped: explicitly gated real Podman acceptance.
- `.venv/bin/python -m compileall -q backend`: passed.
- `.venv/bin/python scripts/demo.py --in-process`: real upload, regex claim,
  BM25 evidence, graph, persistent planning, approval and PDF download passed.
  No experiment executed; report correctly says inconclusive.
- Frontend dependency installation/build in progress at this checkpoint.
- `command -v podman`: absent. Installation being attempted. Real runtime flags,
  Machine mapping, container termination and accuracy remain unverified.

## Reproduced defects fixed

- Code was not rehashed at execution. Recomputed SHA plus owner/approval checks added.
- Multiple outstanding approvals and code reverting could resurrect approval.
  Superseded approvals are now consumed when approving or editing code.
- Timeout previously left containers running. Named containers, engine timeout,
  kill on client timeout, and unconditional forced removal added.
- Invalid boolean/NaN metrics, symlinks and oversized metric files rejected.

## Security boundary

The API account controls Podman. Run the backend locally under a dedicated user;
never expose an engine socket. Jobs receive only their code and result directories.
Rootless cgroups v2 required; UID65534, no network, read-only root, capabilities
dropped, no-new-privileges, memory/CPU/PID/file/time limits. Source ro,Z and output
rw,Z mounts use keep-id mapping; no chmod777. Scratch defaults to data/sandbox in
the shared workspace for Podman Machine. Remote engines must share this path.
Failure to apply flags or mount directories fails the run; security is not relaxed.
The command construction/timeout/cleanup tests use process doubles and do not
prove actual kernel isolation. Live acceptance remains required.

Frontend `npm ci --no-audit --no-fund && npm run build`: passed, TypeScript and
Vite 6.4.5, 28 modules. Podman 6.1.4 installed successfully. Default machine
initialization blocked by incorrectly owned ~/.config; testing a project-local
XDG configuration instead. These are environment observations, not passing live
sandbox evidence. Phase 2 can proceed with this blocker recorded.

Final resumed-turn result: Podman 6.1.4 CLI installed, machine was listed as
running but `podman info --format json` failed with an engine socket connection
error (`connection refused`, then SSH handshake reset). The actual container
build/run and measured accuracy acceptance criteria remain blocked. Backend
final suite: 27 passed, 1 real Podman integration test skipped. Frontend final
production build passed (29 modules).
