"""Focused controller regressions for the UI verification findings."""
import copy

import pytest
from conftest import ROOT, advance, approve
from engineering_harness.storage import HarnessError, digest, read_json, write_json
from engineering_harness.workflow import Harness, finding_status


def test_duplicate_decision_and_auditable_change(setup, backend):
    h, _, key = setup
    advance(h, key, backend, 4)
    h.decide(*key, 'DEMO-01', 'approve', 'Correct the demonstrated defect')
    root, before = h.state(*key)
    recorded = (root / 'state.json').read_bytes()
    with pytest.raises(HarnessError, match='already recorded'):
        h.decide(*key, 'DEMO-01', 'approve', 'Repeated submission')
    assert (root / 'state.json').read_bytes() == recorded
    with pytest.raises(HarnessError, match='requires a reason'):
        h.decide(*key, 'DEMO-01', 'defer')
    h.decide(*key, 'DEMO-01', 'defer', 'Reconsider during the next review')
    _, after = Harness(h.home, h.process_root).state(*key)
    changes = [d for d in after['decisions'] if d.get('id') == 'DEMO-01']
    assert [d['decision'] for d in changes] == ['approve', 'defer']
    assert changes[-1]['previous'] == 'approve'
    assert finding_status(after['findings'][0]) == 'deferred'
    # Deferral must never bypass a mandatory regression.
    with pytest.raises(HarnessError, match='mandatory'):
        h.proceed(*key, 'Attempt to bypass the mandatory correction')


def test_evidence_and_reports_survive_acceptance(setup, backend):
    h, _, key = setup
    advance(h, key, backend, 4)
    root, s = h.state(*key)
    originals = copy.deepcopy(s['findings'])
    review = (root / s['artifacts']['review.md']['path']).read_text()
    assert all(f['evidence'] in review and f['impact'] in review for f in originals)
    h.decide(*key, 'DEMO-01', 'approve', 'Fix punctuation')
    h.decide(*key, 'DEMO-02', 'defer', 'Keep refactoring outside scope')
    advance(h, key, backend, 2)
    root, s = h.state(*key)
    acceptance = (root / s['artifacts']['acceptance-review.md']['path']).read_text()
    assert 'Status: resolved' in acceptance and 'Status: deferred' in acceptance
    assert 'Keep refactoring outside scope' in acceptance
    h.close(*key, 'Accept only the simulated fixture outcome')
    root, s = h.state(*key)
    closure = (root / s['artifacts']['closure-report.md']['path']).read_text()
    assert 'Accept only the simulated fixture outcome' in closure
    for original, current in zip(originals, s['findings']):
        for field in ('evidence', 'impact', 'recommendation', 'paths', 'run'):
            assert current[field] == original[field]
        assert original['evidence'] in closure and original['impact'] in closure
    assert 'Status: resolved' in closure and 'Status: deferred' in closure
    assert (root / s['artifacts']['review.md']['path']).read_text() == review


def test_preview_invalidated_even_when_decision_returns_to_previous_value(setup, backend):
    h, _, key = setup
    advance(h, key, backend, 4)
    h.decide(*key, 'DEMO-01', 'approve')
    preview = h.preview(*key, backend)
    h.decide(*key, 'DEMO-01', 'defer', 'Reconsider')
    h.decide(*key, 'DEMO-01', 'approve', 'Confirmed correction')
    assert h.preview(*key, backend)['digest'] != preview['digest']
    assert not h.next(*key, backend, lambda req: req['digest'] == preview['digest'])
    previous = h.preview(*key, backend)['digest']
    h.pause(*key, 'Owner pauses to review')
    h.resume(*key, 'Ready to continue')
    assert h.preview(*key, backend)['digest'] != previous


def test_revisions_and_legacy_activity_compatibility(setup, backend, tmp_path):
    h, _, key = setup
    root, s = h.state(*key)
    s.pop('display_name')
    s.pop('approval_version')
    h.save(root, s)
    assert h.preview(*key, backend)['stage'] == 'planning'
    original = (root / 'requirements-history/r001.md').read_text()
    revised = tmp_path / 'revised.md'
    revised.write_text('# Revised fictional requirements')
    h.replan(*key, 'Owner revised the objective', revised)
    h.next(*key, backend, approve)
    root, s = Harness(h.home, h.process_root).state(*key)
    assert s['revision'] == 2
    assert (root / 'requirements-history/r001.md').read_text() == original
    assert any(e.get('reason') == 'Owner revised the objective' for e in s['events'])
    advance(h, key, backend, 1)
    root, s = h.state(*key)
    s.pop('approval_version')
    write_json(root / 'state.json', s)
    # Previously reviewed plans retain the original binding format.
    assert h.preview(*key, backend)['stage'] == 'implementation'


