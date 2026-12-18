"""Operational acceptance regressions. Disposable workspaces/fake providers only."""
import copy
import json
import re

import pytest
from conftest import ROOT, approve, call_ui
from test_execution import native
from test_response_diagnostics import response_fixture
from engineering_harness.backends import ScriptedBackend, validate_result
from engineering_harness.storage import HarnessError, digest, read_json


def finding(identity, **extra):
    return {'id': identity, 'kind': 'blocker', 'evidence': 'Observed defect', 'impact': 'Incorrect result',
            'recommendation': 'Correct defect', 'paths': [], 'stage': 'plan-review',
            'status': 'open', 'decision': 'approve', 'run': 'historical', **extra}


def review_state(h, key):
    h.next(*key, ScriptedBackend(), approve)
    root, state = h.state(*key)
    state['findings'] = [finding('PR-001', status='resolved', resolution_run='original',
                                 rationale='Original Manager decision'), finding('PR-002')]
    h.save(root, state)
    return root, state


def test_actual_pending15_resolution_preserves_original(setup):
    h, _, key = setup
    _, before = review_state(h, key)
    result = read_json(ROOT / 'tests/fixtures/oa10-pending-15-response.json')
    assert result['resolved'] == ['PR-001', 'PR-002']
    h.next(*key, ScriptedBackend(result), approve)
    _, after = h.state(*key)
    assert after['findings'][0] == before['findings'][0]
    assert after['findings'][1]['status'] == 'resolved'
    assert after['findings'][1]['resolution_run'] == after['runs'][-1]['id']
    assert after['stage'] == 'implementation' and after['plan_reviewed']


@pytest.mark.parametrize('bad', ['UNKNOWN', 'closed', 'unauthorized'])
def test_resolution_validation_is_atomic(setup, bad):
    h, repo, key = setup
    root, state = review_state(h, key)
    result = read_json(ROOT / 'tests/fixtures/oa10-pending-15-response.json')
    if bad == 'UNKNOWN':
        result['resolved'].append('UNKNOWN')
    elif bad == 'closed':
        state['findings'][1]['status'] = 'rejected'
    else:
        state['stage'] = 'acceptance'
        state['findings'][1]['decision'] = 'pending'
        result = {'outcome': 'ready', 'artifacts': {n: 'Review' for n in ('acceptance-review.md', 'validation.md', 'inspection.md')},
                  'findings': [], 'resolved': ['PR-001', 'PR-002']}
    h.save(root, state)
    before = copy.deepcopy(state)
    reports = sorted((root / 'reports').rglob('*.md'))
    source = (repo / 'demo.py').read_bytes()
    with pytest.raises(HarnessError):
        h.next(*key, ScriptedBackend(result), approve)
    _, after = h.state(*key)
    assert after['findings'] == before['findings'] and after['artifacts'] == before['artifacts']
    assert reports == sorted((root / 'reports').rglob('*.md'))
    assert (repo / 'demo.py').read_bytes() == source


def reject_response(native):
    h, repo, key, Fake, fake = native
    h.next(*key, Fake(), approve)
    response_fixture(fake, "result['resolved']=['UNKNOWN']\nPath(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))")
    with pytest.raises(HarnessError, match='unknown finding'):
        h.next(*key, Fake(), approve)
    return h, repo, key


def test_unchanged_response_failure_manager_recovery_preserves_stage(native):
    h, _, key = reject_response(native)
    root, state = h.state(*key)
    assert not state['reconciliation_required'] and state['status'] == 'blocked'
    run = root / 'evidence/runs' / state['active_run']
    evidence = {str(p.relative_to(run)): p.read_bytes() for p in run.rglob('*') if p.is_file()}
    preview = h.response_recovery_preview(*key)
    with pytest.raises(HarnessError, match='rationale'):
        h.recover_response(*key, preview['digest'], '')
    with pytest.raises(HarnessError, match='stale'):
        h.recover_response(*key, 'stale', 'Review')
    h.recover_response(*key, preview['digest'], 'Manager authorizes same-stage recovery')
    _, after = h.state(*key)
    assert after['stage'] == state['stage'] == 'plan-review' and after['status'] == 'awaiting'
    assert after['findings'] == state['findings'] and after['artifacts'] == state['artifacts']
    assert len(after['runs']) == len(state['runs'])
    assert evidence == {str(p.relative_to(run)): p.read_bytes() for p in run.rglob('*') if p.is_file()}


