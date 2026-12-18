import shutil
import socket
from pathlib import Path
import pytest
from engineering_harness.isolation import offline_probe
from engineering_harness.storage import HarnessError
from engineering_harness.backends import CodexBackend


def test_offline_boundary_probe(setup,tmp_path):
    h,repo,key=setup
    scratch=tmp_path/'scratch';scratch.mkdir()
    if not shutil.which('bwrap'):
        with pytest.raises(HarnessError,match='unavailable'):
            offline_probe(repo,scratch,['/usr/bin/python3','-c','print(1)'])
        pytest.skip('Bubblewrap unavailable: actual OS-enforced boundary must be verified on owner Linux workstation')
    code,out,err=offline_probe(repo,scratch,['/usr/bin/python3','-c','print("probe")'])
    if code:
        pytest.skip('Bubblewrap namespace startup unavailable: '+err.decode(errors='replace')[:200])
    assert b'probe' in out
    # Only a synthetic local listener is probed, never an external address.
    with socket.socket() as listener:
        listener.bind(('127.0.0.1',0));listener.listen()
        port=listener.getsockname()[1]
        code,out,err=offline_probe(repo,scratch,['/usr/bin/python3','-c',
            'from pathlib import Path\nimport socket\nfor name in ["/repo/demo.py","/repo/.git/config"]:\n try: Path(name).write_text("no")\n except OSError: pass\n else: raise SystemExit(7)\nPath("/scratch/result").write_text("ok")\ns=socket.socket();s.settimeout(.2)\ntry: s.connect(("127.0.0.1",'+str(port)+'))\nexcept OSError: pass\nelse: raise SystemExit(8)'])
    assert code==0,err.decode(errors='replace')
    assert (scratch/'result').read_text()=='ok'
    assert 'return "Hello"' in (repo/'demo.py').read_text()


# B2 tests launch only trusted local Python executables. The fixed production
# repository constant is narrowed to each disposable test fixture by monkeypatch.
@pytest.fixture
def native(setup, tmp_path, monkeypatch):
    import engineering_harness.configuration as configuration
    from engineering_harness import compatibility
    from conftest import synthetic_policy_rpc
    monkeypatch.setattr(compatibility, 'native_rpc', synthetic_policy_rpc)
    h, repo, key = setup
    fake = tmp_path / 'package/bin/codex'
    fake.parent.mkdir(parents=True)
    (fake.parent.parent/'codex-package.json').write_text('{"version":"0.177.1","entrypoint":"bin/codex"}')
    fake.write_text('''#!/usr/bin/python3
import json,sys
from pathlib import Path
args=sys.argv[1:]
text=sys.stdin.read()
req=json.loads(text.split("\\n\\n",1)[1])
# All authority is in approved request; this fixture does not implement a sandbox.
result={"outcome":"completed","artifacts":{n:"Trusted fake report" for n in req["outputs"]},"summary":"Synthetic native transport","findings":[],"resolved":[]}
if req.get('manager_guidance'): result['manager_requests']=[]
if req.get('factory_context'): result.update(action_references=[],environment_proposals=[])
if req['stage']=='planning': result['scope']=['demo.py']
if req['stage']=='planning':
 result['proposed_test_commands']=[]
 result.setdefault('scope_roots',[])
 result.setdefault('adopted_paths',[])
if req['stage']=='plan-review': result['reviewed_test_commands']=req.get('validation_proposal',{}).get('commands',[])
if req['stage'] in {'plan-review','independent-review','acceptance','doc-review','guide-review'}: result['outcome']='ready'
if req['stage']=='implementation': Path('demo.py').write_text('value = 2\\n')
Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))
print(json.dumps({'type':'item.completed','item':{'type':'reasoning','text':'NEVER PERSIST THIS'}}))
print(json.dumps({'type':'turn.completed','usage':{'input_tokens':7,'output_tokens':3}}))
''')
    fake.chmod(0o700)
    find_executable = configuration.shutil.which
    monkeypatch.setattr(configuration.shutil, 'which',
                        lambda name, *args, **kwargs: str(fake) if name == 'codex' else find_executable(name, *args, **kwargs))
    def accept_fake():
        # Explicit test-only assessment evidence; never a native compatibility claim.
        from engineering_harness import compatibility
        if compatibility.status(h.home)['status'] != 'approved':
            with monkeypatch.context() as patch:
                patch.setattr(compatibility, 'run_checks', lambda *_: [
                    {'name': 'trusted-fake-fixture', 'result': 'passed', 'detail': 'Simulated transport fixture only'}])
                assessment = compatibility.assess(h.home)
            compatibility.accept(h.home, assessment['id'], 'Test-only owner acceptance of trusted fake fixture')
    class Fake(CodexBackend):
        def prepare(self, request, home, transport, **kwargs):
            accept_fake()
            return super().prepare(request, home, transport, **kwargs)
        def run(self, request):
            return self._transport(request)
    accept_fake()
    return h, repo, key, Fake, fake


def test_native_argv_configuration_and_settings(native):
    import copy
    import tomllib
    from engineering_harness.configuration import argv, resolve, settings, save_settings, CATALOG
    h, repo, key, Fake, fake = native
    initial = settings(h.home)
    assert resolve(initial, 'planner')['model'] == 'gpt-6.1-sol'
    assert CATALOG['gpt-6.1-sol'] == ['low','medium','high','xhigh','max']
    assert initial['factory']['reasoning'] == 'medium'
    saved = save_settings(h.home, {'model':'gpt-6.1-sol','reasoning':'low'}, {'planner':{'reasoning':'high'}}, 1)
    b = Fake(overrides={'reasoning':'medium'})
    request = h.preview(*key,b)
    e = request['execution']; cfg = e['configuration']
    assert e['selection']['provenance'] == {'model':'factory','reasoning':'invocation'}
    assert resolve(saved,'planner')['reasoning'] == 'high'
    assert resolve(saved,'implementer')['reasoning'] == 'low'
    assert settings(h.home) == saved
    with pytest.raises(HarnessError,match='revision'):
        save_settings(h.home,initial['factory'],{},1)
    with pytest.raises(HarnessError,match='Unsupported'):
        resolve(saved,'planner',{'reasoning':'maximum'})
    with pytest.raises(HarnessError,match='Unsupported'):
        resolve(saved,'planner',{'reasoning':'ultra'})
    with pytest.raises(HarnessError,match='Unsupported'):
        save_settings(h.home, {'model':'gpt-6.1-sol','reasoning':'ultra'}, {}, saved['revision'])
    with pytest.raises(HarnessError,match='Unsupported'):
        save_settings(h.home, saved['factory'], {'planner':{'reasoning':'ultra'}}, saved['revision'])
    assert resolve(saved,'planner',{'reasoning':'max'})['reasoning'] == 'max'
    with pytest.raises(HarnessError,match='Unsupported'):
        resolve(saved,'planner',{'model':'made-up-model'})
    args = argv(e['executable'],cfg,request,'/private/schema.json','/private/final.json')
    assert args[:12] == [str(fake),'--ask-for-approval','never','exec','--ignore-user-config','--ignore-rules','--strict-config','--ephemeral','--cd',str(repo),'--model','gpt-6.1-sol']
    assert args[-8:] == ['--output-schema','/private/schema.json','--output-last-message','/private/final.json','--color','never','--json','-']
    values = {}
    for i, arg in enumerate(args):
        if arg == '-c': values.update(tomllib.loads(args[i+1]))
    assert values == cfg['overrides']
    fs = values['permissions']['factory-role']['filesystem']
    assert fs[str(repo)] == 'read' and fs[str(repo/'.git')] == 'read'
    assert fs[':minimal'] == 'read' and fs['/etc'] == 'deny'
    assert values['permissions']['factory-role']['network']['enabled'] is False
    assert values['shell_environment_policy']['inherit'] == 'none'
    assert values['forced_login_method'] == 'chatgpt'
    assert not {'--sandbox','--trust','--skip-git-repo-check','--worktree'} & set(args)
    assert cfg['effective_tool_inventory'] is None
    altered=copy.deepcopy(request);altered['authority']='scoped-write'
    from engineering_harness.configuration import native_configuration
    with pytest.raises(HarnessError,match='authority'):
        native_configuration(altered,e['executable'],repo.parent/'scratch',repo.parent/'auth')