def test_invalid_actions_and_new_input_after_final_review(setup, backend):
    h, _, key = setup
    with pytest.raises(HarnessError):
        h.close(*key, 'Too early')
    with pytest.raises(HarnessError):
        h.resume(*key, 'Not paused')
    advance(h, key, backend, 4)
    h.decide(*key, 'DEMO-01', 'approve')
    h.decide(*key, 'DEMO-02', 'defer')
    advance(h, key, backend, 2)
    h.feedback(*key, 'Final review now needs clarification')
    assert h.state(*key)[1]['stage'] == 'acceptance'
    assert h.state(*key)[1]['status'] == 'awaiting'
    with pytest.raises(HarnessError, match='Not ready'):
        h.close(*key, 'New inputs are not yet reviewed')
    h.pause(*key)
    with pytest.raises(HarnessError, match='active review'):
        h.decide(*key, 'DEMO-02', 'reject', 'Attempt from paused state')
    with pytest.raises(HarnessError):
        h.replan(*key, 'Attempt from paused state')


@pytest.mark.parametrize('kind,review_stage', [('engineering', 'acceptance'), ('documentation', 'doc-review')])
def test_paused_feedback_preserves_required_acceptance(setup, backend, kind, review_stage):
    h, _, key = setup
    if kind == 'engineering':
        advance(h, key, backend, 4)
        h.decide(*key, 'DEMO-01', 'approve')
        h.decide(*key, 'DEMO-02', 'defer')
        advance(h, key, backend, 2)
    else:
        key = ('demo', kind, 'paused-feedback')
        h.create(*key, ROOT / 'examples/documentation.md')
        advance(h, key, backend, 2)
    root, before = h.state(*key)
    original_reports = {r['path']: (root / r['path']).read_bytes() for r in before['artifacts'].values()}
    h.pause(*key, 'Inspect accepted documents')
    h.feedback(*key, 'The documented behaviour needs another acceptance check')
    entry = h.state(*key)[1]['feedback'][-1]
    # Acknowledging the feedback cannot cancel a review already required by it.
    h.feedback_disposition(*key, entry['id'], 'resolved', 'Owner acknowledgement')
    h = Harness(h.home, h.process_root)
    _, s = h.state(*key)
    assert s['status'] == 'paused' and s['paused_from'] == 'awaiting'
    assert s['stage'] == review_stage
    assert s['approval_version'] > before['approval_version']
    h.resume(*key, 'Continue with a fresh review')
    assert h.state(*key)[1]['status'] == 'awaiting'
    with pytest.raises(HarnessError, match='Not ready'):
        h.close(*key, 'Attempt closure using old evidence')
    advance(h, key, backend, 1)
    h.close(*key, 'Accept the newly reviewed result')
    assert all((root / path).read_bytes() == text for path, text in original_reports.items())


@pytest.mark.parametrize('paused', [False, True])
def test_feedback_acknowledgement_and_reopening(setup, backend, paused):
    h, _, _ = setup
    key = ('demo', 'documentation', 'feedback-status')
    h.create(*key, ROOT / 'examples/documentation.md')
    advance(h, key, backend, 1)
    h.feedback(*key, 'Clarify the fictional example')
    advance(h, key, backend, 1)
    _, before = h.state(*key)
    entry = before['feedback'][-1]
    if paused:
        h.pause(*key, 'Read the final response')
    h.feedback_disposition(*key, entry['id'], 'resolved', 'Acknowledged the reviewed response')
    _, s = h.state(*key)
    assert len(s['runs']) == len(before['runs'])
    assert (s['paused_from'] if paused else s['status']) == 'ready-to-close'
    assert s['approval_version'] > before['approval_version']
    h.feedback_disposition(*key, entry['id'], 'open', 'The original concern remains material')
    if paused:
        assert h.state(*key)[1]['status'] == 'paused'
        h.resume(*key, 'Review the reopened concern')
    assert h.state(*key)[1]['stage'] == 'doc-review'
    preview = h.preview(*key, backend)
    h.feedback_disposition(*key, entry['id'], 'deferred', 'Owner records a response pending review')
    assert not h.next(*key, backend, lambda req: req['digest'] == preview['digest'])
    with pytest.raises(HarnessError, match='Not ready'):
        h.close(*key, 'Administrative decisions cannot restore acceptance')
    advance(h, key, backend, 1)
    h.close(*key, 'Fresh review completed')
    decisions = [d for d in h.state(*key)[1]['decisions'] if d['action'] == 'feedback-disposition']
    assert [d['decision'] for d in decisions] == ['resolved', 'open', 'deferred']