@pytest.mark.parametrize('incident', ['source', 'git', 'unknown-cleanup', 'missing-observation', 'unapproved'])
def test_response_recovery_rejects_integrity_or_provenance_incident(native, incident):
    from engineering_harness.storage import write_json
    h, repo, key = reject_response(native)
    root, state = h.state(*key)
    run = root / 'evidence/runs' / state['active_run']
    if incident == 'source':
        (repo / 'demo.py').write_text('unexpected change')
    elif incident == 'git':
        changes = read_json(run / 'changes.json'); changes['git_unchanged'] = False
        write_json(run / 'changes.json', changes)
    elif incident == 'unknown-cleanup':
        execution = read_json(run / 'execution.json'); execution['cleanup_complete'] = False
        write_json(run / 'execution.json', execution)
    elif incident == 'missing-observation':
        write_json(run / 'repository-after.json', {'state': 'unknown'})
    else:
        state['decisions'] = []; h.save(root, state)
    with pytest.raises(HarnessError):
        h.response_recovery_preview(*key)
    assert h.state(*key)[1]['status'] == 'blocked'


def test_legacy_recovery_adopts_explicit_current_process(native):
    h, _, key = reject_response(native)
    root, state = h.state(*key)
    state['reconciliation_required'] = True  # Copy of the legacy blocked condition.
    state.pop('response_recovery_run', None)
    state['process_hash'] = 'prior-process'
    h.save(root, state)
    preview = h.response_recovery_preview(*key)
    assert preview['previous_process'] == 'prior-process'
    h.recover_response(*key, preview['digest'], 'Manager accepts displayed corrected policy baseline')
    assert h.state(*key)[1]['process_hash'] == preview['current_process']
    assert h.state(*key)[1]['stage'] == 'plan-review'


@pytest.mark.parametrize('changed', [False, True])
def test_write_role_response_rejection_depends_on_actual_integrity(native, changed):
    h, _, key, Fake, fake = native
    h.next(*key, Fake(), approve)
    h.next(*key, Fake(), approve)
    if not changed:
        fake.write_text('\n'.join(line for line in fake.read_text().splitlines()
                                  if not line.startswith("if req['stage']=='implementation': Path(")) + '\n')
    response_fixture(fake, "result['summary']=False\nPath(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))")
    with pytest.raises(HarnessError):
        h.next(*key, Fake(), approve)
    _, state = h.state(*key)
    assert state['reconciliation_required'] is changed
    if changed:
        with pytest.raises(HarnessError):
            h.response_recovery_preview(*key)
    else:
        preview = h.response_recovery_preview(*key)
        h.recover_response(*key, preview['digest'], 'Manager verifies write invocation made no changes')
        assert h.state(*key)[1]['stage'] == 'implementation'


def test_rejected_response_ui_is_explicit_untrusted_evidence(native):
    from engineering_harness.web import create_app
    h, _, key = reject_response(native)
    root, state = h.state(*key)
    run = state['active_run']
    params = dict(zip(('project', 'kind', 'activity'), key))
    app = create_app(h.home, ROOT)
    page = call_ui(app, 'activity_view', **params).body.decode()
    assert 'Rejected specialist responses' in page and 'Rejected response · ' + run in page
    selected = digest('evidence/runs/' + run + '/transport/final-response.bin')
    page = call_ui(app, 'activity_view', **params, report=selected).body.decode()
    assert 'REJECTED SPECIALIST RESPONSE' in page and 'not accepted or applied' in page
    assert 'UNKNOWN' in page and 'Controller' not in state['artifacts']


def test_manager_plan_bypass_requires_bound_explicit_decision(setup):
    h, _, key = setup
    h.next(*key, ScriptedBackend(), approve)
    preview = h.plan_bypass_preview(*key)
    with pytest.raises(HarnessError, match='rationale'):
        h.bypass_plan_review(*key, preview['digest'], '')
    with pytest.raises(HarnessError, match='stale'):
        h.bypass_plan_review(*key, 'old', 'Accept proposal')
    h.bypass_plan_review(*key, preview['digest'], 'Small scoped change; Manager accepts assurance tradeoff')
    _, state = h.state(*key)
    assert state['stage'] == 'implementation' and state['status'] == 'awaiting'
    assert state['plan_review_disposition'] == 'skipped-by-manager'
    assert state['plan_reviewed'] is False
    assert len(state['runs']) == 1 and 'plan-review.md' not in state['artifacts']
    assert state['decisions'][-1]['reason'] and state['plan_review_decisions'][-1]['status'] == 'skipped-by-manager'
    assert h.preview(*key, ScriptedBackend())['stage'] == 'implementation'
    options = h.validation_options(state)
    selection = h.select_validation(*key, [], options['digest'], 'Manager excludes local checks for this fixture')
    assert 'independent plan review skipped' in selection['provenance']