def test_native_direct_tree_cumulative_and_guard(native):
    from conftest import approve, advance
    from engineering_harness.storage import read_json
    h,repo,key,Fake,fake=native
    b=Fake()
    with pytest.raises(HarnessError,match='Real Codex is disabled'):
        CodexBackend().run({})
    advance(h,key,b,4)
    root,s=h.state(*key)
    assert (repo/'demo.py').read_text()=='value = 2\n'
    assert s['stage']=='acceptance'
    run=root/'evidence/runs'/s['runs'][2]['id']
    assert not (run/'candidate.json').exists() and not (run/'application.json').exists()
    observed=read_json(run/'changes.json')
    assert observed['git_unchanged'] and observed['changes'][0]['path']=='demo.py'
    assert observed['changes'][0]['kind']=='modified'
    review=root/'evidence/runs'/s['runs'][3]['id']
    assert read_json(review/'changes.json')['changes']==[]
    assert read_json(review/'changes.json')['cumulative'][0]['path']=='demo.py'
    assert s['runs'][3]['usage']=={'input_tokens':7,'output_tokens':3}
    assert s['runs'][3]['execution']['reported_model'] is None
    assert 'NEVER PERSIST THIS' not in (run/'execution.json').read_text()
    assert not (run/'transport/final.json').exists()
    report = (root/s['artifacts']['review.md']['path']).read_text()
    assert '<!-- Codex output; owner acceptance required. -->' in report
    assert 'Restricted Codex' not in report
    # Expected changes from implementation are valid inputs for acceptance.
    assert h.preview(*key,b)['stage']=='acceptance'


@pytest.mark.parametrize('mutation,match', [
    ("Path('demo.py').write_text('readonly violation')",'Read-only'),
    ("Path('.git/extra').write_text('metadata violation')",'Git metadata'),
])
def test_native_boundary_changes_preserved(native, mutation, match):
    from conftest import approve
    from engineering_harness.storage import read_json
    h,repo,key,Fake,fake=native
    fake.write_text(fake.read_text().replace("result={",mutation+"\nresult={"))
    with pytest.raises(HarnessError,match=match): h.next(*key,Fake(),approve)
    root,s=h.state(*key)
    assert s['status']=='blocked' and s['reconciliation_required']
    assert (root/'evidence/runs'/s['runs'][-1]['id']/'repository-after.json').exists()
    with pytest.raises(HarnessError,match='reconciliation'): h.resume(*key,'inspect')
    with pytest.raises(HarnessError,match='reconciliation'): h.replan(*key,'inspect')
    preview=h.reconciliation_preview(*key)
    with pytest.raises(HarnessError,match='stale'): h.reconcile(*key,'wrong','owner inspected')
    h.reconcile(*key,preview['digest'],'Owner verified stopped processes and inspected persistent changes')
    assert h.state(*key)[1]['stage']=='planning'
    assert (repo/'.git/extra').exists() if 'metadata' in mutation else (repo/'demo.py').read_text()=='readonly violation'


def test_native_out_of_scope_failure_and_stale_configuration(native):
    from conftest import approve, advance
    from engineering_harness.configuration import settings, save_settings
    from engineering_harness.storage import read_json
    h,repo,key,Fake,fake=native
    b=Fake()
    def alter(req):
        b.overrides={'reasoning':'high'}
        return True
    with pytest.raises(HarnessError,match='stale'): h.next(*key,b,alter)
    assert h.state(*key)[1]['runs']==[]
    def saved_change(req):
        saved=settings(h.home)
        save_settings(h.home,saved['factory'],{},saved['revision'])
        return True
    with pytest.raises(HarnessError,match='stale'): h.next(*key,b,saved_change)
    advance(h,key,b,2)
    fake.write_text(fake.read_text().replace("Path('demo.py').write_text('value = 2\\n')", "Path('unapproved.py').write_text('persistent')"))
    with pytest.raises(HarnessError,match='out-of-scope'): h.next(*key,b,approve)
    assert (repo/'unapproved.py').read_text()=='persistent'
    root,s=h.state(*key)
    run=root/'evidence/runs'/s['runs'][-1]['id']
    assert read_json(run/'changes.json')['changes'][0]['kind']=='added'
    assert s['stage']=='implementation'


@pytest.mark.parametrize('replacement,expected', [
    ("print('not JSON'); sys.exit(0)",'invalid-events'),
    ("print('authentication required',file=sys.stderr); sys.exit(1)",'authentication'),
    ("print('invalid config',file=sys.stderr); sys.exit(2)",'configuration'),
    ("sys.exit(9)",'unexpected-exit'),
    ("print(json.dumps({'type':'turn.failed'})); sys.exit(0)",'provider-failure'),
    ("import time; time.sleep(5)",'timeout'),
    ("print('x'*5000000)",'output-limit'),
])
def test_native_transport_failures_keep_partial_changes(native,replacement,expected):
    from conftest import approve
    from engineering_harness.storage import read_json
    h,repo,key,Fake,fake=native
    fake.write_text(fake.read_text().split('result={')[0]+"Path('partial.py').write_text('partial remains')\n"+replacement+'\n')
    b=Fake()
    original=b.prepare
    def prepare(req,home,transport,**kwargs):
        req['timeout_seconds']=.3 if expected=='timeout' else 5
        return original(req,home,transport,**kwargs)
    b.prepare=prepare
    with pytest.raises(HarnessError,match=expected): h.next(*key,b,approve)
    assert (repo/'partial.py').read_text()=='partial remains'
    root,s=h.state(*key)
    run=root/'evidence/runs'/s['runs'][-1]['id']
    e=read_json(run/'execution.json')
    assert e['outcome']==expected and e['cleanup_complete']
    assert read_json(run/'changes.json')['changes'][0]['path']=='partial.py'