def test_feedback_acknowledgement_cannot_bypass_mandatory_finding(setup, backend):
    h, _, key = setup
    advance(h, key, backend, 4)
    h.feedback(*key, 'Owner note about the review')
    entry = h.state(*key)[1]['feedback'][-1]
    h.feedback_disposition(*key, entry['id'], 'resolved', 'Acknowledged, mandatory finding remains')
    with pytest.raises(HarnessError, match='Not ready'):
        h.close(*key, 'Try to accept the unresolved regression')
    with pytest.raises(HarnessError, match='mandatory'):
        h.proceed(*key, 'Try to bypass corrections')


def test_transfer_preview_stays_stale_after_identical_regeneration(setup, backend, capsys):
    h, repo, _ = setup
    key = ('demo', 'documentation', 'transfer-version')
    h.create(*key, ROOT / 'examples/documentation.md')
    advance(h, key, backend, 2)
    h.close(*key, 'First acceptance')
    mapping = {'guide.md': 'docs/accepted-guide.md'}
    previews = []
    assert not h.transfer('demo', key[2], mapping, lambda req: previews.append(req) or False)
    old = previews[-1]
    assert old['activity'] == list(key)
    assert old['repo'] == str(repo)
    assert old['artifacts']['guide.md']['path']
    assert old['acceptance']['path']
    from engineering_harness.cli import preview
    preview(old)
    shown = capsys.readouterr().out
    assert 'demo / documentation / transfer-version' in shown
    assert old['artifacts']['guide.md']['path'] in shown and digest(old) in shown
    def change_during_confirmation(req):
        h.replan(*key, 'Reconsider accepted documentation')
        return True
    with pytest.raises(HarnessError, match='became stale'):
        h.transfer('demo', key[2], mapping, change_during_confirmation)
    advance(h, key, backend, 2)
    h.close(*key, 'Renewed acceptance')
    assert not h.transfer('demo', key[2], mapping, lambda req: previews.append(req) or False)
    fresh = previews[-1]
    assert fresh['changes'] == old['changes'] and fresh['snapshot'] == old['snapshot']
    assert fresh['approval_version'] > old['approval_version']
    assert fresh['artifacts'] != old['artifacts'] and fresh['acceptance'] != old['acceptance']
    assert not h.transfer('demo', key[2], mapping, lambda req: digest(req) == digest(old))
    assert not (repo / 'docs/accepted-guide.md').exists()
    assert h.transfer('demo', key[2], mapping, lambda req: digest(req) == digest(fresh))
    root, s = h.state(*key)
    evidence = next((root / 'evidence/transfers').iterdir())
    assert read_json(evidence / 'request.json') == fresh
    assert s['decisions'][-1]['request'] == digest(fresh)


def test_b3_settings_and_bound_worker(setup):
    import re
    from conftest import call_ui
    create_app = pytest.importorskip('engineering_harness.web').create_app
    h, _, key = setup
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    settings = call_ui(app, 'settings').body.decode()
    assert 'Inherit factory model' in settings and 'Save settings explicitly' in settings
    assert '<option value="ultra"' not in settings
    form = {'revision': '1', 'factory_model': 'gpt-6.1-sol', 'factory_reasoning': 'low', 'planner_reasoning': 'high'}
    assert call_ui(app, 'save_settings', form).status_code == 303
    assert h.execution_settings()['effective']['planner']['reasoning'] == 'high'
    with pytest.raises(HarnessError, match='revision changed'):
        call_ui(app, 'save_settings', form)
    with pytest.raises(HarnessError, match='Unsupported'):
        call_ui(app, 'save_settings', dict(form, revision='2', factory_reasoning='ultra'))
    screen = call_ui(app, 'activity_view', **params).body.decode()
    assert 'gpt-6.1-sol / high' in screen and 'Reasoning default: Specialist default.' in screen
    response = call_ui(app, 'preview', {'provider': 'simulated', 'reasoning': 'max'}, **params)
    html = response.body.decode()
    assert 'max' in html and 'invocation' in html and 'Engineering objective' in html
    token = re.search('name="ticket" value="([^"]+)"', html)[1]
    # Forged approval fields cannot change the approved provider/configuration.
    call_ui(app, 'approve', {'ticket': token, 'approval': 'APPROVE', 'provider': 'codex', 'reasoning': 'low'}, **params)
    app.state.worker['future'].result(timeout=5)
    assert app.state.worker['error'] is None
    run = h.invocation_history(*key)[-1]
    assert run['provider'] == 'simulated' and run['requested_reasoning'] == 'max'
    assert run['approved_request']['selection']['provenance']['reasoning'] == 'invocation'
    assert h.execution_settings()['settings']['factory']['reasoning'] == 'low'
    assert run['usage'] is None
    assert run['started'] and run['finished']
    with pytest.raises(HarnessError, match='Expired/used'):
        call_ui(app, 'approve', {'ticket': token, 'approval': 'APPROVE'}, **params)
    assert 'request.json' in call_ui(app, 'activity_view', **params).body.decode()


