"""Restricted activation through the production dispatcher, trusted fake only."""
import json
import re
import sys
import pytest
from conftest import ROOT, approve, call_ui, synthetic_policy_rpc, create
from test_execution import native
from engineering_harness import compatibility as cp
from engineering_harness.cli import main
from engineering_harness.storage import HarnessError, read_json, write_json
from engineering_harness.workflow import Harness, load_backend, RestrictedCodexBackend


@pytest.fixture
def activated(native, tmp_path, monkeypatch):
    _, repo, _, _, fake = native
    h = Harness(tmp_path / 'activated-home', ROOT)
    h.register('factory-test', repo, fixture=True)
    key = ('factory-test', 'engineering', 'native-validation')
    h.create(*key, ROOT / 'examples/requirements.md')
    with monkeypatch.context() as patch:
        patch.setattr(cp, 'run_checks', lambda *_: [
            {'name': 'trusted-fake', 'result': 'passed', 'detail': 'Synthetic activation fixture only'},
            {'name': 'factory-test-write-profile', 'result': 'passed', 'detail': 'Synthetic layout only',
             'target_layout': cp.target_write_layout(repo)}])
        assessment = cp.assess(h.home)
    cp.accept(h.home, assessment['id'], 'Disposable synthetic fixture acceptance only')
    return h, repo, key, fake


def test_authorised_planning_preparation_approval_and_stop(activated):
    h, repo, key, _ = activated
    b = load_backend('codex')
    assert isinstance(b, RestrictedCodexBackend)
    assert h.provider_readiness(*key)['available']
    preview = h.preview(*key, b)
    assert (preview['stage'], preview['role'], preview['authority']) == ('planning', 'planner', 'read-only')
    assert preview['execution']['guard'] == 'registered-workflow'
    assert preview['execution']['policy']['restrictions'] == 'verified'
    assert preview['execution']['configuration']['repository_access'] == 'read'
    before = (repo / 'demo.py').read_bytes()
    approvals = []
    assert h.next(*key, b, lambda req: approvals.append(req['digest']) or True)
    root, state = h.state(*key)
    assert len(approvals) == 1 and len(state['runs']) == 1
    assert state['stage'] == 'plan-review' and state['status'] == 'awaiting'
    assert state['runs'][0]['provider'] == 'codex-restricted'
    assert (repo / 'demo.py').read_bytes() == before
    changes = read_json(root / 'evidence/runs' / state['runs'][0]['id'] / 'changes.json')
    assert changes['git_unchanged'] and not changes['changes']
    assert h.provider_readiness(*key)['available']
    assert h.preview(*key, b)['role'] == 'plan-reviewer'
    h.replan(*key, 'Explicit owner decision to replan')
    assert h.preview(*key, b)['role'] == 'planner'
    assert len(h.state(*key)[1]['runs']) == 1


@pytest.mark.parametrize('field,value', [
    ('activity', ['another-project', 'engineering', 'native-validation']),
    ('activity', ['factory-test', 'engineering', 'another-activity']),
    ('activity', ['factory-test', 'documentation', 'native-validation']),
    ('stage', 'draft'), ('stage', 'guide'), ('stage', 'unknown'),
    ('role', 'implementer'), ('authority', 'scoped-write'), ('repo', '/tmp/another-repository'),
    ('working_directory', '/tmp/another-directory')])
def test_other_genuine_scope_blocked_before_policy_or_transport(activated, monkeypatch, field, value):
    h, _, key, _ = activated
    request = h.preview(*key, load_backend('codex'))
    request[field] = value
    monkeypatch.setattr(cp, 'native_rpc', lambda *_: pytest.fail('Out-of-scope native diagnostic'))
    with pytest.raises(HarnessError, match='registered engineering|Missing path'):
        load_backend('codex').run(request)
    request['model'] = request['reasoning'] = None
    with pytest.raises(HarnessError, match='registered engineering|Missing path'):
        load_backend('codex').prepare(request, h.home, h.home / 'unused-transport')
    assert not h.state(*key)[1]['runs']