@pytest.mark.parametrize('payload', [
    '{"outcome":"completed","outcome":"completed"}',
    '{"outcome":true}',
    '{}',
    'null',
])
def test_native_invalid_structured_result(native,payload):
    from conftest import approve
    h,repo,key,Fake,fake=native
    fake.write_text(fake.read_text().replace('write_text(json.dumps(result))','write_text('+repr(payload)+')'))
    with pytest.raises(HarnessError,match='structured response'): h.next(*key,Fake(),approve)
    assert h.state(*key)[1]['runs'][-1]['execution']['outcome']=='invalid-response'


def test_native_cancellation_detached_descendants_and_progress(native):
    import threading
    from engineering_harness.execution import same_process, process_identity
    from conftest import approve
    from engineering_harness.storage import read_json
    h,repo,key,Fake,fake=native
    fake.write_text(fake.read_text().split('result={')[0]+'''
import subprocess,time,os
child=subprocess.Popen(['/usr/bin/python3','-c','import time; time.sleep(30)'],start_new_session=True)
Path('child-pid.txt').write_text(str(child.pid))
print(json.dumps({'type':'turn.started'}),flush=True)
time.sleep(30)
''')
    seen=[]
    b=Fake()
    def progress(event):
        seen.append(event['outcome'])
        if (repo/'child-pid.txt').exists():
            assert h.progress(*key)['status'] in {'running','finalising'}
            h.cancel(*key)
    b.progress=progress
    with pytest.raises(HarnessError,match='cancelled'): h.next(*key,b,approve)
    pid=int((repo/'child-pid.txt').read_text())
    assert process_identity(pid) is None
    assert 'running' in seen
    state=h.state(*key)[1]
    assert state['runs'][-1]['execution']['cleanup_complete']
    assert 'child-pid.txt' not in state['native_baseline']['files']


def test_native_renames_and_interrupted_reconciliation(native):
    from conftest import approve, advance
    from engineering_harness.storage import read_json, write_json
    h,repo,key,Fake,fake=native
    fake.write_text(fake.read_text().replace("result['scope']=['demo.py']", "result['scope']=['demo.py','new.py']")
                    .replace("Path('demo.py').write_text('value = 2\\n')", "Path('demo.py').rename('new.py')"))
    b=Fake(overrides={'reasoning':'high'})
    advance(h,key,b,2)
    request=h.preview(*key,b)
    fs=request['execution']['configuration']['overrides']['permissions']['factory-role']['filesystem']
    assert fs[str(repo)]=='write' and fs[str(repo/'.git')]=='read'
    assert request['reasoning']=='high'
    advance(h,key,b,1)
    root,s=h.state(*key)
    run=root/'evidence/runs'/s['runs'][-1]['id']
    changes=read_json(run/'changes.json')['changes']
    assert changes[0]['kind']=='deleted' and changes[0]['renamed_to']=='new.py'
    assert changes[1]['kind']=='added' and changes[1]['renamed_from']=='demo.py'
    # Persisted running record after a supervisor has already stopped: recover
    # evidence, block, and require explicit owner adoption rather than resume.
    s['status']='running';s['native_run']=True;s['active_run']=s['runs'][-1]['id']
    write_json(root/'state.json',s)
    assert h.state(*key)[1]['status']=='running'  # reads preserve incomplete records
    with h.guard():
        recovered=h.recover_interrupted(*key)[1]
    assert recovered['status']=='blocked' and recovered['reconciliation_required']
    assert recovered['native_baseline']==s['native_baseline']
    assert (repo/'new.py').exists() and not (repo/'demo.py').exists()


def test_native_result_contract_references(native):
    from conftest import approve, advance
    h,repo,key,Fake,fake=native
    b=Fake()
    advance(h,key,b,1)
    fake.write_text(fake.read_text().replace("'resolved':[]", "'resolved':['UNKNOWN']")
                    .replace('"resolved":[]','"resolved":["UNKNOWN"]'))
    with pytest.raises(HarnessError,match='unknown finding'): h.next(*key,b,approve)
    assert h.state(*key)[1]['stage']=='plan-review'


def test_supervisor_parent_death_cleans_orphans(tmp_path):
    import json, os, signal, subprocess, sys, time
    from engineering_harness.execution import process_identity
    from conftest import ROOT
    transport=tmp_path/'transport';transport.mkdir()
    pidfile=tmp_path/'child.pid'
    child_code="import os,time; from pathlib import Path; Path("+repr(str(pidfile))+").write_text(str(os.getpid())); time.sleep(30)"
    # The disposable coordinator is killed; the supervisor's parent-death signal
    # must still clean up its native process and adopted descendants.
    runner_code="from engineering_harness.execution import supervise; supervise("+repr([sys.executable,'-c',child_code])+", "+repr(str(tmp_path))+", {'PATH':'/usr/bin:/bin'}, '', "+repr(str(transport))+", "+repr(str(transport/'final.json'))+", timeout=20)"
    env={'PATH':os.defpath,'PYTHONPATH':str(ROOT/'src')}
    runner=subprocess.Popen([sys.executable,'-c',runner_code],env=env)
    try:
        deadline=time.monotonic()+5
        while not pidfile.exists() and time.monotonic()<deadline: time.sleep(.02)
        assert pidfile.exists()
        pid=int(pidfile.read_text())
        runner.kill();runner.wait(timeout=3)
        path=transport/'transport.json'
        deadline=time.monotonic()+5
        while not path.exists() and time.monotonic()<deadline: time.sleep(.02)
        assert path.exists()
        record=json.loads(path.read_text())
        assert record['outcome']=='cancelled' and record['cleanup_complete']
        assert process_identity(pid) is None
    finally:
        if runner.poll() is None: runner.kill();runner.wait(timeout=3)


def test_native_documentation_and_context_only_authority(native):
    from conftest import approve
    h,repo,key,Fake,fake=native
    docs=('demo','documentation','native-docs')
    ops=('demo','operational-guidance','native-guide')
    h.create(*docs,h.process_root/'examples/documentation.md')
    h.create(*ops,h.process_root/'examples/operations.md')
    b=Fake()
    doc=h.preview(*docs,b)
    guide=h.preview(*ops,b)
    assert doc['execution']['configuration']['repository_access']=='read'
    assert guide['execution']['configuration']['repository_access']=='none'
    fs=guide['execution']['configuration']['overrides']['permissions']['factory-role']['filesystem']
    assert str(repo) not in fs
    assert guide['execution']['configuration']['overrides']['features']['shell_tool'] is False
    assert guide['repo'] is None and guide['working_directory']=='/'
    assert h.next(*docs,b,approve)
    assert h.next(*ops,b,approve)
    assert h.state(*ops)[1]['status']=='human-action'


