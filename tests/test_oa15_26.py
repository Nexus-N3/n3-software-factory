"""Operational acceptance regressions, using disposable controller fixtures only."""
import pytest
import html
import json
import re
import shlex
from engineering_harness.backends import ScriptedBackend, CodexBackend, validate_response_schema
from engineering_harness.storage import HarnessError, digest, read_json, sha
from engineering_harness.repository import direct_snapshot, git_read
from engineering_harness.web import create_app, document_pages, markdown, reports, document_assurance
from conftest import ROOT, approve, call_ui, advance, create


def params(key):
    return dict(zip(('project', 'kind', 'activity'), key))


def page(h, key, **options):
    return call_ui(create_app(h.home, ROOT), 'activity_view', **params(key), **options).body.decode()


def manager_accept(h, key):
    proposal = h.review_bypass_preview(*key)
    h.bypass_review(*key, proposal['digest'], 'I reviewed this exact revision personally')


def documentation(h, backend, name='docs'):
    key = ('demo', 'documentation', name)
    h.create(*key, objective='Document this project')
    h.next(*key, backend, approve)
    manager_accept(h, key)
    h.close(*key, 'Accept these deliverables')
    return key


def test_revision_direction_reaches_specialist(setup, backend):
    h, _, _ = setup
    key = ('demo', 'operational-guidance', 'revision')
    h.create(*key, objective='Explain the CLI')
    h.next(*key, backend, approve)
    h.replan(*key, 'Use dataset samples/fish.csv; exit status 2 means invalid input.')
    request = h.preview(*key, backend)
    assert request['direction'][-1]['text'] == 'Use dataset samples/fish.csv; exit status 2 means invalid input.'


def test_provenance_does_not_accumulate(setup):
    h, _, _ = setup
    key = ('demo', 'operational-guidance', 'markers')
    h.create(*key, objective='Explain')
    marker = '<!-- Codex output; owner acceptance required. -->'
    specialist = ScriptedBackend({'outcome': 'completed', 'artifacts': {'guide.md': marker + '\n' + marker + '\n# Guide'}})
    h.next(*key, specialist, approve)
    root, state = h.state(*key)
    content = (root / state['artifacts']['guide.md']['path']).read_text()
    assert content.count(marker) <= 1
    raw = read_json(root / 'evidence/runs' / state['runs'][-1]['id'] / 'result.json')
    assert raw['artifacts']['guide.md'].count(marker) == 2


def test_initial_edit_invalidates_preview_and_seals_exact_attachments(setup, backend):
    h, _, key = setup
    old = h.preview(*key, backend)
    root, state = h.state(*key)
    original = (root / 'requirements-history/r001.md').read_bytes()
    h.edit_initial(*key, 'Corrected brief', state['approval_version'], documents=[('facts.md', b'Known CLI facts')])
    current = h.preview(*key, backend)
    assert current['objective'] == 'Corrected brief'
    assert current['input_documents'][-1]['text'] == 'Known CLI facts'
    assert old['digest'] != current['digest']
    assert (root / 'requirements-history/r001.md').read_bytes() == original
    assert not h.next(*key, backend, lambda req: req['digest'] == old['digest'])
    h.next(*key, backend, approve)
    root, state = h.state(*key)
    request = read_json(root / 'evidence/runs' / state['runs'][0]['id'] / 'request.json')
    assert request['digest'] == current['digest']
    assert not state['initial_draft']
    assert request['objective'] == 'Corrected brief'
    with pytest.raises(HarnessError, match='uncommissioned'):
        h.edit_initial(*key, 'Too late', state['approval_version'])