def test_b3_preview_stale_settings_and_guarded_save(setup):
    import re
    from conftest import call_ui
    create_app = pytest.importorskip('engineering_harness.web').create_app
    h, _, key = setup
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    html = call_ui(app, 'preview', {}, **params).body.decode()
    token = re.search('name="ticket" value="([^"]+)"', html)[1]
    form = {'revision': '1', 'factory_model': 'gpt-6.1-sol', 'factory_reasoning': 'high'}
    with h.guard():
        with pytest.raises(HarnessError, match='processing another action'):
            call_ui(app, 'save_settings', form)
    call_ui(app, 'save_settings', form)
    call_ui(app, 'approve', {'ticket': token, 'approval': 'APPROVE'}, **params)
    app.state.worker['future'].result(timeout=5)
    assert 'stale' in app.state.worker['error']
    assert h.state(*key)[1]['runs'] == []
    with pytest.raises(HarnessError):
        call_ui(app, 'preview', {'provider': 'codex'}, **params)
    assert h.state(*key)[1]['runs'] == []
    assert h.provider_readiness(key[0])['available'] is False


def test_b3_ui_progress_and_cancel_without_controller_guard(setup, monkeypatch):
    import json
    from conftest import call_ui
    create_app = pytest.importorskip('engineering_harness.web').create_app
    from engineering_harness.backends import ScriptedBackend
    h, _, key = setup
    root, state = h.state(*key)
    request = h.preview(*key, ScriptedBackend(overrides={'reasoning': 'high'}))
    run = root / 'evidence/runs/active'
    write_json(run / 'request.json', request)
    state.update(status='running', active_run='active', native_run=True)
    h.event(state, 'run-started', run='active')
    h.save(root, state)
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    before = (root / 'state.json').read_bytes()
    with h.guard():
        info = json.loads(call_ui(app, 'progress_view', **params).body)
        assert info['requested_reasoning'] == 'high' and info['run'] == 'active'
        with pytest.raises(HarnessError, match='changed'):
            call_ui(app, 'cancel', {'run': 'previous'}, **params)
        with pytest.raises(HarnessError, match='not yet ready'):
            call_ui(app, 'cancel', {'run': 'active'}, **params)
        write_json(run / 'transport/process.json', {'pid': 123, 'start': 456})
        write_json(run / 'transport/progress.json', {'events': [], 'usage': None})
        signals = []
        monkeypatch.setattr('engineering_harness.workflow.terminate_supervisor', lambda identity: signals.append(identity))
        response = call_ui(app, 'cancel', {'run': 'active'}, **params)
        assert response.status_code == 202 and 'not confirmed' in response.body.decode()
        assert len(signals) == 1
    assert (root / 'state.json').read_bytes() == before


def test_b3_changed_invocation_configuration_invalidates_ticket(setup):
    import re
    from conftest import call_ui
    create_app = pytest.importorskip('engineering_harness.web').create_app
    h, _, key = setup
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    html = call_ui(app, 'preview', {'reasoning':'high'}, **params).body.decode()
    old = re.search('name="ticket" value="([^"]+)"', html)[1]
    call_ui(app, 'preview', {'reasoning':'max'}, **params)
    with pytest.raises(HarnessError, match='Expired/used'):
        call_ui(app, 'approve', {'ticket':old,'approval':'APPROVE'}, **params)


