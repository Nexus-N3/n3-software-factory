"""Manager guidance and readable decisions through existing rendered endpoints."""
import html
import re
import os
import shutil
import subprocess

import pytest
from conftest import ROOT, approve, call_ui
from engineering_harness.backends import ScriptedBackend
from engineering_harness.request_templates import REQUEST_TEMPLATES
from engineering_harness.web import create_app


def test_activity_get_during_startup_never_recovers(setup, monkeypatch):
    import json
    import os
    from engineering_harness.storage import write_json, read_json
    from engineering_harness.execution import process_identity
    from engineering_harness.workflow import Harness
    h, _, key = setup
    app = create_app(h.home, ROOT)
    endpoint = next(r.endpoint for r in app.routes if r.name == 'activity_view')
    view_h = next(c.cell_contents for c in endpoint.__closure__ if isinstance(c.cell_contents, Harness))
    root, initial = h.state(*key)
    assert h.current_activity(*key)['environment']['status']=='not-configured'
    run = root / 'evidence/runs/startup'
    original = view_h.progress
    def interleave(*args):
        current = read_json(root/'state.json')
        current.update(status='running', active_run='startup', native_run=True)
        write_json(root/'state.json', current)
        write_json(run/'request.json', {'stage':'clarification','role':'operational-assistant',
            'backend':'codex-restricted','model':'fixture','reasoning':'medium'})
        return original(*args)
    monkeypatch.setattr(view_h, 'progress', interleave)
    monkeypatch.setattr(view_h, 'review_bypass_preview', lambda *args: pytest.fail('GET called command preview'))
    with h.guard():
        call_ui(app, 'activity_view', **dict(zip(('project','kind','activity'), key)))
        assert h.progress(*key)['status'] == 'starting'
    recorded = (root/'state.json').read_bytes()
    assert h.state(*key)[1]['status'] == 'running'
    assert not (run/'execution.json').exists()
    assert not h.state(*key)[1].get('reconciliation_required')
    assert h.progress(*key)['status'] == 'interrupted'
    write_json(run/'transport/process.json', process_identity(os.getpid()))
    assert h.progress(*key)['status'] == 'running'
    assert (root/'state.json').read_bytes() == recorded
    with h.guard(), pytest.raises(Exception, match='supervisor remains active'):
        h.recover_interrupted(*key)
    assert (root/'state.json').read_bytes() == recorded


