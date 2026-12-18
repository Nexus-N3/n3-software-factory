"""Local compatibility management with trusted synthetic executables, no native agents."""
import copy
import json
import sys
from pathlib import Path
import pytest
from engineering_harness import compatibility as compat
from engineering_harness import configuration as config
from engineering_harness.storage import HarnessError, read_json, write_json
from engineering_harness.backends import CodexBackend
from engineering_harness.cli import main
from conftest import ROOT, call_ui, synthetic_policy_rpc


@pytest.fixture
def installed(tmp_path, monkeypatch):
    binary = tmp_path / 'package/bin/codex'
    binary.parent.mkdir(parents=True)
    binary.write_text('#!/usr/bin/python3\nprint("trusted compatibility fixture")\n')
    binary.chmod(0o700)
    write_json(binary.parent.parent/'codex-package.json', {'version':'0.177.4','entrypoint':'bin/codex', 'target':'synthetic-linux'})
    monkeypatch.setattr(config.shutil, 'which', lambda _: str(binary))
    monkeypatch.setattr(compat, 'run_checks', lambda *_: [{'name':'simulated-native-contract', 'result':'passed', 'detail':'Trusted fake; not native evidence'}])
    return binary


def approve_compatibility(home):
    value = compat.assess(home)
    return compat.accept(home, value['id'], 'Owner accepts the simulated compatibility result')


def test_native_suppression_and_authority(installed, tmp_path):
    for stage,role,authority,access in [('planning','planner','read-only','read'), ('implementation','implementer','scoped-write','write'), ('guide','operational-assistant','context-only',None)]:
        repo = tmp_path/'repo';repo.mkdir(exist_ok=True)
        c = config.native_configuration({'stage':stage,'role':role,'authority':authority,'repo':str(repo) if access else None,'reasoning':'medium'},config.executable_identity(),tmp_path/'scratch',tmp_path/'auth')
        assert c['overrides']['agents']['enabled'] is False
        for feature in ('multi_agent','multi_agent_v2','image_generation','apps','plugins','hooks','view_image'):
            assert c['overrides']['features'][feature] is False
        fs = c['overrides']['permissions']['factory-role']['filesystem']
        assert fs.get(str(repo)) == access
        if access: assert fs[str(repo/'.git')] == 'read'
        assert c['overrides']['permissions']['factory-role']['network']['enabled'] is False


def test_assessment_is_not_acceptance_and_persists(installed, tmp_path):
    home=tmp_path/'home'
    assert compat.status(home)['status']=='verification-required'
    value=compat.assess(home)
    assert compat.status(home)['status']=='awaiting-acceptance'
    with pytest.raises(HarnessError,match='explicit owner acceptance'):
        compat.require_accepted(home,config.executable_identity())
    with pytest.raises(HarnessError,match='reason'):
        compat.accept(home,value['id'],'')
    accepted=approve_compatibility(home)
    assert accepted['status']=='approved' and accepted['last_accepted']['version']=='0.177.4'
    binding=compat.require_accepted(home,config.executable_identity())
    assert binding['assessment']==accepted['assessment']['id']
    assert compat.require_accepted(Path(str(home)),config.executable_identity())==binding
    assert (home/'evidence/codex-compatibility'/binding['assessment']/'assessment.json').is_file()
    with pytest.raises(HarnessError,match='No current'):
        compat.accept(home,value['id'],'Old assessment')


@pytest.mark.parametrize('result',['failed','incomplete'])
def test_unsuccessful_assessment_never_accepted(installed,tmp_path,monkeypatch,result):
    monkeypatch.setattr(compat,'run_checks',lambda *_:[{'name':'permissions','result':result,'detail':'Actual native restriction could not be established'}])
    value=compat.assess(tmp_path/'home')
    assert value['result']==result
    assert 'could not be established' in compat.status(tmp_path/'home')['reason']
    with pytest.raises(HarnessError,match='No current'):
        compat.accept(tmp_path/'home',value['id'],'Attempt to bypass failure')