def test_b3_javascript_polling_metadata_and_lifecycle():
    """Run the maintained script with local DOM/timer stubs, when Node is available.

    NODE_BINARY may select an already installed runtime; no browser/HTTP claim.
    """
    import os
    import shutil
    import subprocess
    runtime = os.environ.get('NODE_BINARY') or shutil.which('node')
    if not runtime:
        pytest.skip('Optional Node runtime unavailable; browser polling verification remains required')
    probe = subprocess.run([runtime, '--version'], capture_output=True, text=True, timeout=10)
    if probe.returncode:
        pytest.skip('Optional Node runtime could not start: ' + probe.stderr[:200])
    script = r'''
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const nodes = {};
const headline = {textContent: ''};
const panel = {dataset: {progress: '/stored/progress'}, querySelector: selector => nodes[selector] ||= {textContent: '', children: [], replaceChildren(...items) {this.children = items;}}};
const field = name => panel.querySelector('[data-execution-field="' + name + '"]').textContent;
const pollStatus = () => panel.querySelector('[data-poll-status]').textContent;
const eventText = () => panel.querySelector('[data-execution-events]').children.map(node => node.textContent).join('\n');
const timers = [];
const clocks = [];
let clockNow = 100000;
const clock = {dataset: {started: new Date(clockNow - 5000).toISOString()}, textContent: ''};
let reloads = 0;
let response;
const running = {status: 'running', requested_model: 'requested-model', requested_reasoning: 'high',
  elapsed_seconds: 0, execution: {outcome: 'running', reported_model: null, reported_reasoning: null,
    usage: null, events: Array.from({length: 12}, (_, seconds) => ({type: 'item.completed', seconds}))}};
vm.runInNewContext(fs.readFileSync(process.argv[1], 'utf8'), {
  document: {createElement: tag => ({dataset: {}, textContent: '', children: [], append(...items) {this.children.push(...items);}}), querySelector: selector => selector === '[data-progress]' ? panel : selector === '[data-primary-execution]' ? headline : null,
    querySelectorAll: selector => selector === '[data-progress]' ? [panel] : selector === '[data-elapsed]' ? [clock] : []},
  Date: class extends Date {static now() {return clockNow;}},
  setInterval: (callback, delay) => {assert.equal(delay, 1000); clocks.push(callback);},
  location: {assign: url => {assert.equal(url, '/stored'); reloads++;}},
  AbortSignal,
  setTimeout: (callback, delay) => { assert.equal(delay, 1500); timers.push(callback); },
  fetch: async (url, options) => {
    assert.equal(url, panel.dataset.progress);
    assert.equal(options.credentials, 'same-origin');
    if (response instanceof Error) throw response;
    return response;
  }
});
async function poll(info) {
  response = {ok: true, json: async () => info};
  assert.equal(timers.length, 1);
  await timers.shift()();
}
(async () => {
  clocks[0]();
  assert.equal(clock.textContent, '5s');
  await poll(running);
  assert.equal(field('requested_model'), 'requested-model');
  assert.equal(field('requested_reasoning'), 'high');
  assert.equal(field('reported_model'), 'Unknown');
  assert.equal(field('elapsed_seconds'), '0s');
  assert.equal(field('status'), 'running');
  assert.equal(headline.textContent, 'Authorized invocation in progress');
  running.cancellation_requested = true; await poll(running);
  assert.equal(headline.textContent, 'Cancellation requested · termination pending');
  running.cancellation_requested = false;
  assert.equal(field('input_tokens'), 'Pending');
  assert.equal(eventText().split('\n').length, 12);
  assert.match(eventText().split('\n')[0], /\+0s/);

  const command = {type: 'item.completed', item_id: 'command-1', seconds: 13,
    command: 'python -m unittest', exit_code: 0, aggregated_output: '<script>literal output</script>'};
  running.execution.events.push(command);
  await poll(running);
  const eventPanel = panel.querySelector('[data-execution-events]');
  const commandNode = eventPanel.children.at(-1);
  const output = commandNode.children[1];
  output.open = true;
  commandNode.dataset.eventKey = '["item.completed","command-1",13.0]'; // Server JSON numeric spelling.
  assert.equal(output.children[1].textContent, command.aggregated_output); // Text, never HTML.
  await poll(running);
  assert.equal(eventPanel.children.at(-1), commandNode);
  assert.equal(output.open, true);
  running.execution.events.push({type: 'turn.started', seconds: 14});
  await poll(running);
  assert.equal(eventPanel.children.at(-2), commandNode);
  assert.equal(output.open, true);
  assert.match(eventPanel.children.at(-1).textContent, /turn started/);
  output.open = false;
  await poll(running);
  assert.equal(output.open, false);

  running.execution.events.push({type: 'error', seconds: 14.5,
    error: {message: '<stream interrupted>', code: 'stream_closed', recoverable: true}});
  await poll(running);
  const errorNode = eventPanel.children.at(-1);
  assert.match(errorNode.children[0].textContent, /provider terminal: Unknown/);
  assert.equal(errorNode.children[1].textContent, '<stream interrupted>');
  assert.equal(errorNode.children[2].textContent, 'code: stream_closed ');
  assert.equal(errorNode.children[3].textContent, 'recoverable: true ');
  assert.equal(field('status'), 'running');
  assert.equal(reloads, 0);

  running.execution.reported_model = 'actual-model';
  running.execution.reported_reasoning = 'medium';
  running.execution.usage = {input_tokens: 7, cached_input_tokens: 0, output_tokens: 0};
  running.elapsed_seconds = 3.25;
  await poll(running);
  assert.equal(field('reported_model'), 'actual-model');
  assert.equal(field('reported_reasoning'), 'medium');
  assert.equal(field('elapsed_seconds'), '3s');
  assert.equal(field('output_tokens'), '0');
  assert.equal(field('cached_input_tokens'), '0');
  for (const failure of [new Error('offline'), {ok: false}, {ok: true, json: async () => { throw new Error('invalid JSON'); }}, {ok: true, json: async () => ({})}]) {
    response = failure;
    await timers.shift()();
    assert.match(pollStatus(), /Progress unavailable; retrying/);
    assert.equal(field('reported_model'), 'actual-model');
    assert.match(eventText(), /item completed/);
    clockNow += 1000; clocks[0]();
    assert.ok(parseInt(clock.textContent) > 5);
    assert.equal(timers.length, 1);
  }
  await poll(running);
  assert.equal(pollStatus(), '');
  assert.equal(field('reported_reasoning'), 'medium');
  running.execution.events.push(...Array.from({length: 80}, (_, index) => ({type: 'item.completed', seconds: 15 + index})));
  await poll(running);
  assert.equal(eventPanel.children.length, 40);
  await poll({status: 'running', execution: null});
  for (const name of ['requested_model','requested_reasoning','reported_model','reported_reasoning']) assert.equal(field(name), 'Unknown');
  assert.equal(field('elapsed_seconds'), 'Unavailable');
  assert.equal(field('input_tokens'), 'Pending');
  assert.match(eventText(), /No execution events/);
  await poll({status: 'blocked', execution: {outcome: 'cancelled'}});
  assert.equal(reloads, 1);
  assert.equal(timers.length, 0);
  console.log('Polling metadata, unknown values, retry and terminal transition passed');
})().catch(error => { console.error(error); process.exitCode = 1; });
'''
    source = ROOT / 'src/engineering_harness/ui/static/factory.js'
    result = subprocess.run([runtime, '-e', script, str(source)], capture_output=True, text=True, timeout=10)
    assert result.returncode == 0, result.stdout + result.stderr


