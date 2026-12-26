#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export XDG_CONFIG_HOME="${XDG_CONFIG_HOME:-$PWD/data/podman-config}"
export XDG_DATA_HOME="${XDG_DATA_HOME:-$PWD/data/podman-data}"
machine="${PODMAN_MACHINE_NAME:-replicai-live}"
if [[ ${#machine} -gt 30 || ! "$machine" =~ ^[a-zA-Z0-9][a-zA-Z0-9_.-]*$ ]]; then
  echo 'PODMAN_MACHINE_NAME must be at most 30 characters; use e.g. replicai-terminal.' >&2
  exit 2
fi
export CONTAINER_CONNECTION="${CONTAINER_CONNECTION:-$machine}"
mkdir -p "$XDG_CONFIG_HOME" "$XDG_DATA_HOME"
if ! podman machine inspect "$machine" >/dev/null 2>&1; then
  podman machine init --cpus 2 --memory 2048 --disk-size 10 "$machine"
fi
if [[ "$(podman machine inspect --format '{{.State}}' "$machine")" != running ]]; then
  podman machine start "$machine"
fi
podman info --format json >/dev/null || { echo 'Podman engine did not start. Check podman machine list and VM console.' >&2; exit 1; }
podman build -f experiment-runner/Dockerfile -t localhost/replicai-sklearn:local .
RUN_PODMAN_INTEGRATION=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q backend/tests/test_podman.py
.venv/bin/python scripts/demo.py --in-process --require-execution
