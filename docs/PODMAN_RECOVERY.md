# Verified Podman recovery — 2026-10-30

The real synthetic Iris experiment pipeline now passes. No ownership changes or sandbox relaxation were made. Earlier failed attempts are retained below as history.

## Verified results

- The supplied timestamped machine name exceeded the 30-character limit. The script now validates this before invoking Podman and defaults to the working `replicai-live` machine.
- Reused the project-local configuration and rootless `replicai-live` machine. A stale forwarding socket blocked the first restart; Podman shutdown cleanup allowed the subsequent restart. A later clean stop/start also succeeded.
- Existing runner image built successfully: `ae730e53616719cc71840a7b28f8e497ca9cd46b4ef199d80315b32731bc7c48`.
- `RUN_PODMAN_INTEGRATION=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests/test_podman.py`: **6 passed**, including one real application/container integration and five mocked unit cases. The live test now verifies unapproved rejection, code-edit approval invalidation, single-use approval, logs, metrics after application restart, and measured report content.
- `scripts/demo.py --in-process --require-execution`: completed real container execution. Persisted experiment 15/run 1: accuracy **0.9666666666666667**, 30 test samples, seed 42, Iris logistic regression. Stored logs match metrics. Verification: **Verified within defined tolerance**, difference **+1.6667 percentage points**, tolerance 5 points against a synthetic 95% claim. This is one synthetic baseline demonstration, not validation of an external publication.
- Parsed `data/demo-report.pdf` and verified measured metrics, completed run, classification, code hash and limitations.
- Real sandbox probe passed UID 65534, zero effective capabilities, no-new-privileges, seccomp mode 2, 512 MiB memory, 64 PID and one-CPU limits, read-only root/source, absent engine sockets and blocked external network. Its accuracy=0 field is explicitly a security probe placeholder, not an experiment result.
- Full default backend suite: **33 passed, 2 opt-in skips**, one Starlette deprecation warning. Shell syntax check passed; overlong-name validation returned exit 2.

Evidence: `data/podman-diagnostics/recovery-verification-2.log`, `data/podman-diagnostics/security-probe.json`, SQLite run 1, and `data/demo-report.pdf`.

## Reproduce

Run in one normal macOS Terminal window:

```bash
cd /Users/ramakrishnavemuru/Desktop/replicai-lab
export XDG_CONFIG_HOME="$PWD/data/podman-config"
export XDG_DATA_HOME="$PWD/data/podman-data"
export PODMAN_MACHINE_NAME=replicai-live
export CONTAINER_CONNECTION=replicai-live
set -o pipefail
bash scripts/podman_verify.sh 2>&1 | tee data/podman-diagnostics/terminal-verification.log
```

For the application server, keep the same exports and run `.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`. Existing API processes must be restarted to inherit them. When finished, use `podman machine stop replicai-live`. The machine was cleanly stopped after this verification. Do not reset or delete the other preserved machines to reproduce this success.

Changed source files: `scripts/podman_verify.sh`, `backend/tests/test_podman.py`. Documentation updated here and in the audit/progress files. Existing sandbox execution flags and other application features remain unchanged. Broader RAG/agent phases remain outside this recovery's acceptance claim. The PDF retains the original pre-execution dataset assessment as part of the plan; measured results appear separately.

---

# Podman recovery — 2026-10-29

Execution remains blocked. No real model metrics or measured PDF report were produced in this recovery attempt.

## Observed diagnosis

- `~/.config` is owned by root. Default Podman invocation refuses it. No ownership changes were made.
- The existing project configuration (`data/podman-config`, `data/podman-data`) contains `podman-machine-default`, contrary to the empty machine list obtained previously with a different isolated configuration. It was stuck starting. Boot logs show Ignition failing to fetch configuration through vsock port 1024 and `/sysroot` failing to mount.
- Preserved that machine and disk. Created `replicai-runner` and `replicai-verified` in the project configuration. Fresh initialization and first startup succeeded and reported rootless mode; a live info query on the latter returned rootless `true` before an unsupported diagnostic Go-template field caused that command to fail. This is not proof of all security controls.
- Connections disappeared after tool commands exited. On restart, gvproxy reported its API socket already in use. Removed only stale socket files for `replicai-runner` after confirming no VM helpers were running; its subsequent boot entered Ignition emergency mode. This suggests command/helper lifecycle problems; it does not establish a healthy persistent VM.
- Explicit image build attempts failed with connection refused. No image build success is claimed.

## Tests and changes

- Real test invocation: `RUN_PODMAN_INTEGRATION=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests/test_podman.py`: **1 failed, 5 passed**, live test returned HTTP 503 before execution. Five passing cases use mocks.
- `scripts/demo.py --in-process --require-execution`: failed at engine readiness. Created only synthetic planning records, no measured run.
- `bash -n scripts/podman_verify.sh`: passed. Updated script to inspect the named machine, select its matching rootless connection explicitly, respect supplied XDG paths and propagate startup failures. Security flags in the runner were unchanged.
- Boot and proxy evidence retained under `docs/podman-diagnostics/`.
- Single-use approval and code-hash checks remain implemented, but their real-execution path, stored logs/metrics, classification and measured report remain unverified in this attempt.

## Next commands in a normal macOS Terminal

No home-directory permission repair is required for this route. Run all commands in the same Terminal session so Podman uses the same configuration. The following are recovery/verification commands, **not a claimed successful workflow**.

```bash
cd /Users/ramakrishnavemuru/Desktop/replicai-lab
export XDG_CONFIG_HOME="$PWD/data/podman-config"
export XDG_DATA_HOME="$PWD/data/podman-data"
export PODMAN_MACHINE_NAME=replicai-terminal
export CONTAINER_CONNECTION=replicai-terminal
bash scripts/podman_verify.sh
```

This creates a fresh named rootless machine without deleting the preserved machines, builds the existing image and runs the live test and demonstration. If startup fails, stop there and inspect `podman machine inspect replicai-terminal` and `$TMPDIR/podman/replicai-terminal.log`. Do not bypass readiness, switch to rootful mode, or run experiment code on the host.

After a successful verification, start the API in that same exported environment with `.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`. Other API processes will not inherit these exports; restart them deliberately before testing through React. Stop the machine cleanly when finished: `podman machine stop replicai-terminal`.

Optional host permission repair, only if you want the normal default Podman config and have confirmed the directory should belong to your account:

```bash
ls -ld "$HOME/.config"
sudo chown "$(id -un):$(id -gn)" "$HOME/.config"
```

This changes only the directory itself; do not add `-R`. It does not repair the existing VM boot failure, and the project configuration above avoids requiring it.