def test_progress_endpoint_and_response_policy_during_controller_lock(setup):
    """Exercise the actual endpoint and middleware response without a worker thread."""
    import asyncio
    import json
    from starlette.requests import Request
    from conftest import call_ui
    from engineering_harness.web import create_app
    from engineering_harness.backends import ScriptedBackend
    h, _, key = setup
    root, state = h.state(*key)
    request = h.preview(*key, ScriptedBackend())
    run = root / 'evidence/runs/active'
    write_json(run / 'request.json', request)
    write_json(run / 'transport/progress.json', {'outcome': 'running', 'events': [{'type': 'turn.started'}]})
    state.update(status='running', active_run='active', native_run=True)
    h.event(state, 'run-started', run='active')
    h.save(root, state)
    retained = (root / 'state.json').read_bytes()
    app = create_app(h.home, ROOT)
    boundary = app.user_middleware[0].kwargs['dispatch']
    params = dict(zip(('project', 'kind', 'activity'), key))
    async def response():
        request = Request({'type': 'http', 'method': 'GET', 'path': '/projects/' + '/'.join(key) + '/progress',
                           'headers': [(b'host', b'127.0.0.1:8765')]})
        async def next_response(_):
            return call_ui(app, 'progress_view', **params)
        return await boundary(request, next_response)
    with h.guard():
        result = asyncio.run(response())
        assert result.status_code == 200
        assert "connect-src 'self'" in result.headers['content-security-policy']
        assert result.headers['cache-control'] == 'no-store'
        info = json.loads(result.body)
        assert info['status'] == 'starting' and info['elapsed_seconds'] >= 0  # no supervisor identity published yet
        assert info['execution']['events'] == [{'type': 'turn.started'}]
        write_json(run / 'transport/progress.json', {'outcome': 'running', 'events': [{'type': 'item.completed'}]})
        assert json.loads(asyncio.run(response()).body)['execution']['events'] == [{'type': 'item.completed'}]
        assert (root / 'state.json').read_bytes() == retained


def test_approval_layout_markdown_and_readable_provenance(setup):
    from conftest import call_ui
    from engineering_harness.web import create_app
    h, _, key = setup
    app = create_app(h.home, ROOT)
    params = dict(zip(('project','kind','activity'), key))
    html = call_ui(app, 'preview', {'reasoning':'high'}, **params).body.decode()
    primary = html.split('<details>')[0]
    assert 'class="approval-page"' in primary
    assert '<h1>Assess the project and plan the work</h1>' in primary
    assert '<details class="approval-context"><summary>Engineering objective · requirements</summary><article class="markdown"><h1>' in html
    assert html.index('class="approval-decision"') < html.index('class="approval-context"')
    details = html.split('<summary>Model and execution settings</summary>')[1].split('</details>')[0]
    assert 'Factory default' in details and 'This invocation' in details
    assert "{'model':" not in primary and 'Request digest' not in primary
    assert 'Expected outputs' in primary and 'Actual repository authority' in primary
    assert 'Exact approval inputs' in html and 'Request digest' in html
    css = (ROOT / 'src/engineering_harness/ui/static/factory.css').read_text()
    assert '.approval-page{width:100%;max-width:950px;margin-inline:auto' in css
    assert '@media(max-width:650px){.execution-metrics' in css


