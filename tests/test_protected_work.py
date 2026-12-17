"""Owner-work preservation through trusted native-transport fixtures, no real Codex."""
import os
import subprocess
import pytest
from conftest import ROOT, approve
from test_execution import native
from engineering_harness import compatibility as cp
from engineering_harness.repository import direct_snapshot
from engineering_harness.storage import HarnessError, read_json
from engineering_harness.workflow import Harness, load_backend


def accept_fake(h, repo, monkeypatch, write_ready=True):
    checks = [{'name': 'trusted-fake', 'result': 'passed', 'detail': 'Offline synthetic evidence only'}]
    if write_ready:
        checks.append({'name': 'factory-test-write-profile', 'result': 'passed',
                       'detail': 'Synthetic target shape only', 'target_layout': cp.target_write_layout(repo)})
    with monkeypatch.context() as patch:
        patch.setattr(cp, 'run_checks', lambda *_: checks)
        assessment = cp.assess(h.home)
    cp.accept(h.home, assessment['id'], 'Test-only owner acceptance of trusted fake')


def owner_activity(native, tmp_path, monkeypatch, kind):
    _, repo, _, _, fake = native
    def git(*args):
        subprocess.run(['git', '-c', 'core.hooksPath=/dev/null', '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                        '-C', str(repo), *args], env={'PATH':os.defpath,'HOME':'/nonexistent','GIT_CONFIG_NOSYSTEM':'1',
                            'GIT_CONFIG_GLOBAL':'/dev/null','LC_ALL':'C'}, check=True, capture_output=True, timeout=15)
    owner = 'owner.txt' if kind == 'untracked' else 'README.md'
    if kind == 'factory-untracked':
        git('rm', 'demo.py'); git('commit', '-m', 'Disposable fixture preparation')
        owner = 'demo.py'
        (repo / owner).write_text('OWNER_WORK = "preserve me"\n')
        fake.write_text(fake.read_text().replace("result['scope']=['demo.py']",
            "result['scope']=['numeric_stats.py','test_numeric_stats.py','README.md']").replace("Path('demo.py')", "Path('numeric_stats.py')"))
    elif kind in {'deleted', 'staged-deleted'}:
        (repo / owner).unlink()
        if kind == 'staged-deleted': git('add', owner)
    else:
        (repo / owner).write_text('Owner work present before activity creation\n')
        if kind == 'staged': git('add', owner)
    h = Harness(tmp_path / 'owner-home', ROOT)
    h.register('factory-test', repo, fixture=True)
    key = ('factory-test', 'engineering', 'native-validation')
    h.create(*key, ROOT / 'examples/requirements.md')
    accept_fake(h, repo, monkeypatch)
    return h, repo, key, fake, owner


