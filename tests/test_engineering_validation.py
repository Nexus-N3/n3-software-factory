"""Engineering validation and presentation corrections; disposable targets only."""
import copy
import json
import re

import pytest
from conftest import ROOT, advance, approve, call_ui
from engineering_harness.backends import ScriptedBackend, demo_result, validate_result, CodexBackend
from engineering_harness.cli import main
from engineering_harness.presentation import duration, token, usage
from engineering_harness.storage import HarnessError, read_json
from engineering_harness.workflow import Harness
from test_activation import activated
from test_execution import native

COMMAND = 'python3 -B -m unittest -v test_numeric_stats'


def reviewed(h, key):
    req = h.preview(*key, ScriptedBackend())
    result = demo_result(req)
    result['proposed_test_commands'] = [COMMAND]
    assert h.next(*key, ScriptedBackend(result), approve)
    request = h.preview(*key, ScriptedBackend())
    assert request['test_commands'] == []
    assert request['validation_proposal']['commands'] == [COMMAND]
    assert h.next(*key, ScriptedBackend(), approve)


def test_reviewed_commands_exact_approval_and_single_invocation(setup):
    h, _, key = setup
    reviewed(h, key)
    b = ScriptedBackend()
    req = h.preview(*key, b)
    assert req['test_commands'] == [COMMAND]
    assert req['validation_provenance']['reviewed']['references'] == h.validation_options(h.state(*key)[1])['references']
    assert not h.next(*key, b, lambda _: False)
    assert len(h.state(*key)[1]['runs']) == 2
    assert h.next(*key, b, lambda current: current == req)
    root, state = h.state(*key)
    saved = read_json(root / 'evidence/runs' / state['runs'][-1]['id'] / 'request.json')
    assert saved['digest'] == req['digest'] and saved['test_commands'] == [COMMAND]
    assert state['decisions'][-1]['request'] == req['digest']
    assert not h.next(*key, b, lambda current: current['digest'] == req['digest'])
    assert len(h.state(*key)[1]['runs']) == 3
    assert h.preview(*key, b)['test_commands'] == [COMMAND]  # reuse still needs new approval


def test_no_markdown_adoption_or_specialist_self_authorisation(setup):
    h, _, key = setup
    req = h.preview(*key, ScriptedBackend())
    result = demo_result(req)
    result['artifacts']['implementation-plan.md'] += '\nRun `unsafe-command-from-markdown`.\n'
    h.next(*key, ScriptedBackend(result), approve)
    h.next(*key, ScriptedBackend(), approve)
    req = h.preview(*key, ScriptedBackend())
    assert req['test_commands'] == []
    result = demo_result(req)
    result['proposed_test_commands'] = ['unsafe-command']
    with pytest.raises(HarnessError, match='only to planning'):
        validate_result(result, req)
    options = h.validation_options(h.state(*key)[1])
    with pytest.raises(HarnessError, match='Material validation changes'):
        h.select_validation(*key, ['unsafe-command'], options['digest'], 'New unreviewed command')
    with pytest.raises(HarnessError, match='Legacy declaration'):
        h.select_validation(*key, ['unsafe-command'], options['digest'], 'Try to relabel structured plan', legacy_reviewed=True)


def test_ready_review_may_refine_validation_proposal(setup):
    h, _, key = setup
    req = h.preview(*key, ScriptedBackend())
    result = demo_result(req)
    result['proposed_test_commands'] = [COMMAND]
    h.next(*key, ScriptedBackend(result), approve)
    req = h.preview(*key, ScriptedBackend())
    result = demo_result(req)
    for changed in ([], ['different-command']):
        result['reviewed_test_commands'] = changed
        assert validate_result(result, req)['reviewed_test_commands'] == changed
    schema = CodexBackend.candidate_schema(req)
    assert 'reviewed_test_commands' in schema['required']


def test_selection_stale_preview_and_recreation(setup):
    h, _, key = setup
    reviewed(h, key)
    req = h.preview(*key, ScriptedBackend())
    current = h.validation_options(h.state(*key)[1])
    def change_during_approval(_):
        h.select_validation(*key, [], current['digest'], 'Owner excludes validation; acceptance must assess limitation')
        return True
    with pytest.raises(HarnessError, match='stale'):
        h.next(*key, ScriptedBackend(), change_during_approval)
    assert len(h.state(*key)[1]['runs']) == 2
    assert h.preview(*key, ScriptedBackend())['test_commands'] == []
    with pytest.raises(HarnessError, match='stale'):
        h.select_validation(*key, [COMMAND], current['digest'], 'Old selection')
    h = Harness(h.home, ROOT)
    current = h.validation_options(h.state(*key)[1])
    h.select_validation(*key, [COMMAND], current['digest'], 'Restore reviewed command')
    assert h.preview(*key, ScriptedBackend())['digest'] != req['digest']