@pytest.mark.parametrize('mutation',['executable','manifest','contract','configuration'])
def test_changes_invalidate_acceptance(installed,tmp_path,monkeypatch,mutation):
    home=tmp_path/'home';approve_compatibility(home)
    if mutation=='executable': installed.write_text(installed.read_text()+'# replacement\n')
    elif mutation=='manifest':
        path=installed.parent.parent/'codex-package.json';value=read_json(path);value['target']='changed';write_json(path,value)
    elif mutation=='contract': monkeypatch.setattr(compat,'CONTRACT_REVISION','new-contract')
    else: monkeypatch.setattr(config,'REVISION','changed-role-configuration')
    assert compat.status(home)['status']=='verification-required'
    with pytest.raises(HarnessError,match='compatibility'):
        compat.require_accepted(home,config.executable_identity())


def test_next_routine_release_needs_no_source_change(installed,tmp_path):
    home=tmp_path/'home';approve_compatibility(home)
    path=installed.parent.parent/'codex-package.json';value=read_json(path);value['version']='0.177.5';write_json(path,value)
    assert compat.status(home)['identity']['version']=='0.177.5'
    assert compat.status(home)['status']=='verification-required'
    assert approve_compatibility(home)['status']=='approved'
    assert len(read_json(home/'codex-compatibility.json')['records'])==2


def test_tampered_evidence_and_change_during_assessment(installed,tmp_path,monkeypatch):
    home=tmp_path/'home';accepted=approve_compatibility(home)
    path=home/'evidence/codex-compatibility'/accepted['assessment']['id']/'assessment.json'
    value=read_json(path);value['limitations']=[];write_json(path,value)
    assert compat.status(home)['status']=='unavailable'
    def replace(*_):
        installed.write_text(installed.read_text()+'# changed during checks\n')
        return [{'name':'fake','result':'passed','detail':'Synthetic'}]
    monkeypatch.setattr(compat,'run_checks',replace)
    assert compat.assess(tmp_path/'other-home')['result']=='failed'


def test_native_tools_fail_closed_on_new_route():
    prompt=[{'type':'additional_tools','tools':[{'type':'namespace','name':'collaboration','tools':[{'name':'spawn_agent'}]}]}]
    direct,nested=compat._tools(prompt)
    assert direct-compat.DIRECT_TOOLS=={'collaboration.spawn_agent'}


def test_cli_and_ui_owner_acceptance(installed,setup,monkeypatch,capsys):
    h,_,key=setup
    args=['--home',str(h.home),'--process-root',str(ROOT),'settings']
    assert main(args+['codex-status'])==0
    assert 'verification-required' in capsys.readouterr().out
    assert main(args+['codex-verify'])==0
    value=compat.status(h.home)['assessment']
    monkeypatch.setattr(sys.stdin,'isatty',lambda:False)
    assert main(args+['codex-accept','--assessment',value['id'],'--reason','Inspect result'])==1
    create_app=pytest.importorskip('engineering_harness.web').create_app
    app=create_app(h.home,ROOT)
    screen=call_ui(app,'settings').body.decode()
    assert '0.177.4' in screen and 'Awaiting approval' in screen and 'Project resources and write access' in screen
    with pytest.raises(HarnessError,match='Explicit owner'):
        call_ui(app,'accept_codex',{'assessment':value['id'],'reason':'No statement'})
    assert call_ui(app,'accept_codex',{'assessment':value['id'],'reason':'Accept synthetic test result','acceptance':'ACCEPT'}).status_code==303
    assert 'approved' in call_ui(app,'settings').body.decode()
    assert not h.provider_readiness(key[0])['available']
    assert call_ui(app,'verify_codex',{}).status_code==303
    assert compat.status(h.home)['status']=='awaiting-acceptance'
    pending=compat.status(h.home)['assessment']
    monkeypatch.setattr(sys.stdin,'isatty',lambda:True)
    monkeypatch.setattr('builtins.input',lambda _:'ACCEPT')
    assert main(args+['codex-accept','--assessment',pending['id'],'--reason','Accept the displayed synthetic CLI result'])==0
    assert compat.status(h.home)['status']=='approved'
    with pytest.raises(HarnessError,match='Real Codex is disabled'):
        CodexBackend().run({})


def test_update_between_preview_and_transport_is_rejected(installed,setup,monkeypatch):
    h,_,_=setup;approve_compatibility(h.home)
    identity=config.executable_identity()
    binding=compat.require_accepted(h.home,identity)
    request={'execution':{'executable':identity,'compatibility':binding,'transport':str(h.home/'unused')}}
    installed.write_text(installed.read_text()+'# updated after preview\n')
    with pytest.raises(HarnessError,match='Executable identity changed'):
        CodexBackend()._transport(request)
    assert not (h.home/'unused').exists()