def test_plan_bypass_preserves_history_and_enforces_material_findings(setup):
    h, _, key = setup
    root, state = review_state(h, key)
    with pytest.raises(HarnessError, match='material'):
        h.plan_bypass_preview(*key)
    state['findings'][1]['status'] = 'resolved'
    state['findings'].append(finding('NOTE', kind='optional', decision='pending'))
    h.save(root, state)
    before = copy.deepcopy(state['findings'])
    preview = h.plan_bypass_preview(*key)
    h.bypass_plan_review(*key, preview['digest'], 'Manager accepts current plan')
    assert h.state(*key)[1]['findings'] == before


def test_proportionate_review_and_manager_direction_summary(setup):
    from engineering_harness.web import create_app
    h, _, key = setup
    h.next(*key, ScriptedBackend(), approve)
    h.add_direction(*key, 'clarification', 'Use ordinary unittest; omit Factory scratch infrastructure')
    request = h.preview(*key, ScriptedBackend())
    result = {'outcome': 'ready', 'artifacts': {'plan-review.md': 'Architecture suitable; ordinary test refinement within scope.'},
              'findings': [], 'resolved': [], 'reviewed_test_commands': ['python3 -m unittest']}
    assert validate_result(result, request) == result
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    html = call_ui(app, 'preview', {'provider': 'simulated'}, **params).body.decode()
    assert 'Current Manager direction' in html and 'omit Factory scratch infrastructure' in html
    h.next(*key, ScriptedBackend(result), approve)
    assert h.state(*key)[1]['stage'] == 'implementation'
    assert h.validation_options(h.state(*key)[1])['commands'] == ['python3 -m unittest']


def test_command_event_projection_is_bounded_and_redacted():
    from engineering_harness.execution import project_event
    starts = {}
    start = project_event({'type': 'item.started', 'item': {'type': 'command_execution', 'id': 'one', 'command': 'python -m pytest'}}, 1, starts)
    done = project_event({'type': 'item.completed', 'item': {'type': 'command_execution', 'id': 'one', 'command': 'python -m pytest', 'exit_code': 1, 'aggregated_output': '<script>' + 'a' * 9000}}, 3.5, starts)
    assert start['command'] == 'python -m pytest' and done['exit_code'] == 1
    assert done['duration_seconds'] == 2.5 and len(done['aggregated_output']) < 8300
    private = project_event({'type': 'item.completed', 'item': {'type': 'command_execution', 'command': 'curl -H "Authorization: Bearer abc"', 'aggregated_output': 'api_key=xyz'}}, 4, starts)
    assert 'abc' not in json.dumps(private) and 'xyz' not in json.dumps(private)
    reason = project_event({'type': 'item.completed', 'item': {'type': 'reasoning', 'text': 'PRIVATE REASONING'}}, 5, starts)
    assert 'PRIVATE' not in json.dumps(reason)


def test_native_command_events_survive_progress_and_history(native):
    h, _, key, Fake, fake = native
    text = fake.read_text().replace("print(json.dumps({'type':'turn.completed'", "print(json.dumps({'type':'item.started','item':{'type':'command_execution','id':'cmd','command':'python -m unittest'}}))\nprint(json.dumps({'type':'item.completed','item':{'type':'command_execution','id':'cmd','command':'python -m unittest','exit_code':0,'aggregated_output':'Tests passed','status':'completed'}}))\nprint(json.dumps({'type':'turn.completed'")
    fake.write_text(text)
    h.next(*key, Fake(), approve)
    events = h.progress(*key)['execution']['events']
    command = next(e for e in events if 'exit_code' in e)
    assert command['command'] == 'python -m unittest' and command['exit_code'] == 0
    assert 'duration_seconds' in command and command['aggregated_output'] == 'Tests passed'
    history = h.invocation_history(*key)
    assert 'python -m unittest' in history[-1]['evidence']['execution.json']['text']


def test_ui_feedback_while_worker_prepares_invocation(setup):
    from concurrent.futures import Future
    from engineering_harness.web import create_app
    h, _, key = setup
    app = create_app(h.home, ROOT)
    future = Future()
    app.state.worker.update(key=key, future=future, startup={'model': 'requested-override', 'reasoning': 'high', 'role': 'planner'})
    params = dict(zip(('project', 'kind', 'activity'), key))
    html = call_ui(app, 'activity_view', **params).body.decode()
    assert 'Preparing authorized invocation' in html and 'requested-override / high' in html
    assert 'data-refresh' in html and h.state(*key)[1]['runs'] == []
    future.set_result(None)


