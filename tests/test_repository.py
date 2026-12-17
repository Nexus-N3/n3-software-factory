import os
import pytest
from engineering_harness.backends import ScriptedBackend
from engineering_harness.repository import snapshot, validate_changes, FIXTURE
from engineering_harness.storage import HarnessError, safe_path, lock, digest
from conftest import ROOT, approve, advance, create


def test_dirty_protection_and_no_git_mutation(setup,backend):
    h,repo,key=setup
    (repo/'README.md').write_text('Existing owner edit')
    with pytest.raises(HarnessError,match='Repository changed'):
        h.next(*key,backend,approve)
    h.replan(*key,'Protect owner edit')
    advance(h,key,backend,2)
    before=snapshot(repo)
    bad=ScriptedBackend({'outcome':'completed','artifacts':{
        'implementation-report.md':'Out of scope', 'validation.md':'Synthetic', 'inspection.md':'Synthetic'},
        'changes':{'README.md':'overwrite'}})
    with pytest.raises(HarnessError,match='Unauthorised or protected'):
        h.next(*key,bad,approve)
    assert snapshot(repo)==before
    assert (repo/'README.md').read_text()=='Existing owner edit'
    h.resume(*key,'Rejected unauthorised change')
    advance(h,key,backend,1)
    assert (repo/'README.md').read_text()=='Existing owner edit'


def test_no_write_to_real_repositories(setup,backend,tmp_path):
    h,_,_=setup
    repo=create(tmp_path/'not-authorised-as-fixture')
    h.register('ordinary',repo)
    key=('ordinary','engineering','attempt')
    h.create(*key,ROOT/'examples/requirements.md')
    advance(h,key,backend,2)
    before=snapshot(repo)
    with pytest.raises(HarnessError,match='disposable fixtures'):
        h.next(*key,backend,approve)
    assert snapshot(repo)==before


def test_path_escape_links_and_git_metadata(setup,tmp_path):
    h,repo,key=setup
    for path in ('../outside','/etc/passwd','.git/config','.', 'a/../b', '.env', 'a\\b'):
        with pytest.raises(HarnessError):safe_path(repo,path,allow_missing=True)
    outside=tmp_path/'outside';outside.write_text('private')
    (repo/'alias').symlink_to(outside)
    with pytest.raises(HarnessError,match='Symlink'):
        snapshot(repo)
    (repo/'alias').unlink()
    os.link(outside,repo/'hardlink')
    with pytest.raises(HarnessError,match='single-link'):
        snapshot(repo)
    (repo/'hardlink').unlink()
    (repo/'nested').mkdir();(repo/'nested/.git').mkdir();(repo/'nested/data.txt').write_text('x')
    with pytest.raises(HarnessError):safe_path(repo,'nested/data.txt')
    assert outside.read_text()=='private'


def test_read_only_result_rejects_source_changes(setup):
    h,repo,key=setup
    before=snapshot(repo)
    bad=ScriptedBackend({'outcome':'completed','artifacts':{'assessment.md':'x','implementation-plan.md':'x'},'scope':['demo.py'],'changes':{'demo.py':'bad'}})
    with pytest.raises(HarnessError,match='Read-only'):
        h.next(*key,bad,approve)
    assert snapshot(repo)==before


def test_workspace_lock(setup):
    h,_,_=setup
    with h.guard():
        with pytest.raises(HarnessError,match='processing another action'):
            with h.guard():pass


def test_staged_and_untracked_work_is_preserved(setup,backend):
    import subprocess
    h,repo,key=setup
    (repo/'README.md').write_text('Owner staged change')
    # Fixture construction only, not a harness Git mutation.
    subprocess.run(['git','-C',str(repo),'add','--','README.md'],check=True,capture_output=True,timeout=5)
    (repo/'notes.txt').write_text('Untracked owner work')
    h.replan(*key,'Protect staged and untracked fixture work')
    before=snapshot(repo)
    assert {'README.md','notes.txt'}<=set(before['dirty'])
    advance(h,key,backend,3)
    after=snapshot(repo)
    assert after['head']==before['head'] and after['index']==before['index']
    assert after['files']['README.md']==before['files']['README.md']
    assert after['files']['notes.txt']==before['files']['notes.txt']


@pytest.mark.parametrize('stream',['stdout','stderr'])
def test_git_output_is_bounded_while_process_is_running(tmp_path,monkeypatch,stream):
    import time
    import engineering_harness.repository as repository
    fake=tmp_path/'git'
    # Keep writing forever: checking a completed process's output cannot pass.
    fake.write_text('#!/usr/bin/python3\nimport os\nwhile True: os.write('+('1' if stream=='stdout' else '2')+', b"x"*8192)\n')
    fake.chmod(0o700)
    monkeypatch.setattr(repository,'GIT',str(fake))
    monkeypatch.setattr(repository,'GIT_STDOUT_LIMIT',4096)
    monkeypatch.setattr(repository,'GIT_STDERR_LIMIT',4096)
    started=time.monotonic()
    with pytest.raises(HarnessError,match=stream+' exceeds output limit'):
        repository.git_read(tmp_path,'status')
    assert time.monotonic()-started<5


def test_git_deadline_and_allowed_exit_are_preserved(tmp_path,monkeypatch):
    import engineering_harness.repository as repository
    fake=tmp_path/'git';fake.write_text('#!/usr/bin/python3\nimport time\ntime.sleep(10)\n')
    fake.chmod(0o700)
    monkeypatch.setattr(repository,'GIT',str(fake))
    monkeypatch.setattr(repository,'GIT_TIMEOUT',.2)
    with pytest.raises(HarnessError,match='timed out'):repository.git_read(tmp_path,'status')
    fake.write_text('#!/usr/bin/python3\nimport os\nos.write(1,b"normal output")\nos.write(2,b"diagnostic")\nraise SystemExit(1)\n')
    assert repository.git_read(tmp_path,'status',allowed=(1,))==b'normal output'
    with pytest.raises(HarnessError,match='diagnostic'):repository.git_read(tmp_path,'status')


def test_ignored_environment_exclusion_keeps_relevant_source(setup,monkeypatch):
    import engineering_harness.repository as repository
    h,repo,key=setup
    (repo/'.gitignore').write_text('.venv/\nvenv/\nnode_modules/\ngenerated/\n')
    for name in repository.ENVIRONMENT_DIRS:
        directory=repo/name;directory.mkdir()
        # An unsupported link would fail source inspection if not excluded.
        (directory/'runtime').symlink_to('/usr/bin/python3')
    (repo/'generated').mkdir();(repo/'generated/maintained.py').write_text('ignored source')
    (repo/'generated/venv').mkdir();(repo/'generated/venv/source.py').write_text('nested names remain source')
    returned=[]
    original=repository.git_read
    def observe(root,*args,**kwargs):
        data=original(root,*args,**kwargs)
        if '--ignored' in args:
            returned.extend(data.split(b'\0'))
            assert all(':(top,exclude)'+name in args for name in repository.ENVIRONMENT_DIRS)
        return data
    monkeypatch.setattr(repository,'git_read',observe)
    before=repository.direct_snapshot(repo)
    assert not any(entry.startswith((b'.venv/',b'venv/',b'node_modules/')) for entry in returned)
    assert 'generated/maintained.py' in before['files']
    assert 'generated/venv/source.py' in before['files']
    (repo/'generated/maintained.py').write_text('changed relevant ignored source')
    after=repository.direct_snapshot(repo)
    assert [r['path'] for r in repository.observed_changes(before,after)]==['generated/maintained.py']