@pytest.mark.parametrize('combine',[False,True])
def test_human_action_journey_shared_project_forms_and_explicit_resolution(setup, tmp_path, monkeypatch, combine):
    import json
    from fastapi.testclient import TestClient
    from engineering_harness import compatibility as cp
    from engineering_harness.storage import HarnessError
    from engineering_harness.backends import CodexBackend
    h, repo, key = setup
    for _ in range(2):
        h.next(*key, ScriptedBackend(), approve)
    req = h.preview(*key,ScriptedBackend())
    result = {'outcome':'needs-clarification','summary':'Install fixture dependencies',
        'artifacts':{name:'# Human provisioning\nRun the supplied installation outside the Factory.' for name in req['outputs']},
        'manager_requests':[{'kind':'human-action','subject':'dependencies','instructions':'Install fixture dependencies; retain demo.py and refresh approved resources.'}]}
    h.next(*key,ScriptedBackend(result),approve)
    root,before = h.state(*key)
    preserved = {v['path']:(root/v['path']).read_bytes() for v in before['artifacts'].values()}
    with pytest.raises(HarnessError,match='human-action'):
        h.respond_to_clarification(*key,'Done',before['approval_version'])
    with pytest.raises(HarnessError,match='outstanding'):
        h.resolution_preview(*key)
    tools = tmp_path/'runtime';tools.mkdir();runtime=tools/'runtime';runtime.write_text('#!/bin/sh\necho fixture\n');runtime.chmod(0o700)
    monkeypatch.setattr(cp.config,'executable_identity',lambda:{'path':'/native/codex','version':'fixture'})
    monkeypatch.setattr(cp,'_run',lambda argv,*args:subprocess.CompletedProcess(argv,0,'fixture runtime 1\n',''))
    monkeypatch.setattr(cp,'run_checks',lambda *args:[{'name':'synthetic-boundary','result':'passed','detail':'Fixture only'}])
    monkeypatch.setattr(cp,'target_write_checks',lambda identity,work,target:[{'name':'target-write-profile','result':'passed','detail':'Fixture replica only','target_layout':cp.target_write_layout(target)}])
    global_assessment=cp.assess(h.home);cp.accept(h.home,global_assessment['id'],'Fixture-only compatibility')
    app=create_app(h.home,ROOT);url='/projects/'+'/'.join(key);origin='http://127.0.0.1:8765'
    with TestClient(app,base_url=origin) as client:
        client.get('/')
        def post(endpoint,**data):
            return client.post(endpoint,data={'csrf':client.cookies['n3_session'],**data},headers={'Origin':origin},follow_redirects=False)
        page=client.get(url).text
        assert 'Human action required' in page and 'name="text" required maxlength="16000" rows="8"' not in page
        assert 'Outstanding questions' not in page and '<details open>' not in page
        assert 'Project settings' in client.get('/projects/demo').text
        assert client.get('/settings?project=demo',follow_redirects=False).headers['location']=='/projects/demo/settings'
        assert 'Project development environment' not in client.get('/settings').text
        fragment=client.get('/projects/demo/settings',params={'activity':key[2],'kind':key[1],'overlay':'true'}).text
        assert 'data-configuration-content' in fragment and 'name="activity"' in fragment and 'Codex account status' not in fragment
        response=post('/settings/environment/save',project='demo',activity=key[2],kind=key[1],revision='0',approval='APPROVE',
                      path=str(tools),dependency_reads=str(tools),variables='{}',tools='runtime',provisioning_files='demo.py',provisioning='Fixture installation',reason='Approve narrow fixture runtime')
        assert response.status_code==303 and 'configuration=open' in response.headers['location']
        assert post('/settings/environment/diagnose',project='demo',activity=key[2],kind=key[1],confirmation='yes').status_code==303
        (repo/'demo.py').write_text('human_fixture = True\n')
        def accept_write_access():
            assert post('/settings/codex/verify',project='demo',activity=key[2],kind=key[1]).status_code==303
            assessment=cp.status(h.home,str(repo))['assessment']
            assert post('/settings/codex/accept',project='demo',activity=key[2],kind=key[1],assessment=assessment['id'],acceptance='ACCEPT',reason='Fixture replica accepted').status_code==303
        if combine:
            accept_write_access()
        proposal=h.provisioning_preview(*key,resolve=combine)
        assert proposal['resolution_ready']==combine
        page=post(url+'/preview',action='confirm-provisioning',resolve='yes' if combine else '').text
        token=re.search(r'name="ticket" value="([^"]+)"',page)[1]
        assert post(url+'/approve',ticket=token,approval='APPROVE',reason='Inspected fixture human provisioning').status_code==303
        if not combine:
            assert h.state(*key)[1]['status']=='blocked' and h.clarification(h.state(*key)[1])
            assert h.current_activity(*key)['human_action']['provisioned']
            assert 'do not approve provisioning again' in client.get(url).text.lower()
            accept_write_access()
            page=post(url+'/preview',action='resolve-clarification').text
            token=re.search(r'name="ticket" value="([^"]+)"',page)[1]
            assert post(url+'/approve',ticket=token,approval='APPROVE',reason='The requested action is satisfied').status_code==303
        after=h.state(*key)[1]
        assert after['status']=='awaiting' and after['stage']=='implementation'
        assert after['plan_binding']==before['plan_binding'] and after['runs']==before['runs']
        assert all((root/name).read_bytes()==body for name,body in preserved.items())
        assert h.current_activity(*key)['request'] is None
        assert 'Clarification resolved' in client.get(url).text
        assert post(url+'/approve',ticket=token,approval='APPROVE',reason='Duplicate').status_code==409
        # A refreshed environment invalidates previous diagnostics without reopening the request.
        config=h.project_environment('demo')['configuration']
        h.save_project_environment('demo',config,[str(tools)],config['revision'],'Refresh in-place fixture resources')
        assert cp.environment_status(h,'demo')['status']=='verification-required'
        with pytest.raises(HarnessError,match='diagnostics'):
            h.require_environment('demo')
        assert h.current_activity(*key)['request'] is None
        # Read-only assistance remains possible; the actual prompt receives current evidence.
        question=h.preview(*key,ScriptedBackend(),question={'text':'Can implementation continue?','anchor':''})
        prompt=json.loads(CodexBackend.candidate_prompt(question).split('\n\n',1)[1])
        assert prompt['factory_context']['stage']=='implementation'
        assert prompt['factory_context']['environment']['status']=='verification-required'
        assert 'environment' in prompt['factory_context']['actions'] and prompt['factory_help']


