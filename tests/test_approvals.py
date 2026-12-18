import shutil
from pathlib import Path
import pytest
from engineering_harness.backends import ScriptedBackend, CodexBackend
from engineering_harness.storage import HarnessError, write_json
from engineering_harness.workflow import Harness
from conftest import ROOT, approve, advance


def test_denial_and_stale_inputs(setup, backend):
    h, repo, key = setup
    root,s=h.state(*key)
    assert not h.next(*key,backend,lambda req:False)
    assert not h.state(*key)[1]['runs']
    def change(req):
        (h.project_dir('demo')/'context'/'new.md').write_text('Context changed after preview')
        return True
    with pytest.raises(HarnessError,match='stale'):
        h.next(*key,backend,change)
    assert not h.state(*key)[1]['runs']
    (root/'requirements.md').write_text('Unapproved edit')
    with pytest.raises(HarnessError,match='outside revision'):
        h.next(*key,backend,approve)
    h.replan(*key,'Owner approved revised requirement',ROOT/'examples/requirements.md')
    assert len(list((root/'requirements-history').iterdir()))==2
    advance(h,key,backend,1)


def test_process_definition_cannot_bypass_controls(setup, backend, tmp_path):
    h,repo,key=setup
    process=tmp_path/'process'
    process.mkdir()
    for d in ('agents','policies','workflows','templates'):
        shutil.copytree(ROOT/d,process/d)
    h2=Harness(h.home,process)
    f=process/'workflows/engineering.yaml'
    original=f.read_text()
    f.write_text(original.replace('completed: plan-review','completed: implementation'))
    with pytest.raises(HarnessError,match='mandatory execution contract'):
        h2.preview(*key,backend)
    f.write_text(original+'\nversion: 1\n')
    with pytest.raises(HarnessError,match='duplicate'):
        h2.preview(*key,backend)
    f.write_text(original+'\nother: &x [a]\ncopy: *x\n')
    with pytest.raises(HarnessError,match='aliases'):
        h2.preview(*key,backend)
    f.write_text(original)
    with (process/'policies/scope.md').open('a') as fp:fp.write('\nMore restrictive policy\n')
    with pytest.raises(HarnessError,match='Process definitions changed'):
        h2.preview(*key,backend)
    h2.replan(*key,'Review amended policy')
    assert h2.preview(*key,backend)['stage']=='planning'


def test_malformed_result_and_recovery(setup, backend):
    h,repo,key=setup
    bad=ScriptedBackend({'outcome':'completed','artifacts':{'assessment.md':'missing plan'},'scope':[]})
    with pytest.raises(HarnessError,match='artifacts'):
        h.next(*key,bad,approve)
    root,s=h.state(*key)
    assert s['status']=='blocked' and s['stage']=='planning'
    assert (root/'evidence/runs'/s['runs'][0]['id']/'failure.txt').exists()
    h.resume(*key,'Inspected malformed result')
    advance(h,key,backend,1)
    root,s=h.state(*key)
    s['status']='running'; s['active_run']='interrupted-run';write_json(root/'state.json',s)
    assert h.state(*key)[1]['status']=='running'  # reads never perform recovery
    with h.guard():
        assert h.recover_interrupted(*key)[1]['status']=='blocked'
    h.resume(*key,'Inspected interrupted run; no source changes')
    assert h.state(*key)[1]['stage']=='plan-review'


def test_real_backend_never_launched(setup,monkeypatch):
    h,repo,key=setup
    import subprocess
    # Inspect repository through the ordinary trusted Git reader, but no Codex call.
    old=subprocess.Popen
    def guarded(argv,*args,**kwargs):
        assert 'codex' not in str(argv[0])
        return old(argv,*args,**kwargs)
    monkeypatch.setattr(subprocess,'Popen',guarded)
    with pytest.raises(HarnessError,match='Codex compatibility'):
        h.next(*key,CodexBackend(),approve)
    assert h.state(*key)[1]['status']=='awaiting'
    assert h.state(*key)[1]['runs']==[]
    with pytest.raises(HarnessError,match='Real Codex is disabled'):
        CodexBackend().run({})


def test_blocker_cannot_be_rejected_into_closure(setup,backend):
    h,repo,key=setup
    advance(h,key,backend,4)
    h.decide(*key,'DEMO-01','reject')
    h.decide(*key,'DEMO-02','defer')
    with pytest.raises(HarnessError,match='mandatory'):
        h.proceed(*key,'Try to skip genuine regression')
    with pytest.raises(HarnessError,match='Not ready'):
        h.close(*key,'Try to accept')
    assert h.state(*key)[1]['stage']=='correction'


def test_review_context_change_requires_replan(setup,backend):
    h,repo,key=setup
    advance(h,key,backend,2)
    prior = h.preview(*key, backend)['digest']
    h.feedback(*key,'Question the additional state before implementation')
    assert h.preview(*key,backend)['stage'] == 'planning'
    assert not h.next(*key,backend,lambda request: request['digest'] == prior)
    assert h.preview(*key,backend)['feedback'][0]['text'].startswith('Question')
    advance(h,key,backend,2)
    assert h.preview(*key,backend)['stage']=='implementation'


def test_scope_expansion_and_material_clarification(setup,backend):
    h,repo,key=setup
    clarify=ScriptedBackend({'outcome':'needs-clarification','artifacts':{'assessment.md':'Ambiguous','implementation-plan.md':'Need owner decision'},'scope':[]})
    h.next(*key,clarify,approve)
    assert h.state(*key)[1]['status']=='blocked'
    h.replan(*key,'Owner clarifies',ROOT/'examples/requirements.md')
    advance(h,key,backend,3)
    review=ScriptedBackend({'outcome':'changes-required','artifacts':{'review.md':'Scope expansion needed'},'findings':[{'id':'EXPAND','kind':'regression','evidence':'Synthetic relevant regression','impact':'Needs another file','recommendation':'Replan scope','paths':['README.md']}]})
    h.next(*key,review,approve)
    h.decide(*key,'EXPAND','approve')
    with pytest.raises(HarnessError,match='scope expansion'):
        h.next(*key,backend,approve)
    assert h.state(*key)[1]['stage']=='correction'


def test_safe_process_variation_used_by_controller(setup,backend,tmp_path):
    import yaml
    h,repo,key=setup
    process=tmp_path/'configured-process';process.mkdir()
    for d in ('agents','policies','workflows','templates'):
        shutil.copytree(ROOT/d,process/d)
    path=process/'workflows/engineering.yaml'
    cfg=yaml.safe_load(path.read_text())
    cfg['stages']['planning']['outputs'].append('limitations.md')
    cfg['stages']['plan-review']['transitions']['changes-required']='blocked'
    path.write_text(yaml.safe_dump(cfg,sort_keys=False))
    h2=Harness(h.home,process)
    h2.replan(*key,'Approve safe process definition variation')
    req=h2.preview(*key,backend)
    assert 'limitations.md' in req['outputs']
    advance(h2,key,backend,1)
    root,s=h2.state(*key)
    assert (root/s['artifacts']['limitations.md']['path']).is_file()
    assert h2.preview(*key,backend)['transitions']['changes-required']=='blocked'
