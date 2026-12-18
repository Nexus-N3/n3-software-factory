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
        page = call_ui(app, 'settings', project=project).body.decode()
        form = re.search(r'<form method="post" action="/settings/codex/accept">(.*?)</form>', page, re.S)[1]
        assert '<fieldset><legend>' + label in form
        assert 'assessment-fixture' in form and 'authorizes no specialist invocation or repository mutation' in form
        assert 'name="assessment" value="assessment-fixture"' in form
        assert 'pattern="ACCEPT"' in form and '<button>' + label + '</button>' in form