@pytest.mark.parametrize('kind,artifact', [('operational-guidance', 'guide.md'), ('documentation', 'guide.md'), ('engineering', 'implementation-plan.md')])
def test_clarification_answers_reach_exact_subsequent_specialist(setup, kind, artifact):
    h, repo, _ = setup
    key = ('demo', kind, 'clarify')
    h.create(*key, objective='Explain the CLI')
    names = {'operational-guidance': ['guide.md'], 'documentation': ['guide.md', 'tutorial.md', 'example.md'],
             'engineering': ['assessment.md', 'implementation-plan.md']}[kind]
    script = {'outcome': 'needs-clarification', 'artifacts': {name: '# Questions\nWhich dataset? What exit status?' for name in names}}
    if kind == 'engineering':
        script['scope'] = []
    h.next(*key, ScriptedBackend(script), approve)
    root, before = h.state(*key)
    assert before['status'] == 'blocked'
    assert 'Respond to clarification' in page(h, key)
    answer = 'Use samples/fish.csv. Exit status 2 means invalid input.\nPreserve this line exactly.'
    h.respond_to_clarification(*key, answer, before['approval_version'], documents=[('answer.md', b'Additional exact context')])
    preview = h.preview(*key, ScriptedBackend())
    assert preview['objective'] == 'Explain the CLI'
    assert preview['revision'] == before['revision']
    assert preview['direction'][-1]['text'] == answer
    assert preview['direction'][-1]['run'] == before['runs'][-1]['id']
    assert preview['direction'][-1]['documents'][0]['text'] == 'Additional exact context'
    assert before['artifacts'][artifact] == h.state(*key)[1]['artifacts'][artifact]
    class ObservingSpecialist(ScriptedBackend):
        def run(self, req):
            assert req['direction'][-1]['text'] == answer
            assert req['authority'] == ('context-only' if kind == 'operational-guidance' else 'read-only')
            return super().run(req)
    h.next(*key, ObservingSpecialist(), approve)
    assert len(h.state(*key)[1]['runs']) == 2
    assert direct_snapshot(repo)['head'] == before['expected_snapshot']['head'] if before['expected_snapshot'] else True


def test_manager_edit_preserves_history_and_requires_current_review(setup, backend):
    h, _, _ = setup
    key = documentation(h, backend)
    root, state = h.state(*key)
    prior = dict(state['artifacts']['guide.md'])
    original = (root / prior['path']).read_bytes()
    h.edit_document(*key, 'guide.md', '# Manager corrected guide\n\nUse the exact CLI.', prior['sha256'])
    _, state = h.state(*key)
    assert state['status'] == 'awaiting' and state['stage'] == 'doc-review'
    assert state['artifacts']['guide.md']['author'] == 'Manager'
    assert (root / prior['path']).read_bytes() == original
    rendered = page(h, key, report=digest(state['artifacts']['guide.md']['path']))
    assert 'Review outstanding' in rendered and 'Compare document revisions' in rendered
    with pytest.raises(HarnessError, match='Not ready'):
        h.close(*key, 'Cannot inherit old review')
    manager_accept(h, key)
    h.close(*key, 'Accept the new revision')
    assert len(h.state(*key)[1]['runs']) == 1
    assert h.state(*key)[1]['accepted_deliverables']['guide.md']['sha256'] != prior['sha256']
    h.replan(*key, 'Specialist revision after Manager edit')
    h.next(*key, backend, approve)
    _, state = h.state(*key)
    revisions = [d for d in reports(root, state) if d['logical'] == 'guide.md']
    assert revisions[-1]['path'] == state['artifacts']['guide.md']['path']
    assert len(revisions) == 3


def test_document_pagination_preserves_bytes_and_literal_blocks(setup):
    h, _, _ = setup
    code = '```python\n' + 'print(42)\n' * 1800 + '```\n'
    table = '| A | B |\n|---|---|\n' + '| x | y |\n' * 1100
    text = '# Long guide\n\n' + ''.join(f'## Section {n}\n\n' + 'Text. ' * 1600 + '\n\n' for n in range(4)) + code + '\n' + table
    pages = document_pages(text)
    assert len(pages) > 3 and ''.join(pages) == text
    assert any(code in p for p in pages) and any(table in p for p in pages)
    assert document_pages('# Short\n\nOne paragraph') == ['# Short\n\nOne paragraph']
    key = ('demo', 'operational-guidance', 'long-guide')
    h.create(*key, objective='Explain')
    h.next(*key, ScriptedBackend({'outcome':'completed', 'artifacts':{'guide.md': text}}), approve)
    root, state = h.state(*key)
    path = root / state['artifacts']['guide.md']['path']
    before = path.read_bytes()
    rendered = page(h, key, document_page=2)
    assert 'Previous page' in rendered and 'Next page' in rendered and 'Page 2 of' in rendered
    assert sha(path.read_bytes()) == sha(before) == state['artifacts']['guide.md']['sha256']