@pytest.mark.parametrize('bad_result', [
    "result['findings']=[{'id':'BAD','kind':'risk','evidence':'x','impact':'y','recommendation':'z','paths':['../escape']}]",
    "result['resolved']=['duplicate','duplicate']",
    "result['summary']=False",
    "result['changes']={'demo.py':'model patch'}",
    "result['artifacts']={}",
])
def test_native_rejects_contract_and_path_violations(native,bad_result):
    from conftest import approve
    h,repo,key,Fake,fake=native
    fake.write_text(fake.read_text().replace("Path(args[args.index('--output-last-message')+1])", bad_result+"\nPath(args[args.index('--output-last-message')+1])"))
    with pytest.raises(HarnessError,match='structured response'): h.next(*key,Fake(),approve)


def test_native_unknown_cleanup_requires_owner_confirmation(native,monkeypatch):
    from conftest import approve
    from engineering_harness.storage import read_json,write_json
    import engineering_harness.workflow as workflow
    h,repo,key,Fake,fake=native
    fake.write_text(fake.read_text().split('result={')[0]+'sys.exit(1)\n')
    with pytest.raises(HarnessError): h.next(*key,Fake(),approve)
    root,s=h.state(*key)
    run=root/'evidence/runs'/s['active_run']
    execution=read_json(run/'execution.json');execution['cleanup_complete']=False
    write_json(run/'execution.json',execution)
    s['reconciliation_required'] = True  # Simulate unknown cleanup, rather than a safe failure.
    h.save(root, s)
    observations=[]
    original=workflow.direct_snapshot
    def observe(path):
        observations.append(path)
        return original(path)
    monkeypatch.setattr(workflow,'direct_snapshot',observe)
    with pytest.raises(HarnessError,match='explicitly verify'): h.reconciliation_preview(*key)
    with pytest.raises(HarnessError,match='explicitly verify'): h.reconcile(*key,'unbound','Inspected tree only')
    assert observations==[]
    monkeypatch.setattr(workflow,'same_process',lambda identity:True)
    with pytest.raises(HarnessError,match='Supervisor remains active'):
        h.confirm_processes_stopped(*key,'Owner assertion cannot override live supervisor')
    assert observations==[]
    monkeypatch.setattr(workflow,'same_process',lambda identity:False)
    confirmation=h.confirm_processes_stopped(*key,'Owner verified all invocation processes stopped')
    assert observations==[]
    assert confirmation['execution_digest']
    assert list((root/'evidence').glob('process-stop-confirmation-*.json'))
    # Changed cleanup evidence invalidates the previously recorded statement.
    execution['outcome']='cleanup-unknown';write_json(run/'execution.json',execution)
    with pytest.raises(HarnessError,match='explicitly verify'): h.reconciliation_preview(*key)
    assert observations==[]
    h.confirm_processes_stopped(*key,'Owner reverified stopped processes against changed evidence')
    preview=h.reconciliation_preview(*key)
    assert len(observations)==1 and not preview['owner_process_confirmation_required']
    (repo/'owner.py').write_text('owner observation after preview')
    with pytest.raises(HarnessError,match='stale'): h.reconcile(*key,preview['digest'],'Changed tree')
    preview=h.reconciliation_preview(*key)
    h.reconcile(*key,preview['digest'],'Owner adopted inspected state after stop confirmation')
    assert h.state(*key)[1]['stage']=='planning'


@pytest.mark.parametrize('event,expected', [
    ("print(json.dumps({'type':'turn.started'}))",'incomplete-events'),
    ("print(json.dumps({'type':'turn.completed','model':'unexpected-model'}))",'unexpected model'),
])
def test_native_incomplete_events_and_reported_rerouting(native,event,expected):
    from conftest import approve
    h,repo,key,Fake,fake=native
    fake.write_text(fake.read_text().replace("print(json.dumps({'type':'turn.completed','usage':{'input_tokens':7,'output_tokens':3}}))",event))
    with pytest.raises(HarnessError,match=expected): h.next(*key,Fake(),approve)


def test_native_owner_drift_and_executable_change_invalidate_preview(native):
    from conftest import approve, advance
    h,repo,key,Fake,fake=native
    b=Fake()
    def replace_executable(req):
        fake.write_text(fake.read_text()+'\n# Changed executable identity\n')
        return True
    with pytest.raises(HarnessError,match='stale'): h.next(*key,b,replace_executable)
    advance(h,key,b,1)
    old=h.preview(*key,b)
    version=h.state(*key)[1]['approval_version']
    (repo/'.git/owner-note').write_text('unexpected metadata')
    with pytest.raises(HarnessError,match='Unexpected repository or Git'): h.preview(*key,b)
    assert (repo/'.git/owner-note').read_text()=='unexpected metadata'
    state=h.state(*key)[1]
    assert state['reconciliation_required'] and state['approval_version']>version
    assert not state['plan_reviewed']
    with pytest.raises(HarnessError,match='reconciliation'):h.replan(*key,'Cannot silently adopt drift')
    with pytest.raises(HarnessError,match='reconciliation'):h.resume(*key,'Cannot bypass recovery')
    preview=h.reconciliation_preview(*key)
    (repo/'.git/owner-note').write_text('second explicit metadata state')
    with pytest.raises(HarnessError,match='stale'):h.reconcile(*key,preview['digest'],'Stale adoption')
    preview=h.reconciliation_preview(*key)
    h.reconcile(*key,preview['digest'],'Owner accepts metadata note with provenance')
    assert h.state(*key)[1]['stage']=='planning'
    assert not h.next(*key,b,lambda request:request['digest']==old['digest'])
    advance(h,key,b,5)
    root,state=h.state(*key)
    assert state['status']=='ready-to-close'
    assert not state.get('reconciliation_required')
    assert (repo/'.git/owner-note').read_text()=='second explicit metadata state'
    assert list((root/'evidence').glob('reconciliation-*.json'))


def test_native_environment_and_dependency_preflight(native,tmp_path):
    from engineering_harness.configuration import native_configuration
    h,repo,key,Fake,fake=native
    (tmp_path/'auth').mkdir()
    request=h.preview(*key,Fake())
    e=request['execution']
    venv=repo/'.venv';(venv/'bin').mkdir(parents=True)
    (venv/'pyvenv.cfg').write_text('home = /usr/bin\n')
    (venv/'bin/python').symlink_to('/usr/bin/python3')
    cfg=native_configuration(request,e['executable'],tmp_path/'transport/scratch',tmp_path/'auth')
    assert cfg['overrides']['permissions']['factory-role']['filesystem'][str(venv)]=='read'
    assert cfg['resource_identities'][0]['interpreter']['path']==str(Path('/usr/bin/python3').resolve())
    external=tmp_path/'dependency';external.mkdir();python=external/'python';python.write_text('trusted external interpreter fixture')
    (venv/'bin/python').unlink();(venv/'bin/python').symlink_to(python)
    with pytest.raises(HarnessError,match='approved dependency'): native_configuration(request,e['executable'],tmp_path/'transport/scratch',tmp_path/'auth')
    cfg=native_configuration(request,e['executable'],tmp_path/'transport/scratch',tmp_path/'auth',[str(external)])
    assert cfg['overrides']['permissions']['factory-role']['filesystem'][str(external)]=='read'
    for forbidden in [str(repo),str(tmp_path/'auth'),'/usr']:
        with pytest.raises(HarnessError): native_configuration(request,e['executable'],tmp_path/'transport/scratch',tmp_path/'auth',[forbidden])