def test_registered_activities_share_read_only_native_assessment(activated, tmp_path):
    h, _, key, _ = activated
    h.create(key[0], key[1], 'other', ROOT / 'examples/requirements.md')
    assert h.preview(key[0], key[1], 'other', load_backend('codex'))['authority'] == 'read-only'
    repo = create(tmp_path / 'other-repo')
    h.register('other-project', repo)
    other = ('other-project', 'engineering', 'improvement')
    h.create(*other, ROOT / 'examples/requirements.md')
    assert h.preview(*other, load_backend('codex'))['repo'] == str(repo)
    assert h.provider_readiness(*other)['available']


def test_missing_and_stale_owner_approval_still_blocked(activated):
    h, _, key, _ = activated
    assert not h.next(*key, load_backend('codex'), lambda req: False)
    assert not h.state(*key)[1]['runs']
    def stale(req):
        (h.project_dir(key[0]) / 'context/new.md').write_text('Changed after approval')
        return True
    with pytest.raises(HarnessError, match='stale'):
        h.next(*key, load_backend('codex'), stale)
    assert not h.state(*key)[1]['runs']


@pytest.mark.parametrize('change', ['compatibility', 'policy', 'repository'])
def test_activation_preserves_existing_launch_checks(activated, monkeypatch, change):
    h, repo, key, fake = activated
    b = load_backend('codex')
    def approve_changed(req):
        if change == 'compatibility':
            fake.write_text(fake.read_text() + '# replacement after approval\n')
        elif change == 'repository':
            (repo / 'demo.py').write_text('Disposable owner change\n')
        else:
            def changed_rpc(*args):
                response = synthetic_policy_rpc(*args)
                response[2] = {'requirements': {'allowedLoginMethods': ['chatgpt']}}
                return response
            monkeypatch.setattr(cp, 'native_rpc', changed_rpc)
        return True
    with pytest.raises(HarnessError):
        h.next(*key, b, approve_changed)
    assert not b.execution or b.execution.get('process_started') is False


def test_ui_real_preview_ticket_approval_and_stop_with_fake(activated):
    from engineering_harness.web import create_app
    h, _, key, _ = activated
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    html = call_ui(app, 'activity_view', **params).body.decode()
    assert 'specialist available' in html
    html = call_ui(app, 'preview', {'provider': 'codex'}, **params).body.decode()
    assert 'Genuine Codex specialist invocation' in html
    token = re.search(r'name="ticket" value="([^"]+)"', html)[1]
    with pytest.raises(HarnessError, match='Explicit approval'):
        call_ui(app, 'approve', {'ticket': token}, **params)
    assert call_ui(app, 'approve', {'ticket': token, 'approval': 'APPROVE', 'provider': 'simulated'}, **params).status_code == 303
    app.state.worker['future'].result(timeout=10)
    assert app.state.worker['error'] is None
    state = h.state(*key)[1]
    assert state['stage'] == 'plan-review' and len(state['runs']) == 1
    assert state['runs'][0]['provider'] == 'codex-restricted'
    with pytest.raises(HarnessError, match='Expired/used'):
        call_ui(app, 'approve', {'ticket': token, 'approval': 'APPROVE'}, **params)
    assert 'specialist available' in call_ui(app, 'activity_view', **params).body.decode()
    assert 'plan-reviewer' in call_ui(app, 'preview', {'provider': 'codex'}, **params).body.decode()


def test_ui_stale_native_ticket_cannot_launch(activated):
    from engineering_harness.web import create_app
    h, _, key, _ = activated
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    html = call_ui(app, 'preview', {'provider': 'codex'}, **params).body.decode()
    token = re.search(r'name="ticket" value="([^"]+)"', html)[1]
    h.feedback(*key, 'Changed after exact preview')
    call_ui(app, 'approve', {'ticket': token, 'approval': 'APPROVE'}, **params)
    app.state.worker['future'].result(timeout=10)
    assert 'stale' in app.state.worker['error'].lower()
    assert not h.state(*key)[1]['runs']