def test_assistant_references_proposals_and_followup_are_reviewable(setup,tmp_path):
    from engineering_harness.configuration import ENVIRONMENT_DEFAULT
    from engineering_harness.storage import HarnessError
    h,_,key=setup
    h.next(*key,ScriptedBackend(),approve)
    origin=h.state(*key)[1]
    question={'text':'How do I configure the runtime?','anchor':''}
    resource=tmp_path/'approved-runtime';resource.mkdir()
    proposal={'reason':'Use the supplied narrow fixture resource','path':[], 'dependency_reads':[str(resource)],'variables':[],
              'tools':[],'provisioning_files':[],'provisioning':'Human preparation remains required'}
    script={'outcome':'completed','summary':'Review the project environment','artifacts':{'explanation.md':'# Explanation\nReview Project environment; no access has been granted.'},
            'action_references':['environment','invented-operation'],'environment_proposals':[proposal]}
    h.next(*key,ScriptedBackend(script),approve,question=question)
    state=h.state(*key)[1];exchange=state['clarifications'][-1]
    assert exchange['action_references']==['environment']
    assert h.profile('demo').get('development_environment') is None
    preview=h.environment_proposal(*key,exchange['run'])
    h.accept_environment_proposal(*key,exchange['run'],preview['digest'],'Manager reviewed exact resource proposal')
    assert h.project_environment('demo')['dependency_reads']==[str(resource)]
    with pytest.raises(HarnessError,match='changed'):
        h.accept_environment_proposal(*key,exchange['run'],preview['digest'],'Duplicate')
    invalid={**script,'environment_proposals':[{**proposal,'dependency_reads':['/home']} ]}
    h.next(*key,ScriptedBackend(invalid),approve,question={'text':'What about broad access?','anchor':''})
    latest=h.state(*key)[1]['clarifications'][-1]
    assert 'proposal_error' in latest and 'environment_proposal' not in latest
    assert h.state(*key)[1]['stage']==origin['stage'] and h.state(*key)[1]['artifacts']==origin['artifacts']
    assert not h.state(*key)[1].get('direction')
    app=create_app(h.home,ROOT)
    body=call_ui(app,'activity_view',**dict(zip(('project','kind','activity'),key))).body.decode()
    assert body.count('Review Project environment; no access has been granted.')==1
    assert 'Ask a follow-up' in body and 'Return to current activity' in body and 'Latest explanation</h2>' not in body
    followup=h.preview(*key,ScriptedBackend(),question={'text':'Explain the earlier proposal','followup':exchange['run']})
    assert followup['question']['earlier_exchanges'][0]['run']==exchange['run']
    with pytest.raises(HarnessError,match='Unknown follow-up'):
        h.preview(*key,ScriptedBackend(),question={'text':'Invalid origin','followup':'invented'})


def test_editable_request_guidance_and_unstructured_replacement(setup):
    h, _, key = setup
    app = create_app(h.home, ROOT)
    page = call_ui(app, 'project_view', project=key[0]).body.decode()
    assert 'data-request-kind' in page and 'data-request-editor' in page
    for name, template in REQUEST_TEMPLATES.items():
        assert 'data-request-template="' + name + '"' in page
        assert html.escape(template, quote=False) in page
    params = dict(zip(('project', 'kind', 'activity'), key))
    activity = call_ui(app, 'activity_view', **params).body.decode()
    for name in ('direction', 'correction', 'revision'):
        assert html.escape(REQUEST_TEMPLATES[name], quote=False) in activity
    # No headings or mandatory structure: the existing creation endpoint accepts full replacement.
    route = next(r.name for r in app.routes if r.path == '/projects/{project}/create')
    call_ui(app, route, {'kind': 'engineering', 'activity': 'freeform', 'display_name': 'Freeform',
                        'requirements': 'Implement exactly this ordinary sentence.'}, project=key[0])
    root, state = h.state(key[0], 'engineering', 'freeform')
    assert 'Implement exactly this ordinary sentence.' in (root / 'requirements.md').read_text()
    assert 'Describe what' not in (root / 'requirements.md').read_text()


def test_approval_summary_exposes_material_inputs_without_changing_binding(setup):
    h, _, key = setup
    backend = ScriptedBackend()
    h.next(*key, backend, approve)
    h.next(*key, backend, approve)
    before = h.preview(*key, backend)
    params = dict(zip(('project', 'kind', 'activity'), key))
    page = call_ui(create_app(h.home, ROOT), 'preview', {'provider': 'simulated'}, **params).body.decode()
    ordinary = page.split('<summary>Exact approval inputs')[0]
    for text in ('Engineering objective', 'Project preparation', before['snapshot']['branch'],
                 'Engineering readiness', 'implementation-plan.md', 'Independently reviewed',
                 'Specialist execution', before['model'], before['reasoning'], 'Expected outputs',
                 'Reviewed engineering scope', 'not OS per-file isolation', 'Local validation'):
        assert text in ordinary
    assert h.preview(*key, backend)['digest'] == before['digest']
    assert 'pattern="APPROVE"' in page