def test_native_initial_failure_baseline_and_owner_input_provenance(native):
    from conftest import approve, advance
    from engineering_harness.storage import read_json
    h,repo,key,Fake,fake=native
    good=fake.read_text()
    fake.write_text(good.split('result={')[0]+"Path('partial.py').write_text('preserved first-run addition')\nsys.exit(1)\n")
    b=Fake()
    original=b.run
    def run(request):
        state=read_json(h.activity_dir(*key)/'state.json')
        assert state['status']=='running'
        assert state['native_baseline']==request['repository_before']
        return original(request)
    b.run=run
    with pytest.raises(HarnessError,match='unexpected-exit'):h.next(*key,b,approve)
    baseline=h.state(*key)[1]['native_baseline']
    assert 'partial.py' not in baseline['files']
    # This later owner input is distinct from the invocation's preserved addition.
    (repo/'owner.py').write_text('owner input after stopped invocation')
    preview=h.reconciliation_preview(*key)
    assert [r['path'] for r in preview['owner_input_changes']]==['owner.py']
    assert {r['path'] for r in preview['cumulative_changes']}=={'partial.py','owner.py'}
    h.reconcile(*key,preview['digest'],'Owner accepts partial activity work and separate protected input')
    fake.write_text(good)
    advance(h,key,Fake(),2)
    root,state=h.state(*key)
    assert state['native_baseline']==baseline
    assert state['protected']==['owner.py']
    run=root/'evidence/runs'/state['runs'][-1]['id']
    evidence=read_json(run/'changes.json')
    assert {r['path'] for r in evidence['cumulative']}=={'partial.py','owner.py'}
    assert evidence['owner_inputs'][0]['changes'][0]['path']=='owner.py'
    assert h.preview(*key,Fake())['protected'] == ['owner.py']
    owner_before = (repo/'owner.py').read_bytes()
    assert h.next(*key,Fake(),approve)
    assert (repo/'owner.py').read_bytes() == owner_before
    latest = h.state(*key)[1]['runs'][-1]['id']
    assert read_json(root/'evidence/runs'/latest/'changes.json')['owner_inputs'] == evidence['owner_inputs']
    h.replan(*key,'Reassess without replacing original native baseline')
    assert h.state(*key)[1]['native_baseline']==baseline


def test_native_replan_cannot_adopt_unreconciled_source_drift(native):
    from conftest import approve,advance
    h,repo,key,Fake,fake=native
    advance(h,key,Fake(),1)
    (repo/'README.md').write_text('owner changed existing source')
    with pytest.raises(HarnessError,match='owner reconciliation required'):
        h.replan(*key,'Do not silently adopt new source')
    preview=h.reconciliation_preview(*key)
    assert [r['path'] for r in preview['owner_input_changes']]==['README.md']
    h.reconcile(*key,preview['digest'],'Owner accepts protected source input')
    assert 'README.md' in h.state(*key)[1]['protected']
    assert h.next(*key,Fake(),approve)


def test_native_moderate_repository_prompt_is_proportionate(native):
    import json,subprocess
    from conftest import ROOT,approve
    from engineering_harness.storage import sha
    h,repo,key,Fake,fake=native
    small=h.preview(*key,Fake())['prompt_bytes']
    for i in range(2200):(repo/f'source_{i:04d}.py').write_text(f'value = {i}\n')
    subprocess.run(['git','-C',str(repo),'add','--all'],check=True,capture_output=True,timeout=5)
    subprocess.run(['git','-C',str(repo),'-c','user.name=Review Fixture','-c','user.email=review@example.invalid',
                    'commit','-qm','Disposable moderate fixture'],check=True,capture_output=True,timeout=5)
    key=('demo','engineering','moderate');h.create(*key,ROOT/'examples/requirements.md')
    request=h.preview(*key,Fake())
    prompt=CodexBackend.candidate_prompt(request)
    context=json.loads(prompt.split('\n\n',1)[1])
    assert len(request['repository_before']['files'])==2203
    assert request['execution']['prompt_limit_bytes']==2_000_000
    assert request['prompt_bytes']<small+2000 and request['prompt_bytes']<60_000
    assert request['prompt_sha256']==sha(prompt.encode())
    assert not {'snapshot','repository_before','activity_baseline','execution','digest'} & set(context)
    assert context['repository_state']['file_count']==2203
    assert 'source_2199.py' not in prompt
    assert context['specialist_instructions'] and context['policies'] and context['templates']
    assert h.next(*key,Fake(),approve)
    assert not h.state(*key)[1].get('reconciliation_required')


def test_native_prompt_limit_precedes_approval_and_run_records(native,tmp_path):
    h,repo,key,Fake,fake=native
    brief=tmp_path/'large-brief.md';brief.write_text('x'*1_999_000)
    key=('demo','engineering','too-large');root=h.create(*key,brief)
    before=h.state(*key)[1]
    approvals=[]
    with pytest.raises(HarnessError,match='prompt exceeds execution limit'):h.preview(*key,Fake())
    with pytest.raises(HarnessError,match='prompt exceeds execution limit'):
        h.next(*key,Fake(),lambda request:approvals.append(request) or True)
    assert not approvals
    assert h.state(*key)[1]==before
    assert not (root/'evidence/runs').exists()


def test_native_effective_prompt_change_invalidates_approval(native,monkeypatch):
    h,repo,key,Fake,fake=native
    original=Fake.candidate_prompt
    def confirm(request):
        monkeypatch.setattr(Fake,'candidate_prompt',staticmethod(lambda value:original(value)+'\nChanged specialist transport context'))
        return True
    with pytest.raises(HarnessError,match='stale'):h.next(*key,Fake(),confirm)
    assert h.state(*key)[1]['runs']==[]


def test_native_prelaunch_failure_needs_no_repository_reconciliation(native):
    from conftest import approve
    h,repo,key,Fake,fake=native
    b=Fake()
    original=b.run
    def run(request):
        # Executable replacement after the controller's last check is rejected
        # inside the adapter, before it creates a supervisor or process.
        fake.write_text(fake.read_text()+'\n# prelaunch replacement\n')
        return original(request)
    b.run=run
    with pytest.raises(HarnessError,match='Executable identity changed'):h.next(*key,b,approve)
    root,state=h.state(*key)
    assert state['status']=='blocked' and not state['reconciliation_required']
    assert state['runs'][-1]['execution']['process_started'] is False
    assert not list((root/'evidence/runs').glob('*/transport/process.json'))
    h.resume(*key,'Owner reviewed failed prelaunch validation; fresh approval next')
    assert h.preview(*key,Fake())['stage']=='planning'