def test_exact_project_context_selection_survives_source_revision(setup, backend):
    h, _, _ = setup
    docs = documentation(h, backend)
    key = ('demo', 'operational-guidance', 'reuse')
    h.create(*key, objective='Use established CLI details')
    selection = next(d for d in h.project_documents('demo') if d['activity'] == docs[2] and d['name'] == 'guide.md')
    prior = h.preview(*key, backend)
    h.select_project_documents(*key, [selection['id']], h.state(*key)[1]['approval_version'])
    request = h.preview(*key, backend)
    assert request['repo'] is None and request['authority'] == 'context-only'
    assert request['digest'] != prior['digest']
    assert request['input_documents'][-1]['path'] == selection['path']
    assert request['input_documents'][-1]['sha256'] == selection['sha256']
    h.edit_document(*docs, 'guide.md', '# Updated source guide', selection['sha256'])
    assert h.preview(*key, backend)['input_documents'][-1] == request['input_documents'][-1]
    with pytest.raises(HarnessError, match='sixteen'):
        h.select_project_documents(*key, ['foreign-document'], h.state(*key)[1]['approval_version'])


def test_explicit_document_delivery_and_commit_on_nonfixture_registration(setup, backend):
    h, repo, _ = setup
    # Production registration, still a disposable test repository.
    profile_path = h.project_dir('demo') / 'project.json'
    from engineering_harness.storage import write_json
    profile = h.profile('demo')
    profile['fixture'] = False
    write_json(profile_path, profile)
    (repo / 'owner-notes.txt').write_text('Unrelated staged owner work')
    git_read(repo, 'add', '--', 'owner-notes.txt')
    owner_index = direct_snapshot(repo)['index']['owner-notes.txt']
    key = documentation(h, backend)
    root, state = h.state(*key)
    raw = (root / state['artifacts']['guide.md']['path']).read_bytes()
    mapping = {'guide.md': 'manual/usage.md'}
    before = direct_snapshot(repo)
    assert not h.transfer('demo', key[2], mapping, lambda req: False)
    assert direct_snapshot(repo) == before
    assert h.transfer('demo', key[2], mapping, approve)
    assert (repo / 'manual/usage.md').read_bytes() == raw
    assert (root / state['artifacts']['guide.md']['path']).read_bytes() == raw
    options = dict(message='Deliver accepted manual', author_name='Fixture author', author_email='fixture@example.invalid')
    proposal = h.git_preview(*key, 'commit', **options)
    assert proposal['paths'] == ['manual/usage.md']
    with pytest.raises(HarnessError, match='stale'):
        h.git_action(*key, 'commit', 'obsolete-digest', **options)
    h.git_action(*key, 'commit', proposal['digest'], **options)
    assert git_read(repo, 'show', 'HEAD:manual/usage.md') == raw
    assert git_read(repo, 'diff-tree', '--no-commit-id', '--name-only', '-r', 'HEAD').strip() == b'manual/usage.md'
    assert h.state(*key)[1]['delivery_commit']
    assert direct_snapshot(repo)['index']['owner-notes.txt'] == owner_index
    assert git_read(repo, 'ls-tree', '--name-only', 'HEAD', '--', 'owner-notes.txt') == b''
    assert len(h.state(*key)[1]['runs']) == 1


@pytest.mark.parametrize('destination', ['../escape.md', '/tmp/escape.md', '.git/config.md', '.aws/credentials.md', 'README.md'])
def test_document_delivery_rejects_unsafe_or_existing_paths(setup, backend, destination):
    h, repo, _ = setup
    key = documentation(h, backend)
    before = direct_snapshot(repo)
    with pytest.raises(HarnessError):
        h.transfer('demo', key[2], {'guide.md': destination}, approve)
    assert direct_snapshot(repo) == before


def test_document_delivery_rejects_symlink_and_stale_preview(setup, backend, tmp_path):
    h, repo, _ = setup
    (repo / 'manual').symlink_to(tmp_path, target_is_directory=True)
    # Snapshot refuses links when commissioning too, so introduce it after acceptance.
    (repo / 'manual').unlink()
    key = documentation(h, backend)
    (repo / 'manual').symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(HarnessError):
        h.transfer('demo', key[2], {'guide.md': 'manual/escape.md'}, approve)
    assert not (tmp_path / 'escape.md').exists()
    (repo / 'manual').unlink()
    def stale(req):
        (repo / 'unrelated.txt').write_text('external drift')
        return True
    with pytest.raises(HarnessError, match='drift'):
        h.transfer('demo', key[2], {'guide.md': 'docs/guide.md'}, stale)
    assert not (repo / 'docs/guide.md').exists()


