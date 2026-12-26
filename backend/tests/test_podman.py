import io
import json
import subprocess
from pathlib import Path

import pytest
from backend.app import execution


@pytest.mark.parametrize('mode', ['completed', 'failed', 'timeout', 'bad-metrics'])
def test_runner_security_cleanup_and_failures(tmp_path, monkeypatch, mode):
    monkeypatch.setenv('PODMAN_SCRATCH_DIRECTORY', str(tmp_path))
    monkeypatch.setattr(execution, 'check_engine', lambda: {'ready': True})
    commands = []
    class Process:
        stdout = io.BytesIO(b'actual stdout')
        stderr = io.BytesIO(b'actual stderr')
        killed = False
        def __init__(self, command, **kwargs):
            commands.append(command)
            folder = Path(command[command.index('--volume') + 3].removesuffix(':/output:rw,Z'))
            (folder / 'metrics.json').write_text(json.dumps({'accuracy': .9 if mode != 'bad-metrics' else True}))
        def wait(self, timeout):
            if mode == 'timeout' and not self.killed:
                raise subprocess.TimeoutExpired('podman', timeout)
            return 1 if mode == 'failed' else 0
        def kill(self): self.killed = True
    monkeypatch.setattr(execution.subprocess, 'Popen', Process)
    def run(command, **kwargs):
        commands.append(command)
        return subprocess.CompletedProcess(command, 0, '', '')
    monkeypatch.setattr(execution.subprocess, 'run', run)
    result = execution.execute('print(1)')
    assert result['status'] == ('failed' if mode == 'bad-metrics' else mode)
    command = commands[0]
    for flag, value in [('--network','none'),('--user','65534:65534'),('--cap-drop','ALL'),('--security-opt','no-new-privileges'),('--pids-limit','64'),('--memory','512m')]:
        assert command[command.index(flag)+1] == value
    assert '--read-only' in command and '--privileged' not in command
    assert commands[-1][:4] == ['podman','rm','--force','--ignore']
    assert not list(tmp_path.iterdir())
    if mode == 'timeout': assert commands[1][1] == 'kill'
    if mode == 'completed': assert result['metrics']['accuracy'] == .9


def test_unavailable_never_executes(monkeypatch):
    monkeypatch.setattr(execution.shutil, 'which', lambda _: None)
    assert not execution.check_engine()['ready']
    with pytest.raises(execution.ExecutionUnavailable, match='not installed'):
        execution.execute('print(1)')


def test_live_podman_pipeline(tmp_path):
    import os
    if os.getenv('RUN_PODMAN_INTEGRATION') != '1':
        pytest.skip('Set RUN_PODMAN_INTEGRATION=1 for the real engine acceptance test')
    from backend.tests.test_workflow import client, auth, SAMPLE
    c = client(tmp_path); h = auth(c, 'live@example.com')
    project = c.post('/projects', headers=h, json={'name':'Live Podman'}).json()['id']
    paper = c.post(f'/projects/{project}/papers', headers=h, files={'file':('sample.pdf', SAMPLE.read_bytes(),'application/pdf')}).json()['id']
    claim = c.get(f'/papers/{paper}',headers=h).json()['claims'][0]['id']
    assert c.get(f'/projects/{project}/search?q=Iris',headers=h).json()['evidence']
    exp = c.post(f'/claims/{claim}/experiments',headers=h).json()['id']
    assert c.post(f'/experiments/{exp}/runs',headers=h).status_code == 403
    original = c.get(f'/experiments/{exp}',headers=h).json()
    c.post(f'/experiments/{exp}/approve',headers=h)
    assert c.put(f'/experiments/{exp}/code',headers=h,json={'code':original['code']+'\n# live approval invalidation test\n'}).status_code == 200
    assert c.post(f'/experiments/{exp}/runs',headers=h).status_code == 403
    c.post(f'/experiments/{exp}/approve',headers=h)
    start = c.post(f'/experiments/{exp}/runs',headers=h)
    assert start.status_code == 202, start.text
    run = c.get(f"/runs/{start.json()['run_id']}",headers=h).json()
    assert run['status'] == 'completed', run
    assert 0 <= run['metrics']['accuracy'] <= 1
    assert run['verification']
    assert 'accuracy' in run['logs']
    assert c.post(f'/experiments/{exp}/runs',headers=h).status_code == 403
    assert c.post(f'/experiments/{exp}/approve',headers=h).status_code == 409
    restarted = client(tmp_path)
    assert restarted.get(f"/runs/{start.json()['run_id']}",headers=h).json()['metrics'] == run['metrics']
    report = c.post(f'/experiments/{exp}/reports',headers=h).json()
    from pypdf import PdfReader
    pdf = PdfReader(io.BytesIO(c.get(report['download_url'],headers=h).content))
    assert 'Measured results' in pdf.pages[0].extract_text()