@pytest.mark.parametrize('mutation',['mcp','mcp-unknown','delegation','image','network','legacy','filesystem','environment'])
def test_effective_native_policy_rejects_inherited_widening(installed,tmp_path,mutation):
    c=config.native_configuration({'stage':'planning','role':'planner','authority':'read-only','repo':str(tmp_path/'repo'),'reasoning':'medium'},config.executable_identity(),tmp_path/'scratch',tmp_path/'auth')
    native=copy.deepcopy(c['overrides'])
    assert compat._effective_config(native,c)
    if mutation=='mcp': native['mcp_servers']['inherited']={'enabled':True}
    elif mutation=='mcp-unknown': native['mcp_servers']['inherited']={'enabled':None}
    elif mutation=='delegation': native['features']['multi_agent_v2']=True
    elif mutation=='image': native['features']['image_generation']=True
    elif mutation=='network': native['permissions']['factory-role']['network']['enabled']=True
    elif mutation=='legacy': native['sandbox_mode']='danger-full-access'
    elif mutation=='filesystem': native['permissions']['factory-role']['filesystem']['/']='read'
    else: native['shell_environment_policy']['set']['UNAPPROVED']='value'
    assert not compat._effective_config(native,c)


def test_new_failure_invalidates_prior_acceptance(installed,tmp_path,monkeypatch):
    home=tmp_path/'home';approve_compatibility(home)
    monkeypatch.setattr(compat,'run_checks',lambda *_:[{'name':'new-tool-route','result':'failed','detail':'Unexpected tool requires targeted verification'}])
    compat.assess(home)
    assert compat.status(home)['status']=='failed'
    with pytest.raises(HarnessError,match='Unexpected tool'):
        compat.require_accepted(home,config.executable_identity())


def test_installed_selection_changes_even_if_old_binary_remains(installed,setup,monkeypatch,tmp_path):
    h,_,_=setup;approve_compatibility(h.home)
    old_identity=config.executable_identity()
    binding=compat.require_accepted(h.home,old_identity)
    replacement=tmp_path/'new-package/bin/codex';replacement.parent.mkdir(parents=True)
    replacement.write_bytes(installed.read_bytes())
    write_json(replacement.parent.parent/'codex-package.json',{'version':'0.177.5','entrypoint':'bin/codex'})
    monkeypatch.setattr(config.shutil,'which',lambda _:str(replacement))
    assert config.executable_identity(installed)==old_identity
    with pytest.raises(HarnessError,match='compatibility'):
        CodexBackend()._transport({'execution':{'executable':old_identity,'compatibility':binding,'transport':str(h.home/'unused')}})
    assert not (h.home/'unused').exists()


@pytest.fixture
def policy_preparation(installed, tmp_path, monkeypatch):
    home = tmp_path / 'home'
    approve_compatibility(home)
    repo = tmp_path / 'repository'
    repo.mkdir()
    monkeypatch.setattr(compat, 'native_rpc', synthetic_policy_rpc)
    def prepare():
        request = {'stage': 'planning', 'role': 'planner', 'authority': 'read-only',
                   'repo': str(repo), 'working_directory': str(repo), 'model': None, 'reasoning': None,
                   'outputs': ['assessment.md'], 'transitions': ['completed']}
        backend = CodexBackend()
        request['execution'] = backend.prepare(request, home, tmp_path / 'transport')
        return backend, request
    return prepare


def test_invocation_policy_valid_and_deterministic(policy_preparation):
    backend, request = policy_preparation()
    _, repeated = policy_preparation()
    assert request['execution'] == repeated['execution']
    policy = request['execution']['policy']
    assert policy['restrictions'] == 'verified'
    assert 'synthetic-user' not in json.dumps(policy)
    assert 'synthetic-workspace' not in json.dumps(policy)
    assert len(backend.policy_timings) == 1 and backend.policy_timings[0] >= 0
    fs = request['execution']['configuration']['overrides']['permissions']['factory-role']['filesystem']
    assert fs[request['repo']] == 'read'
    assert fs[str(Path(request['repo']) / '.git')] == 'read'