def test_owner_path_schema_constrains_adoption_without_redefining_scope():
    request = {'stage':'planning', 'engineering_autonomy':True, 'outputs':['assessment.md','implementation-plan.md'],
               'transitions':{'completed':'plan-review'}, 'owner_paths':[]}
    result = {'outcome':'completed','artifacts':{'assessment.md':'Assessment','implementation-plan.md':'Plan'},
              'scope':['committed.py'],'scope_roots':[],'adopted_paths':[],'findings':[],'resolved':[],
              'proposed_test_commands':[],'summary':'Ready'}
    validate_response_schema(result, CodexBackend.candidate_schema(request))
    result['adopted_paths'] = ['committed.py']
    with pytest.raises(HarnessError):
        validate_response_schema(result, CodexBackend.candidate_schema(request))
    request['owner_paths'] = ['dirty.py']
    result['adopted_paths'] = ['dirty.py']
    validate_response_schema(result, CodexBackend.candidate_schema(request))
    result['adopted_paths'] = ['committed.py']
    with pytest.raises(HarnessError, match='enum'):
        validate_response_schema(result, CodexBackend.candidate_schema(request))


def test_provenance_renderer_preserves_literal_examples():
    marker = '<!-- Codex output; owner acceptance required. -->'
    content = marker + '\n\n# Guide\n\n' + marker + '\n\n```html\n' + marker + '\n```\n\n<!-- legitimate note -->'
    rendered = str(markdown(content))
    assert rendered.count('Codex output; owner acceptance required.') == 1
    assert 'legitimate note' in rendered
    assert '<!--' not in rendered


def test_manager_review_cannot_dispose_blockers_or_bypass_integrity(setup, backend):
    h, repo, key = setup
    advance(h, key, backend, 4)
    with pytest.raises(HarnessError, match='disposition'):
        h.review_bypass_preview(*key)
    h.decide(*key, 'DEMO-01', 'accept-risk', 'I accept the known regression implications')
    h.decide(*key, 'DEMO-02', 'defer', 'Optional future work')
    h.proceed(*key, 'No additional changes')
    proposal = h.review_bypass_preview(*key)
    (repo / 'demo.py').write_text('Unexpected source drift')
    with pytest.raises(HarnessError, match='changed'):
        h.bypass_review(*key, proposal['digest'], 'Cannot bypass drift')


def test_practical_views_display_registered_quoted_repository(setup, backend, tmp_path):
    h, _, _ = setup
    repo = create(tmp_path / "Owner's repository with spaces")
    h.register('quoted', repo, fixture=True)
    key = ('quoted', 'engineering', 'practical')
    h.create(*key, objective='Make a small change')
    advance(h, key, backend, 3)
    root, state = h.state(*key)
    for name in ('validation.md', 'inspection.md'):
        rendered = page(h, key, report=digest(state['artifacts'][name]['path']))
        assert str(repo) in html.unescape(rendered)
        assert 'cd ' + shlex.quote(str(repo)) in html.unescape(rendered)
        assert 'Copy working-directory command' in rendered


def test_amended_proposal_supersedes_ticket_and_binds_exact_settings(setup, backend):
    h, _, key = setup
    app = create_app(h.home, ROOT)
    first = call_ui(app, 'preview', {'provider':'simulated'}, **params(key)).body.decode()
    old = re.search(r'name="ticket" value="([^"]+)"', first)[1]
    fields = {'provider':'simulated','manager_direction':'Use the supplied CLI facts',
              'manager_instructions':'Explain the exit statuses in the report', 'reasoning':'high','budget':'600'}
    amended = call_ui(app, 'preview', fields, **params(key)).body.decode()
    token = re.search(r'name="ticket" value="([^"]+)"', amended)[1]
    assert token != old
    assert 'Explain the exit statuses' in amended and 'Regenerate proposed action' in amended
    with pytest.raises(HarnessError, match='Expired'):
        call_ui(app, 'approve', {'ticket':old,'approval':'APPROVE'}, **params(key))
    call_ui(app, 'approve', {'ticket':token,'approval':'APPROVE'}, **params(key))
    app.state.worker['future'].result(timeout=10)
    assert app.state.worker['error'] is None
    root, state = h.state(*key)
    request = read_json(root / 'evidence/runs' / state['runs'][-1]['id'] / 'request.json')
    assert request['reasoning'] == 'high' and request['timeout_seconds'] == 600
    assert request['manager_instructions'] == fields['manager_instructions']
    assert request['direction'][-1]['text'] == fields['manager_direction']
    assert 'Do not' in request['specialist_instructions'] or request['process']


