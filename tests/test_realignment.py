"""Exercise the controller and local Git with disposable projects and a trusted fake."""
import base64

import pytest

from conftest import ROOT, approve, call_ui, create
from test_activation import activated
from test_execution import native
from engineering_harness import compatibility as cp
from engineering_harness.repository import git_read
from engineering_harness.storage import HarnessError, read_json
from engineering_harness.workflow import load_backend


@pytest.fixture
def factory_provider(activated, monkeypatch):
    h, _, _, fake = activated
    fake.write_text(fake.read_text().replace(
        "if req['stage']=='planning': result['scope']=['demo.py']",
        """if req['stage']=='planning':
 result.update(scope=['demo.py'] if Path('demo.py').exists() else [],scope_roots=['src'],adopted_paths=['demo.py'] if 'demo.py' in req['owner_paths'] else [])
if req['stage']=='implementation':
 assert req['allow_local_validation']
 if Path('demo.py').exists(): Path('demo.py').write_text('value = 2\\n')
 Path('src').mkdir(exist_ok=True)
 Path('src/app.py').write_text('def answer(): return 42\\n')
if req['stage'] in {'independent-review','acceptance'}:
 delivery=Path(req['delivery_source'])
 assert (delivery/'src/app.py').exists()
 assert not (delivery/'private-notes.txt').exists()
 assert not (delivery/'staged-notes.txt').exists()
 assert not (delivery/'.git').exists()
 if Path('demo.py').exists(): assert (delivery/'demo.py').read_text() == 'value = 2\\n'
if req['stage']=='correction': Path('src/app.py').write_text('def answer(): return 43\\n')
if req['stage']=='acceptance': result['resolved']=[f['id'] for f in req['findings'] if f['decision']=='approve']
if req['stage']=='clarification':
 result['artifacts']['explanation.md']='Answer for '+req['question']['text']
for i,arg in enumerate(args):
 if arg=='--image': assert Path(args[i+1]).read_bytes().startswith((bytes.fromhex('89504e470d0a1a0a'),bytes.fromhex('ffd8ff')))
""").replace("if req['stage']=='implementation': Path('demo.py').write_text('value = 2\\n')\n", ''))
    monkeypatch.setattr(cp, 'run_checks', lambda *_: [{'name': 'base', 'result': 'passed', 'detail': 'Trusted fake'}])
    monkeypatch.setattr(cp, 'target_write_checks', lambda identity, root, target: [
        {'name': 'target-write-profile', 'result': 'passed', 'detail': 'Trusted fake', 'target_layout': cp.target_write_layout(target)}])
    evidence = cp.assess(h.home)
    cp.accept(h.home, evidence['id'], 'Synthetic base acceptance')
    return h


@pytest.mark.parametrize('existing', [False, True])
def test_review_prepare_verify_and_commit_exact_delivery(factory_provider, tmp_path, existing):
    h = factory_provider
    repo = tmp_path / 'delivery'
    if existing:
        create(repo)
        (repo / 'demo.py').write_text('value = 1\n')
        (repo / 'staged-notes.txt').write_text('personal\n')
        git_read(repo, 'add', '--', 'staged-notes.txt')
    else:
        repo.mkdir()
    (repo / 'private-notes.txt').write_text('private\n')
    h.register('delivery', repo)
    key = ('delivery', 'engineering', 'answer')
    h.create(*key, ROOT / 'examples/requirements.md')
    native = load_backend('codex')
    request = h.preview(*key, native, budget=600)
    assert request['timeout_seconds'] == 600
    if existing:
        assert request['snapshot']['head']
    else:
        assert request['snapshot']['git_initialised'] is False
        assert str(repo / '.git') not in request['execution']['configuration']['overrides']['permissions']['factory-role']['filesystem']
    assert request['authority'] == 'read-only'
    assert h.next(*key, native, approve)
    assert h.next(*key, native, approve)
    assert (repo / '.git').exists() is existing
    with pytest.raises(HarnessError, match='Git preparation'):
        h.preview(*key, native)
    proposal = h.git_preview(*key, 'prepare-git')
    with pytest.raises(HarnessError, match='stale'):
        h.git_action(*key, 'prepare-git', 'stale')
    h.git_action(*key, 'prepare-git', proposal['digest'])
    assert git_read(repo, 'symbolic-ref', '--short', 'HEAD').strip() == b'factory/answer'
    with pytest.raises(HarnessError, match='Target-specific'):
        h.preview(*key, native)
    assessment = cp.assess(h.home, str(repo))
    cp.accept(h.home, assessment['id'], 'Synthetic write acceptance', str(repo))
    assert cp.status(h.home)['status'] == 'approved'
    assert h.next(*key, native, approve)
    assert h.next(*key, native, approve)
    h.owner_finding(*key, 'I expected 43', 'Incorrect result', 'Return 43', ['src/app.py'], 'blocker')
    finding = h.state(*key)[1]['findings'][0]
    h.decide(*key, finding['id'], 'approve')
    assert h.next(*key, native, approve)
    assert h.next(*key, native, approve)
    root, state = h.state(*key)
    assert state['status'] == 'ready-to-close'
    assert {'validation.md', 'inspection.md'} <= state['artifacts'].keys()
    report = read_json(root / 'evidence/runs' / state['runs'][-1]['id'] / 'request.json')
    assert sorted(report['delivery_paths']) == (['demo.py', 'src/app.py'] if existing else ['src/app.py'])
    assert not (root / 'evidence/runs' / state['runs'][-1]['id'] / 'transport/scratch/delivery-source').exists()
    options = dict(message='Deliver answer', author_name='Fixture author', author_email='fixture@example.invalid')
    with pytest.raises(HarnessError, match='accepted'):
        h.git_preview(*key, 'commit', **options)
    h.close(*key, 'Accepted delivery fixture')
    plan = h.git_preview(*key, 'commit', **options)
    assert plan['paths'] == report['delivery_paths']
    assert '43' in (repo / 'src/app.py').read_text()
    h.git_action(*key, 'commit', plan['digest'], **options)
    assert git_read(repo, 'show', 'HEAD:src/app.py') == b'def answer(): return 43\n'
    tree = git_read(repo, 'ls-tree', '-r', '--name-only', 'HEAD').decode().splitlines()
    assert 'private-notes.txt' not in tree and 'staged-notes.txt' not in tree
    assert (repo / 'private-notes.txt').read_text() == 'private\n'
    if existing:
        assert git_read(repo, 'show', ':staged-notes.txt') == b'personal\n'
        assert git_read(repo, 'show', 'HEAD:demo.py') == b'value = 2\n'
        assert git_read(repo, 'show', 'main:demo.py') != b'value = 2\n'