def test_native_initial_interruption_preserves_baseline_through_recovery(native):
    from conftest import approve
    from engineering_harness.storage import read_json
    h,repo,key,Fake,fake=native
    b=Fake()
    def interrupted(request):
        (repo/'partial.py').write_text('interrupted activity addition')
        b.execution={'outcome':'interrupted','cleanup_complete':False,'usage':None}
        raise KeyboardInterrupt()
    b.run=interrupted
    with pytest.raises(HarnessError,match='Execution interrupted'):h.next(*key,b,approve)
    root,state=h.state(*key)
    baseline=state['native_baseline']
    assert 'partial.py' not in baseline['files']
    h.confirm_processes_stopped(*key,'Owner verified interrupted invocation processes stopped')
    preview=h.reconciliation_preview(*key)
    assert preview['owner_input_changes'] is None
    h.reconcile(*key,preview['digest'],'Owner reconciles interrupted changes without asserting authorship')
    assert h.next(*key,Fake(),approve)
    root,state=h.state(*key)
    assert state['native_baseline']==baseline
    run=root/'evidence/runs'/state['runs'][-1]['id']
    assert [r['path'] for r in read_json(run/'changes.json')['cumulative']]==['partial.py']


def test_b3_ui_native_inspection_and_unknown_recovery(native, monkeypatch):
    import re
    import engineering_harness.workflow as workflow
    from conftest import ROOT, approve, call_ui
    create_app = pytest.importorskip('engineering_harness.web').create_app
    from engineering_harness.storage import read_json, write_json
    h, repo, key, Fake, fake = native
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    html = call_ui(app, 'preview', {'provider': 'codex', 'reasoning': 'max'}, **params).body.decode()
    assert 'Genuine Codex specialist invocation' in html
    assert h.state(*key)[1]['runs'] == []
    fake.write_text(fake.read_text().split('result={')[0] + 'sys.exit(1)\n')
    with pytest.raises(HarnessError):
        h.next(*key, Fake(), approve)
    root, state = h.state(*key)
    run = root / 'evidence/runs' / state['active_run']
    execution = read_json(run/'execution.json')
    execution['cleanup_complete'] = False
    write_json(run/'execution.json', execution)
    state['reconciliation_required'] = True  # Fixture now models unknown termination.
    h.save(root, state)
    observations = []
    original = workflow.direct_snapshot
    monkeypatch.setattr(workflow, 'direct_snapshot', lambda path: observations.append(path) or original(path))
    assert h.recovery_readiness(*key)['stop_required']
    html = call_ui(app, 'activity_view', **params).body.decode()
    assert 'Source inspection is not yet permitted' in html
    assert 'Review repository state</button>' not in html
    assert 'Resume activity</button>' not in html
    with pytest.raises(HarnessError, match='explicitly verify'):
        call_ui(app, 'preview', {'action': 'reconcile'}, **params)
    with pytest.raises(HarnessError, match='Explicit statement'):
        call_ui(app, 'action', {'action': 'confirm-stopped', 'reason': 'Owner verified'}, **params)
    stop_binding = {'run': state['active_run'], 'execution_digest': h.recovery_readiness(*key)['execution_digest']}
    monkeypatch.setattr(workflow, 'same_process', lambda _: True)
    with pytest.raises(HarnessError, match='Supervisor remains active'):
        call_ui(app, 'action', {**stop_binding, 'action':'confirm-stopped', 'stop_statement':'STOPPED', 'reason':'Verified'}, **params)
    monkeypatch.setattr(workflow, 'same_process', lambda _: False)
    execution['outcome'] = 'updated-cleanup-unknown'
    write_json(run/'execution.json', execution)
    with pytest.raises(HarnessError, match='became stale'):
        call_ui(app, 'action', {**stop_binding, 'action':'confirm-stopped', 'stop_statement':'STOPPED', 'reason':'Stale statement'}, **params)
    stop_binding['execution_digest'] = h.recovery_readiness(*key)['execution_digest']
    call_ui(app, 'action', {**stop_binding, 'action':'confirm-stopped', 'stop_statement':'STOPPED', 'reason':'Owner verified all stopped'}, **params)
    assert observations == []
    assert h.recovery_readiness(*key)['preview_available']
    assert h.state(*key)[1]['reconciliation_required']
    html = call_ui(app, 'preview', {'action':'reconcile'}, **params).body.decode()
    assert len(observations) == 1
    token = re.search('name="ticket" value="([^"]+)"', html)[1]
    (repo/'owner.py').write_text('owner changed after preview')
    with pytest.raises(HarnessError, match='stale'):
        call_ui(app, 'approve', {'ticket':token, 'approval':'APPROVE', 'reason':'Adopt'}, **params)
    html = call_ui(app, 'preview', {'action':'reconcile'}, **params).body.decode()
    token = re.search('name="ticket" value="([^"]+)"', html)[1]
    call_ui(app, 'approve', {'ticket':token, 'approval':'APPROVE', 'reason':'Adopt inspected state for fresh planning'}, **params)
    state = h.state(*key)[1]
    assert state['stage'] == 'planning' and not state['reconciliation_required']
    assert not state['plan_reviewed'] and state['status'] == 'awaiting'


def test_b3_ui_known_drift_and_evidence_navigation(native, monkeypatch):
    import re
    from conftest import ROOT, approve, call_ui
    create_app = pytest.importorskip('engineering_harness.web').create_app
    from engineering_harness.storage import digest
    h, repo, key, Fake, fake = native
    # Keep this recovery regression on the trusted fake provider. Production
    # dispatch now rejects this demo activity before inspecting its native drift.
    monkeypatch.setattr('engineering_harness.web.load_backend', lambda _name, **kwargs: Fake(**kwargs))
    h.next(*key, Fake(), approve)
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    (repo/'.git/owner-note').write_text('between-invocation drift')
    with pytest.raises(HarnessError, match='reconciliation'):
        call_ui(app, 'preview', {'provider':'codex'}, **params)
    html = call_ui(app, 'activity_view', **params).body.decode()
    assert 'Review repository state</button>' in html
    assert 'Record process-stop statement only</button>' not in html
    assert 'Request revision / replan</button>' not in html
    run = h.invocation_history(*key)[-1]
    assert run['requested_model'] == 'gpt-6.1-sol'
    assert 'NEVER PERSIST THIS' not in str(run)
    assert 'cumulative.diff' in run['evidence']
    selected = digest('evidence/runs/' + run['id'] + '/changes.json')
    html = call_ui(app, 'activity_view', report=selected, **params).body.decode()
    assert 'Execution evidence' in html and 'git_unchanged' in html
    assert 'request.json' in html and 'Open evidence' in html
    html = call_ui(app, 'preview', {'action':'reconcile'}, **params).body.decode()
    token = re.search('name="ticket" value="([^"]+)"', html)[1]
    call_ui(app, 'approve', {'ticket':token,'approval':'APPROVE','reason':'Adopt observed drift'}, **params)
    assert h.state(*key)[1]['stage'] == 'planning'