def test_manager_amended_validation_is_not_independently_reviewed(setup, backend):
    h, _, key = setup
    advance(h, key, backend, 2)
    app = create_app(h.home, ROOT)
    fields = {'provider':'simulated','commands':json.dumps(['python -m compileall .']),
              'validation_reason':'Manager reviewed the additional local command'}
    amended = call_ui(app, 'preview', fields, **params(key)).body.decode()
    assert 'Manager-amended validation proposal; commands not independently reviewed' in amended
    request = h.preview(*key, backend)
    assert request['test_commands'] == ['python -m compileall .']
    assert request['validation_provenance']['reviewed']['commands'] == []


def test_guidance_preview_uses_activity_terminology_and_context_authority(setup, backend):
    h, _, _ = setup
    key = ('demo', 'operational-guidance', 'appropriate')
    h.create(*key, objective='Guide a human through the CLI')
    app = create_app(h.home, ROOT)
    preview = call_ui(app, 'preview', {'provider':'simulated'}, **params(key)).body.decode()
    ordinary = preview.split('<summary>Exact approval inputs')[0]
    assert 'Activity objective' in ordinary
    assert 'Engineering readiness' not in ordinary and 'Git preparation:' not in ordinary
    assert 'context only; no repository grant' in ordinary
    h.next(*key, backend, approve)
    h.replan(*key, 'Describe exit statuses')
    assert 'Replanning' not in h.state(*key)[1]['message']


def test_document_editor_preview_export_and_manager_acceptance_routes(setup, backend):
    h, _, _ = setup
    key = documentation(h, backend)
    app = create_app(h.home, ROOT)
    editor = call_ui(app, 'document_edit', **params(key), name='guide.md').body.decode()
    assert 'Save revision' in editor and 'Preview' in editor and 'Cancel' in editor
    root, state = h.state(*key)
    fields = {'action':'preview-document','name':'guide.md','sha':state['artifacts']['guide.md']['sha256'],
              'text':'# Revised by Manager\n\nUseful content'}
    preview = call_ui(app, 'action', fields, **params(key)).body.decode()
    assert '<h1>Revised by Manager</h1>' in preview
    assert h.state(*key)[1]['status'] == 'closed'
    fields['action'] = 'save-document'
    call_ui(app, 'action', fields, **params(key))
    assert h.state(*key)[1]['status'] == 'awaiting'
    decision = call_ui(app, 'preview', {'action':'skip-review'}, **params(key)).body.decode()
    token = re.search(r'name="ticket" value="([^"]+)"', decision)[1]
    call_ui(app, 'approve', {'ticket':token,'approval':'APPROVE','reason':'Personally reviewed the corrected guide'}, **params(key))
    call_ui(app, 'action', {'action':'close','confirmation':'yes','reason':'Accept corrected guide'}, **params(key))
    exported = call_ui(app, 'document_export', **params(key), name='guide.md')
    assert exported.body.decode().endswith(fields['text'])
    assert len(h.state(*key)[1]['runs']) == 1


def test_manager_engineering_review_gates_need_no_specialist_invocations(setup, backend):
    h, _, key = setup
    advance(h, key, backend, 3)
    manager_accept(h, key)
    assert h.state(*key)[1]['stage'] == 'acceptance'
    manager_accept(h, key)
    h.close(*key, 'Manager accepts the simulated workflow')
    root, state = h.state(*key)
    assert state['status'] == 'closed' and len(state['runs']) == 3
    assert len([d for d in state['decisions'] if d['action'] == 'skip-review']) == 2
    closure = (root / state['artifacts']['closure-report.md']['path']).read_text()
    assert 'Simulated results do not establish engineering readiness' in closure
    assert 'Accepted following Manager review' in closure


def test_administrative_replan_rationale_is_distinct_from_revision_instructions(setup, backend):
    h, _, _ = setup
    key = ('demo', 'operational-guidance', 'administrative')
    h.create(*key, objective='Explain the CLI')
    h.next(*key, backend, approve)
    h.replan(*key, 'Administrative decision only', instructions='Explain the invalid-input exit status precisely.')
    request = h.preview(*key, backend)
    assert request['direction'][-1]['text'] == 'Explain the invalid-input exit status precisely.'
    assert 'Administrative decision only' not in json.dumps(request['direction'])
    h.replan(*key, 'Refresh process baseline only', instructions='')
    assert h.preview(*key, backend)['direction'] == request['direction']


@pytest.mark.parametrize('name', ['documentation-review.md', 'closure-report.md', '../evidence.md'])
def test_manager_editor_cannot_modify_reviews_decisions_or_evidence(setup, backend, name):
    h, _, _ = setup
    key = documentation(h, backend)
    with pytest.raises(HarnessError, match='current documentation'):
        h.edit_document(*key, name, '# Forbidden replacement', 'irrelevant')


