"""Response failures and the owner's single recovery allowance; fake CLI only."""
import base64
import hashlib
import json
import stat

import pytest
from conftest import ROOT, approve, call_ui
from test_execution import native
from test_activation import activated
from engineering_harness.backends import CodexBackend
from engineering_harness.storage import HarnessError, read_json
from engineering_harness.workflow import load_backend


def response_fixture(fake, statement):
    text = fake.read_text().replace(
        "Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))", statement)
    text = text.replace("print(json.dumps({'type':'turn.completed'", "print(json.dumps({'type':'item.completed','item':{'type':'agent_message','text':'PRIVATE FINAL MESSAGE'}}))\nprint('PRIVATE STDERR: final output warning',file=sys.stderr)\nprint(json.dumps({'type':'turn.completed'")
    fake.write_text(text)


@pytest.mark.parametrize('statement,phase,field', [
    ('pass', 'file-access', None),
    ("Path(args[args.index('--output-last-message')+1]).mkdir()", 'file-access', None),
    ("Path(args[args.index('--output-last-message')+1]).write_bytes(b'\\xff')", 'decoding', None),
    ("Path(args[args.index('--output-last-message')+1]).write_text('{bad json')", 'json-parsing', None),
    ("result['summary']=False\nPath(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))", 'schema-validation', '$/summary'),
    ("result['resolved']=['unauthorised']\nPath(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))", 'schema-validation', '$/resolved'),
    ("result['findings']=[{}]\nPath(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))", 'schema-validation', '$/findings'),
    ("result['summary']='  '\nPath(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))", 'semantic-validation', '$/summary'),
    ("result['artifacts']['assessment.md']='  '\nPath(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))", 'semantic-validation', '$/artifacts/assessment.md'),
    ("result['scope']=['../PRIVATE PATH']\nPath(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))", 'semantic-validation', '$/scope'),
])
def test_failed_response_private_evidence_survives_cleanup(native, statement, phase, field):
    h, repo, key, Fake, fake = native
    response_fixture(fake, statement)
    with pytest.raises(HarnessError, match=phase):
        h.next(*key, Fake(), approve)
    root, state = h.state(*key)
    run = root / 'evidence/runs' / state['active_run']
    transport = run / 'transport'
    diagnostic = read_json(transport / 'response-diagnostics.json')
    assert diagnostic['phase'] == phase and diagnostic['field'] == field
    assert diagnostic['expected_output_path'] == str(transport / 'final.json')
    assert diagnostic['output_file_existed'] == (statement != 'pass')
    assert diagnostic['reason']
    if statement == 'pass':
        assert diagnostic['byte_length'] is None and not (transport / 'final-response.bin').exists()
    elif phase != 'file-access':
        data = (transport / 'final-response.bin').read_bytes()
        assert diagnostic['byte_length'] == len(data)
        assert diagnostic['sha256'] == hashlib.sha256(data).hexdigest()
        assert diagnostic['hash_covers'] == 'complete-response'
        assert not (transport / 'final.json').exists()
    if phase == 'json-parsing':
        assert diagnostic['json_position'] == {'offset': 1, 'line': 1, 'column': 2}
    if phase == 'decoding':
        assert diagnostic['decoding_position'] == {'start': 0, 'end': 1}
    capture = read_json(transport / 'native-diagnostics.json')
    assert capture['final_agent_message']['text'] == 'PRIVATE FINAL MESSAGE'
    assert base64.b64decode(capture['stderr']['base64']) == b'PRIVATE STDERR: final output warning\n'
    assert state['reconciliation_required'] and state['status'] == 'blocked'
    assert not state['artifacts']
    assert read_json(run / 'changes.json')['git_unchanged']
    assert read_json(run / 'execution.json')['response_failure']['phase'] == phase
    assert 'PRIVATE' not in state['message']
    for path in transport.glob('*diagnostics.json'):
        assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_controller_semantic_failure_keeps_response_and_message(native):
    h, _, key, Fake, fake = native
    response_fixture(fake, "result['scope']=['.venv/new.py']\nPath(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))")
    with pytest.raises(HarnessError, match='protected environment'):
        h.next(*key, Fake(), approve)
    root, state = h.state(*key)
    transport = root / 'evidence/runs' / state['active_run'] / 'transport'
    diagnostic = read_json(transport / 'response-diagnostics.json')
    assert diagnostic['phase'] == 'semantic-validation' and diagnostic['field'] == '$/scope'
    assert (transport / 'final-response.bin').exists()
    assert (transport / 'native-diagnostics.json').exists()
    assert not (transport.parent / 'result.json').exists()


def test_diagnostics_explicit_download_only_and_not_prompt(native):
    from engineering_harness.web import create_app
    h, _, key, Fake, fake = native
    response_fixture(fake, "Path(args[args.index('--output-last-message')+1]).write_text('PRIVATE BAD JSON')")
    with pytest.raises(HarnessError):
        h.next(*key, Fake(), approve)
    root, state = h.state(*key)
    run = state['active_run']
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    page = call_ui(app, 'activity_view', **params).body.decode()
    assert '/diagnostics/' + run + '/final-response.bin' in page
    assert 'PRIVATE BAD JSON' not in page and 'PRIVATE FINAL MESSAGE' not in page and 'PRIVATE STDERR' not in page
    response = call_ui(app, 'response_diagnostic', **params, run=run, name='final-response.bin')
    assert response.body == b'PRIVATE BAD JSON'
    assert response.headers['cache-control'] == 'no-store'
    assert response.headers['content-disposition'].startswith('attachment;')
    for name in ('../request.json', 'schema.json', 'job.json'):
        with pytest.raises(HarnessError, match='Unknown'):
            call_ui(app, 'response_diagnostic', **params, run=run, name=name)
    with pytest.raises(HarnessError, match='Unknown'):
        call_ui(app, 'response_diagnostic', **params, run='unknown', name='response-diagnostics.json')
    request = read_json(root / 'evidence/runs' / run / 'request.json')
    assert 'PRIVATE' not in CodexBackend.candidate_prompt(request)