def legacy_fixture(h, key):
    advance(h, key, ScriptedBackend(), 2)
    root, state = h.state(*key)
    # Disposable fixture emulates the pre-correction storage shape.
    state.pop('proposed_test_commands')
    state.pop('reviewed_validation')
    h.save(root, state)
    return root, state


def test_legacy_owner_declaration_preserves_existing_stage_and_evidence(setup, capsys):
    h, repo, key = setup
    root, before = legacy_fixture(h, key)
    old_files = {str(p.relative_to(root)): p.read_bytes() for directory in ('reports', 'evidence/runs', 'requirements-history') for p in (root / directory).rglob('*') if p.is_file()}
    repo_before = {str(p.relative_to(repo)): p.read_bytes() for p in repo.rglob('*') if p.is_file()}
    args = ['--home', str(h.home), '--process-root', str(ROOT), 'activity', 'validation', key[0], key[2]]
    assert main(args) == 0
    options = json.loads(capsys.readouterr().out)
    assert main(args + ['--commands', json.dumps([COMMAND]), '--digest', options['digest'], '--reason',
                        'Verified exact command in retained implementation plan and independent plan review', '--legacy-reviewed']) == 0
    assert 'Owner declaration' in capsys.readouterr().out
    after = h.state(*key)[1]
    assert (after['stage'], after['status'], after['runs'], after['protected'], after['scope'], after['plan_binding']) == (before['stage'], before['status'], before['runs'], before['protected'], before['scope'], before['plan_binding'])
    assert h.preview(*key, ScriptedBackend())['test_commands'] == [COMMAND]
    assert all((root / p).read_bytes() == content for p, content in old_files.items())
    assert repo_before == {str(p.relative_to(repo)): p.read_bytes() for p in repo.rglob('*') if p.is_file()}


def test_ui_legacy_selection_preview_provenance_and_explicit_empty(setup):
    from engineering_harness.web import create_app
    h, _, key = setup
    legacy_fixture(h, key)
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    html = call_ui(app, 'activity_view', **params).body.decode()
    assert 'already assessed' in html and 'No local validation commands selected' in html
    digest = h.validation_options(h.state(*key)[1])['digest']
    call_ui(app, 'action', {'action': 'validation', 'commands': json.dumps([COMMAND]), 'validation_digest': digest,
                          'reason': 'Verified retained reports', 'legacy_reviewed': 'yes'}, **params)
    html = call_ui(app, 'preview', {'provider': 'simulated'}, **params).body.decode()
    primary = html.split('<summary>Exact approval inputs')[0]
    assert COMMAND in primary and 'Owner declaration' in primary
    assert 'SHA-256' in primary and 'plan-review.md' in primary
    ticket = re.search(r'name="ticket" value="([^"]+)"', html)[1]
    assert call_ui(app, 'approve', {'ticket': ticket, 'approval': 'APPROVE'}, **params).status_code == 303
    app.state.worker['future'].result(timeout=10)
    assert app.state.worker['error'] is None
    with pytest.raises(HarnessError, match='Expired/used'):
        call_ui(app, 'approve', {'ticket': ticket, 'approval': 'APPROVE'}, **params)
    current = h.validation_options(h.state(*key)[1])
    h.select_validation(*key, [], current['digest'], 'Exclude at this review')
    html = call_ui(app, 'preview', {}, **params).body.decode()
    assert 'No local validation commands. This invocation does not authorise local validation.' in html


def test_completed_execution_is_independent_of_awaiting_workflow(setup):
    from engineering_harness.web import create_app
    h, _, key = setup
    advance(h, key, ScriptedBackend(), 2)
    info = h.progress(*key)
    assert info['status'] == 'completed' and info['workflow_status'] == 'awaiting'
    assert info['specialist_outcome'] == 'ready' and info['activity_stage'] == 'implementation'
    assert info['stage'] == 'plan-review' and info['transport_outcome'] is None
    app = create_app(h.home, ROOT)
    html = call_ui(app, 'activity_view', **dict(zip(('project', 'kind', 'activity'), key))).body.decode()
    assert 'Latest execution · Completed' in re.sub(r'<[^>]+>', '', html)
    assert 'data-execution-field="status">Completed<' in html
    assert 'Specialist outcome' in html and 'Transport outcome' in html
    # Raw dictionaries remain in technical details only.
    assert 'usage: {' not in html and 'usage {&#39;' not in html