def test_starting_lifecycle_does_not_claim_process_started(native):
    h, _, key, Fake, _ = native
    h.next(*key, Fake(), approve)
    root, state = h.state(*key)
    state.update(status='running', active_run=state['runs'][-1]['id'])
    h.save(root, state)
    run = root / 'evidence/runs' / state['active_run']
    from engineering_harness.storage import write_json
    write_json(run / 'transport/progress.json', {'outcome': 'starting', 'events': []})
    with h.guard():
        info = h.progress(*key)
        assert info['status'] == 'starting' and info['cancellation_supported']
        from engineering_harness.web import create_app
        app = create_app(h.home, ROOT)
        params = dict(zip(('project', 'kind', 'activity'), key))
        html = call_ui(app, 'activity_view', **params).body.decode()
    primary = html.split('<summary>Raw execution metadata')[0]
    for label in ('Input tokens', 'Output tokens', 'Repository changes', 'Reported actual model', 'Reported actual reasoning'):
        assert label not in primary
    assert 'Requested model' in primary and 'Requested reasoning' in primary
    assert 'Request cancellation' in html


def test_ui_plan_bypass_requires_approval_and_records_rationale(setup):
    from engineering_harness.web import create_app
    h, _, key = setup
    h.next(*key, ScriptedBackend(), approve)
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    html = call_ui(app, 'preview', {'action': 'skip-plan-review'}, **params).body.decode()
    assert 'Independent plan review is recommended' in html
    token = re.search(r'name="ticket" value="([^"]+)"', html)[1]
    with pytest.raises(HarnessError, match='Explicit approval'):
        call_ui(app, 'approve', {'ticket': token, 'reason': 'Manager accepts plan'}, **params)
    call_ui(app, 'approve', {'ticket': token, 'approval': 'APPROVE', 'reason': 'Manager accepts plan'}, **params)
    assert h.state(*key)[1]['decisions'][-1]['action'] == 'skip-plan-review'
    html = call_ui(app, 'activity_view', **params).body.decode()
    assert 'Skipped by Manager' in html and 'independent plan review skipped' in html.lower()
    assert h.preview(*key, ScriptedBackend())['plan_review_disposition'] == 'skipped-by-manager'


def test_capacity_multiwindow_unavailable_and_refresh(setup, monkeypatch):
    from engineering_harness import capacity, compatibility, configuration
    h, _, _ = setup
    payload = {'rateLimits': {}, 'rateLimitsByLimitId': {'codex': {
        'primary': {'usedPercent': 20, 'windowDurationMins': 300, 'resetsAt': 1800000000},
        'secondary': {'usedPercent': 85, 'windowDurationMins': 10080, 'resetsAt': 1800600000}}}}
    projected = capacity.project_usage(payload)
    assert [w['remaining_percent'] for w in projected['windows']] == [80, 15]
    assert projected['windows'][1]['low'] and projected['windows'][0]['resets_at']
    assert capacity.project_usage({'rateLimits': {}})['status'] == 'unavailable'
    for bad in (-1, 101, False, '20'):
        with pytest.raises(HarnessError):
            capacity.project_usage({'rateLimits': {'primary': {'usedPercent': bad}}})
    monkeypatch.setattr(configuration, 'executable_identity', lambda: {'path': '/synthetic/codex', 'version': 'fixture'})
    account = {'account': {'type': 'chatgpt'}, 'workspaceRouting': {'chatgptAccountId': 'synthetic'}}
    monkeypatch.setattr(compatibility, 'native_rpc', lambda *args: [account, payload, account])
    result = capacity.refresh(h.home)
    assert result['status'] == 'available' and result['last_success']
    def unsupported(*args):
        raise HarnessError('PRIVATE AUTH ERROR')
    monkeypatch.setattr(compatibility, 'native_rpc', unsupported)
    failed = capacity.refresh(h.home)
    assert failed['status'] == 'unavailable' and failed['windows'] == []
    assert failed['last_success'] == result['last_success'] and 'PRIVATE' not in json.dumps(failed)