def test_valid_response_contract_and_cleanup(native):
    h, _, key, Fake, fake = native
    response_fixture(fake, "Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))")
    request = h.preview(*key, Fake())
    schema = request['execution']['output_schema']
    assert schema['properties']['findings']['maxItems'] == 0
    assert schema['properties']['resolved']['maxItems'] == 0
    assert 'empty `findings` and `resolved`' in request['specialist_instructions']
    assert h.next(*key, Fake(), approve)
    root, state = h.state(*key)
    transport = root / 'evidence/runs' / state['runs'][-1]['id'] / 'transport'
    assert state['stage'] == 'plan-review' and state['artifacts']
    assert not (transport / 'final.json').exists()
    assert not (transport / 'final-response.bin').exists()
    assert not (transport / 'native-diagnostics.json').exists()


def test_bounded_native_stderr_and_final_agent_message(native):
    h, _, key, Fake, fake = native
    response_fixture(fake, 'pass')
    text = fake.read_text().replace("print('PRIVATE STDERR: final output warning',file=sys.stderr)", "print('x'*70000,file=sys.stderr)")
    fake.write_text(text)
    with pytest.raises(HarnessError):
        h.next(*key, Fake(), approve)
    root, state = h.state(*key)
    capture = read_json(root / 'evidence/runs' / state['active_run'] / 'transport/native-diagnostics.json')
    assert capture['stderr']['truncated']
    assert len(base64.b64decode(capture['stderr']['base64'])) == 65536
    assert capture['stderr']['byte_length'] == 70001


@pytest.mark.parametrize('second_fails', [False, True])
def test_explicit_recovery_preserves_original_and_approval(activated, monkeypatch, second_fails):
    h, _, key, fake = activated
    original = fake.read_text()
    response_fixture(fake, 'pass')
    # Fake executable identity changed: accept its synthetic identity through the fixture.
    from engineering_harness import compatibility as cp
    def accept_fake():
        with monkeypatch.context() as patch:
            patch.setattr(cp, 'run_checks', lambda *_: [{'name': 'trusted-fake', 'result': 'passed', 'detail': 'Offline only'}])
            assessment = cp.assess(h.home)
        cp.accept(h.home, assessment['id'], 'Synthetic test identity only')
    accept_fake()
    with pytest.raises(HarnessError, match='file-access'):
        h.next(*key, load_backend('codex'), approve)
    root, state = h.state(*key)
    first = state['runs'][0]
    first_dir = root / 'evidence/runs' / first['id']
    preserved = {str(p.relative_to(first_dir)): p.read_bytes() for p in first_dir.rglob('*') if p.is_file()}
    assert not h.provider_readiness(*key)['available']
    with pytest.raises(HarnessError):
        h.preview(*key, load_backend('codex'))
    with pytest.raises(HarnessError, match='reconciliation'):
        h.replan(*key, 'Cannot bypass owner reconciliation')
    preview = h.reconciliation_preview(*key)
    h.reconcile(*key, preview['digest'], 'Owner approves unchanged disposable repository')
    # Recovery grants no execution: every attempt still needs a fresh approval.
    assert h.preview(*key, load_backend('codex'))['stage'] == 'planning'
    fake.write_text(original)
    if second_fails:
        response_fixture(fake, 'pass')
    accept_fake()
    assert h.provider_readiness(*key)['available']
    assert not h.next(*key, load_backend('codex'), lambda _: False)
    assert len(h.state(*key)[1]['runs']) == 1
    # UI endpoint approval/ticket boundary uses the same production dispatcher.
    from engineering_harness.web import create_app
    import re
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    html = call_ui(app, 'preview', {'provider': 'codex'}, **params).body.decode()
    token = re.search(r'name="ticket" value="([^"]+)"', html)[1]
    with pytest.raises(HarnessError, match='Explicit approval'):
        call_ui(app, 'approve', {'ticket': token}, **params)
    call_ui(app, 'approve', {'ticket': token, 'approval': 'APPROVE'}, **params)
    app.state.worker['future'].result(timeout=10)
    assert (app.state.worker['error'] is not None) == second_fails
    assert len(h.state(*key)[1]['runs']) == 2
    assert h.provider_readiness(*key)['available'] is (not second_fails)
    with pytest.raises(HarnessError, match='Expired/used'):
        call_ui(app, 'approve', {'ticket': token, 'approval': 'APPROVE'}, **params)
    if second_fails:
        preview = h.reconciliation_preview(*key)
        h.reconcile(*key, preview['digest'], 'Owner reviews second failure before a separately approved invocation')
    else:
        h.replan(*key, 'Owner explicitly requests replanning')
    assert h.preview(*key, load_backend('codex'))['stage'] == 'planning'
    assert not h.next(*key, load_backend('codex'), lambda _: False)
    assert len(h.state(*key)[1]['runs']) == 2
    assert preserved == {str(p.relative_to(first_dir)): p.read_bytes() for p in first_dir.rglob('*') if p.is_file()}
