"""Codebase hygiene reuses the established activity, approvals and delivery path."""

import subprocess
import sys

import pytest
from fastapi.testclient import TestClient

from conftest import ROOT, approve, create
from test_activation import activated
from test_execution import native
from test_realignment_corrections import documents, run_once
from engineering_harness import compatibility as cp
from engineering_harness.backends import ScriptedBackend
from engineering_harness.repository import direct_snapshot, git_read
from engineering_harness.storage import HarnessError, read_json
from engineering_harness.web import create_app
from engineering_harness.workflow import Harness, load_backend


def test_hygiene_with_findings_and_delivery(activated, tmp_path, monkeypatch):
    h, _, old_key, fake = activated
    _, older_activity = h.state(*old_key)
    repo = create(tmp_path / 'hygiene-project')
    files = {
        'app.py': 'from importlib import import_module\nprint(import_module("runtime_adapter").render())\n',
        'runtime_adapter.py': 'from demo import greeting\ndef render():\n    return greeting()\n',
        'retired_formatter.py': 'def render():\n    return "Hello"\n',
        'old_settings.py': 'DEFAULTS = {"display": "legacy"}\n',
    }
    for path, content in files.items():
        (repo / path).write_text(content)
    git_read(repo, 'add', '--', *files)
    git_read(repo, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
             'commit', '-m', 'Disposable hygiene fixture baseline')
    (repo / 'owner-notes.txt').write_text('Unrelated owner work')
    staged_owner = b'unrelated staging'
    (repo / 'staged.txt').write_bytes(staged_owner)
    git_read(repo, 'add', '--', 'staged.txt')
    original_head = git_read(repo, 'rev-parse', 'HEAD')
    h.register('cleanup', repo)

    output = "Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))"
    fake.write_text(fake.read_text().replace(output, r'''
assert req['purpose'] == 'hygiene'
def finding(fid, kind, path, evidence, recommendation):
    return {'id': fid, 'kind': kind, 'paths': [path], 'evidence': evidence, 'impact': 'Maintenance cost',
            'recommendation': recommendation, 'correction_risk': 'Verify the application entry point keeps its output.'}
if req['stage'] == 'independent-review':
    assert req['authority'] == 'read-only' and not req['allowed_paths']
    assert 'application adapters' in req['objective']
    assert req['input_documents'][0]['text'] == 'Keep the runtime adapter in use.'
    result.update(outcome='changes-required', findings=[
        finding('HYG-01', 'risk', 'retired_formatter.py', 'retired_formatter.py:1 is a superseded implementation.', 'Remove retired_formatter.py.'),
        finding('HYG-02', 'risk', 'old_settings.py', 'old_settings.py:1 is an unused legacy mapping.', 'Remove old_settings.py.'),
        finding('HYG-03', 'limitation', 'runtime_adapter.py', 'An import search misses the dynamic import in app.py:2.', 'Keep the dynamically loaded adapter.'),
        finding('HYG-04', 'risk', 'owner-notes.txt', 'Owner notes are outside the maintained tree.', 'Review separately with the owner.'),
    ], artifacts={'review.md': 'Synthetic assessment of legacy paths, entry point and dynamic imports.'})
elif req['stage'] == 'correction':
    assert req['allowed_paths'] == ['retired_formatter.py']
    assert req['direction'][-1]['findings'] == ['HYG-01']
    Path('retired_formatter.py').unlink()
elif req['stage'] == 'acceptance':
    assert req['delivery_paths'] == ['retired_formatter.py']
    assert {f['id'] for f in req['findings'] if f['decision'] == 'approve'} == {'HYG-01'}
    clean = Path(req['delivery_source'])
    assert not (clean/'retired_formatter.py').exists()
    assert not (clean/'owner-notes.txt').exists()
    assert not (clean/'staged.txt').exists()
    assert (clean/'old_settings.py').is_file()
    import subprocess
    check = subprocess.run([sys.executable, '-B', 'app.py'], cwd=clean, capture_output=True, check=True)
    assert check.stdout.splitlines() == [b'Hello']
    result.update(resolved=['HYG-01'])
    result['artifacts']['acceptance-review.md'] = 'Trusted test fixture: clean delivery source still runs app.py.'
''' + output))
    monkeypatch.setattr(cp, 'run_checks', lambda *_: [{'name': 'base', 'result': 'passed', 'detail': 'Trusted fake'}])
    monkeypatch.setattr(cp, 'target_write_checks', lambda identity, root, target: [
        {'name': 'target-write-profile', 'result': 'passed', 'detail': 'Trusted fake',
         'target_layout': cp.target_write_layout(target)}])
    evidence = cp.assess(h.home)
    cp.accept(h.home, evidence['id'], 'Fixture base compatibility')

    app = create_app(h.home, ROOT)
    origin = 'http://127.0.0.1:8765'
    with TestClient(app, base_url=origin) as client:
        project = client.get('/projects/cleanup')
        assert 'Codebase hygiene review' in project.text
        csrf = client.cookies['n3_session']

        def post(url, **fields):
            return client.post(url, data={'csrf': csrf, **fields}, headers={'Origin': origin}, follow_redirects=False)

        commission = post('/projects/cleanup/create', kind='hygiene', activity='trim', display_name='Review adapters',
                          requirements='Focus on application adapters.',
                          documents=documents(('notes.md', b'Keep the runtime adapter in use.')))
        assert commission.status_code == 303, commission.text
        url = commission.headers['location']
        key = ('cleanup', 'engineering', 'trim')
        root, state = h.state(*key)
        assert not state['runs'] and state['stage'] == 'independent-review'
        before = direct_snapshot(repo)
        preview = run_once(app, post, url)
        assert 'read-only hygiene assessment' in preview and 'Focus on application adapters' in preview
        assert before == direct_snapshot(repo)
        root, state = h.state(*key)
        assert state['stage'] == 'correction' and len(state['runs']) == 1
        entry = root / 'evidence/runs' / state['runs'][0]['id']
        assessed = read_json(entry / 'request.json')
        assert assessed['execution']['configuration']['repository_access'] == 'read'
        assert read_json(entry / 'changes.json')['changes'] == []
        page = client.get(url).text
        assert 'Hygiene assessment' in page and 'Verified hygiene issue' in page
        assert 'Suspected issue' in page and 'Correction implications' in page
        assert post(url + '/action', action='decide', finding='HYG-03', decision='approve').status_code == 409
        assert post(url + '/action', action='decide', finding='HYG-04', decision='approve').status_code == 409
        for fid, choice in [('HYG-02', 'defer'), ('HYG-03', 'reject'), ('HYG-01', 'approve')]:
            assert post(url + '/action', action='decide', finding=fid, decision=choice).status_code == 303
        assert post(url + '/action', action='direction', category='correction', text='Keep the runtime adapter unchanged.').status_code == 303
        with pytest.raises(HarnessError, match='Git preparation'):
            h.preview(*key, load_backend('codex'))
        preparation = h.git_preview(*key, 'prepare-git')
        assert git_read(repo, 'rev-parse', 'HEAD') == original_head
        h.git_action(*key, 'prepare-git', preparation['digest'])
        evidence = cp.assess(h.home, str(repo))
        cp.accept(h.home, evidence['id'], 'Fixture target compatibility', str(repo))
        run_once(app, post, url)
        assert h.state(*key)[1]['stage'] == 'acceptance'
        assert (repo / 'runtime_adapter.py').read_text() == files['runtime_adapter.py']
        assert subprocess.check_output([sys.executable, '-B', 'app.py'], cwd=repo) == b'Hello\n'
        run_once(app, post, url)
        assert h.state(*key)[1]['status'] == 'ready-to-close'
        h.close(*key, 'Accepted synthetic fixture evidence')
        preview = h.git_preview(*key, 'commit', message='Remove retired formatter',
                                author_name='Fixture author', author_email='fixture@example.invalid')
        assert preview['paths'] == ['retired_formatter.py']
        assert git_read(repo, 'rev-parse', 'HEAD') == original_head
        assert git_read(repo, 'show', ':staged.txt') == staged_owner
        assert (repo / 'owner-notes.txt').read_text() == 'Unrelated owner work'
        state = h.state(*key)[1]
        assert [r['stage'] for r in state['runs']] == ['independent-review', 'correction', 'acceptance']
        assert state['findings'][0]['status'] == 'resolved'
        assert state['findings'][1]['decision'] == 'defer'
        assert h.state(*old_key)[1] == older_activity