@pytest.mark.parametrize('decision,addresses', [('reject', True), ('defer', True), ('accept-risk', False)])
def test_manager_disposition_retains_rejected_plan_for_explicit_acceptance(setup, decision, addresses):
    from engineering_harness.workflow import finding_status
    h, repo, key = setup
    h.next(*key, ScriptedBackend(), approve)
    issued = {k: v for k, v in finding('PR-X').items()
              if k in {'id', 'kind', 'evidence', 'impact', 'recommendation', 'paths'}}
    h.next(*key, ScriptedBackend({'outcome': 'changes-required', 'artifacts': {'plan-review.md': 'Additional infrastructure recommended'},
                                 'findings': [issued], 'resolved': []}), approve)
    if decision == 'accept-risk':
        h.next(*key, ScriptedBackend(), approve, question={'text': 'Explain the documented compatibility limitation'})
    root, before = h.state(*key)
    assert before['stage'] == 'planning'
    reports = {v['path']: (root / v['path']).read_bytes() for v in before['artifacts'].values()}
    source = (repo / 'demo.py').read_bytes()
    rationale = 'The current release accepts the documented limitation without additional infrastructure'
    with pytest.raises(HarnessError, match='rationale'):
        h.decide(*key, 'PR-X', decision, '', addresses_blocking=addresses)
    h.decide(*key, 'PR-X', decision, rationale, addresses_blocking=addresses)
    _, state = h.state(*key)
    assert state['stage'] == 'plan-review' and state['status'] == 'awaiting'
    current = state['findings'][0]
    assert all(current[k] == v for k, v in before['findings'][0].items() if k not in {'decision', 'reason', 'decided_at'})
    assert current['status'] == 'open' and 'resolution_run' not in current
    assert 'not independently resolved' in finding_status(current)
    assert state['decisions'][-1]['reason'] == rationale and state['decisions'][-1]['blocking_addressed']
    assert reports == {path: (root / path).read_bytes() for path in reports}
    preview = h.plan_bypass_preview(*key)
    h.bypass_plan_review(*key, preview['digest'], 'Manager explicitly accepts this plan and validation proposal')
    _, accepted = h.state(*key)
    assert accepted['stage'] == 'implementation' and not accepted['plan_reviewed']
    assert len(accepted['runs']) == len(before['runs']) and not accepted.get('git_preparation')
    assert not h.next(*key, ScriptedBackend(), lambda req: False)
    assert (repo / 'demo.py').read_bytes() == source
    from engineering_harness.web import create_app
    html = call_ui(create_app(h.home, ROOT), 'activity_view', **dict(zip(('project', 'kind', 'activity'), key))).body.decode()
    assert rationale in html and 'not independent resolution' in html and issued['evidence'] in html


@pytest.mark.parametrize('decision', ['approve', 'reject', 'defer'])
def test_generic_decisions_do_not_remove_plan_blockers(setup, decision):
    h, _, key = setup
    root, state = review_state(h, key)
    state['findings'][1]['decision'] = 'pending'
    h.save(root, state)
    h.decide(*key, 'PR-002', decision, 'A recorded decision without accepting blocking consequences')
    with pytest.raises(HarnessError, match='material'):
        h.plan_bypass_preview(*key)
    # The same reject/defer can be supplemented explicitly, without rewriting history.
    if decision != 'approve':
        h.decide(*key, 'PR-002', decision, 'Manager addresses the consequences within current authority', addresses_blocking=True)
        assert h.plan_bypass_preview(*key)
        assert [d['blocking_addressed'] for d in h.state(*key)[1]['decisions'] if d.get('id') == 'PR-002'] == [False, True]


def test_disposition_changes_invalidate_plan_approval_without_replanning(setup):
    h, _, key = setup
    review_state(h, key)
    h.decide(*key, 'PR-002', 'accept-risk', 'Compatibility limit accepted for this release')
    preview = h.plan_bypass_preview(*key)
    h.bypass_plan_review(*key, preview['digest'], 'Accept plan')
    invocation = h.preview(*key, ScriptedBackend())
    h.decide(*key, 'PR-002', 'approve', 'The limitation now requires correction')
    _, state = h.state(*key)
    assert state['stage'] == 'plan-review' and not state['plan_reviewed'] and state['plan_binding'] is None
    assert not state['findings'][1]['blocking_addressed']
    with pytest.raises(HarnessError, match='material'):
        h.plan_bypass_preview(*key)
    assert not h.next(*key, ScriptedBackend(), lambda req: req['digest'] == invocation['digest'])


@pytest.mark.parametrize('incident', ['repository', 'reconciliation', 'git-pending'])
def test_manager_disposition_cannot_waive_integrity_conditions(setup, incident):
    h, repo, key = setup
    root, _ = review_state(h, key)
    h.decide(*key, 'PR-002', 'accept-risk', 'Accept the engineering limitation, not controller restrictions')
    _, state = h.state(*key)
    if incident == 'repository':
        (repo / 'demo.py').write_text('unexpected change')
    elif incident == 'reconciliation':
        state['reconciliation_required'] = True
    else:
        state['git_operation_pending'] = 'pending-operation'
    h.save(root, state)
    with pytest.raises(HarnessError):
        h.plan_bypass_preview(*key)