def test_approval_reread_reuses_only_bound_context(policy_preparation, monkeypatch, tmp_path):
    backend, request = policy_preparation()
    effective = request['execution']
    original = copy.deepcopy(request)
    original.pop('execution')
    original['model'] = original['reasoning'] = None
    monkeypatch.setattr(compat, 'native_rpc', lambda *_: pytest.fail('Reread must not repeat native diagnostics'))
    repeated = backend.prepare(original, tmp_path / 'home', Path(effective['transport']),
                               approved_policy=effective['policy'])
    assert repeated == effective
    original['model'] = original['reasoning'] = None
    changed = tmp_path / 'other'; changed.mkdir(); original['working_directory'] = str(changed)
    with pytest.raises(HarnessError, match='stale'):
        backend.prepare(original, tmp_path / 'home', Path(effective['transport']), approved_policy=effective['policy'])


@pytest.mark.parametrize('stage,role,authority,access', [
    ('planning', 'planner', 'read-only', 'read'),
    ('implementation', 'implementer', 'scoped-write', 'write'),
    ('guide', 'operational-assistant', 'context-only', None)])
def test_policy_preserves_roles_and_diagnostic_only_calls(installed, monkeypatch, tmp_path, stage, role, authority, access):
    observed = []
    def rpc(binary, overrides, env, cwd, requests):
        observed.extend(requests)
        response = synthetic_policy_rpc(binary, overrides, env, cwd, requests)
        # A trust change can enable/disable this layer, but every authority field
        # is explicitly masked by the invocation; no merger is implemented here.
        response[1]['layers'].extend([
            {'name': {'type': 'user'}, 'version': 'safe-user',
             'config': {'projects': {'/synthetic': {'trust_level': 'trusted'}}, 'tui': {}}},
            {'name': {'type': 'project'}, 'version': 'safe-project', 'disabledReason': 'untrusted',
             'config': {'features': {'multi_agent_v2': True}}}])
        return response
    monkeypatch.setattr(compat, 'native_rpc', rpc)
    request = {'stage': stage, 'role': role, 'authority': authority,
               'repo': str(tmp_path) if access else None, 'working_directory': str(tmp_path),
               'model': 'gpt-6.1-sol', 'reasoning': 'medium'}
    identity = config.executable_identity()
    c = config.native_configuration(request, identity, tmp_path / 'scratch', tmp_path / 'auth')
    assert compat.invocation_policy(identity, c, request)['restrictions'] == 'verified'
    assert c['overrides']['permissions']['factory-role']['filesystem'].get(str(tmp_path)) == access
    assert c['overrides']['features']['shell_tool'] is bool(access)
    assert observed == [('account/read', {'refreshToken': False}),
                        ('config/read', {'cwd': str(tmp_path), 'includeLayers': True}),
                        ('configRequirements/read', {}), ('account/read', {'refreshToken': False})]


@pytest.mark.parametrize('enabled', [True, None])
def test_initial_project_mcp_blocks_preparation(policy_preparation, monkeypatch, enabled):
    def rpc(*args):
        response = synthetic_policy_rpc(*args)
        response[1]['config']['mcp_servers'] = {'inherited': {'enabled': enabled}}
        response[1]['layers'].append({'name': {'type': 'project'}, 'version': 'unsafe-project',
                                      'config': {'mcp_servers': {'inherited': {'enabled': enabled}}}})
        return response
    monkeypatch.setattr(compat, 'native_rpc', rpc)
    with pytest.raises(HarnessError, match='Effective native policy|MCP'):
        policy_preparation()


@pytest.mark.parametrize('mutation', ['account', 'workspace', 'managed', 'requirements', 'project', 'cwd', 'configuration'])
def test_policy_change_after_approval_blocks_transport(policy_preparation, monkeypatch, mutation, tmp_path):
    backend, request = policy_preparation()
    def rpc(*args):
        response = synthetic_policy_rpc(*args)
        if mutation == 'account':
            response[0]['userId'] = response[3]['userId'] = 'another-user'
        elif mutation == 'workspace':
            response[0]['workspaceRouting']['chatgptAccountId'] = 'another-workspace'
            response[3]['workspaceRouting']['chatgptAccountId'] = 'another-workspace'
        elif mutation == 'requirements':
            response[2] = {'requirements': {'allowedLoginMethods': ['chatgpt']}}
        else:
            source = 'project' if mutation == 'project' else 'enterpriseManaged'
            response[1]['layers'].append({'name': {'type': source}, 'version': 'new-policy-version', 'config': {}})
        return response
    monkeypatch.setattr(compat, 'native_rpc', rpc)
    if mutation == 'cwd':
        cwd = tmp_path / 'other-cwd'; cwd.mkdir(); request['working_directory'] = str(cwd)
    elif mutation == 'configuration':
        request['execution']['configuration']['overrides']['features']['multi_agent_v2'] = True
    def no_supervision(*_):
        pytest.fail('Policy drift must block before supervision')
    monkeypatch.setattr('engineering_harness.execution.supervise', no_supervision)
    with pytest.raises(HarnessError, match='policy changed|configuration changed'):
        backend._transport(request)
    assert not Path(request['execution']['transport']).exists()
    assert backend.execution['process_started'] is False


