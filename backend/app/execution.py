"""Podman-only execution. The API account controls the engine: keep it local.

No engine sockets, host environment, application data or home mounts enter jobs.
A local/shared scratch path is required for Podman Machine bind mounts.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path


class ExecutionUnavailable(RuntimeError):
    pass


def settings():
    if os.getenv('EXPERIMENT_RUNNER', 'podman') != 'podman':
        raise ExecutionUnavailable('EXPERIMENT_RUNNER must be podman')
    timeout = int(os.getenv('PODMAN_EXECUTION_TIMEOUT', '70'))
    cpu = float(os.getenv('PODMAN_CPU_LIMIT', '1'))
    memory = os.getenv('PODMAN_MEMORY_LIMIT', '512m')
    import re
    if not 1 <= timeout <= 600 or not math.isfinite(cpu) or not 0 < cpu <= 8 or not re.fullmatch(r'[1-9][0-9]*[mg]', memory):
        raise ExecutionUnavailable('Invalid Podman timeout, CPU or memory configuration')
    return os.getenv('PODMAN_IMAGE', 'localhost/replicai-sklearn:local'), timeout, cpu, memory


def check_engine() -> dict:
    try:
        image, *_ = settings()
        if not shutil.which('podman'):
            raise ExecutionUnavailable('Podman CLI is not installed')
        info = subprocess.run(['podman', 'info', '--format', 'json'], capture_output=True, text=True, timeout=10)
        if info.returncode:
            raise ExecutionUnavailable('Podman engine unavailable; start Podman Machine on macOS/Windows')
        host = json.loads(info.stdout).get('host', {})
        if not host.get('security', {}).get('rootless') or host.get('cgroupVersion') != 'v2':
            raise ExecutionUnavailable('Rootless Podman with cgroups v2 is required to enforce limits')
        result = subprocess.run(['podman', 'image', 'inspect', image], capture_output=True, text=True, timeout=10)
        if result.returncode:
            raise ExecutionUnavailable(f'Build the sandbox image first: {image}')
        return {'ready': True, 'runner': 'podman', 'reason': None}
    except (ExecutionUnavailable, OSError, ValueError, subprocess.TimeoutExpired) as exc:
        return {'ready': False, 'runner': 'podman', 'reason': str(exc)}


def podman_ready() -> bool:
    return check_engine()['ready']


def execute(code: str) -> dict:
    health = check_engine()
    if not health['ready']:
        raise ExecutionUnavailable(health['reason'])
    image, timeout, cpu, memory = settings()
    # Within the workspace (shared by default by Podman Machine), not macOS /var.
    scratch = Path(os.getenv('PODMAN_SCRATCH_DIRECTORY', './data/sandbox')).resolve()
    scratch.mkdir(parents=True, exist_ok=True, mode=0o700)
    name = 'replicai-' + uuid.uuid4().hex
    with tempfile.TemporaryDirectory(prefix='job-', dir=scratch) as root:
        work = Path(root)
        source, output = work / 'source', work / 'output'
        source.mkdir(); output.mkdir()
        (source / 'experiment.py').write_text(code, encoding='utf-8')
        command = [
            'podman', 'run', '--name', name, '--pull', 'never', '--network', 'none',
            '--read-only', '--read-only-tmpfs=false', '--cap-drop', 'ALL',
            '--security-opt', 'no-new-privileges', '--pids-limit', '64',
            '--memory', memory, '--memory-swap', memory, '--cpus', str(cpu),
            '--userns', 'keep-id:uid=65534,gid=65534', '--user', '65534:65534',
            '--ulimit', 'fsize=1048576:1048576', '--log-driver', 'none',
            '--timeout', str(timeout),
            '--tmpfs', '/tmp:rw,noexec,nosuid,nodev,size=64m',
            '--volume', f'{source}:/work:ro,Z', '--volume', f'{output}:/output:rw,Z',
            '--workdir', '/work', image, 'python', '/work/experiment.py',
        ]
        # stdout is bounded in memory by draining pipes into a fixed-size tail.
        import threading
        tails = [bytearray(), bytearray()]
        def drain(pipe, tail):
            while chunk := pipe.read(4096):
                tail.extend(chunk)
                del tail[:-20000]
        result = None
        try:
            process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            threads = [threading.Thread(target=drain, args=(pipe, tail), daemon=True) for pipe, tail in zip((process.stdout, process.stderr), tails)]
            for thread in threads: thread.start()
            try:
                exit_code = process.wait(timeout=timeout + 5)
                status = 'completed' if exit_code == 0 else 'failed'
            except subprocess.TimeoutExpired:
                subprocess.run(['podman', 'kill', name], capture_output=True, timeout=10)
                process.kill(); process.wait(timeout=5)
                exit_code, status = None, 'timeout'
            for thread in threads: thread.join(timeout=2)
            logs = '\n'.join(t.decode('utf-8', errors='replace') for t in tails)
            metrics = None
            path = output / 'metrics.json'
            if status == 'completed':
                if path.is_symlink() or not path.is_file() or path.stat().st_size > 65536:
                    raise ValueError('Missing, oversized or unsafe metrics.json')
                metrics = json.loads(path.read_text())
                value = metrics.get('accuracy') if isinstance(metrics, dict) else None
                if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 1:
                    raise ValueError('Invalid accuracy metric')
            result = {'status': status, 'exit_code': exit_code, 'logs': logs, 'metrics': metrics}
        except (OSError, ValueError) as exc:
            result = {'status': 'failed', 'exit_code': None, 'logs': str(exc), 'metrics': None}
        finally:
            try:
                cleanup = subprocess.run(['podman', 'rm', '--force', '--ignore', name], capture_output=True, text=True, timeout=15)
                if cleanup.returncode:
                    raise ExecutionUnavailable('Podman container cleanup failed; inspect ' + name)
            except subprocess.TimeoutExpired as exc:
                raise ExecutionUnavailable('Podman cleanup timed out; inspect ' + name) from exc
        return result