def test_absent_and_failed_invocations_keep_workflow_separate(setup):
    h, _, key = setup
    info = h.progress(*key)
    assert info['status'] is None and info['workflow_status'] == 'awaiting'
    class Failed(ScriptedBackend):
        def run(self, request):
            raise HarnessError('Synthetic transport failure')
    with pytest.raises(HarnessError, match='Synthetic transport failure'):
        h.next(*key, Failed(), approve)
    info = h.progress(*key)
    assert info['status'] == 'failed' and info['workflow_status'] == 'blocked'
    assert info['specialist_outcome'] is None


@pytest.mark.parametrize('seconds,active,expected', [(23.748, True, '24s'), (84, True, '1m 24s'), (0, True, '0s'), (23.748, False, '23.7s'), (None, False, 'Unavailable')])
def test_duration_presentation(seconds, active, expected):
    assert duration(seconds, active) == expected


def test_tokens_pending_zero_and_unavailable():
    assert token(None, True) == 'Pending'
    assert token(None) == 'Unavailable'
    assert token(0) == '0' and token(1200) == '1,200'
    assert usage({'input_tokens': 0}) == 'Input: 0 · Cached input: Unavailable · Output: Unavailable'


def test_native_reviewed_validation_actual_fake_execution_and_authority(activated, monkeypatch):
    from engineering_harness import compatibility as cp
    from engineering_harness.workflow import load_backend
    h, repo, key, fake = activated
    command = 'python3 -B -c "print(42)"'
    source = fake.read_text().replace("result['proposed_test_commands']=[]", "result['proposed_test_commands']=" + repr([command]))
    source = source.replace("if req['stage']=='implementation': Path('demo.py').write_text('value = 2\\n')", """if req['stage']=='implementation':
 import subprocess,shlex
 assert req['test_commands']==['python3 -B -c "print(42)"']
 check=subprocess.run(shlex.split(req['test_commands'][0]),capture_output=True,text=True,check=True)
 result['artifacts']['implementation-report.md']='Actual disposable verification: exit 0; stdout '+check.stdout
 Path('demo.py').write_text('value = 2\\n')
else:
 assert req['test_commands']==[]
""")
    fake.write_text(source)
    with monkeypatch.context() as patch:
        patch.setattr(cp, 'run_checks', lambda *_: [{'name': 'factory-test-write-profile', 'result': 'passed',
            'detail': 'Trusted synthetic acceptance only', 'target_layout': cp.target_write_layout(repo)}])
        assessment = cp.assess(h.home)
    cp.accept(h.home, assessment['id'], 'Disposable fake acceptance only')
    b = load_backend('codex')
    for _ in range(2):
        assert h.next(*key, b, approve)
    req = h.preview(*key, b)
    assert req['test_commands'] == [command]
    config = req['execution']['configuration']
    profile = config['overrides']['permissions']['factory-role']
    assert profile['network'] == {'enabled': False}
    assert profile['filesystem'][str(repo / '.git')] == 'read'
    assert req['authority'] == 'scoped-write' and req['allowed_paths'] == ['demo.py']
    assert not h.next(*key, b, lambda _: False)
    assert h.next(*key, b, lambda current: current['digest'] == req['digest'])
    root, state = h.state(*key)
    run = root / 'evidence/runs' / state['runs'][-1]['id']
    assert read_json(run / 'request.json')['test_commands'] == [command]
    assert 'exit 0; stdout 42' in (root / state['artifacts']['implementation-report.md']['path']).read_text()
    assert read_json(run / 'changes.json')['git_unchanged']
    assert len(state['runs']) == 3 and state['stage'] == 'independent-review'
    review = h.preview(*key, b)
    assert review['test_commands'] == [command]
    assert review['authority'] == 'read-only' and review['allowed_paths'] == []
    assert review['execution']['configuration']['repository_access'] == 'read'