def test_activation_http_approval_boundary_fake_only(activated):
    from fastapi.testclient import TestClient
    from engineering_harness.web import create_app
    h, _, key, _ = activated
    app = create_app(h.home, ROOT)
    origin = 'http://127.0.0.1:8765'
    url = '/projects/' + '/'.join(key)
    with TestClient(app, base_url=origin) as client:
        assert 'specialist available' in client.get(url).text
        csrf = client.cookies['n3_session']
        def post(path, **data):
            return client.post(path, data={'csrf': csrf, **data}, headers={'Origin': origin}, follow_redirects=False)
        assert client.post(url + '/preview', data={'provider': 'codex'}).status_code == 403
        response = post(url + '/preview', provider='codex')
        assert response.status_code == 200 and 'Genuine Codex specialist invocation' in response.text
        token = re.search(r'name="ticket" value="([^"]+)"', response.text)[1]
        assert post(url + '/approve', ticket=token).status_code == 409
        assert post(url + '/approve', ticket=token, approval='APPROVE').status_code == 303
        app.state.worker['future'].result(timeout=10)
        assert app.state.worker['error'] is None
        assert post(url + '/approve', ticket=token, approval='APPROVE').status_code == 409
        assert post(url + '/preview', provider='codex').status_code == 200
        assert len(h.state(*key)[1]['runs']) == 1


def test_cli_readiness_preview_and_interactive_approval_fake_only(activated, monkeypatch, capsys):
    h, _, key, _ = activated
    args = ['--home', str(h.home), '--process-root', str(ROOT), 'activity']
    assert main(args + ['readiness', key[0], key[2]]) == 0
    assert json.loads(capsys.readouterr().out)['available'] is True
    assert main(args + ['next', key[0], key[2], '--provider', 'codex', '--preview']) == 0
    assert 'codex-restricted' in capsys.readouterr().out
    monkeypatch.setattr(sys.stdin, 'isatty', lambda: False)
    assert main(args + ['next', key[0], key[2], '--provider', 'codex']) == 2
    assert not h.state(*key)[1]['runs']
    monkeypatch.setattr(sys.stdin, 'isatty', lambda: True)
    monkeypatch.setattr('builtins.input', lambda _: 'APPROVE')
    assert main(args + ['next', key[0], key[2], '--provider', 'codex']) == 0
    assert h.state(*key)[1]['stage'] == 'plan-review'
    assert main(args + ['readiness', key[0], key[2]]) == 0
    assert h.provider_readiness(*key)['available']


def test_simulation_remains_available(activated):
    h, _, key, _ = activated
    assert h.next(*key, load_backend('simulated'), approve)
    assert h.next(*key, load_backend('simulated'), approve)
    assert len(h.state(*key)[1]['runs']) == 2


def test_missing_compatibility_blocks_activated_scope(activated):
    h, _, key, _ = activated
    index = read_json(h.home / 'codex-compatibility.json')
    index['records'][-1]['acceptance'] = None
    write_json(h.home / 'codex-compatibility.json', index)
    assert not h.provider_readiness(*key)['available']
    with pytest.raises(HarnessError, match='compatibility'):
        h.preview(*key, load_backend('codex'))


