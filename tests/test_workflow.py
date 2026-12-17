from pathlib import Path
import pytest
from engineering_harness.backends import ScriptedBackend
from engineering_harness.repository import snapshot
from engineering_harness.storage import HarnessError
from engineering_harness.workflow import Harness
from conftest import ROOT, create, approve, advance


def test_full_engineering_workflow_and_history(setup, backend):
    h, repo, key = setup
    before = snapshot(repo)
    advance(h, key, backend, 4)
    root, state = h.state(*key)
    assert state['stage'] == 'correction' and state['status'] == 'awaiting'
    with pytest.raises(HarnessError, match='Select individual'):
        h.next(*key, backend, approve)
    h.decide(*key, 'DEMO-01', 'approve')
    h.decide(*key, 'DEMO-02', 'defer')
    advance(h, key, backend, 2)
    assert h.state(*key)[1]['status'] == 'ready-to-close'
    h.close(*key, 'Owner accepts simulated evidence only')
    root, s = Harness(h.home, h.process_root).state(*key)
    assert s['status'] == 'closed'
    assert len(s['runs']) == 6 and len({r['id'] for r in s['runs']}) == 6
    assert s['findings'][0]['status'] == 'resolved' and s['findings'][1]['decision'] == 'defer'
    assert (repo / 'demo.py').read_text() == 'def greeting():\n    return "Hello, factory!"\n'
    after = snapshot(repo)
    assert after['head'] == before['head'] and after['index'] == before['index']
    assert after['files']['README.md'] == before['files']['README.md']
    assert (root / s['artifacts']['closure-report.md']['path']).is_file()
    assert len(list((root / 'reports').iterdir())) == 7
    assert all(r['provider'] == 'simulated' and r['usage'] is None for r in s['runs'])


def test_two_repos_context_and_no_registration_change(setup, tmp_path, backend):
    h, repo, key = setup
    other = create(tmp_path / 'second')
    before = snapshot(other)
    h.register('second', other, fixture=True)
    (h.project_dir('second') / 'context' / 'principles.md').write_text('Second project only')
    k = ('second', 'engineering', 'greeting')
    h.create(*k, ROOT / 'examples/requirements.md')
    assert h.preview(*k, backend)['context'] == {'principles.md': 'Second project only'}
    assert h.preview(*key, backend)['context'] == {}
    advance(h, k, backend, 2)
    assert snapshot(other) == before
    assert h.state(*key)[1]['stage'] == 'planning'
    with pytest.raises(HarnessError, match='overlapping'):
        h.register('alias', other)


def test_documentation_revision_transfer_and_staleness(setup, backend):
    h, repo, _ = setup
    key = ('demo', 'documentation', 'guide')
    h.create(*key, ROOT / 'examples/documentation.md')
    before = snapshot(repo)
    advance(h, key, backend, 1)
    root, s = h.state(*key)
    old = root / s['artifacts']['guide.md']['path']
    assert 'greeting()' in old.read_text()
    review = ScriptedBackend({'outcome':'changes-required','artifacts':{'documentation-review.md':'Synthetic unsupported claim'},'findings':[{'id':'DOC-1','kind':'blocker','evidence':'Synthetic unsupported claim','impact':'Misleads user','recommendation':'Clarify','paths':[]}]})
    h.next(*key, review, approve)
    h.decide(*key, 'DOC-1', 'approve')
    advance(h, key, backend, 2)
    assert old.exists()
    assert snapshot(repo) == before
    h.close(*key, 'Accept simulated documentation')
    assert not h.transfer('demo', 'guide', {'guide.md':'docs/guide.md'}, lambda req:False)
    assert not (repo/'docs').exists()
    assert h.transfer('demo', 'guide', {'guide.md':'docs/guide.md'}, approve)
    assert 'greeting()' in (repo/'docs/guide.md').read_text()
    with pytest.raises(HarnessError, match='new Markdown'):
        h.transfer('demo', 'guide', {'guide.md':'docs/guide.md'}, approve)
    (repo/'demo.py').write_text('def greeting():\n    return "new"\n')
    with pytest.raises(HarnessError, match='baseline changed'):
        h.transfer('demo', 'guide', {'guide.md':'docs/second.md'}, approve)
    h.replan(*key, 'Refresh against changed code')
    assert h.state(*key)[1]['stage'] == 'draft'
    assert old.exists()


def test_context_only_operations(setup, backend):
    h, _, _ = setup
    h.register('lab')
    key = ('lab', 'operational-guidance', 'tunnel')
    h.create(*key, ROOT/'examples/operations.md')
    advance(h,key,backend,1)
    assert h.state(*key)[1]['status'] == 'human-action'
    h.note(*key,'Step 2: synthetic timeout',question=True)
    h.pause(*key)
    with pytest.raises(HarnessError,match='Cannot launch'):
        h.next(*key,backend,approve)
    h.resume(*key,'Continue the fictional exercise')
    req=h.preview(*key,backend)
    assert req['repo'] is None and req['authority']=='context-only'
    assert 'guide.md' in req['prior_reports'] and 'timeout' in req['notes'][0]['text']
    advance(h,key,backend,1)
    h.close(*key,'Human-reported simulated outcome; no live validation')
    assert h.state(*key)[1]['status']=='closed'
    with pytest.raises(HarnessError,match='registered repository'):
        h.create('lab','engineering','bad',ROOT/'examples/requirements.md')


def test_optional_work_not_blocking(setup, backend):
    h, repo, key = setup
    advance(h,key,backend,3)
    review=ScriptedBackend({'outcome':'changes-required','artifacts':{'review.md':'Optional refactor only'},'findings':[{'id':'OPT','kind':'optional','evidence':'Preference','impact':'No blocker','recommendation':'Rewrite module','paths':['demo.py']}]})
    h.next(*key,review,approve)
    h.decide(*key,'OPT','reject')
    h.proceed(*key,'No speculative refactor')
    advance(h,key,backend,1)
    h.close(*key,'No blocker; simulation accepted')
    assert 'factory"' in (repo/'demo.py').read_text()


def test_repeated_correction_cycles(setup,backend):
    h,repo,key=setup
    advance(h,key,backend,4)
    h.decide(*key,'DEMO-01','approve');h.decide(*key,'DEMO-02','defer')
    advance(h,key,backend,1)
    again=ScriptedBackend({'outcome':'changes-required','artifacts':{
        'acceptance-review.md':'Another synthetic regression', 'validation.md':'Synthetic', 'inspection.md':'Synthetic'},
        'resolved':['DEMO-01'],'findings':[{'id':'SECOND','kind':'regression','evidence':'Synthetic second finding','impact':'Requires second review','recommendation':'Verify greeting','paths':['demo.py']}]})
    h.next(*key,again,approve)
    h.decide(*key,'SECOND','approve')
    advance(h,key,backend,2)
    h.close(*key,'Simulated repeated review accepted')
    assert len(h.state(*key)[1]['runs'])==8
    assert len([r for r in h.state(*key)[1]['runs'] if r['stage']=='correction'])==2
