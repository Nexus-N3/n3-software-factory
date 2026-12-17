import subprocess
import json
import os
import sys
import pty
import select
import time
from pathlib import Path
import pytest
from engineering_harness.cli import main
from conftest import ROOT, create


def test_cli_preview_and_noninteractive_denial(tmp_path,capsys):
    repo=create(tmp_path/'repo');home=tmp_path/'workspace'
    args=['--home',str(home),'--process-root',str(ROOT)]
    assert main(args+['project','register','demo','--repo',str(repo),'--fixture'])==0
    assert main(args+['activity','create','demo','hello','--requirements',str(ROOT/'examples/requirements.md')])==0
    assert main(args+['activity','next','demo','hello','--preview'])==0
    assert 'Proposed action: planning' in capsys.readouterr().out
    assert main(args+['activity','next','demo','hello'])==2
    assert 'no agent invocation' in capsys.readouterr().out
    assert main(args+['recent'])==0
    assert 'created' in capsys.readouterr().out


def test_manual_handover(tmp_path,capsys):
    home=tmp_path/'workspace';args=['--home',str(home),'--process-root',str(ROOT)]
    assert main(args+['project','register','lab','--context-only'])==0
    assert main(args+['ops','create','lab','guide'])==0
    root=home/'projects/lab/operations/guide'
    (root/'requirements.md').write_text('# Fictional operation\n')
    assert main(args+['ops','seal','lab','guide'])==0
    assert main(args+['ops','status','lab','guide'])==0
    assert 'Status: awaiting' in capsys.readouterr().out


@pytest.mark.parametrize('group,kind,example', [
    ('activity', 'engineering', 'requirements.md'),
    ('docs', 'documentation', 'documentation.md'),
    ('ops', 'operational-guidance', 'operations.md'),
])
def test_b3_cli_successful_status_inspection(setup, backend, monkeypatch, capsys, group, kind, example):
    import engineering_harness.workflow as workflow
    from conftest import approve
    h, repo, _ = setup
    key = ('demo', kind, 'successful-status')
    h.create(*key, ROOT / 'examples' / example)
    assert h.next(*key, backend, approve)
    root, state = h.state(*key)
    before = (root / 'state.json').read_bytes()
    observations = []
    snapshot = workflow.snapshot
    monkeypatch.setattr(workflow, 'snapshot', lambda path: observations.append(path) or snapshot(path))
    assert main(['--home', str(h.home), '--process-root', str(ROOT), group, 'status', key[0], key[2]]) == 0
    output = capsys.readouterr().out
    assert 'Current repository observation unavailable' not in output
    assert len(observations) == (0 if kind == 'operational-guidance' else 1)
    assert (root / 'state.json').read_bytes() == before
    assert not state.get('reconciliation_required')


def test_interactive_terminal_approval(tmp_path):
    repo=create(tmp_path/'fixture');home=tmp_path/'workspace'
    args=['--home',str(home),'--process-root',str(ROOT)]
    assert main(args+['project','register','demo','--repo',str(repo),'--fixture'])==0
    assert main(args+['activity','create','demo','hello','--requirements',str(ROOT/'examples/requirements.md')])==0
    env=dict(os.environ,PYTHONPATH=os.pathsep.join(filter(None,[str(ROOT/'src'),os.environ.get('PYTHONPATH')])))
    master,slave=pty.openpty()
    proc=subprocess.Popen([sys.executable,'-m','engineering_harness',*args,'activity','next','demo','hello'],stdin=slave,stdout=slave,stderr=slave,env=env)
    os.close(slave)
    output=b'';sent=False;deadline=time.monotonic()+10
    try:
        while time.monotonic()<deadline:
            ready,_,_=select.select([master],[],[],.1)
            if ready:
                try: output+=os.read(master,65536)
                except OSError: break  # Linux PTY closes with EIO
                if not sent and b'Type APPROVE' in output:
                    os.write(master,b'APPROVE\n');sent=True
            if proc.poll() is not None and not ready:break
        assert proc.wait(timeout=2)==0,output.decode(errors='replace')
        assert sent and b'Stage: plan-review' in output and b'Runs: 1' in output
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
        os.close(master)


def test_b3_cli_settings_overrides_and_readiness(tmp_path, capsys):
    repo = create(tmp_path/'fixture')
    home = tmp_path/'workspace'
    args = ['--home', str(home), '--process-root', str(ROOT)]
    assert main(args+['settings','show']) == 0
    assert 'account_availability' in capsys.readouterr().out
    assert main(args+['settings','set','--reasoning','low','--expected-revision','1']) == 0
    assert main(args+['settings','set','--specialist','planner','--reasoning','high','--expected-revision','2']) == 0
    assert main(args+['settings','set','--reasoning','ultra','--expected-revision','3']) == 1
    assert 'Unsupported reasoning' in capsys.readouterr().err
    assert main(args+['settings','set','--reasoning','medium','--expected-revision','1']) == 1
    assert 'revision changed' in capsys.readouterr().err
    assert main(args+['project','register','demo','--repo',str(repo),'--fixture']) == 0
    assert main(args+['activity','create','demo','hello','--requirements',str(ROOT/'examples/requirements.md')]) == 0
    assert main(args+['activity','next','demo','hello','--provider','simulated','--reasoning','max','--preview']) == 0
    text = capsys.readouterr().out
    assert 'max' in text and 'invocation' in text and 'Actual repository authority' in text
    assert main(args+['activity','readiness','demo','hello']) == 0
    text = capsys.readouterr().out
    assert 'Codex compatibility' in text and json.loads(text)['available'] is False
    assert main(args+['activity','next','demo','hello','--provider','codex']) == 1
    assert 'Codex compatibility' in capsys.readouterr().err
    assert main(args+['activity','progress','demo','hello']) == 0
    assert main(args+['activity','cancel','demo','hello','--run','stale']) == 1
    assert main(args+['settings','set','--specialist','planner','--reasoning','inherit','--expected-revision','3']) == 0
    from engineering_harness.workflow import Harness
    assert Harness(home, ROOT).execution_settings()['effective']['planner']['reasoning'] == 'low'