def test_execution_metrics_and_documents_are_readable(setup, backend):
    from conftest import call_ui, advance
    from engineering_harness.web import create_app
    h, _, key = setup
    advance(h, key, backend, 2)
    root, state = h.state(*key)
    state['runs'][-1]['execution'] = {'outcome':'transport-completed', 'reported_model':'actual-model',
        'usage':{'input_tokens':7,'cached_input_tokens':0,'output_tokens':0},
        'events':[{'type':'turn.completed','seconds':1.5}]}
    h.save(root, state)
    # The progress projection reads terminal execution evidence when available.
    run = root / 'evidence/runs' / state['runs'][-1]['id']
    write_json(run / 'execution.json', state['runs'][-1]['execution'])
    app = create_app(h.home, ROOT)
    html = call_ui(app,'activity_view',**dict(zip(('project','kind','activity'),key))).body.decode()
    assert 'Repository assessment' in html and 'Implementation plan' in html and 'Plan review' in html
    primary = html.split('<summary>Raw execution metadata')[0]
    assert 'Reported actual model' in primary and 'actual-model' in primary
    assert 'Input tokens' in primary and 'Cached input tokens' in primary and 'Output tokens' in primary
    assert 'data-execution-field="cached_input_tokens">0<' in primary
    assert 'data-execution-field="reported_reasoning">Unknown<' not in primary
    assert 'has not independently reported' in primary
    assert 'data-execution-field="repository_changes">No repository changes recorded<' in primary
    assert 'Turn completed' in primary and 'Raw execution metadata' in html


def test_provider_preference_survives_reload_and_unavailability():
    import os, shutil, subprocess
    runtime = os.environ.get('NODE_BINARY') or shutil.which('node')
    if not runtime: pytest.skip('Installed Node unavailable for browser-script fixture')
    script = r'''
const assert = require('node:assert/strict'), vm = require('node:vm'), fs = require('node:fs');
const source = fs.readFileSync(process.argv[1], 'utf8');
const stored = new Map([['factory-provider:/projects/factory-test/engineering/native-validation','codex']]);
function page(available) {
 const events = {}, notice = {}, button = {};
 const form = {dataset:{},querySelector: () => notice, addEventListener: (name, callback) => events[name] = callback};
 const select = {value:'simulated', dataset:{providerKey:'/projects/factory-test/engineering/native-validation', codexAvailable:String(available)},
  closest: () => form, addEventListener: (name, callback) => events[name] = callback};
 const context = vm.createContext({
  document:{querySelector: selector => selector === '[data-provider-submit]' ? button : null,
   querySelectorAll: selector => selector === '[data-provider-key]' ? [select] : []},
  localStorage:{getItem:key => stored.get(key), setItem:(key,value) => stored.set(key,value)}
 });
 vm.runInContext(source, context);
 vm.runInContext(source, context); // document replacement reinitializes in the same window

 return {select,button,notice,events,form};
}
let activity = page(true);
assert.equal(activity.select.value,'codex'); assert.equal(activity.button.disabled,false);
activity.form.dataset.submitting='true'; activity.events.change();
assert.equal(activity.button.disabled,true); // preference update cannot unlock an in-flight action
activity = page(false); // refresh or return from a cancelled preview
assert.equal(activity.select.value,'codex'); assert.equal(activity.button.disabled,true); assert.equal(activity.notice.hidden,false);
activity.select.value='simulated'; activity.events.change();
assert.equal(activity.button.disabled,false); assert.equal(activity.notice.hidden,true);
assert.equal(page(false).select.value,'simulated'); // explicit owner selection, no fallback
'''
    result = subprocess.run([runtime,'-e',script,str(ROOT/'src/engineering_harness/ui/static/factory.js')],capture_output=True,text=True,timeout=10)
    assert result.returncode == 0, result.stdout + result.stderr