def test_document_delivery_ui_requires_separate_preview_and_commit_authorisation(setup, backend):
    h, repo, _ = setup
    key = documentation(h, backend)
    app = create_app(h.home, ROOT)
    preview = call_ui(app, 'preview', {'action':'transfer','deliver-guide.md':'yes','destination-guide.md':'docs/howto.md'}, **params(key)).body.decode()
    assert 'New file; no existing file will be overwritten' in preview
    assert not (repo / 'docs/howto.md').exists()
    token = re.search(r'name="ticket" value="([^"]+)"', preview)[1]
    call_ui(app, 'approve', {'ticket':token,'approval':'APPROVE'}, **params(key))
    app.state.worker['future'].result(timeout=10)
    assert app.state.worker['error'] is None
    assert (repo / 'docs/howto.md').exists() and not h.state(*key)[1].get('delivery_commit')
    assert 'Review local documentation commit' in page(h, key)
    assert 'not delivered to repository' in page(h, key)  # other documents remain in Factory storage


def test_exact_assurance_for_legacy_and_identical_manager_revisions(setup, backend):
    h, _, _ = setup
    key = ('demo', 'documentation', 'assurance')
    h.create(*key, objective='Document the CLI')
    advance(h, key, backend, 2)
    root, state = h.state(*key)
    docs = reports(root, state)
    chosen = next(d for d in docs if d['path'] == state['artifacts']['guide.md']['path'])
    state.pop('document_reviews')  # Legacy records rely on retained approved inputs.
    assert document_assurance(root, state, chosen, docs) == 'Independently reviewed'
    h.edit_document(*key, 'guide.md', '# Same Manager text', chosen['sha'])
    h.next(*key, backend, approve)
    _, state = h.state(*key)
    first = state['artifacts']['guide.md']
    h.edit_document(*key, 'guide.md', '# Same Manager text', first['sha256'])
    _, state = h.state(*key)
    assert state['artifacts']['guide.md']['sha256'] == first['sha256']
    docs = reports(root, state)
    chosen = next(d for d in docs if d['path'] == state['artifacts']['guide.md']['path'])
    assert document_assurance(root, state, chosen, docs) == 'Review outstanding'
    h.next(*key, backend, approve)
    _, state = h.state(*key)
    docs = reports(root, state)
    historical = next(d for d in docs if d['path'] == first['path'])
    assert document_assurance(root, state, historical, docs) == 'Independently reviewed'


def test_document_edits_cannot_recover_blocked_clarification(setup):
    h, _, _ = setup
    key = ('demo', 'operational-guidance', 'blocked-edit')
    h.create(*key, objective='Explain the CLI')
    h.next(*key, ScriptedBackend({'outcome':'needs-clarification','artifacts':{'guide.md':'Which CLI?'}}), approve)
    _, state = h.state(*key)
    with pytest.raises(HarnessError, match='current documentation'):
        h.edit_document(*key, 'guide.md', '# New content', state['artifacts']['guide.md']['sha256'])
    assert h.state(*key)[1]['status'] == 'blocked'


def test_pending_document_copy_blocks_commit_even_with_previous_delivery(setup, backend):
    from engineering_harness.storage import write_json
    h, _, _ = setup
    key = documentation(h, backend)
    h.transfer('demo', key[2], {'guide.md':'docs/guide.md'}, approve)
    root, state = h.state(*key)
    state['document_delivery_pending'] = 'evidence/transfers/needs-inspection'
    write_json(root / 'state.json', state)
    with pytest.raises(HarnessError, match='established repository state'):
        h.git_preview(*key, 'commit', message='Must not bypass copy inspection')