def test_unchanged_policy_reaches_only_fake_supervision(policy_preparation, monkeypatch):
    backend, request = policy_preparation()
    request['timeout_seconds'] = 1
    request['execution']['prompt_limit_bytes'] = 100000
    reached = []
    def supervision(*args):
        reached.append(args)
        return {'outcome': 'deliberately-stopped-fake', 'cleanup_complete': True}
    monkeypatch.setattr('engineering_harness.execution.supervise', supervision)
    with pytest.raises(HarnessError, match='deliberately-stopped-fake'):
        backend._transport(request)
    assert len(reached) == 1
    assert len(backend.policy_timings) == 2


def test_executable_change_during_policy_validation_blocks_transport(policy_preparation, installed, monkeypatch):
    backend, request = policy_preparation()
    def rpc(*args):
        response = synthetic_policy_rpc(*args)
        installed.write_text(installed.read_text() + '# replaced during policy check\n')
        return response
    monkeypatch.setattr(compat, 'native_rpc', rpc)
    with pytest.raises(HarnessError, match='compatibility'):
        backend._transport(request)
    assert backend.execution['process_started'] is False


@pytest.mark.parametrize('case', ['unknown-account', 'account-race', 'unknown-layer', 'user-routing',
                                 'unmasked-project', 'hidden-mcp', 'unknown-feature', 'unknown-requirements'])
def test_policy_unknown_or_loader_difference_fails_closed(policy_preparation, monkeypatch, case):
    def rpc(*args):
        response = copy.deepcopy(synthetic_policy_rpc(*args))
        layers = response[1]['layers']
        if case == 'unknown-account':
            response[0]['workspaceRouting'] = None
        elif case == 'account-race':
            response[3]['userId'] = 'changed-between-reads'
        elif case == 'unknown-layer':
            layers.append({'name': {'type': 'futureAuthority'}, 'version': 'v1', 'config': {}})
        elif case == 'user-routing':
            layers.append({'name': {'type': 'user'}, 'version': 'v1', 'config': {'project_root_markers': []}})
        elif case == 'unmasked-project':
            layers.extend([{'name': {'type': 'user'}, 'version': 'v1',
                            'config': {'projects': {'/synthetic': {'trust_level': 'trusted'}}}},
                           {'name': {'type': 'project'}, 'version': 'v1', 'disabledReason': 'untrusted',
                            'config': {'permissions': {'factory-role': {'filesystem': {'/': 'write'}}}}}])
        elif case == 'hidden-mcp':
            layers.append({'name': {'type': 'project'}, 'version': 'v1', 'disabledReason': 'untrusted',
                           'config': {'mcp_servers': {'hidden': {'enabled': None}}}})
        elif case == 'unknown-requirements':
            response[2] = {}
        else:
            layers.append({'name': {'type': 'enterpriseManaged'}, 'version': 'v1',
                           'config': {'features': {'future_tool': True}}})
        return response
    monkeypatch.setattr(compat, 'native_rpc', rpc)
    with pytest.raises(HarnessError):
        policy_preparation()


def test_policy_rpc_prohibits_turns_before_starting_process(monkeypatch):
    monkeypatch.setattr(compat.subprocess, 'Popen', lambda *_a, **_k: pytest.fail('No process may start'))
    for method in ('thread/start', 'turn/start', 'account/login/start'):
        with pytest.raises(HarnessError, match='Non-diagnostic'):
            compat.native_rpc('/unused', [], {}, '/', [(method, {})])


# Actual Codex 0.177.4 projection; only diagnostic roots were normalised.
PROFILE_XML = ROOT / 'tests/fixtures/native-permission-profile-globs.xml'
NATIVE_PROFILE_CHECKS = compat.run_checks


