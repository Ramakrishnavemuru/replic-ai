"""Only invoked by the dedicated worker. No engine operations in API routes."""

import json
import os
import subprocess
import tempfile
import threading
import time
from pathlib import Path


class Unavailable(Exception):
    pass


def invoke(*args):
    result = subprocess.run(["podman", *args], capture_output=True, timeout=18)
    if result.returncode:
        raise Unavailable(
            "Rootless Podman unavailable or image missing. Check the worker machine and approved image ID."
        )
    return result.stdout


def engine(limits):
    host = json.loads(invoke("info", "--format", "json"))["host"]
    security = host["security"]
    if not (
        security["rootless"]
        and security["seccompEnabled"]
        and host["cgroupVersion"] == "v2"
        and {"memory", "pids", "cpu"} <= set(host["cgroupControllers"])
    ):
        raise Unavailable("Rootless Podman, seccomp and delegated cgroups v2 required")
    image = json.loads(invoke("image", "inspect", limits["image_id"]))[0]["Id"].removeprefix(
        "sha256:"
    )
    if image != limits["image_id"]:
        raise Unavailable("Image identity mismatch")
    return image


def command(name, source, limits):
    mem = str(limits["memory_mb"]) + "m"
    return [
        "podman",
        "run",
        "--name",
        name,
        "--pull=never",
        "--network=none",
        "--read-only",
        "--read-only-tmpfs=false",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--pids-limit",
        str(limits["pids"]),
        "--memory",
        mem,
        "--memory-swap",
        mem,
        "--cpus",
        "1",
        "--userns=keep-id:uid=65534,gid=65534",
        "--user=65534:65534",
        "--ulimit=fsize=8388608:8388608",
        "--log-driver=none",
        "--timeout",
        str(limits["timeout"] + 3),
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,nodev,size=48m",
        "--tmpfs",
        "/output:rw,noexec,nosuid,nodev,size=9m,mode=1777",
        "--volume",
        str(source) + ":/work:ro,Z",
        "--workdir=/work",
        "--entrypoint=python",
        limits["image_id"],
        "-I",
        "-B",
        "/work/experiment.py",
    ]


def remove(name):
    invoke("rm", "--force", "--ignore", name)


def run(name, files, limits, cancelled, notify):
    root = Path(os.getenv("PODMAN_SCRATCH_DIRECTORY", "./data/sandbox")).resolve()
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    if ":" in str(root):
        raise Unavailable("Unsupported sandbox path")
    if not set(files) <= {"experiment.py", "config.json", "indices.json", "table.json"}:
        raise Unavailable("Unexpected staging file")
    with tempfile.TemporaryDirectory(dir=root) as directory:
        for key, value in files.items():
            (Path(directory) / key).write_bytes(value)
        if cancelled():
            return "cancelled", None, b"", ""
        p = subprocess.Popen(
            command(name, directory, limits),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            stdin=subprocess.DEVNULL,
        )
        stdout, stderr = bytearray(), bytearray()
        over = threading.Event()

        def drain(stream, buf, cap):
            while block := stream.read1(8192):
                buf.extend(block)
                if len(buf) > cap:
                    if buf is stdout:
                        over.set()
                    del buf[:-cap]

        readers = [
            threading.Thread(target=drain, args=(stream, b, cap), daemon=True)
            for stream, b, cap in [
                (p.stdout, stdout, limits["output_bytes"]),
                (p.stderr, stderr, 20000),
            ]
        ]
        for t in readers:
            t.start()
        status = None
        then = last = time.monotonic()
        try:
            notify("running", "Submitted to isolated Podman runtime")
            while p.poll() is None:
                now = time.monotonic()
                if cancelled():
                    status = "cancelled"
                elif now - then > limits["timeout"]:
                    status = "timed_out"
                elif over.is_set():
                    status = "failed"
                if status:
                    break
                if now - last >= 1 and stderr:
                    notify("running", safe_log(stderr))
                    last = now
                time.sleep(0.2)
        finally:
            if p.poll() is None:
                p.kill()
                p.wait(timeout=5)
            remove(name)
            for t in readers:
                t.join(timeout=3)
        if any(t.is_alive() for t in readers) or over.is_set():
            status = "failed"
        return (
            status or ("completed" if p.returncode == 0 else "failed"),
            p.returncode,
            bytes(stdout),
            safe_log(stderr),
        )


def safe_log(stderr):
    # Never relay command paths, dataset values or arbitrary exception text.
    text = bytes(stderr).decode(errors="replace")
    import re

    lines = [
        x
        for x in text.splitlines()
        if re.fullmatch(r"(Fitting training|Evaluated) partition [0-9]{1,2}", x)
    ]
    lines.extend(re.findall(r"(?m)^([a-zA-Z]{1,40}(?:Error|Warning)):", text)[-5:])
    # Only fixed diagnostic codes leave the container.
    for match, tag in [
        ("Expected n_neighbors <= n_samples_fit", "neighbors_exceed_training"),
        ("n_components=", "component_count"),
        ("Found array with", "array_dimensions"),
        ("could not convert string", "incompatible_type"),
        ("must be greater than one", "one_class"),
    ]:
        if match in text:
            lines.append(tag)
    return "\n".join(lines)[-4000:]