def test_b3_cli_explicit_recovery_order(native, monkeypatch, capsys):
    import sys
    from conftest import ROOT, approve
    from engineering_harness.cli import main
    from engineering_harness.storage import read_json, write_json
    h, repo, key, Fake, fake = native
    fake.write_text(fake.read_text().split('result={')[0] + 'sys.exit(1)\n')
    with pytest.raises(HarnessError):
        h.next(*key, Fake(), approve)
    root, state = h.state(*key)
    run = root / 'evidence/runs' / state['active_run']
    execution = read_json(run/'execution.json'); execution['cleanup_complete'] = False
    write_json(run/'execution.json', execution)
    state['reconciliation_required'] = True  # Fixture now models unknown termination.
    h.save(root, state)
    args = ['--home', str(h.home), '--process-root', str(ROOT), 'activity']
    identity = [key[0], key[2]]
    assert main(args+['reconcile', *identity, '--preview']) == 1
    assert 'explicitly verify' in capsys.readouterr().err
    assert main(args+['resume', *identity, '--reason','Attempt bypass']) == 1
    assert main(args+['replan', *identity, '--reason','Attempt bypass']) == 1
    monkeypatch.setattr(sys.stdin, 'isatty', lambda: True)
    monkeypatch.setattr('builtins.input', lambda _: 'STOPPED')
    assert main(args+['confirm-stopped', *identity, '--reason','Owner checked all processes stopped']) == 0
    assert h.state(*key)[1]['reconciliation_required']
    assert main(args+['reconcile', *identity, '--preview']) == 0
    preview = h.reconciliation_preview(*key)
    monkeypatch.setattr('builtins.input', lambda _: 'APPROVE')
    assert main(args+['reconcile', *identity, '--digest',preview['digest'],'--reason','Adopt inspected source for new planning']) == 0
    assert h.state(*key)[1]['stage'] == 'planning'


@pytest.mark.parametrize('group,kind', [('activity', 'engineering'), ('docs', 'documentation')])
def test_b3_cli_status_respects_recovery_inspection_order(native, monkeypatch, capsys, group, kind):
    import engineering_harness.workflow as workflow
    from conftest import ROOT, approve
    from engineering_harness.cli import main
    from engineering_harness.storage import read_json, write_json
    h, repo, key, Fake, fake = native
    if kind != key[1]:
        key = (key[0], kind, 'status-recovery')
        h.create(*key, ROOT / 'examples/documentation.md')
    fake.write_text(fake.read_text().split('result={')[0] + 'sys.exit(1)\n')
    with pytest.raises(HarnessError):
        h.next(*key, Fake(), approve)
    root, state = h.state(*key)
    run = root / 'evidence/runs' / state['active_run']
    execution = read_json(run / 'execution.json')
    observations = []
    snapshot, direct_snapshot = workflow.snapshot, workflow.direct_snapshot
    monkeypatch.setattr(workflow, 'snapshot', lambda path: observations.append(path) or snapshot(path))
    monkeypatch.setattr(workflow, 'direct_snapshot', lambda path: observations.append(path) or direct_snapshot(path))
    args = ['--home', str(h.home), '--process-root', str(ROOT), group, 'status', key[0], key[2]]

    # Known cleanup needs no extra statement, even while adoption is pending.
    assert execution['cleanup_complete']
    assert main(args) == 0
    assert len(observations) == 1
    observations.clear()
    capsys.readouterr()
    execution['cleanup_complete'] = False
    write_json(run / 'execution.json', execution)
    state['reconciliation_required'] = True  # Fixture now models unknown termination.
    h.save(root, state)
    before = (root / 'state.json').read_bytes()
    assert main(args) == 0
    output = capsys.readouterr().out
    assert 'Last recorded repository (not a current observation)' in output
    assert state['expected_snapshot']['digest'] in output
    assert 'Current repository observation unavailable: Process termination is unknown' in output
    assert '"cleanup_complete": false' in output  # stored execution evidence remains visible
    assert observations == [] and (root / 'state.json').read_bytes() == before
    readiness = h.recovery_readiness(*key)
    with pytest.raises(HarnessError, match='became stale'):
        h.confirm_processes_stopped(*key, 'Wrong binding', expected_run='wrong',
                                    expected_execution_digest=readiness['execution_digest'])
    assert observations == []
    h.confirm_processes_stopped(*key, 'Owner verified all invocation processes stopped',
                                expected_run=readiness['run'], expected_execution_digest=readiness['execution_digest'])
    assert observations == []  # the statement itself never inspects source
    assert main(args) == 0
    assert len(observations) == 1 and h.state(*key)[1]['reconciliation_required']
    observations.clear()

    # A recorded statement cannot outlive changed execution evidence or a live supervisor.
    execution['outcome'] = 'updated-unknown'
    write_json(run / 'execution.json', execution)
    assert main(args) == 0
    assert observations == [] and h.recovery_readiness(*key)['stop_required']
    monkeypatch.setattr(workflow, 'same_process', lambda _: True)
    assert main(args) == 0
    assert 'Supervisor remains active' in capsys.readouterr().out
    assert observations == []
    monkeypatch.setattr(workflow, 'same_process', lambda _: False)

    # Ordinary between-stage drift remains inspectable without a stop statement.
    state = h.state(*key)[1]
    with pytest.raises(HarnessError, match='reconciliation'):
        h._repository_drift(root, state, 'Between-stage drift')
    assert main(args) == 0
    assert len(observations) == 1
    assert not h.recovery_readiness(*key)['stop_required']


def test_b3_live_fake_progress_and_cancel_under_guard(native):
    import json
    from conftest import ROOT, approve, call_ui
    create_app = pytest.importorskip('engineering_harness.web').create_app
    h, repo, key, Fake, fake = native
    fake.write_text(fake.read_text().split('result={')[0] + '''
import time
print(json.dumps({'type':'turn.started'}), flush=True)
time.sleep(30)
''')
    app = create_app(h.home, ROOT)
    params = dict(zip(('project', 'kind', 'activity'), key))
    seen = []
    backend = Fake(overrides={'reasoning':'high'})
    def monitor(event):
        if seen or event['outcome'] != 'running' or not event['events']:
            return
        info = json.loads(call_ui(app, 'progress_view', **params).body)
        seen.append(info)
        assert info['requested_reasoning'] == 'high'
        assert info['execution']['events'][0]['type'] == 'turn.started'
        assert info['started'] and info['cancellation_supported'] and info['elapsed_seconds'] >= 0
        assert call_ui(app, 'cancel', {'run':info['run']}, **params).status_code == 202
    backend.progress = monitor
    with h.guard(), pytest.raises(HarnessError, match='cancelled'):
        h.next(*key, backend, approve)
    assert seen
    info = h.progress(*key)
    assert info['execution']['outcome'] == 'cancelled'
    assert info['execution']['cleanup_complete']
    assert not info['reconciliation_required']
    assert h.response_recovery_preview(*key)['stage'] == 'planning'