def test_direction_question_and_views_preserve_workflow(factory_provider, tmp_path):
    h = factory_provider
    repo = tmp_path / 'questions'
    repo.mkdir()
    h.register('questions', repo)
    key = ('questions', 'engineering', 'review')
    h.create(*key, ROOT / 'examples/requirements.md')
    native = load_backend('codex')
    assert h.next(*key, native, approve)
    assert h.next(*key, native, approve)
    root, before = h.state(*key)
    question = {'text': 'Why use this approach?', 'anchor': 'Design',
                'document': before['artifacts']['implementation-plan.md']['path'],
                'revision': before['artifacts']['implementation-plan.md']['sha256']}
    assert not h.next(*key, native, lambda _: False, question=question)
    assert h.next(*key, native, approve, question=question)
    after = h.state(*key)[1]
    for field in ('stage', 'status', 'artifacts', 'revision', 'plan_binding', 'findings', 'expected_snapshot'):
        assert after[field] == before[field]
    follow_up = h.preview(*key, native, question={'text': 'Show the implications'})
    assert 'Why use this approach?' in follow_up['question']['earlier_exchanges'][0]['answer']
    h.add_direction(*key, 'future', 'Possible export feature')
    assert h.state(*key)[1]['plan_binding'] == before['plan_binding']
    screenshot = base64.b64encode(bytes.fromhex('89504e470d0a1a0a') + b'disposable fixture').decode()
    h.add_direction(*key, 'scope', 'Add a reviewed display', filename='example.png', encoded=screenshot)
    changed = h.state(*key)[1]
    assert changed['stage'] == 'planning' and not changed['plan_reviewed']
    assert changed['artifacts'] == before['artifacts']
    assert changed['revision'] == before['revision']
    request = h.preview(*key, native)
    assert [item['text'] for item in request['direction']] == ['Add a reviewed display']
    assert request['document_visuals'][0]['sha256'] == changed['direction'][-1]['documents'][0]['sha256']
    assert h.next(*key, native, approve)
    from engineering_harness.web import create_app
    app = create_app(h.home, ROOT)
    html = call_ui(app, 'activity_view', **dict(zip(('project', 'kind', 'activity'), key))).body.decode()
    assert all(text in html for text in ('Ask the Factory', 'Clarification exchanges', 'Provide direction', 'example.png'))
    assert (root / after['clarifications'][0]['answer']).is_file()


def test_preparation_interruption_has_explicit_read_only_recovery(factory_provider, tmp_path, monkeypatch):
    from engineering_harness import workflow
    h = factory_provider
    repo = tmp_path / 'recovery'
    repo.mkdir()
    h.register('recovery', repo)
    key = ('recovery', 'engineering', 'example')
    h.create(*key, ROOT / 'examples/requirements.md')
    native = load_backend('codex')
    assert h.next(*key, native, approve)
    assert h.next(*key, native, approve)
    real_prepare = workflow.prepare_git

    def interrupted(*args, **kwargs):
        real_prepare(*args, **kwargs)
        raise OSError('Synthetic interruption after Git preparation')

    monkeypatch.setattr(workflow, 'prepare_git', interrupted)
    preview = h.git_preview(*key, 'prepare-git')
    with pytest.raises(HarnessError, match='Synthetic interruption'):
        h.git_action(*key, 'prepare-git', preview['digest'])
    root, state = h.state(*key)
    original = state['git_operation_pending']
    with pytest.raises(HarnessError, match='pending Git operation'):
        h.preview(*key, native)
    assert git_read(repo, 'symbolic-ref', '--short', 'HEAD').strip() == b'factory/example'
    recovery = h.git_preview(*key, 'confirm-git-state')
    assert recovery['recovered']['prepared']
    h.git_action(*key, 'confirm-git-state', recovery['digest'])
    assert 'git_operation_pending' not in h.state(*key)[1]
    assert (root / original).is_file()
    assert h.state(*key)[1]['stage'] == 'implementation'


def test_git_unavailable_allows_assessment_but_blocks_preparation(factory_provider, tmp_path, monkeypatch):
    from engineering_harness import repository
    h = factory_provider
    repo = tmp_path / 'unprepared'
    repo.mkdir()
    monkeypatch.setattr(repository, 'GIT', None)
    h.register('unprepared', repo)
    key = ('unprepared', 'engineering', 'example')
    h.create(*key, ROOT / 'examples/requirements.md')
    native = load_backend('codex')
    assert h.preview(*key, native)['snapshot']['git_available'] is False
    assert h.next(*key, native, approve)
    assert h.next(*key, native, approve)
    with pytest.raises(HarnessError, match='Install it locally'):
        h.git_preview(*key, 'prepare-git')
    assert not (repo / '.git').exists()