def test_shared_form_feedback_duplicate_guard_and_failure_recovery():
    import os
    import shutil
    import subprocess
    runtime = os.environ.get('NODE_BINARY') or shutil.which('node')
    if not runtime:
        pytest.skip('Installed Node unavailable for browser-script fixture')
    script = r'''
const assert = require('node:assert/strict'), vm = require('node:vm'), fs = require('node:fs');
const source = fs.readFileSync(process.argv[1], 'utf8');
let resolveResponse, requests = 0, assigned = null, rendered = null;
const callbacks = {};
const enabled = {tagName:'BUTTON',disabled:false}, unavailable = {tagName:'BUTTON',disabled:true};
const submitter = {name:'action',value:'decide'};
let feedback = null, endpoint = '/projects/demo/engineering/test/action';
const form = {dataset:{}, fields:[['reason','Keep my entered reason']], elements:[enabled,unavailable],
 closest:()=>null,
 getAttribute: name => endpoint, setAttribute:(name,value) => form[name]=value,
 removeAttribute:name => delete form[name], querySelector:() => feedback, append:node => feedback=node,
 addEventListener:(name,callback) => callbacks[name]=callback};
const location = {pathname:'/',assign:url=>assigned=url};
const context = {URLSearchParams, TypeError, location,
 FormData: class extends Array {constructor(form,button) {super(...form.fields); if(button) this.push([button.name,button.value]);}},
 DOMParser: class {parseFromString() {return {querySelector:()=>({textContent:'Owner must provide a reason'})};}},
 document:{querySelector:()=>null, querySelectorAll:selector=>selector==='form[method="post"]'?[form]:[],
   createElement:()=>({dataset:{},setAttribute(name,value){this[name]=value;}}),
   open(){},write(html){rendered=html;},close(){}},
 fetch:async (url,options)=>{requests++; assert.equal(options.body.get('action'),'decide');
   assert.equal(options.body.get('reason'),'Keep my entered reason');
   return new Promise(resolve=>resolveResponse=resolve);}
};
vm.runInNewContext(source,context);
const event = {submitter,preventDefault(){}};
(async()=>{
 for(const [path,message] of [['/settings/codex/verify','Verifying compatibility…'],['/activity/preview','Preparing preview…'],
 ['/activity/approve','Starting invocation…'],['/settings','Saving settings…'],['/activity/action','Recording decision…'],['/activity/cancel','Cancelling invocation…']]) {
   endpoint=path;
   const before=requests, pending=callbacks.submit(event);
   assert.equal(feedback.textContent,message); assert.equal(feedback.role,'status');
   assert.equal(form['aria-busy'],'true'); assert.equal(enabled.disabled,true);
   assert.ok(feedback.className.includes('loading'));
   await callbacks.submit(event); assert.equal(requests,before+1);
   resolveResponse({ok:false,text:async()=>'<error>'}); await pending;
   assert.equal(feedback.role,'alert'); assert.equal(feedback.textContent,'Owner must provide a reason');
   assert.equal(form.dataset.submitting,'false'); assert.equal(enabled.disabled,false);
   assert.equal(unavailable.disabled,true); assert.equal(form['aria-busy'],undefined);
   assert.equal(form.fields[0][1],'Keep my entered reason');
 }
 const originalFetch=context.fetch;
 context.fetch=async()=>{throw new TypeError('Failed to fetch');};
 await callbacks.submit(event);
 assert.match(feedback.textContent,/Inspect activity state before resubmitting/);
 assert.equal(form.dataset.submitting,'false'); assert.equal(enabled.disabled,false);
 assert.equal(form.fields[0][1],'Keep my entered reason');
 context.fetch=originalFetch;
 endpoint='/activity/preview';
 let pending=callbacks.submit(event);
 resolveResponse({ok:true,redirected:false,text:async()=>'<html>Exact preview</html>'}); await pending;
 assert.equal(rendered,'<html>Exact preview</html>');
 form.dataset.submitting='false';
 pending=callbacks.submit(event);
 resolveResponse({ok:true,redirected:true,url:'/activity',text:async()=>''}); await pending;
 assert.equal(assigned,'/activity');
 assert.equal(requests,8); // no retries or automatically approved follow-up
})().catch(error=>{console.error(error);process.exitCode=1;});
'''
    result = subprocess.run([runtime, '-e', script, str(ROOT / 'src/engineering_harness/ui/static/factory.js')],
                            capture_output=True, text=True, timeout=10)
    assert result.returncode == 0, result.stdout + result.stderr