def test_manager_plan_revision_preserves_contract_and_requires_new_assurance(setup, backend):
    from conftest import advance
    h, _, key = setup
    advance(h, key, backend, 2)
    root, state = h.state(*key)
    parent = state['artifacts']['implementation-plan.md'].copy()
    prior = (root/parent['path']).read_bytes()
    contract = h.plan_contract(state)
    old = h.preview(*key, backend)
    reviewed = state['reviewed_validation'].copy()
    app = create_app(h.home, ROOT)
    fields = {'name':'implementation-plan.md', 'sha':parent['sha256'], 'text':'# Manager plan\n\nRetain the reviewed scope.'}
    assert 'Structured engineering contract' in call_ui(app, 'document_edit', name=fields['name'], **params(key)).body.decode()
    assert 'Preview · unsaved' in call_ui(app, 'action', {'action':'preview-document', **fields}, **params(key)).body.decode()
    assert (root/parent['path']).read_bytes() == prior
    with pytest.raises(HarnessError, match='structured scope'):
        h.edit_document(*key, fields['name'], fields['text'], parent['sha256'])
    call_ui(app, 'action', {'action':'save-document', 'preserve_contract':'yes', **fields}, **params(key))
    _, amended = h.state(*key)
    record = amended['artifacts']['implementation-plan.md']
    assert record['author'] == 'Manager' and record['parent'] == parent
    assert record['structured_contract'] == contract == h.plan_contract(amended)
    assert amended['stage'] == 'plan-review' and not amended['plan_reviewed'] and amended['plan_binding'] is None
    assert amended['previous_validation_assurance'][-1] == reviewed
    assert len(amended['runs']) == 2 and (root/parent['path']).read_bytes() == prior
    request = h.preview(*key, backend)
    assert 'Manager plan' in request['prior_reports']['implementation-plan.md']
    assert request['digest'] != old['digest']
    with pytest.raises(HarnessError):
        h.edit_document(*key, fields['name'], '# stale', parent['sha256'], preserve_contract=True)
    # Existing Manager acceptance remains separate and can accept only the new plan.
    preview = h.plan_bypass_preview(*key)
    assert preview['plan'] == record and preview['scope'] == contract['scope']
    h.bypass_plan_review(*key, preview['digest'], 'Manager assessed the revised text and unchanged structured contract')
    assert h.state(*key)[1]['stage'] == 'implementation'
    assert h.preview(*key, backend)['allowed_paths'] == contract['scope']
    h.next(*key, backend, approve)
    assert not h.editable_document(h.state(*key)[1], 'implementation-plan.md')


def test_environment_approvals_bind_resources_and_provisioning_continues_stage(setup, backend, tmp_path):
    from engineering_harness.configuration import ENVIRONMENT_DEFAULT, native_configuration
    from conftest import advance
    h, repo, key = setup
    advance(h, key, backend, 2)
    root, before = h.state(*key)
    old_request = h.preview(*key, backend)
    tools = tmp_path/'runtime'
    tools.mkdir()
    tool = tools/'example-runtime'
    tool.write_text('#!/bin/sh\necho fixture\n'); tool.chmod(0o700)
    value = {**ENVIRONMENT_DEFAULT, 'path':[str(tools)], 'tools':['example-runtime'],
             'provisioning_files':['demo.py'], 'provisioning':'Install separately using the project manifest.'}
    h.save_project_environment('demo', value, [str(tools)], 0, 'Approve the fixture runtime')
    request = h.preview(*key, backend)
    assert request['digest'] != old_request['digest']
    assert request['environment_resources']['tools']['example-runtime']['path'] == str(tool)
    configuration = native_configuration({**request, 'stage':'implementation', 'role':'implementer',
        'authority':'scoped-write'}, {'path':'/native/codex'}, tmp_path/'native/scratch', tmp_path/'auth', [str(tools)])
    assert configuration['overrides']['shell_environment_policy']['inherit'] == 'none'
    assert configuration['overrides']['shell_environment_policy']['set']['PATH'].startswith(str(tools)+':')
    assert configuration['overrides']['permissions']['factory-role']['filesystem'][str(tools)] == 'read'
    assert configuration['overrides']['permissions']['factory-role']['network']['enabled'] is False
    with pytest.raises(HarnessError, match='revision'):
        h.save_project_environment('demo', value, [str(tools)], 0, 'Stale save')
    # Explicit human input inside the already reviewed scope; no new planning cycle.
    (repo/'demo.py').write_text('human_provisioning_input = True\n')
    proposal = h.provisioning_preview(*key)
    assert proposal['contents']['demo.py'] == 'human_provisioning_input = True\n'
    h.confirm_provisioning(*key, proposal['digest'], 'Manager inspected exact fixture provisioning input')
    after = h.state(*key)[1]
    assert after['stage'] == before['stage'] == 'implementation'
    assert after['plan_binding'] == before['plan_binding'] and after['artifacts'] == before['artifacts']
    assert after['runs'] == before['runs'] and after['findings'] == before['findings']
    assert h.preview(*key, backend)['stage'] == 'implementation'
    with pytest.raises(HarnessError, match='stale'):
        h.confirm_provisioning(*key, proposal['digest'], 'Cannot reuse the approval')
    (repo/'unreviewed.txt').write_text('outside approved provisioning files')
    with pytest.raises(HarnessError, match='within reviewed scope'):
        h.provisioning_preview(*key)