def test_template_switch_preserves_manager_edits():
    runtime = os.environ.get('NODE_BINARY') or shutil.which('node')
    if not runtime:
        pytest.skip('Node unavailable')
    script = r'''
const fs=require('fs'), vm=require('vm'), assert=require('node:assert/strict');
const handlers={};
const kind={value:'engineering',addEventListener:(name,fn)=>handlers.change=fn};
const templates=['engineering','documentation'].map(name=>({dataset:{requestTemplate:name},content:{textContent:name+' guidance'}}));
const editor={defaultValue:'engineering guidance',value:'engineering guidance',addEventListener:(name,fn)=>handlers.input=fn,
 closest:()=>({querySelector:()=>kind,querySelectorAll:()=>templates})};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{document:{querySelector:()=>null,
 querySelectorAll:selector=>selector==='[data-request-editor]'?[editor]:[]}});
kind.value='documentation';handlers.change();assert.equal(editor.value,'documentation guidance');
editor.value='My requirements <unchanged>';handlers.input();kind.value='engineering';handlers.change();
assert.equal(editor.value,'My requirements <unchanged>');
// Back/validation-restored values also survive without a new input event.
editor.value='Restored request';handlers.change();assert.equal(editor.value,'Restored request');
editor.value='';handlers.input();handlers.change();assert.equal(editor.value,'engineering guidance');
'''
    result = subprocess.run([runtime, '-e', script, str(ROOT/'src/engineering_harness/ui/static/factory.js')],
                            capture_output=True, text=True, timeout=10)
    assert result.returncode == 0, result.stdout + result.stderr


def test_readiness_distinguishes_project_prerequisites_from_provider(setup, monkeypatch):
    from engineering_harness import compatibility
    from engineering_harness.storage import HarnessError
    h, _, key = setup
    h.next(*key, ScriptedBackend(), approve)
    h.next(*key, ScriptedBackend(), approve)
    monkeypatch.setattr(compatibility, 'status', lambda *args: {
        'status': 'approved', 'identity': {'version': 'fixture'}, 'reason': 'Accepted'})
    root, state = h.state(*key)
    branch = state['expected_snapshot']['branch']
    state['expected_snapshot']['branch'] = None
    h.save(root, state)
    readiness = h.provider_readiness(*key)
    assert readiness['readiness_category'] == 'git' and not readiness['available']
    assert readiness['next_action'] == 'Select Review Git preparation.'
    state['expected_snapshot']['branch'] = branch
    h.save(root, state)
    def blocked(*_):
        raise HarnessError('Project profile acceptance required')
    monkeypatch.setattr(compatibility, 'require_target_write_accepted', blocked)
    assert h.provider_readiness(*key)['readiness_category'] == 'write'
    monkeypatch.setattr(compatibility, 'require_target_write_accepted', lambda *_: {})
    readiness = h.provider_readiness(*key)
    assert readiness['available'] and readiness['readiness_category'] == 'approval'
    monkeypatch.setattr(compatibility, 'status', lambda *args: {
        'status': 'verification-required', 'identity': {'version': 'fixture'}, 'reason': 'Verify'})
    assert h.provider_readiness(*key)['readiness_category'] == 'compatibility'
    monkeypatch.setattr(compatibility, 'status', lambda *args: {
        'status': 'unavailable', 'identity': None, 'reason': 'Executable absent'})
    assert h.provider_readiness(*key)['readiness_category'] == 'provider'


def test_compatibility_acceptance_controls_are_scoped(setup, monkeypatch):
    from engineering_harness import compatibility
    h, _, key = setup
    assessment = {'id': 'assessment-fixture', 'assessed_at': '2026-12-18T12:00:00+00:00',
                  'result': 'passed', 'checks': [], 'limitations': []}
    monkeypatch.setattr(compatibility, 'status', lambda *args: {
        'status': 'awaiting-acceptance', 'identity': {'version': 'fixture'},
        'assessment': assessment, 'last_accepted': None, 'reason': 'Review successful assessment'})
    app = create_app(h.home, ROOT)
    for project, label in [('', 'Accept installed Codex compatibility'), (key[0], 'Accept project write compatibility')]:
        page = call_ui(app, 'project_settings' if project else 'settings', project=project).body.decode()
        form = re.search(r'<form method="post" action="/settings/codex/accept">(.*?)</form>', page, re.S)[1]
        assert '<fieldset><legend>' + label in form
        assert 'assessment-fixture' in form and 'authorizes no specialist invocation or repository mutation' in form
        assert 'name="assessment" value="assessment-fixture"' in form
        assert 'pattern="ACCEPT"' in form and '<button>' + label + '</button>' in form