@pytest.mark.parametrize('ending,expected', [
    ("print(json.dumps({'type':'turn.completed'}),flush=True)", 'transport-completed'),
    ("print(json.dumps({'type':'turn.failed','error':{'message':'Native turn failed','code':'stream_closed'}}),flush=True)", 'provider-failure'),
    ('sys.exit(1)', 'provider-failure'),
    ('pass', 'incomplete-events'),
])
def test_oa14_native_error_is_retained_without_implying_terminal(tmp_path, ending, expected):
    import json
    import sys
    from engineering_harness.execution import supervise
    transport = tmp_path / 'transport'; transport.mkdir()
    error = {'type': 'error', 'message': '<native stream interrupted>', 'code': 'stream_reset',
             'recoverable': True, 'private_reasoning': 'NEVER PERSIST THIS', 'raw': {'password': 'NEVER PERSIST THIS'}}
    code = ('import json,sys,time\n'
            + 'print(json.dumps(' + repr(error) + '),flush=True)\n'
            + 'time.sleep(.12)\n' + ending)
    progress = []
    record = supervise([sys.executable, '-c', code], tmp_path, {'PATH': '/usr/bin:/bin'}, '',
                       transport, transport / 'final.json', timeout=5,
                       progress=lambda value: progress.append(value))
    assert record['outcome'] == expected and record['cleanup_complete']
    event = record['events'][0]
    assert event['error']['message'] == error['message']
    assert event['error']['code'] == 'stream_reset' and event['error']['recoverable'] is True
    assert 'terminal' not in event['error'] and event['seconds'] >= 0
    assert any(p['outcome'] == 'running' and p['events'] for p in progress)
    assert 'NEVER PERSIST THIS' not in json.dumps(record)
    for name in ('progress.json', 'transport.json'):
        assert json.loads((transport / name).read_text()) == record
    if ending.startswith('print') and expected == 'provider-failure':
        assert record['events'][-1]['error']['terminal'] is True
        assert record['events'][-1]['error']['message'] == 'Native turn failed'


def test_oa14_cancel_after_unclassified_error_preserves_actual_outcome(tmp_path):
    import sys
    import threading
    from engineering_harness.execution import supervise
    transport = tmp_path / 'transport'; transport.mkdir()
    cancel = threading.Event()
    def progress(value):
        if value['events']:
            assert value['outcome'] in {'running', 'cancelled'}
            cancel.set()
    record = supervise([sys.executable, '-c',
                        'import json,time; print(json.dumps({"type":"error","message":"Connection interrupted"}),flush=True); time.sleep(10)'],
                       tmp_path, {'PATH': '/usr/bin:/bin'}, '', transport, transport / 'final.json',
                       timeout=5, cancel=cancel, progress=progress)
    assert record['outcome'] == 'cancelled' and record['cleanup_complete']
    assert record['events'][0]['error']['message'] == 'Connection interrupted'
    assert 'terminal' not in record['events'][0]['error']


def test_oa14_error_projection_bounds_and_sensitive_payloads():
    from engineering_harness.execution import project_event
    for error in [{'message': 'authorization: Bearer private'}, {'message': 'password=private'},
                  {'message': 'api_key=private'}, {'code': 'secret-private'}]:
        event = project_event({'type': 'error', 'error': error}, 40, {})
        assert 'private' not in str(event)
        assert 'Withheld' in str(event)
    event = project_event({'type': 'turn.failed', 'error': {'message': 'm'*10000, 'category': 'c'*1000,
                          'code': 429, 'retryable': False, 'reasoning': 'NEVER RETAIN',
                          'raw': {'message': 'NEVER RETAIN'}}}, 40, {})
    assert len(event['error']['message']) < 4200 and len(event['error']['category']) < 200
    assert event['error']['code'] == '429' and event['error']['terminal'] is True
    assert event['error']['retryable'] is False and 'NEVER RETAIN' not in str(event)
    item = project_event({'type': 'item.completed', 'item': {'type': 'mcp_tool_call',
                         'error': {'message': 'Tool declined', 'code': 'denied'}}}, 2, {})
    assert item['item_type'] == 'mcp_tool_call' and item['error']['message'] == 'Tool declined'


def test_oa14_error_flood_keeps_existing_event_and_output_bounds(tmp_path):
    import json
    import sys
    from engineering_harness.execution import supervise
    transport = tmp_path / 'transport'; transport.mkdir()
    record = supervise([sys.executable, '-c',
                        'import json; [print(json.dumps({"type":"error","message":str(i)})) for i in range(250)]'],
                       tmp_path, {'PATH': '/usr/bin:/bin'}, '', transport, transport / 'final.json', timeout=5)
    assert record['outcome'] == 'incomplete-events'
    assert len(record['events']) == 200 and record['events'][0]['error']['message'] == '50'
    assert record['events'][-1]['error']['message'] == '249'
    # The supervisor still applies the existing aggregate byte limit to error events.
    other = tmp_path / 'bounded'; other.mkdir()
    record = supervise([sys.executable, '-c',
                        'import json; print(json.dumps({"type":"error","message":"x"*2000}))'],
                       tmp_path, {'PATH': '/usr/bin:/bin'}, '', other, other / 'final.json', timeout=5, limit=1024)
    assert record['outcome'] == 'output-limit' and record['cleanup_complete']
    assert len(json.dumps(record)) < 1024


def test_new_manifests_then_human_provisioning_preserve_completed_work(native):
    from conftest import approve
    from engineering_harness.configuration import ENVIRONMENT_DEFAULT
    h, repo, key, Fake, fake = native
    # Reuse the trusted native transport fixture: source is written directly,
    # unlike simulated source promotion, which correctly refuses blocked patches.
    source = fake.read_text().replace("result['scope']=['demo.py']",
        "result['scope']=['demo.py','package.json','package-lock.json','.gitignore']")
    marker = "Path(args[args.index('--output-last-message')+1])"
    insert = "if req['stage']=='implementation':\n Path('package.json').write_text('{}\\n')\n Path('.gitignore').write_text('node_modules/\\n.venv/\\n')\n result['outcome']='needs-clarification'\n"
    fake.write_text(source.replace(marker, insert+marker))
    for _ in range(3):
        h.next(*key, Fake(), approve)
    root, before = h.state(*key)
    assert before['status'] == 'blocked' and before['stage'] == 'implementation'
    reports_before = {v['path']:(root/v['path']).read_bytes() for v in before['artifacts'].values()}
    h.save_project_environment('demo', {**ENVIRONMENT_DEFAULT, 'provisioning_files':['package-lock.json']}, [], 0,
                               'Approve lockfile provisioning inside reviewed scope')
    (repo/'node_modules').mkdir(); (repo/'node_modules/package.json').write_text('{}')
    (repo/'package-lock.json').write_text('{"lockfileVersion":3}\n')
    proposal = h.provisioning_preview(*key)
    h.confirm_provisioning(*key, proposal['digest'], 'Human installed declared dependencies from the approved package source')
    assert h.state(*key)[1]['status']=='blocked'
    h.respond_to_clarification(*key,'Human installed declared dependencies; the original request is satisfied',h.state(*key)[1]['approval_version'])
    request = h.preview(*key, Fake())
    assert request['stage'] == 'implementation' and request['scope'] == before['scope']
    assert request['direction'][-1]['text'].startswith('Human installed')
    assert h.state(*key)[1]['plan_binding'] == before['plan_binding']
    assert h.state(*key)[1]['runs'] == before['runs']
    assert all((root/name).read_bytes() == text for name,text in reports_before.items())