def test_environment_rejects_sensitive_or_ungranted_locations(setup, tmp_path):
    from engineering_harness.configuration import ENVIRONMENT_DEFAULT
    h, repo, _ = setup
    with pytest.raises(HarnessError, match='read'):
        h.save_project_environment('demo', {**ENVIRONMENT_DEFAULT, 'path':[str(tmp_path)]}, [], 0, 'Unapproved path')
    with pytest.raises(HarnessError, match='protected|repository'):
        h.save_project_environment('demo', ENVIRONMENT_DEFAULT, [str(repo)], 0, 'Repository grant')
    with pytest.raises(HarnessError, match='Invalid'):
        h.save_project_environment('demo', {**ENVIRONMENT_DEFAULT, 'variables':{'NODE_OPTIONS':'--require=private'}}, [], 0, 'Injection')
    with pytest.raises(HarnessError, match='narrow'):
        h.save_project_environment('demo', ENVIRONMENT_DEFAULT, ['/home'], 0, 'Broad grant')
    forbidden = tmp_path/'.ssh'
    forbidden.mkdir()
    with pytest.raises(HarnessError, match='Sensitive'):
        h.save_project_environment('demo', ENVIRONMENT_DEFAULT, [str(forbidden)], 0, 'Sensitive grant')


def test_environment_diagnostic_evidence_is_local_and_becomes_stale(setup, tmp_path, monkeypatch):
    import subprocess
    from engineering_harness import compatibility as cp
    from engineering_harness.configuration import ENVIRONMENT_DEFAULT
    h, _, _ = setup
    folder = tmp_path/'approved-tools'; folder.mkdir()
    tool = folder/'runtime'; tool.write_text('#!/bin/sh\necho one\n'); tool.chmod(0o700)
    value = {**ENVIRONMENT_DEFAULT, 'path':[str(folder)], 'tools':['runtime']}
    h.save_project_environment('demo', value, [str(folder)], 0, 'Fixture resource approval')
    monkeypatch.setattr(cp.config, 'executable_identity', lambda: {'path':'/native/codex'})
    monkeypatch.setattr(cp, 'contract_digest', lambda: 'fixture-contract')
    calls = []
    def run(args, env, cwd):
        calls.append(args)
        assert 'sandbox' in args and 'exec' not in args and 'app-server' not in args
        assert args[-2:] == ['runtime', '--version']
        assert 'PATH='+str(folder)+':/usr/bin:/bin' in args
        return subprocess.CompletedProcess(args, 0, 'fixture-runtime 1\n', '')
    monkeypatch.setattr(cp, '_run', run)
    evidence = h.environment_diagnostics('demo')
    assert len(calls) == 1 and evidence['result'] == 'passed'
    assert cp.environment_status(h, 'demo')['current']
    original = h.project_dir('demo')/'evidence/environment-diagnostics'/evidence['id']/'assessment.json'
    retained = original.read_bytes()
    tool.write_text('#!/bin/sh\necho two\n')
    assert cp.environment_status(h, 'demo')['status'] == 'verification-required'
    assert original.read_bytes() == retained
    h.save_project_environment('demo', value, [str(folder)], 1, 'Confirm in-place resource update')
    assert not cp.environment_status(h, 'demo')['current']
    assert h.state('demo', 'engineering', 'greeting')[1]['runs'] == []


def test_environment_save_rejects_unapproved_request_and_stales_invocation(setup, backend, tmp_path):
    from engineering_harness.configuration import ENVIRONMENT_DEFAULT
    h, _, key = setup
    app = create_app(h.home, ROOT)
    fields = {'project':'demo', 'revision':'0', 'variables':'{}', 'reason':'Fixture approval'}
    with pytest.raises(HarnessError, match='Explicit Manager approval'):
        call_ui(app, 'save_environment', fields)
    def change_during_approval(request):
        call_ui(app, 'save_environment', {**fields, 'approval':'APPROVE'})
        return True
    with pytest.raises(HarnessError, match='stale'):
        h.next(*key, backend, change_during_approval)
    assert h.state(*key)[1]['runs'] == []
    assert (h.project_dir('demo')/'evidence/development-environment').is_dir()
    assert 'Project development environment' in call_ui(app, 'project_settings', project='demo').body.decode()