def test_complete_native_workflow_with_separate_approvals_and_selected_correction(activated, monkeypatch):
    h, repo, key, fake = activated
    # Trusted local provider exercises the production transport and controller.
    fake.write_text(fake.read_text().replace(
        "Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))",
        """if req['stage']=='independent-review':
 result['outcome']='changes-required'
 result['findings']=[{'id':'FIX-1','kind':'regression','evidence':'Synthetic fixture defect','impact':'Wrong fixture value','recommendation':'Fix demo.py','paths':['demo.py']}]
if req['stage']=='correction':
 Path('demo.py').write_text('value = 3\\n')
if req['stage']=='acceptance': result['resolved']=['FIX-1']
Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))"""))
    with monkeypatch.context() as patch:
        patch.setattr(cp, 'run_checks', lambda *_: [{'name': 'factory-test-write-profile', 'result': 'passed',
            'detail': 'Trusted synthetic acceptance only', 'target_layout': cp.target_write_layout(repo)}])
        assessment = cp.assess(h.home)
    cp.accept(h.home, assessment['id'], 'Test-only owner acceptance of modified fake')
    originals = {}
    for stage, role, authority in [('planning','planner','read-only'), ('plan-review','plan-reviewer','read-only'),
            ('implementation','implementer','scoped-write'), ('independent-review','independent-reviewer','read-only'),
            ('correction','corrector','scoped-write'), ('acceptance','acceptance-reviewer','read-only')]:
        root, state = h.state(*key)
        assert state['stage'] == stage and state['status'] == 'awaiting'
        if stage == 'correction':
            with pytest.raises(HarnessError, match='Select individual'):
                h.preview(*key, load_backend('codex'))
            h.decide(*key, 'FIX-1', 'approve', 'Owner selects this fixture correction')
        assert h.provider_readiness(*key)['available']
        preview = h.preview(*key, load_backend('codex'))
        assert (preview['role'], preview['authority']) == (role, authority)
        assert preview['execution']['configuration']['repository_access'] == ('write' if authority == 'scoped-write' else 'read')
        count = len(state['runs'])
        assert not h.next(*key, load_backend('codex'), lambda req: False)
        assert len(h.state(*key)[1]['runs']) == count
        approvals = []
        assert h.next(*key, load_backend('codex'), lambda req: approvals.append(req['digest']) or True)
        root, state = h.state(*key)
        assert len(approvals) == 1 and len(state['runs']) == count + 1
        for path, content in originals.items():
            assert (root / path).read_bytes() == content
        originals.update({r['path']: (root / r['path']).read_bytes() for r in state['artifacts'].values()})
    assert state['status'] == 'ready-to-close' and state['findings'][0]['status'] == 'resolved'
    assert (repo / 'demo.py').read_text() == 'value = 3\n'
    assert len(state['runs']) == 6
    h.close(*key, 'Owner accepts trusted fixture evidence only')
    assert h.state(*key)[1]['status'] == 'closed'


@pytest.mark.parametrize('stage', ['planning','plan-review','implementation','independent-review','correction','acceptance','clarification'])
def test_native_specialist_cannot_broaden_its_authority(activated, stage):
    from engineering_harness.workflow import require_native_workflow
    from engineering_harness.process import CONTRACTS
    h, repo, key, _ = activated
    role, authority = CONTRACTS[stage][:2]
    request = {'activity': key, 'repo': str(repo), 'stage': stage, 'role': role, 'authority': authority}
    root, state = h.state(*key)
    if stage != 'clarification':
        state['stage'] = stage
        h.save(root, state)
    require_native_workflow(request, h.home)
    request['authority'] = 'scoped-write' if authority == 'read-only' else 'read-only'
    with pytest.raises(HarnessError, match='registered engineering|Missing path'):
        require_native_workflow(request, h.home)


def test_target_write_readiness_requires_matching_accepted_native_evidence(activated):
    h, repo, key, _ = activated
    cp.require_target_write_accepted(h.home, repo)
    (repo / '.env').write_text('SYNTHETIC=1\n')
    with pytest.raises(HarnessError, match='Target-specific'):
        cp.require_target_write_accepted(h.home, repo)
    (repo / '.env').unlink()
    index = read_json(h.home / 'codex-compatibility.json')
    index['records'][-1]['acceptance'] = None
    write_json(h.home / 'codex-compatibility.json', index)
    with pytest.raises(HarnessError, match='Target-specific'):
        cp.require_target_write_accepted(h.home, repo)