def test_manager_disposition_preserves_native_git_and_compatibility_gates(native):
    from engineering_harness.storage import write_json
    from engineering_harness.workflow import RestrictedCodexBackend
    h, repo, key, Fake, _ = native
    source = (repo / 'demo.py').read_bytes()
    h.next(*key, Fake(), approve)
    root, state = h.state(*key)
    state['findings'] = [finding('PR-X')]
    h.save(root, state)
    h.decide(*key, 'PR-X', 'accept-risk', 'Manager accepts the compatibility limitation')
    preview = h.plan_bypass_preview(*key)
    h.bypass_plan_review(*key, preview['digest'], 'Manager accepts plan')
    profile = h.profile(key[0]); profile['fixture'] = False
    write_json(h.project_dir(key[0]) / 'project.json', profile)
    with pytest.raises(HarnessError, match='Git preparation'):
        h.preview(*key, Fake())
    git = h.git_preview(*key, 'prepare-git')
    with pytest.raises(HarnessError, match='stale'):
        h.git_action(*key, 'prepare-git', 'not-an-approved-digest')
    h.git_action(*key, 'prepare-git', git['digest'])  # Disposable fixture only.
    with pytest.raises(HarnessError, match='write|permission|compatibility'):
        h.preview(*key, RestrictedCodexBackend())
    assert len(h.state(*key)[1]['runs']) == 1
    assert (repo / 'demo.py').read_bytes() == source


@pytest.mark.parametrize('cache', ['{', '[]', '{"status":"available","windows":"invalid"}',
                                  '{"status":"available","windows":[],"message":"bad","last_success":123}'])
def test_invalid_capacity_cache_does_not_block_pages_or_explicit_refresh(setup, monkeypatch, cache):
    from engineering_harness import capacity, compatibility, configuration
    from engineering_harness.web import create_app
    h, _, key = setup
    (h.home / 'codex-capacity.json').write_text(cache)
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    def no_provider(*args):
        raise AssertionError('Ordinary page rendering must not request native diagnostics')
    monkeypatch.setattr(compatibility, 'native_rpc', no_provider)
    assert capacity.status(h.home)['status'] == 'unavailable'
    assert call_ui(app, 'dashboard').status_code == 200
    assert call_ui(app, 'activity_view', **params).status_code == 200
    assert call_ui(app, 'preview', {'provider': 'simulated'}, **params).status_code == 200
    monkeypatch.setattr(configuration, 'executable_identity', lambda: {'path': '/synthetic/codex', 'version': 'fixture'})
    account = {'account': {'type': 'chatgpt'}, 'workspaceRouting': {'chatgptAccountId': 'synthetic'}}
    payload = {'rateLimits': {'primary': {'usedPercent': 25, 'windowDurationMins': 300, 'resetsAt': 1800000000},
                              'secondary': {'usedPercent': 40, 'windowDurationMins': 10080, 'resetsAt': 1800600000}}}
    calls = []
    def diagnostic(*args):
        calls.append(args[-1])
        return [account, payload, account]
    monkeypatch.setattr(compatibility, 'native_rpc', diagnostic)
    assert call_ui(app, 'refresh_capacity', {}).status_code == 303
    assert len(calls) == 1
    assert [method for method, _ in calls[0]] == ['account/read', 'account/rateLimits/read', 'account/read']
    stored = capacity.status(h.home)
    assert stored['status'] == 'available' and [w['remaining_percent'] for w in stored['windows']] == [75, 60]
    monkeypatch.setattr(compatibility, 'native_rpc', no_provider)
    page = call_ui(app, 'settings').body.decode()
    assert 'Last successful status check' in page and 'Five-hour window' in page and 'Weekly window' in page
    assert 'no automatic refresh' in page and '75% remaining' in page
    h.next(*key, ScriptedBackend(), approve)
    assert call_ui(app, 'activity_view', **params).status_code == 200  # Includes retained evidence.


def test_unreadable_capacity_and_failed_check_are_advisory(setup, monkeypatch):
    from engineering_harness import capacity, compatibility, configuration
    from engineering_harness.web import create_app
    h, _, _ = setup
    (h.home / 'codex-capacity.json').write_text('{}')
    def unreadable(*args):
        raise OSError('private filesystem error')
    monkeypatch.setattr(capacity, 'read_json', unreadable)
    assert capacity.status(h.home)['status'] == 'unavailable'
    assert call_ui(create_app(h.home, ROOT), 'dashboard').status_code == 200
    monkeypatch.setattr(configuration, 'executable_identity', lambda: {'path': '/synthetic/codex', 'version': 'fixture'})
    monkeypatch.setattr(compatibility, 'native_rpc', unreadable)
    result = capacity.refresh(h.home)
    assert result['status'] == 'unavailable' and result['windows'] == []
    assert 'unsuccessful' in result['message'] and 'private filesystem' not in json.dumps(result)