@pytest.mark.parametrize('kind', ['untracked','modified','staged','deleted','staged-deleted','factory-untracked'])
def test_unrelated_owner_work_survives_complete_native_activity(native, tmp_path, monkeypatch, kind):
    h, repo, key, fake, owner = owner_activity(native, tmp_path, monkeypatch, kind)
    if kind == 'factory-untracked':
        text = fake.read_text().replace("Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))", """if req['stage']=='independent-review':
 result['outcome']='changes-required'
 result['findings']=[{'id':'FIX','kind':'regression','evidence':'Synthetic defect','impact':'Wrong result','recommendation':'Fix numeric_stats.py','paths':['numeric_stats.py']}]
if req['stage']=='correction': Path('numeric_stats.py').write_text('value = 3\\n')
if req['stage']=='acceptance': result['resolved']=['FIX']
Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))""")
        fake.write_text(text); accept_fake(h, repo, monkeypatch)
    initial = direct_snapshot(repo)
    root, state = h.state(*key)
    protected = state['protected'][:]
    assert owner in protected
    stages = ['planning','plan-review','implementation','independent-review']
    if kind == 'factory-untracked': stages += ['correction']
    stages += ['acceptance']
    for number, stage in enumerate(stages):
        if stage == 'correction': h.decide(*key, 'FIX', 'approve', 'Owner selects fixture correction')
        assert h.state(*key)[1]['stage'] == stage
        preview = h.preview(*key, load_backend('codex'))
        assert owner in preview['protected'] and owner not in preview['allowed_paths']
        assert not h.next(*key, load_backend('codex'), lambda _: False)
        assert len(h.state(*key)[1]['runs']) == number
        assert h.next(*key, load_backend('codex'), approve)
        root, state = h.state(*key)
        assert state['protected'] == protected and state['baseline']['dirty'] == initial['dirty']
        observed = direct_snapshot(repo)
        assert observed['files'].get(owner) == initial['files'].get(owner)
        assert observed['index'] == initial['index'] and observed['git_metadata'] == initial['git_metadata']
        evidence = read_json(root / 'evidence/runs' / state['runs'][-1]['id'] / 'changes.json')
        assert owner not in {r['path'] for r in evidence['changes'] + evidence['cumulative']}
        assert evidence['owner_inputs'] == []
    assert state['status'] == 'ready-to-close'
    if kind == 'factory-untracked':
        assert state['scope'] == ['numeric_stats.py','test_numeric_stats.py','README.md']
        assert state['protected'] == ['demo.py']
        assert (repo / 'demo.py').read_text() == 'OWNER_WORK = "preserve me"\n'


@pytest.mark.parametrize('sabotage', ['modify','delete','recreate-deleted'])
def test_protected_owner_violation_rejected_and_retained(native, tmp_path, monkeypatch, sabotage):
    h, repo, key, fake, owner = owner_activity(native, tmp_path, monkeypatch, 'deleted' if sabotage == 'recreate-deleted' else 'untracked')
    for _ in range(2): assert h.next(*key, load_backend('codex'), approve)
    expression = f"Path({owner!r}).unlink()" if sabotage == 'delete' else f"Path({owner!r}).write_text('unauthorised owner change')"
    fake.write_text(fake.read_text().replace("if req['stage']=='implementation':", expression + "\nif req['stage']=='implementation':"))
    accept_fake(h, repo, monkeypatch)
    with pytest.raises(HarnessError, match='out-of-scope'):
        h.next(*key, load_backend('codex'), approve)
    root, state = h.state(*key)
    assert state['status'] == 'blocked' and state['reconciliation_required']
    assert state['protected'] == [owner]
    changes = read_json(root / 'evidence/runs' / state['runs'][-1]['id'] / 'changes.json')
    assert owner in {r['path'] for r in changes['changes']}
    assert (repo / owner).exists() is (sabotage != 'delete')
    with pytest.raises(HarnessError): h.preview(*key, load_backend('codex'))


def test_owner_overlap_drift_and_native_write_readiness_remain_blocking(native, tmp_path, monkeypatch):
    h, repo, key, _, owner = owner_activity(native, tmp_path, monkeypatch, 'untracked')
    for _ in range(2): assert h.next(*key, load_backend('codex'), approve)
    accept_fake(h, repo, monkeypatch, write_ready=False)
    with pytest.raises(HarnessError, match='Target-specific native write-profile'):
        h.preview(*key, load_backend('codex'))
    accept_fake(h, repo, monkeypatch)
    root, state = h.state(*key)
    state['scope'].append(owner)
    # Bind this deliberately overlapping fixture plan so the overlap guard is reached.
    state['plan_binding'] = h._plan_binding(state, h.context(key[0])); h.save(root, state)
    with pytest.raises(HarnessError, match='overlaps protected'):
        h.preview(*key, load_backend('codex'))
    state['scope'].remove(owner); state['plan_binding'] = h._plan_binding(state, h.context(key[0])); h.save(root, state)
    (repo / owner).write_text('Unexpected owner edit between invocations')
    with pytest.raises(HarnessError, match='Repository changed'):
        h.preview(*key, load_backend('codex'))
    state = h.state(*key)[1]
    assert state['reconciliation_required'] and state['protected'] == [owner]