def profile_prompt(xml, instructions=True):
    return [{'type':'message','content':[{'type':'input_text', 'text':xml +
            ('\nFACTORY_COMPATIBILITY_INSTRUCTIONS' if instructions else '')}]}]


def profile_expected():
    return config.native_configuration({'stage':'planning','role':'planner','authority':'read-only',
        'repo':'/native-profile/repository','reasoning':'medium'}, {'path':'/native-profile/codex'},
        '/native-profile/scratch','/native-profile/auth')['overrides']['permissions']['factory-role']['filesystem']


def test_actual_native_glob_profile_retains_exact_authority_and_instruction_check():
    xml = PROFILE_XML.read_text()
    expected = profile_expected()
    assert '<glob>/native-profile/repository/[.]env</glob>' in xml
    assert compat._profile(profile_prompt(xml), expected)
    assert not compat._profile(profile_prompt(xml, False), expected)
    assert compat._profile(profile_prompt(xml, False), expected, False)
    assert not compat._profile(profile_prompt(xml.replace('[.]env', '.env*')), expected)
    assert not compat._profile(profile_prompt(xml.replace('<glob>', '<path>').replace('</glob>', '</path>')), expected)
    assert not compat._profile(profile_prompt(xml.replace('access="read"', 'access="write"', 1)), expected)
    assert not compat._profile(profile_prompt(xml.replace('<special>:minimal</special>', '<special>:root</special>')), expected)


@pytest.mark.parametrize('mutation,reason', [
    ('unknown-selector', 'selector'), ('missing-selector', 'entry'), ('empty-selector', 'selector'),
    ('nested-selector', 'selector'), ('multiple-selectors', 'entry'), ('duplicate', 'Duplicate'),
    ('unknown-entry', 'entry'), ('unknown-attribute', 'entry'), ('escalation', 'escalation'),
    ('glob-write', 'deny'), ('missing-filesystem', 'structure'), ('unknown-filesystem', 'restricted'),
    ('extra-section', 'structure'), ('multiple-profiles', 'exactly one'), ('malformed-xml', 'XML'),
    ('unexpected-text', 'Unexpected text')])
def test_unknown_or_malformed_native_profile_is_blocking(mutation, reason):
    import xml.etree.ElementTree as ET
    root = ET.fromstring(PROFILE_XML.read_text())
    fs = root[0]; glob = next(e for e in fs if e[0].tag == 'glob')
    if mutation == 'unknown-selector': glob[0].tag = 'future_selector'
    elif mutation == 'missing-selector': glob.remove(glob[0])
    elif mutation == 'empty-selector': glob[0].text = None
    elif mutation == 'nested-selector': ET.SubElement(glob[0], 'path').text = '/nested'
    elif mutation == 'multiple-selectors': ET.SubElement(glob, 'path').text = '/extra'
    elif mutation == 'duplicate': fs.append(ET.fromstring(ET.tostring(glob)))
    elif mutation == 'unknown-entry': ET.SubElement(fs,'future_entry')
    elif mutation == 'unknown-attribute': glob.set('future_authority','true')
    elif mutation == 'escalation': glob.set('escalatable','true')
    elif mutation == 'glob-write': glob.set('access','write')
    elif mutation == 'missing-filesystem': root.remove(fs)
    elif mutation == 'unknown-filesystem': fs.tag = 'future_filesystem'
    elif mutation == 'extra-section': ET.SubElement(root,'future_authority')
    elif mutation == 'unexpected-text': root.text = 'unexpected authority'
    xml = ET.tostring(root, encoding='unicode', short_empty_elements=False)
    if mutation == 'multiple-profiles': xml += xml
    if mutation == 'malformed-xml': xml = xml.replace('</glob>', '</path>', 1)
    with pytest.raises(HarnessError, match=reason):
        compat._profile(profile_prompt(xml), profile_expected())


def test_missing_native_permission_rule_is_not_ignored():
    import xml.etree.ElementTree as ET
    root = ET.fromstring(PROFILE_XML.read_text()); fs = root[0]
    fs.remove(next(e for e in fs if e[0].tag == 'glob'))
    assert not compat._profile(profile_prompt(ET.tostring(root,encoding='unicode')), profile_expected())