def test_manager_disposition_does_not_resurrect_a_materially_revised_plan(setup):
    h, _, key = setup
    h.next(*key, ScriptedBackend(), approve)
    issued = {k: v for k, v in finding('PR-X').items()
              if k in {'id', 'kind', 'evidence', 'impact', 'recommendation', 'paths'}}
    h.next(*key, ScriptedBackend({'outcome': 'changes-required', 'artifacts': {'plan-review.md': 'Material recommendation'},
                                 'findings': [issued], 'resolved': []}), approve)
    h.add_direction(*key, 'scope', 'Manager commissions a different outcome requiring a new plan')
    h.decide(*key, 'PR-X', 'accept-risk', 'Old recommendation no longer applies')
    assert h.state(*key)[1]['stage'] == 'planning'
    with pytest.raises(HarnessError, match='awaiting plan review'):
        h.plan_bypass_preview(*key)


def test_manager_disposition_ui_and_cli_share_explicit_semantics(setup, monkeypatch):
    from engineering_harness.web import create_app
    from engineering_harness.cli import main
    h, _, key = setup
    root, _ = review_state(h, key)
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    call_ui(app, 'action', {'action': 'decide', 'finding': 'PR-002', 'decision': 'reject',
                           'addresses_blocking': 'yes', 'reason': 'Additional infrastructure is unnecessary within current scope'}, **params)
    assert h.plan_bypass_preview(*key)
    # CLI records a new explicit tradeoff decision through the same controller.
    assert main(['--home', str(h.home), 'activity', 'decide', key[0], key[2], 'PR-002',
                 '--decision', 'accept-risk', '--reason', 'Compatibility limit explicitly accepted for this release']) == 0
    state = h.state(*key)[1]
    assert state['findings'][1]['decision'] == 'accept-risk' and state['findings'][1]['status'] == 'open'
    assert len([d for d in state['decisions'] if d.get('id') == 'PR-002']) == 2


def unsuccessful_implementation(native, monkeypatch, outcome='cancelled'):
    """Disposable pending-22 structure, including no final specialist response."""
    from engineering_harness import execution as native_execution
    h, repo, key, Fake, _ = native
    h.next(*key, Fake(), approve)
    h.next(*key, Fake(), approve)
    root, state = h.state(*key)
    state['git_preparation'] = {'branch': state['expected_snapshot']['branch'], 'initialised': False}
    state['findings'] = [finding('PR-001', status='resolved', resolution_run='original'),
                         finding('PR-002', status='resolved', resolution_run='review')]
    h.save(root, state)
    execution = {'outcome': outcome, 'cleanup_complete': True, 'exit_code': None, 'usage': None,
                 'seconds': 280.87, 'events': [{'type': 'error', 'seconds': 39.969}]}
    monkeypatch.setattr(native_execution, 'supervise', lambda *args, **kwargs: copy.deepcopy(execution))
    with pytest.raises(HarnessError, match=outcome):
        h.next(*key, Fake(), approve)
    return h, repo, key, Fake


@pytest.mark.parametrize('outcome', ['cancelled', 'timeout', 'provider-failure', 'transport-failure',
                                    'unexpected-exit', 'authentication', 'configuration',
                                    'configuration-mismatch', 'invalid-events', 'incomplete-events', 'output-limit'])
def test_oa13_unsuccessful_write_recovers_only_after_manager_approval(native, monkeypatch, outcome):
    from engineering_harness.web import create_app
    h, _, key, Fake = unsuccessful_implementation(native, monkeypatch, outcome)
    root, before = h.state(*key)
    assert before['status'] == 'blocked' and not before['reconciliation_required']
    run = root / 'evidence/runs' / before['active_run']
    assert not (run / 'result.json').exists()
    evidence = {str(p.relative_to(run)): p.read_bytes() for p in run.rglob('*') if p.is_file()}
    preview = h.response_recovery_preview(*key)
    assert preview['outcome'] == {'controller': 'provider-or-transport', 'transport': outcome, 'engineering': None}
    assert h.state(*key)[1] == before  # Preview grants nothing.
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    page = call_ui(app, 'preview', {'action': 'recover-response'}, **params).body.decode()
    token = re.search(r'name="ticket" value="([^"]+)"', page)[1]
    with pytest.raises(HarnessError, match='Explicit approval'):
        call_ui(app, 'approve', {'ticket': token, 'reason': 'Reviewed stopped execution'}, **params)
    # A rejected approval consumes the ticket; review again.
    page = call_ui(app, 'preview', {'action': 'recover-response'}, **params).body.decode()
    token = re.search(r'name="ticket" value="([^"]+)"', page)[1]
    call_ui(app, 'approve', {'ticket': token, 'approval': 'APPROVE', 'reason': 'Verified unchanged execution'}, **params)
    _, after = h.state(*key)
    assert after['status'] == 'awaiting' and after['stage'] == 'implementation'
    for field in ('findings', 'artifacts', 'plan_reviewed', 'plan_binding', 'git_preparation',
                  'runs', 'scope', 'expected_snapshot', 'expected_native_snapshot'):
        assert after.get(field) == before.get(field)
    assert h.preview(*key, Fake())['stage'] == 'implementation'
    assert not h.next(*key, Fake(), lambda _: False)
    assert len(h.state(*key)[1]['runs']) == len(before['runs'])
    assert evidence == {str(p.relative_to(run)): p.read_bytes() for p in run.rglob('*') if p.is_file()}