def test_settings_recovery_wording_and_unchanged_confirmation_controls(activated, monkeypatch):
    from engineering_harness.web import create_app
    h, _, key, fake = activated
    fake.write_text(fake.read_text().split('result={')[0] + 'sys.exit(1)\n')
    from test_protected_work import accept_fake
    accept_fake(h, activated[1], monkeypatch)
    with pytest.raises(HarnessError): h.next(*key, load_backend('codex'), approve)
    # Retain coverage of the legacy reconciliation presentation. New safe
    # unsuccessful invocations instead offer explicit same-stage recovery.
    root, state = h.state(*key)
    state['reconciliation_required'] = True
    h.save(root, state)
    preview = h.reconciliation_preview(*key)
    assert preview['owner_input_changes'] == []
    assert preview['attribution'].startswith('No repository changes observed')
    app = create_app(h.home, ROOT)
    params = dict(zip(('project','kind','activity'),key))
    html = call_ui(app,'preview',{'action':'reconcile'},**params).body.decode()
    primary = html.split('<summary>Exact approval inputs')[0]
    assert 'Confirm repository state and resume planning' in primary
    assert 'No repository changes observed' in primary
    assert 'owner changes since last stopped observation' not in primary
    assert 'Repository adoption' not in primary
    assert 'name="ticket"' in html and 'pattern="APPROVE"' in html
    settings = call_ui(app,'settings').body.decode()
    assert 'Detected Codex version' in settings and 'Last owner acceptance' in settings
    assert '<details id="compatibility-details">' in settings and 'compatibility-details" open' not in settings
    assert 'Assessment evidence' in settings and 'factory-test-write-profile' in settings

@pytest.mark.parametrize('kind,stages', [
    ('documentation', ['draft', 'doc-review', 'doc-revision', 'doc-review']),
    ('operational-guidance', ['guide', 'assistance', 'guide-review']),
])
def test_native_documentation_and_guidance_production_lifecycle(activated, kind, stages):
    h, repo, _, fake = activated
    project = 'factory-test'
    if kind == 'operational-guidance':
        project = 'context-only'
        h.register(project)
    key = (project, kind, 'native-existing-workflow')
    h.create(*key, ROOT / ('examples/documentation.md' if kind == 'documentation' else 'examples/operations.md'))
    output = "Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))"
    fake.write_text(fake.read_text().replace(output, '''
if req['stage'] == 'doc-review' and not req['findings']:
    result.update(outcome='changes-required', findings=[{'id':'DOC-01','kind':'risk','paths':[],
        'evidence':'Synthetic missing example','impact':'Incomplete guide','recommendation':'Complete the example'}])
if req['stage'] == 'doc-review' and any(f['decision'] == 'approve' for f in req['findings']):
    result.update(resolved=['DOC-01'])
''' + output))
    # The executable identity changed. Accept only synthetic compatibility evidence.
    from unittest.mock import patch
    with patch.object(cp, 'run_checks', return_value=[{'name':'fake','result':'passed','detail':'Trusted fixture'}]):
        evidence = cp.assess(h.home)
    cp.accept(h.home, evidence['id'], 'Trusted fixture only')
    for stage in stages:
        if stage == 'assistance':
            h.note(*key, 'Human supplied observation', question=True)
        if stage == 'guide-review':
            h.note(*key, 'Review this guidance', review=True)
        assert h.state(*key)[1]['stage'] == stage
        if stage == 'doc-revision':
            h.decide(*key, 'DOC-01', 'approve')
        backend = load_backend('codex')
        assert h.provider_readiness(*key)['available']
        request = h.preview(*key, backend)
        configuration = request['execution']['configuration']
        assert configuration['repository_access'] == ('read' if kind == 'documentation' else 'none')
        assert configuration['overrides']['permissions']['factory-role']['network']['enabled'] is False
        assert configuration['overrides']['features']['shell_tool'] == (kind == 'documentation')
        if kind == 'operational-guidance':
            assert request['repo'] is None and request['working_directory'] == '/'
            assert request['dependency_reads'] == []
            assert str(repo) not in configuration['overrides']['permissions']['factory-role']['filesystem']
        assert not h.next(*key, backend, lambda _: False)
        assert h.next(*key, backend, approve)
        with pytest.raises(HarnessError):
            backend.run(request)
    h.close(*key, 'Accept trusted fixture results')
    assert h.state(*key)[1]['status'] == 'closed'