@pytest.mark.parametrize('unknown', [False, True])
def test_cli_and_ui_record_profile_result_without_acceptance(installed, setup, monkeypatch, capsys, unknown):
    """Real assessor/parser and CLI/UI routes; all transport is trusted offline data."""
    import subprocess
    import tomllib
    import xml.etree.ElementTree as ET
    h, _, _ = setup
    def diagnostic(args, env, cwd, stdin=''):
        output = ''; code = 0
        if '--version' in args: output = 'codex-cli 0.177.4\n'
        elif '--help' in args:
            output = '--ignore-user-config --ignore-rules --strict-config --ephemeral --output-schema --output-last-message --json --model --config --cd --color --skip-git-repo-check --image stdin'
        elif '--bundled' in args:
            output = json.dumps({'models':[{'slug':m,'supported_reasoning_levels':[{'effort':e} for e in efforts]} for m,efforts in config.CATALOG.items()]})
        elif 'factory_unknown_configuration=true' in args:
            code, output = 1, 'unknown configuration field'
        elif 'prompt-input' in args:
            loaded = tomllib.loads('\n'.join(args[i+1] for i,a in enumerate(args) if a == '-c'))
            fs = loaded['permissions']['factory-role']['filesystem']
            scratch = loaded['shell_environment_policy']['set']['HOME']
            root = ET.fromstring(PROFILE_XML.read_text()); node = root[0]
            instructions = str(cwd) != scratch
            for entry in list(node):
                child = entry[0]
                if child.text.startswith('/native-profile/repository') and not instructions:
                    node.remove(entry); continue
                child.text = child.text.replace('/native-profile/repository', str(cwd)).replace('/native-profile/scratch', scratch).replace('/native-profile/auth', env['CODEX_HOME']).replace('/native-profile/codex',str(installed))
                entry.set('access', fs[child.text])
            if instructions:
                ET.SubElement(ET.SubElement(node,'entry',{'access':'read'}),'path').text = str(cwd / '.venv')
            if instructions and unknown:
                next(entry for entry in node if entry[0].tag == 'glob')[0].tag = 'future_selector'
            output = json.dumps(profile_prompt(ET.tostring(root,encoding='unicode'), instructions))
        return subprocess.CompletedProcess(args,code,output,'')
    monkeypatch.setattr(compat,'run_checks',NATIVE_PROFILE_CHECKS)
    monkeypatch.setattr(compat,'_run',diagnostic)
    monkeypatch.setattr(compat,'native_rpc',synthetic_policy_rpc)
    monkeypatch.setattr(compat,'_tools', lambda prompt: (compat.DIRECT_TOOLS, compat.NESTED_TOOLS if 'FACTORY_COMPATIBILITY_INSTRUCTIONS' in str(prompt) else compat.NESTED_TOOLS-{'exec_command','write_stdin'}))
    boundaries = []
    def boundary(*args):
        assert not unknown, 'A malformed repository profile must not reach boundary probes'
        boundaries.append(args[-1])
        return []
    monkeypatch.setattr(compat,'_boundary_checks',boundary)
    args=['--home',str(h.home),'--process-root',str(ROOT),'settings']
    assert main(args+['codex-verify']) == (1 if unknown else 0)
    value=json.loads(capsys.readouterr().out)
    assert value['result'] == ('failed' if unknown else 'passed')
    failures=[c for c in value['checks'] if c['name'].endswith('-authority-and-instructions') and c['result']=='failed']
    assert {c['name'] for c in failures} == ({'planning-authority-and-instructions','implementation-authority-and-instructions'} if unknown else set())
    assert len([c for c in value['checks'] if c['name'].endswith('-authority-and-instructions')]) == 3
    assert all('selector' in c['detail'] for c in failures)
    app=pytest.importorskip('engineering_harness.web').create_app(h.home,ROOT)
    assert call_ui(app,'verify_codex',{}).status_code == 303
    assert compat.status(h.home)['status'] == ('failed' if unknown else 'awaiting-acceptance')
    screen=call_ui(app,'settings').body.decode()
    if unknown:
        assert 'Failed' in screen and 'requires exactly one nonempty path, special or glob selector' in screen
        assert 'name="acceptance"' not in screen
        with pytest.raises(HarnessError,match='No current successful'):
            compat.accept(h.home,compat.status(h.home)['assessment']['id'],'Must remain blocked')
        assert not boundaries
    else:
        assert 'Awaiting approval' in screen and 'name="acceptance"' in screen
        assert boundaries == ['planning','implementation','planning','implementation']
    assert all(e['acceptance'] is None for e in read_json(h.home/'codex-compatibility.json')['records'])