@pytest.mark.parametrize('incident', ['unknown-cleanup', 'live-process', 'unapproved', 'source', 'git',
                                     'observation', 'outcome', 'request', 'process', 'report', 'changed'])
def test_oa13_legacy_cancelled_recovery_rejects_unverified_state(native, monkeypatch, incident):
    from engineering_harness.storage import write_json
    from engineering_harness import workflow
    h, repo, key, _ = unsuccessful_implementation(native, monkeypatch)
    root, state = h.state(*key)
    state['reconciliation_required'] = True  # Existing pending-22 predates correction.
    state.pop('response_recovery_run', None)
    run = root / 'evidence/runs' / state['active_run']
    if incident == 'unapproved':
        state['decisions'] = []
    elif incident == 'process':
        state['process_hash'] = 'changed-process'
    elif incident == 'report':
        (root / state['artifacts']['implementation-plan.md']['path']).write_text('tampered report')
    elif incident == 'source':
        (repo / 'demo.py').write_text('unapproved change')
    elif incident == 'live-process':
        write_json(run / 'transport/process.json', {'pid': 123, 'start': 'synthetic'})
        monkeypatch.setattr(workflow, 'same_process', lambda _: True)
    else:
        name, field, value = {
            'unknown-cleanup': ('execution.json', 'cleanup_complete', False),
            'git': ('changes.json', 'git_unchanged', False),
            'observation': ('repository-after.json', 'files', {}),
            'changed': ('changes.json', 'changes', [{'path': 'demo.py'}]),
            'outcome': ('outcome.json', 'transport', 'provider-failure'),
            'request': ('request.json', 'authority', 'read-only'),
        }[incident]
        data = read_json(run / name); data[field] = value; write_json(run / name, data)
    h.save(root, state)
    with pytest.raises(HarnessError):
        h.response_recovery_preview(*key)
    assert h.state(*key)[1]['status'] == 'blocked'


def test_oa13_existing_cancelled_activity_can_preview_without_mandatory_replan(native, monkeypatch):
    from engineering_harness.web import create_app
    h, _, key, _ = unsuccessful_implementation(native, monkeypatch)
    root, state = h.state(*key)
    state['reconciliation_required'] = True
    state.pop('response_recovery_run', None)
    h.save(root, state)
    preview = h.response_recovery_preview(*key)
    assert preview['stage'] == 'implementation'
    params = dict(zip(('project', 'kind', 'activity'), key))
    page = call_ui(create_app(h.home, ROOT), 'activity_view', **params).body.decode()
    assert 'Review recovery of current stage' in page
    assert 'Resume and replan remain blocked until it is confirmed' not in page
    assert 'For a safely stopped, unchanged unsuccessful invocation' in page


def test_oa14_completed_error_diagnostics_render_escaped_with_transport_state(native):
    from engineering_harness.web import create_app
    h, _, key, Fake, fake = native
    fake.write_text(fake.read_text().split("print(json.dumps({'type':'turn.completed'")[0] + "\nprint(json.dumps({'type':'error','message':'<stream reset>','code':'stream_closed'}))\nprint(json.dumps({'type':'turn.failed','error':{'message':'Provider ended turn','category':'stream'}}))\n")
    with pytest.raises(HarnessError, match='provider-failure'):
        h.next(*key, Fake(), approve)
    root, state = h.state(*key)
    execution = read_json(root / 'evidence/runs' / state['active_run'] / 'execution.json')
    assert execution['events'][-2]['error']['message'] == '<stream reset>'
    assert execution['events'][-1]['error']['terminal'] is True
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    page = call_ui(app, 'activity_view', **params).body.decode()
    assert '&lt;stream reset&gt;' in page and '<stream reset>' not in page
    assert 'stream_closed' in page and 'Provider ended turn' in page
    assert 'provider terminal: Unknown' in page and 'provider terminal: True' in page
    assert 'An error report alone does not establish process termination' in page
    assert 'Provider failure' in page