@pytest.mark.parametrize('kind,stage', [('documentation','draft'), ('operational-guidance','guide')])
def test_native_other_workflows_cli_and_ui(activated, kind, stage, monkeypatch, capsys):
    from engineering_harness.web import create_app
    from engineering_harness.workflow import require_native_workflow
    h, _, _, _ = activated
    key = ('factory-test', kind, 'interface-check')
    group = 'docs' if kind == 'documentation' else 'ops'
    args = ['--home', str(h.home), '--process-root', str(ROOT), group]
    brief = ROOT / ('examples/documentation.md' if group == 'docs' else 'examples/operations.md')
    assert main(args + ['create', key[0], key[2], '--requirements', str(brief)]) == 0
    assert main(args + ['next', key[0], key[2], '--provider', 'codex', '--preview']) == 0
    capsys.readouterr()
    request = h.preview(*key, load_backend('codex'))
    for field, value in [('stage','implementation'), ('role','implementer'), ('authority','scoped-write'),
                         ('activity',[key[0],'engineering',key[2]]), ('working_directory',str(h.home))]:
        with pytest.raises(HarnessError):
            require_native_workflow({**request, field:value}, h.home)
    app = create_app(h.home, ROOT)
    params = dict(zip(('project','kind','activity'), key))
    html = call_ui(app, 'preview', {'provider':'codex'}, **params).body.decode()
    token = re.search(r'name="ticket" value="([^"]+)"', html)[1]
    call_ui(app, 'approve', {'ticket':token, 'approval':'APPROVE'}, **params)
    app.state.worker['future'].result(timeout=15)
    assert app.state.worker['error'] is None
    assert h.state(*key)[1]['runs'][-1]['stage'] == stage
    with pytest.raises(HarnessError):
        call_ui(app, 'approve', {'ticket':token, 'approval':'APPROVE'}, **params)
    monkeypatch.setattr(sys.stdin, 'isatty', lambda: True)
    monkeypatch.setattr('builtins.input', lambda _: 'APPROVE')
    if group == 'ops':
        h.note(*key, 'A human observation', question=True)
    assert main(args + ['next', key[0], key[2], '--provider', 'codex']) == 0
    assert len(h.state(*key)[1]['runs']) == 2

def test_context_only_native_configuration_rejects_resource_grants(activated):
    from engineering_harness.configuration import native_configuration
    h, repo, _, _ = activated
    key = ('factory-test', 'operational-guidance', 'resource-check')
    h.create(*key, ROOT / 'examples/operations.md')
    request = h.preview(*key, load_backend('codex'))
    execution = request['execution']
    configuration = execution['configuration']
    scratch = configuration['overrides']['shell_environment_policy']['set']['HOME']
    auth = configuration['provider_environment']['CODEX_HOME']
    for changed, dependencies in [({**request, 'repo': str(repo)}, []), (request, ['/usr/bin/python3'])]:
        with pytest.raises(HarnessError, match='Context-only'):
            native_configuration(changed, execution['executable'], scratch, auth, dependencies)

@pytest.mark.parametrize('kind', ['documentation', 'operational-guidance'])
def test_native_other_workflows_reject_source_changes(activated, kind):
    from unittest.mock import patch
    h, repo, _, fake = activated
    key = ('factory-test', kind, 'bad-specialist')
    h.create(*key, ROOT / ('examples/documentation.md' if kind == 'documentation' else 'examples/operations.md'))
    output = "Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))"
    mutation = "Path('demo.py').write_text('Unauthorised fixture write')" if kind == 'documentation' else "result['changes'] = {'demo.py':'unauthorised patch'}"
    fake.write_text(fake.read_text().replace(output, mutation + '\n' + output))
    with patch.object(cp, 'run_checks', return_value=[{'name':'fake','result':'passed','detail':'Trusted fixture'}]):
        evidence = cp.assess(h.home)
    cp.accept(h.home, evidence['id'], 'Trusted fixture only')
    with pytest.raises(HarnessError, match='Read-only|structured response'):
        h.next(*key, load_backend('codex'), approve)
    state = h.state(*key)[1]
    assert state['status'] == 'blocked'
    if kind == 'operational-guidance':
        assert not state['reconciliation_required']
        h.replan(*key, 'Retry after inspecting the failed synthetic response')
        assert h.preview(*key, load_backend('codex'))['stage'] == 'guide'