def test_new_running_status_clears_stale_error_and_preserves_history(setup, backend):
    from conftest import approve
    from engineering_harness.backends import ScriptedBackend
    from engineering_harness.storage import read_json
    h, _, key = setup
    with pytest.raises(HarnessError): h.next(*key, ScriptedBackend({'outcome':'nonsense'}), approve)
    root, state = h.state(*key)
    failure = state['runs'][-1]['id']
    retained = (root / 'evidence/runs' / failure / 'failure.txt').read_bytes()
    h.resume(*key, 'Owner reviewed fixture failure')
    from conftest import call_ui
    from engineering_harness.web import create_app
    app = create_app(h.home, ROOT)
    app.state.worker.update(key=key, error='STALE_UI_ERROR_SENTINEL', error_run=failure)
    params = dict(zip(('project','kind','activity'),key))
    assert 'STALE_UI_ERROR_SENTINEL' in call_ui(app, 'activity_view', **params).body.decode()
    class Inspect(ScriptedBackend):
        def run(self, req):
            current = read_json(root / 'state.json')
            assert current['status'] == 'running' and current['message'] == 'Running planner'
            assert 'STALE_UI_ERROR_SENTINEL' not in call_ui(app, 'activity_view', **params).body.decode()
            return super().run(req)
    assert h.next(*key, Inspect(), approve)
    assert 'STALE_UI_ERROR_SENTINEL' not in call_ui(app, 'activity_view', **params).body.decode()
    assert (root / 'evidence/runs' / failure / 'failure.txt').read_bytes() == retained
    assert any(e['action']=='run-failed' and e['run']==failure for e in h.state(*key)[1]['events'])


def test_favicon_embeds_original_brand_with_proportional_square_canvas():
    import base64
    import xml.etree.ElementTree as ET
    svg = ET.parse(ROOT / 'src/engineering_harness/ui/static/favicon.svg').getroot()
    assert svg.attrib['viewBox'] == '0 0 256 256'
    image = svg.find('{http://www.w3.org/2000/svg}image')
    assert image.attrib['preserveAspectRatio'] == 'xMidYMid meet'
    assert (image.attrib['x'],image.attrib['y'],image.attrib['width'],image.attrib['height']) == ('16','16','224','224')
    assert base64.b64decode(image.attrib['href'].split(',',1)[1]) == (ROOT/'src/engineering_harness/ui/static/Nexus_icon_light_and_blue.png').read_bytes()


def test_action_lock_feedback_has_known_operation_and_manual_return(setup):
    import asyncio
    from concurrent.futures import Future
    from starlette.requests import Request
    from conftest import call_ui
    from engineering_harness.web import create_app
    h, _, key = setup
    app = create_app(h.home, ROOT)
    params = dict(zip(('project','kind','activity'),key))
    before = (h.activity_dir(*key)/'state.json').read_bytes()
    with h.guard(), pytest.raises(HarnessError, match='processing another action') as failure:
        call_ui(app, 'preview', {}, **params)
    request = Request({'type':'http','method':'POST','scheme':'http','server':('127.0.0.1',8765),
        'path':'/projects/'+'/'.join(key)+'/preview','headers':[], 'path_params':params})
    handler = app.exception_handlers[HarnessError]
    result = asyncio.run(handler(request, failure.value))
    assert result.status_code == 409 and 'Current UI invocation' not in result.body.decode()
    assert 'retry manually' in result.body.decode() and 'Return to activity' in result.body.decode()
    app.state.worker.update(future=Future(), key=key)
    html = asyncio.run(handler(request, failure.value)).body.decode()
    assert 'Current UI invocation: demo / engineering / greeting' in html
    assert (h.activity_dir(*key)/'state.json').read_bytes() == before


@pytest.mark.parametrize('kind, heading', [
    ('engineering', 'Commission independent plan review'),
    ('documentation', 'Commission documentation drafting'),
    ('operational-guidance', 'Commission an operational guide'),
])
def test_specific_approval_heading_preserves_inputs_and_state(setup, backend, kind, heading):
    from conftest import call_ui, advance
    from engineering_harness.web import create_app
    h, _, key = setup
    if kind == 'engineering':
        advance(h, key, backend, 1)
    else:
        key = ('demo', kind, 'ui-hierarchy')
        h.create(*key, ROOT / 'examples/requirements.md')
    root, _ = h.state(*key)
    before = (root / 'state.json').read_bytes()
    bound = h.preview(*key, backend)['digest']
    html = call_ui(create_app(h.home, ROOT), 'preview', {'provider': 'simulated'},
                   **dict(zip(('project', 'kind', 'activity'), key))).body.decode()
    assert f'<h1>{heading}</h1>' in html
    assert 'Review proposed action' not in html
    assert 'pattern="APPROVE"' in html and 'Approve and run once' in html
    assert 'Actual repository authority' in html and 'Exact approval inputs' in html
    assert '<details class="approval-context">' in html
    assert (root / 'state.json').read_bytes() == before
    assert h.preview(*key, backend)['digest'] == bound