def test_general_hygiene_clean_result_and_read_only_guard(tmp_path):
    repo = create(tmp_path / 'fixture')
    h = Harness(tmp_path / 'workspace', ROOT)
    h.register('demo', repo, fixture=True)
    key = ('demo', 'engineering', 'general')
    h.create(*key, purpose='hygiene')
    backend = ScriptedBackend()
    before = direct_snapshot(repo)
    assert not h.next(*key, backend, lambda _: False)
    assert h.preview(*key, backend)['authority'] == 'read-only'
    assert h.next(*key, backend, approve)
    assert h.state(*key)[1]['stage'] == 'acceptance'
    assert h.next(*key, backend, approve)
    h.close(*key, 'Accept simulated assessment')
    assert direct_snapshot(repo) == before

    bad_key = ('demo', 'engineering', 'blocked')
    h.create(*bad_key, purpose='hygiene')
    invalid = ScriptedBackend({'outcome': 'ready', 'artifacts': {'review.md': 'Invalid synthetic proposal'},
                               'changes': {'demo.py': '# invalid write'}})
    with pytest.raises(HarnessError, match='Read-only'):
        h.next(*bad_key, invalid, approve)
    assert direct_snapshot(repo) == before
    h.replan(*bad_key, 'Reassess the existing codebase')
    assert h.preview(*bad_key, backend)['stage'] == 'independent-review'
