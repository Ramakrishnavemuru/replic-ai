# Rootless experiment worker

Use `.venv311/bin/python` in place of the older interpreter path below for Phase 5. Configure the API and the worker with the same trusted full image ID. The dedicated verification VM was removed after testing. No previous approval transfers to a new job.

## Native setup

From the repository root install the [application dependencies](../README.md). The Phase 3 worker targets a Unix host with a working rootless Podman CLI and cgroups v2. Podman Machine on macOS needs a shared scratch path. For Windows use Linux under WSL with rootless Podman. The separate legacy Iris runner keeps its own image and settings.

For a new macOS installation, use the same Podman configuration and path for the build and the worker. On this checkout the default home configuration has had ownership issues. A private test machine worked with separate XDG paths. Use a new name only if initializing a new machine.

```sh
export XDG_CONFIG_HOME="$PWD/data/lab-podman/config"
export XDG_DATA_HOME="$PWD/data/lab-podman/vms"
export PODMAN_SCRATCH_DIRECTORY="$PWD/data/sandbox"
mkdir -p "$PODMAN_SCRATCH_DIRECTORY"
podman machine init --volume "$PODMAN_SCRATCH_DIRECTORY:$PODMAN_SCRATCH_DIRECTORY" --cpus 2 --memory 3072 --disk-size 12 --now replicai-lab
```

For a previously initialized machine use `podman machine start replicai-lab` if needed. On a native Linux host configure rootless Podman directly. For either environment run

```sh
podman info --format json
podman build -f experiment-runner/Containerfile -t localhost/replicai-lab:v3 experiment-runner
export LAB_IMAGE_ID="$(podman image inspect localhost/replicai-lab:v3 --format '{{.Id}}')"
export LAB_EXTENDED=false
```

For the optional CPU neural network and XGBoost image use the following build instead.

```sh
podman build -f experiment-runner/Containerfile --build-arg EXTENDED=1 -t localhost/replicai-lab:extended experiment-runner
export LAB_IMAGE_ID="$(podman image inspect localhost/replicai-lab:extended --format '{{.Id}}')"
export LAB_EXTENDED=true
```

Inspect image provenance and dependencies before registering the full ID. Supply the same `LAB_IMAGE_ID`, `LAB_EXTENDED`, time and memory settings and database URL to the API and worker. Save shared settings in the private `.env` or export them in both shells. The web process does not launch Phase 3 containers. Start the API after schema upgrade. In the worker shell run `.venv/bin/python -m backend.app.intelligence.worker`. Use `--once` to consume at most one available job. Keep the worker alive to drain the queue. An ordinary Phase 3 plan needs a separate execution action after approval. In a Phase 4 workflow the scheduler submits the authorized operations after the owner approves them. A paused workflow must be resumed first.

## Controls and failures

- A worker checks the exact decision, latest configuration, claim and citations, data, split, policy, template bytes and hashes before launch. The runtime must report rootless mode, seccomp and delegated CPU, memory and PID controllers. Only the registered full image ID can run. There is no image pull, package installation, dynamic command or host fallback during a job.
- UID/GID 65534 in a user namespace, no external network, no new privileges, zero capabilities, default seccomp, private PID namespace, read-only root and read-only scratch input. Only fixed files are staged. The output uses a 9 MiB private no-exec tmpfs with a per-file and result cap of 8 MiB. Temporary space is 48 MiB. No credentials, sockets, project mounts or host home directories are passed to the container.
- One CPU, 64 processes, 768 MiB total memory with no extra swap and 90 seconds by default. Worker cancellation is polled, with forced removal on exit and a runtime backup timeout. Stderr is bounded and reduced to known progress lines and exception categories. The worker receives a size-bounded JSON result stream, validates schema, row identities, labels, environment, metrics and matrices, then constructs named artifacts. No untrusted output paths or pickle loads.
- Missing image ID blocks approval. A stopped worker leaves queued work pending. A failed preflight is retried once. Check `podman info` and the image ID in the worker environment. Canceled, interrupted and invalid jobs produce no scientific conclusion. A worker interrupted during cleanup may require administrator inspection of the corresponding `replicai-lab-<run UUID>` container and scratch directory before restart. Never disable limits to recover.
- Use one worker, database and scratch directory together. Keep management privileges restricted to a trusted operator. The local legacy API still includes its original Podman integration, so a shared deployment should run it without engine access. Container isolation depends on the kernel, VM, image and administrator. Use a separate VM and dedicated credentials for stronger isolation. No arbitrary code service is provided.

The temporary test machines used for this implementation do not configure a permanent workstation engine. Build and register a local image before approving new experiments.
