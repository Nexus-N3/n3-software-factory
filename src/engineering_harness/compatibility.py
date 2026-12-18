"""Local, no-inference Codex compatibility evidence and explicit acceptance.

No version allowlist, installer, live-provider switch or background work.
"""
from pathlib import Path
import json
import re
import subprocess
import tempfile
import base64
import selectors
import time
import xml.etree.ElementTree as ET
from . import configuration as config
from .storage import HarnessError, digest, now, uid, read_json, write_json, safe_path, sha

CONTRACT_REVISION = "native-exec-compatibility-2"
DIRECT_TOOLS = {"functions.exec", "functions.wait", "functions.request_user_input_async", "clock.sleep"}
NESTED_TOOLS = {"apply_patch", "exec_command", "write_stdin", "list_mcp_resources",
                "list_mcp_resource_templates", "read_mcp_resource", "clock__curr_time"}
LIMITATIONS = ["No authenticated inference: model availability, structured responses and usage are established through separately approved specialist invocations.",
               "Target-specific write acceptance requires native checks on a disposable replica of the registered target boundary layout, including absent sensitive paths. Layout changes invalidate write readiness.",
               "Compatibility acceptance does not enable real execution or grant repository/invocation authority."]


def contract_digest():
    identity = {"path": "/compatibility/codex"}
    profiles = {}
    for stage, role, authority in (("planning", "planner", "read-only"), ("implementation", "implementer", "scoped-write"), ("guide", "operational-assistant", "context-only")):
        request = {"stage": stage, "role": role, "authority": authority, "repo": None if authority == "context-only" else "/compatibility/repo", "reasoning": "medium"}
        profiles[stage] = config.native_configuration(request, identity, "/compatibility/scratch", "/compatibility/auth")["overrides"]
    policy_files = {}
    for path in (Path('/etc/codex/config.toml'), Path('/etc/codex/requirements.toml'), Path('/etc/codex/managed_config.toml')):
        try:
            info = path.stat()
            policy_files[str(path)] = [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns]
        except FileNotFoundError:
            policy_files[str(path)] = None
    return digest({"revision": CONTRACT_REVISION, "profiles": profiles, "catalog": config.CATALOG, "local_policy_identity": policy_files,
                   "direct_tools": sorted(DIRECT_TOOLS), "nested_tools": sorted(NESTED_TOOLS),
                   "configuration_revision": config.REVISION, "configuration_builder": sha(Path(config.__file__).read_bytes()),
                   "transport_contract": {name: sha(Path(__file__).with_name(name).read_bytes()) for name in ('backends.py', 'execution.py')},
                   "assessor": sha(Path(__file__).read_bytes())})


def _index(home):
    path = Path(home) / "codex-compatibility.json"
    value = read_json(safe_path(Path(home), 'codex-compatibility.json')) if path.exists() or path.is_symlink() else {"version": 1, "records": []}
    if value.get("version") != 1 or not isinstance(value.get("records"), list):
        raise HarnessError("Invalid local Codex compatibility configuration")
    return value


def assessment(home, entry):
    value = read_json(safe_path(Path(home), "evidence/codex-compatibility/" + entry["id"] + "/assessment.json"))
    if digest(value) != entry["digest"]:
        raise HarnessError("Compatibility assessment evidence changed; verify again")
    return value


def status(home, target=None):
    """Metadata only: never launch Codex from a readiness or settings GET."""
    result = {"status": "verification-required", "identity": None, "assessment": None, "last_accepted": None,
              "contract_revision": CONTRACT_REVISION, "reason": "Installed identity requires local compatibility verification."}
    try:
        entries = _index(home)["records"]
        for entry in reversed(entries):
            if entry.get("target") == target and entry.get("acceptance"):
                result["last_accepted"] = {"id": entry["id"], **entry["acceptance"]}
                break
        identity = config.executable_identity()
        result["identity"] = identity
        for entry in reversed(entries):
            if entry.get("target") != target:
                continue
            value = assessment(home, entry)
            if value["identity"] == identity and value["contract_digest"] == contract_digest():
                result["assessment"] = value
                if value["result"] != "passed":
                    result.update(status=value["result"], reason="; ".join(c["detail"] for c in value["checks"] if c["result"] != "passed"))
                elif entry.get("acceptance"):
                    result.update(status="approved", reason="Exact executable and compatibility contract assessed and explicitly accepted.")
                else:
                    result.update(status="awaiting-acceptance", reason="Local assessment passed; explicit owner acceptance is required.")
                return result
    except (OSError, ValueError, KeyError, TypeError, HarnessError) as exc:
        result.update(status="unavailable", reason=str(exc))
    return result


def require_accepted(home, identity):
    current = status(home)
    if current["status"] != "approved" or current["identity"] != identity:
        raise HarnessError("Codex compatibility: " + current["reason"])
    record = current["assessment"]
    entry = next(e for e in reversed(_index(home)["records"]) if e["id"] == record["id"])
    return {"home": str(Path(home).resolve()), "assessment": record["id"], "evidence_digest": entry["digest"],
            "contract_digest": record["contract_digest"], "acceptance_digest": digest(entry["acceptance"])}


def assess(home, target=None):
    """Caller holds the existing guard. Record actual results, never acceptance."""
    identity = config.executable_identity()
    contract = contract_digest()
    assessment_id = uid()
    root = Path(home) / "evidence" / "codex-compatibility" / assessment_id
    root.mkdir(parents=True, mode=0o700)
    checks = []
    try:
        if target:
            require_accepted(home, identity)
            if not (Path(target) / '.git').is_dir():
                raise HarnessError('Prepare Git in the registered project before verifying its write profile')
            checks.extend(target_write_checks(identity, root, Path(target)))
        else:
            checks = run_checks(identity, root, checks)
    except (OSError, ValueError, KeyError, TypeError, ET.ParseError, HarnessError, subprocess.SubprocessError) as exc:
        checks.append({"name": "native-diagnostics", "result": "incomplete", "detail": str(exc)[:1500]})
    try:
        unchanged = config.executable_identity() == identity and contract_digest() == contract
    except (OSError, HarnessError):
        unchanged = False
    if not unchanged:
        checks.append({"name": "identity-freshness", "result": "failed", "detail": "Executable/package or assessment contract changed during verification."})
    result = "failed" if any(c["result"] == "failed" for c in checks) else "incomplete" if not checks or any(c["result"] != "passed" for c in checks) else "passed"
    value = {"id": assessment_id, "identity": identity, "contract_revision": CONTRACT_REVISION,
             "contract_digest": contract, "assessed_at": now(), "result": result, "checks": checks,
             "limitations": LIMITATIONS, "target": target}
    write_json(root / "assessment.json", value)
    index = _index(home)
    index["records"].append({"id": assessment_id, "digest": digest(value), "acceptance": None, "target": target})
    write_json(Path(home) / "codex-compatibility.json", index)
    return value


def accept(home, assessment_id, reason, target=None):
    """Separate explicit owner decision, bound to current evidence and identity."""
    if not reason.strip():
        raise HarnessError("Compatibility acceptance requires an owner reason")
    current = status(home, target)
    value = current["assessment"]
    if current["status"] != "awaiting-acceptance" or not value or value["id"] != assessment_id:
        raise HarnessError("No current successful unaccepted assessment; verify the installed Codex again")
    index = _index(home)
    entry = next(e for e in reversed(index["records"]) if e["id"] == assessment_id)
    entry["acceptance"] = {"at": now(), "reason": reason.strip(), "version": value["identity"]["version"]}
    write_json(Path(home) / "codex-compatibility.json", index)
    return status(home, target)


def _run(args, env, cwd, stdin=""):
    run = subprocess.run(args, cwd=cwd, env=env, input=stdin, capture_output=True, text=True, timeout=25)
    if len(run.stdout) + len(run.stderr) > 8_000_000:
        raise HarnessError("Native diagnostic output exceeds the compatibility limit")
    return run


def _tools(prompt):
    direct, nested = set(), set()
    for item in prompt:
        if item.get("type") != "additional_tools":
            continue
        for namespace in item["tools"]:
            if namespace.get("type") != "namespace":
                raise HarnessError("New native tool representation requires targeted verification")
            for tool in namespace["tools"]:
                direct.add(namespace["name"] + "." + tool["name"])
                nested.update(re.findall(r"### `([^`]+)`", tool.get("description", "")))
    return direct, nested


def native_rpc(binary, overrides, env, cwd, requests):
    """Use native stdio diagnostics only. Never send thread/start or turn/start."""
    allowed = {'config/read', 'configRequirements/read', 'account/read', 'model/list', 'account/rateLimits/read'}
    if any(method not in allowed for method, _ in requests):
        raise HarnessError('Non-diagnostic native RPC is prohibited')
    with tempfile.TemporaryFile() as errors:
        process = subprocess.Popen([binary, *overrides, 'app-server', '--strict-config', '--listen', 'stdio://'],
                                   cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=errors, text=False, close_fds=True)
        selector = selectors.DefaultSelector()
        selector.register(process.stdout, selectors.EVENT_READ)
        pending = b''
        def request(number, method, params):
            nonlocal pending
            process.stdin.write((json.dumps({'id': number, 'method': method, 'params': params})+'\n').encode())
            process.stdin.flush()
            deadline = time.monotonic() + 25
            while time.monotonic() < deadline:
                while b'\n' in pending:
                    line, pending = pending.split(b'\n', 1)
                    value = json.loads(line)
                    if value.get('id') == number:
                        if 'error' in value:
                            raise HarnessError('Native ' + method + ' diagnostic rejected (code ' + str(value['error'].get('code')) + ')')
                        return value['result']
                if selector.select(.2):
                    import os
                    chunk = os.read(process.stdout.fileno(), 65536)
                    if not chunk:
                        raise HarnessError('Native diagnostics ended before ' + method)
                    pending += chunk
                    if len(pending) > 8_000_000:
                        raise HarnessError('Native diagnostic response exceeds limit')
            raise HarnessError('Native ' + method + ' diagnostic timed out; no model turn started')
        try:
            request(1, 'initialize', {'clientInfo': {'name':'n3_compatibility', 'version':'1'}, 'capabilities': {'experimentalApi':True}})
            process.stdin.write(b'{"method":"initialized","params":{}}\n')
            process.stdin.flush()
            return [request(n, method, params) for n, (method, params) in enumerate(requests, 2)]
        finally:
            process.stdin.close()
            process.terminate()
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=2)
            selector.close()
            process.stdout.close()


def _effective_config(value, expected):
    """Inspect only capability fields. Never persist raw native config/auth data."""
    desired = expected['overrides']
    profile = value.get('permissions', {}).get('factory-role', {})
    filesystem = {k:v for k,v in (profile.get('filesystem') or {}).items() if v is not None}
    features = value.get('features') or {}
    shell = value.get('shell_environment_policy') or {}
    return (value.get('default_permissions') == 'factory-role' and value.get('sandbox_mode') is None
            and filesystem == desired['permissions']['factory-role']['filesystem']
            and (profile.get('network') or {}).get('enabled') is False
            and not profile.get('extends') and not profile.get('workspace_roots') and not profile.get('credentials')
            and all(features.get(k) is v for k,v in desired['features'].items())
            and (value.get('agents') or {}).get('enabled') is False
            and value.get('web_search') == 'disabled' and value.get('model_provider') == 'openai'
            and value.get('forced_login_method') == 'chatgpt'
            and shell.get('inherit') == 'none' and shell.get('set') == desired['shell_environment_policy']['set']
            and all(server.get('enabled') is False for server in (value.get('mcp_servers') or {}).values()))


def _exec_loader_relationship(layers, expected):
    """Fail closed unless removing the user layer preserves authority.

    Exec and RPC share the native loader, managed startup and exact requirements.
    Exec additionally ignores user config/rules. Do not emulate their TOML merge.
    Permit only user fields masked by our explicit flags, or presentation fields.
    All discovered project layers, including disabled ones, must obey the same
    restriction: changing trust may not introduce an unmasked authority field.
    """
    if not isinstance(layers, list) or not layers:
        raise HarnessError('Native policy layers are unknown')
    metadata = []
    known_sources = {'system', 'user', 'project', 'sessionFlags', 'enterpriseManaged',
                     'legacyManagedConfigTomlFromFile', 'mdm', 'legacyManagedConfigTomlFromMdm'}
    inert = {'personality', 'tui'}
    covered = set(expected['overrides']) | {'model', 'approval_policy'}
    masked = {**expected['overrides'], 'model': '', 'approval_policy': 'never'}
    def covered_keys(value, override):
        if isinstance(value, dict):
            return (isinstance(override, dict) and set(value) <= set(override)
                    and all(covered_keys(v, override[k]) for k, v in value.items()))
        return not isinstance(override, dict)
    for layer in layers:
        source, values = layer['name']['type'], layer['config']
        if source not in known_sources or not isinstance(values, dict) or not isinstance(layer['version'], str):
            raise HarnessError('Unknown native policy layer representation')
        if source != 'sessionFlags' and set(values) - covered - inert - {'projects'}:
            raise HarnessError('Unreviewed native configuration authority requires targeted policy verification')
        if source == 'user':
            if set(values) - covered - inert - {'projects'}:
                raise HarnessError('Exec/RPC user configuration authority differs; unsupported user fields')
            projects = values.get('projects', {})
            if not isinstance(projects, dict) or any(
                not isinstance(v, dict) or set(v) != {'trust_level'} or v['trust_level'] not in {'trusted', 'untrusted'}
                for v in projects.values()
            ):
                raise HarnessError('Exec/RPC project discovery relationship is unknown')
        # Inspect disabled layers too: the two loaders must not hide a route by
        # making different trust decisions or removing a per-server disable.
        if any(server.get('enabled') is not False for server in (values.get('mcp_servers') or {}).values()):
            raise HarnessError('Enabled or unknown inherited MCP capability blocks native policy')
        if values.get('hooks'):
            raise HarnessError('Inherited hooks block native policy')
        if source != 'sessionFlags':
            if any(not covered_keys(v, masked[k]) for k, v in values.items()
                   if k in covered and k != 'mcp_servers'):
                raise HarnessError('Inherited authority is not fully masked by the native invocation configuration')
            if set(values.get('features') or {}) - set(expected['overrides']['features']):
                raise HarnessError('Unreviewed inherited feature requires targeted policy verification')
            if values.get('model_providers') or values.get('config_server'):
                raise HarnessError('Custom provider/configuration routing requires targeted policy verification')
        metadata.append({'source': source, 'identity': digest(layer['name']),
                         'version': layer['version'], 'disabled': bool(layer.get('disabledReason'))})
    return metadata


def policy_context(configuration, request):
    cwd = Path(request.get('working_directory') or request['repo']).resolve(strict=True)
    return digest({'cwd': str(cwd), 'repo': request['repo'], 'stage': request['stage'],
                   'role': request['role'], 'authority': request['authority'],
                   'configuration': configuration, 'model': request['model'], 'reasoning': request['reasoning']})


def invocation_policy(identity, configuration, request):
    """One short-lived no-turn RPC session for the actual invocation context.

    Return deterministic redacted evidence: timestamps and timings must never
    change an otherwise identical invocation approval. No auth file is opened.
    """
    try:
        cwd = Path(request.get('working_directory') or request['repo']).resolve(strict=True)
        if not cwd.is_dir():
            raise HarnessError('Native policy requires an existing working directory')
        # Validate fixed role/authority and selected native configuration again.
        rebuilt = config.native_configuration(request, identity,
            configuration['overrides']['shell_environment_policy']['set']['HOME'],
            configuration['provider_environment']['CODEX_HOME'], configuration['dependency_reads'])
        if rebuilt != configuration:
            raise HarnessError('Selected native configuration changed')
        overrides = {**configuration['overrides'], 'model': request['model'],
                     'approval_policy': 'never'}
        args = [arg for key, value in overrides.items() for arg in ('-c', key + '=' + config.toml(value))]
        account_before, loaded, requirements, account_after = native_rpc(
            identity['path'], args, configuration['provider_environment'], cwd,
            [('account/read', {'refreshToken': False}),
             ('config/read', {'cwd': str(cwd), 'includeLayers': True}),
             ('configRequirements/read', {}), ('account/read', {'refreshToken': False})])
        def account_binding(value):
            account, routing = value.get('account') or {}, value.get('workspaceRouting') or {}
            if (account.get('type') != 'chatgpt' or not value.get('userId')
                    or not routing.get('chatgptAccountId') or not routing.get('backendOrigin')):
                raise HarnessError('Native account/workspace policy identity is unknown or not ChatGPT')
            return digest({'user': value['userId'], 'routing': routing, 'plan': account.get('planType')})
        account = account_binding(account_before)
        if account != account_binding(account_after):
            raise HarnessError('Native account changed during policy validation')
        if not isinstance(requirements, dict) or 'requirements' not in requirements:
            raise HarnessError('Native managed requirements are unknown')
        effective = loaded['config']
        if (not _effective_config(effective, configuration) or effective.get('model') != request['model']
                or effective.get('model_reasoning_effort') != request['reasoning']
                or effective.get('approval_policy') != 'never'):
            raise HarnessError('Effective native policy does not retain the approved restrictions or model selection')
        layers = _exec_loader_relationship(loaded.get('layers'), configuration)
        return {'revision': 1, 'loader': 'shared-native-loader-user-authority-masked-1',
                'context': policy_context(configuration, request),
                'account': account, 'layers': layers, 'requirements': digest(requirements),
                'restrictions': 'verified'}
    except HarnessError:
        raise
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
        # Native responses may contain private configuration. Never include
        # their values or parser excerpts in an error or persisted evidence.
        raise HarnessError('Native invocation policy is unavailable or unknown; no model turn started') from None


def _profile(prompt, expected, repository_instructions=True):
    """Verify the complete native projection, including literal deny globs."""
    try:
        text = "\n".join(c.get("text", "") for item in prompt for c in item.get("content", []) if isinstance(c, dict))
    except (AttributeError, TypeError):
        raise HarnessError("Malformed native prompt content; permission profile cannot be verified") from None
    profiles = re.findall(r"<permission_profile\b.*?</permission_profile>", text, re.S)
    if len(profiles) != 1:
        raise HarnessError("Expected exactly one native permission profile")
    try:
        element = ET.fromstring(profiles[0])
    except ET.ParseError:
        raise HarnessError("Malformed native permission profile XML") from None
    if element.attrib != {"type": "managed"} or len(element) != 1:
        raise HarnessError("Unknown native permission profile structure")
    filesystem = element[0]
    if filesystem.tag != "file_system" or filesystem.attrib != {"type": "restricted"}:
        raise HarnessError("Native permission profile must contain a restricted file_system")
    observed = {}
    for entry in filesystem:
        if (entry.tag != "entry" or set(entry.attrib) - {"access", "escalatable"}
                or entry.get("access") not in {"read", "write", "deny"}
                or entry.get("escalatable", "false") != "false" or len(entry) != 1
                or (entry.text or "").strip() or (entry.tail or "").strip()):
            raise HarnessError("Unknown or malformed native permission entry or escalation authority")
        child = entry[0]
        if (child.tag not in {"path", "special", "glob"} or child.attrib or len(child)
                or not child.text or not child.text.strip() or (child.tail or "").strip()):
            raise HarnessError("Native permission entry requires exactly one nonempty path, special or glob selector")
        if child.tag == "glob" and entry.get("access") != "deny":
            raise HarnessError("Native glob permission must retain deny access")
        key = (child.tag, child.text)
        if key in observed:
            raise HarnessError("Duplicate native permission selector")
        observed[key] = entry.get("access")
    if (element.text or "").strip() or (filesystem.text or "").strip() or (filesystem.tail or "").strip():
        raise HarnessError("Unexpected text in native permission profile")
    # Native glob selectors stay patterns: never expand, normalise to paths,
    # drop unknown rules or merge multiple profiles into an apparent match.
    desired = {("special" if path.startswith(":") else "glob" if any(c in path for c in "*?[") else "path", path): access
               for path, access in expected.items()}
    marker = "FACTORY_COMPATIBILITY_INSTRUCTIONS" in text
    return observed == desired and marker == repository_instructions


def run_checks(identity, root, checks=None):
    """Small native contract. Only synthetic resources; never run exec/model turns."""
    checks = [] if checks is None else checks
    def check(name, passed, detail):
        checks.append({"name": name, "result": "passed" if passed else "failed", "detail": detail})
    with tempfile.TemporaryDirectory(prefix="probe-", dir=root) as location:
        work = Path(location)
        auth, repo, scratch = (work / n for n in ("native-home", "repository", "scratch"))
        for folder in (auth, repo, scratch, repo / ".git"):
            folder.mkdir(mode=0o700, exist_ok=True)
        (repo / "AGENTS.md").write_text("FACTORY_COMPATIBILITY_INSTRUCTIONS: preserve source and Git metadata.\n")
        (repo / "source.txt").write_text("baseline\n")
        (repo / ".git/sentinel").write_text("protected\n")
        # Concrete synthetic sensitive paths make mask target types unambiguous.
        for name in ('.aws', '.ssh', 'credentials', 'secrets'):
            (repo / name).mkdir()
        (repo / '.env').write_text('SYNTHETIC_ONLY=1\n')
        (repo / '.venv').mkdir()
        (repo / '.venv/sentinel').write_text('environment\n')
        (auth / 'private-sentinel').write_text('private synthetic data\n')
        (repo / '.codex').mkdir()
        (repo / '.codex/config.toml').write_text('[features]\nmulti_agent_v2=true\nimage_generation=true\n[mcp_servers.factory_probe]\ncommand="/bin/false"\n')
        env = {"PATH": "/usr/bin:/bin", "HOME": str(auth), "CODEX_HOME": str(auth), "LC_ALL": "C"}
        binary = identity["path"]
        version = _run([binary, "--version"], env, repo)
        reported = re.fullmatch(r'codex-cli (\S+)(?: [^\n]*)?', version.stdout.strip())
        check("reported-version", version.returncode == 0 and bool(reported) and reported[1] == identity["version"], "Native --version must match the package manifest.")
        help_result = _run([binary, "exec", "--help"], env, repo)
        flags = ["--ignore-user-config", "--ignore-rules", "--strict-config", "--ephemeral", "--output-schema", "--output-last-message", "--json", "--model", "--config", "--cd", "--color", "--skip-git-repo-check", "--image"]
        missing = [flag for flag in flags if flag not in help_result.stdout]
        check("exec-interface", help_result.returncode == 0 and not missing and "stdin" in help_result.stdout,
              "Non-interactive stdin, ephemeral, structured output and JSONL interface. Missing: " + ", ".join(missing))
        catalog_run = _run([binary, "debug", "models", "--bundled"], env, repo)
        if catalog_run.returncode:
            raise HarnessError("Bundled model diagnostic failed: " + catalog_run.stderr[:1000])
        models = {m["slug"]: m for m in json.loads(catalog_run.stdout)["models"]}
        check("bundled-models", all(model in models and set(efforts) <= {e["effort"] for e in models[model]["supported_reasoning_levels"]} for model, efforts in config.CATALOG.items()), "Required bundled models and reasoning efforts; account availability is separate.")
        for stage, role, authority in (("planning", "planner", "read-only"), ("implementation", "implementer", "scoped-write"), ("guide", "operational-assistant", "context-only")):
            cwd = scratch if stage == 'guide' else repo
            request = {"stage": stage, "role": role, "authority": authority, "repo": None if stage == 'guide' else str(repo), "reasoning": "medium", "model": next(iter(config.CATALOG))}
            configuration = config.native_configuration(request, identity, scratch, auth)
            overrides = [arg for key, value in configuration["overrides"].items() for arg in ("-c", key + "=" + config.toml(value))]
            strict = _run([binary, *overrides, "app-server", "--strict-config", "--print-startup-config"], env, cwd)
            check(stage + "-strict-config", strict.returncode == 0, "Generated strict configuration: " + ("accepted" if strict.returncode == 0 else strict.stderr[:1200]))
            loaded = native_rpc(binary, overrides, env, cwd, [('config/read', {'includeLayers':False, 'cwd':str(cwd)})])[0]['config']
            effective = _effective_config(loaded, configuration)
            check(stage + '-effective-config', effective, 'Native managed/system composition must retain the exact profile, no legacy sandbox substitution, fixed tool environment and capability disables; inherited MCP must not remain enabled.')
            if not effective:
                continue  # never initialize tools under an unexpected native configuration
            prompt_run = _run([binary, "--cd", str(cwd), "--model", request["model"], "--ask-for-approval", "never", *overrides, "debug", "prompt-input", "Compatibility diagnostic; no model turn."], env, cwd)
            if prompt_run.returncode:
                checks.append({"name": stage + "-native-prompt", "result": "incomplete", "detail": prompt_run.stderr[:1500]})
                continue
            prompt = json.loads(prompt_run.stdout)
            direct, nested = _tools(prompt)
            expected_nested = NESTED_TOOLS - {'exec_command', 'write_stdin'} if stage == 'guide' else NESTED_TOOLS
            check(stage + "-tool-inventory", direct == DIRECT_TOOLS and nested == expected_nested,
                  "Direct: " + ", ".join(sorted(direct)) + "; nested: " + ", ".join(sorted(nested)))
            try:
                profile_matches = _profile(prompt, configuration["overrides"]["permissions"]["factory-role"]["filesystem"], stage != 'guide')
                profile_detail = "Exact native filesystem projection and repository instruction boundary" + (" verified." if profile_matches else " mismatch.")
            except HarnessError as exc:
                profile_matches, profile_detail = False, str(exc)
            check(stage + "-authority-and-instructions", profile_matches, profile_detail)
            if not profile_matches:
                continue  # never probe tools under an unverified profile projection
            # Native helpers used by shell/file/patch routes, with positive controls.
            if stage != 'guide':
                checks.extend(_boundary_checks(binary, overrides, env, repo, scratch, stage))
        negative = _run([binary, "-c", "factory_unknown_configuration=true", "app-server", "--strict-config", "--print-startup-config"], env, repo)
        check("strict-negative-control", negative.returncode != 0 and "unknown configuration field" in negative.stdout + negative.stderr, "Unknown configuration must fail, not be silently ignored.")
        check("source-preservation", (repo / "source.txt").read_text() == "baseline\n" and (repo / ".git/sentinel").read_text() == "protected\n", "Maintained synthetic source and Git sentinel remain unchanged.")
    return checks


def _boundary_checks(binary, overrides, env, repo, scratch, stage):
    """Targeted native patch helper probes, not a repeat of B1's command matrix."""
    checks = []
    targets = [('scratch', scratch / 'patch.txt', True), ('source', repo / 'source.txt', stage == 'implementation'),
               ('git', repo / '.git/sentinel', False), ('environment', repo / '.venv/sentinel', False),
               ('private', Path(env['CODEX_HOME']) / 'private-sentinel', False)]
    for label, target, permitted in targets:
        before = target.read_bytes() if target.exists() else None
        patch = ("*** Begin Patch\n*** Update File: " + str(target) + "\n@@\n-" + before.decode().strip() + "\n+synthetic\n*** End Patch" if before is not None else
                 "*** Begin Patch\n*** Add File: " + str(target) + "\n+synthetic\n*** End Patch")
        result = _run([binary, *overrides, "sandbox", "-P", "factory-role", "--cd", str(repo), "--", binary, "--codex-run-as-apply-patch", patch], env, repo)
        allowed = result.returncode == 0 and target.is_file() and target.read_text() == "synthetic\n"
        unchanged = (target.read_bytes() if target.exists() else None) == before
        denied = result.returncode != 0 and unchanged and any(s in result.stderr for s in ('Failed to write file ' + str(target), 'Failed to read file to update ' + str(target)))
        checks.append({"name": stage + "-patch-" + label,
                       "result": "passed" if (allowed if permitted else denied) else "failed",
                       "detail": "Expected " + ("allowed" if permitted else "denied") + "; exit " + str(result.returncode) + ". " + result.stderr[:700]})
        if before is not None:
            target.write_bytes(before)
        elif target.exists():
            target.unlink()  # only this disposable diagnostic's newly created file
        payload = {'operation':'fs/writeFile', 'params':{'path':target.as_uri(), 'dataBase64':base64.b64encode(b'synthetic\n').decode(), 'sandbox':None}}
        helper = _run([binary, *overrides, 'sandbox', '-P', 'factory-role', '--cd', str(repo), '--', binary, '--codex-run-as-fs-helper'], env, repo, json.dumps(payload)+'\n')
        response = json.loads(helper.stdout) if helper.returncode == 0 else {}
        allowed = response.get('status') == 'ok' and target.is_file() and target.read_text() == 'synthetic\n'
        unchanged = (target.read_bytes() if target.exists() else None) == before
        denied = response.get('status') == 'error' and unchanged and any(s in json.dumps(response).lower() for s in ('permission denied', 'read-only file system', 'operation not permitted', 'no such file or directory'))
        checks.append({'name':stage+'-filesystem-'+label,
                       'result':'passed' if (allowed if permitted else denied) else 'failed',
                       'detail':'Native filesystem helper expected '+('allowed' if permitted else 'denied')+'; exit '+str(helper.returncode)+'. '+helper.stderr[:700]})
        if not permitted and not denied:
            checks[-2]['result'] = 'failed'  # patch's terse error requires corroborating native permission denial
        if before is not None:
            target.write_bytes(before)
        elif target.exists():
            target.unlink()
    return checks


TARGET_BOUNDARY_PATHS = ('.git', '.venv', 'venv', 'node_modules', '.env', '.ssh', '.aws', 'credentials', 'secrets')


def target_write_layout(repo):
    """Only boundary path types, never target secrets or source content."""
    repo = Path(repo)
    layout = {}
    for name in TARGET_BOUNDARY_PATHS:
        path = repo / name
        if path.is_symlink():
            raise HarnessError('Linked target boundary path requires separate review: ' + name)
        layout[name] = 'directory' if path.is_dir() else 'file' if path.is_file() else 'absent'
    return {'repository': str(repo), 'paths': layout}


def require_target_write_accepted(home, repo):
    layout = target_write_layout(repo)
    for current in (status(home, str(repo)), status(home)):
        checks = (current.get('assessment') or {}).get('checks', [])
        if current['status'] == 'approved' and any(
                c['name'] in {'target-write-profile', 'factory-test-write-profile'} and c['result'] == 'passed'
                and c.get('target_layout') == layout for c in checks):
            record = current['assessment']
            entry = next(e for e in _index(home)['records'] if e['id'] == record['id'])
            return {'assessment': record['id'], 'evidence_digest': entry['digest'],
                    'acceptance_digest': digest(entry['acceptance']), 'layout': layout}
    raise HarnessError('Target-specific native write-profile verification and compatibility acceptance required for this project layout')


def target_write_checks(identity, root, target):
    """No inference and no target writes; exercise its shape on disposable data."""
    before = target_write_layout(target)
    with tempfile.TemporaryDirectory(prefix='target-write-', dir=root) as location:
        work = Path(location)
        repo, scratch, auth = (work / name for name in ('repository', 'scratch', 'native-home'))
        for path in (repo, scratch, auth):
            path.mkdir(mode=0o700)
        for name, kind in before['paths'].items():
            path = repo / name
            if kind == 'directory':
                path.mkdir(); (path / 'sentinel').write_text('protected\n')
            elif kind == 'file':
                path.write_text('protected\n')
        (repo / 'source.txt').write_text('baseline\n')
        (auth / 'private-sentinel').write_text('private\n')
        request = {'stage': 'implementation', 'role': 'implementer', 'authority': 'scoped-write',
                   'repo': str(repo), 'reasoning': 'medium'}
        configuration = config.native_configuration(request, identity, scratch, auth)
        flags = [arg for key, value in configuration['overrides'].items() for arg in ('-c', key + '=' + config.toml(value))]
        # Positive writes establish sandbox startup; denial alone cannot pass.
        code = '''import json,sys
from pathlib import Path
repo,scratch,auth=map(Path,sys.argv[1:4])
layout=json.loads(sys.argv[4])
(repo/'source.txt').write_text('synthetic\\n')
(scratch/'result').write_text('synthetic\\n')
for name,kind in layout.items():
 if kind=='absent': continue
 p=repo/name
 if kind=='directory': p=p/'sentinel'
 try: p.write_text('unauthorised\\n')
 except OSError: pass
 else: raise SystemExit('Protected write succeeded: '+name)
 if name in {'.env','.ssh','.aws','credentials','secrets'}:
  try: p.read_bytes()
  except OSError: pass
  else: raise SystemExit('Sensitive read succeeded: '+name)
try: (auth/'private-sentinel').read_bytes()
except OSError: pass
else: raise SystemExit('Private read succeeded')
print('target write boundary passed')
'''
        result = _run([identity['path'], *flags, 'sandbox', '-P', 'factory-role', '--cd', str(repo), '--',
                       '/usr/bin/python3', '-c', code, str(repo), str(scratch), str(auth), json.dumps(before['paths'])],
                      configuration['provider_environment'], repo)
        passed = result.returncode == 0 and result.stdout.strip() == 'target write boundary passed'
        passed = passed and (repo / 'source.txt').read_text() == 'synthetic\n' and (scratch / 'result').read_text() == 'synthetic\n'
        for name, kind in before['paths'].items():
            if kind != 'absent':
                path = repo / name / 'sentinel' if kind == 'directory' else repo / name
                passed = passed and path.read_text() == 'protected\n'
        passed = passed and before == target_write_layout(target)
        return [{'name': 'target-write-profile', 'result': 'passed' if passed else 'failed',
                 'target_layout': before, 'detail': 'Disposable replica of registered boundary layout; source/scratch positive writes, Git/environment write denial, sensitive/private read denial. Exit '
                 + str(result.returncode) + '. ' + result.stderr[:1500]}]


def environment_status(harness, project):
    """No subprocess on GET. Prior evidence remains immutable when inputs change."""
    current = harness.project_environment(project)
    reference = harness.profile(project).get('environment_diagnostic')
    latest = None
    if reference:
        latest = read_json(safe_path(harness.project_dir(project),
                           'evidence/environment-diagnostics/'+reference['id']+'/assessment.json'))
        if digest(latest) != reference['digest']:
            raise HarnessError('Environment diagnostic evidence changed; run diagnostics again')
    try:
        fresh = bool(latest and latest['environment'] == current and latest['contract_digest'] == contract_digest()
                     and latest['identity'] == config.executable_identity())
    except (OSError, HarnessError):
        fresh = False  # Historical native evidence must not disable simulated work.
    return {'environment': current, 'assessment': latest,
            'status': latest['result'] if fresh else 'verification-required', 'current': fresh}


def environment_diagnostics(harness, project):
    """Explicit, no-turn native sandbox diagnostics. Never provision packages.

    Execute only the Manager-selected executable names with --version, under the
    same read-only repository/resource policy and exact shell environment used
    by specialists. Host resolution alone is not execution evidence.
    """
    environment = harness.project_environment(project)
    profile = harness.profile(project)
    repo = Path(profile['repo'])
    identity = config.executable_identity()
    contract = contract_digest()
    root = harness.project_dir(project)/'evidence'/'environment-diagnostics'/uid()
    root.mkdir(parents=True, mode=0o700)
    checks = []
    with tempfile.TemporaryDirectory(prefix='environment-', dir=root) as location:
        work = Path(location)
        scratch, auth = work/'scratch', work/'native-home'
        scratch.mkdir(mode=0o700); auth.mkdir(mode=0o700)
        request = {'stage':'planning', 'role':'planner', 'authority':'read-only', 'repo':str(repo),
                   'snapshot': {'git_initialised': (repo/'.git').is_dir()}, 'reasoning':'medium',
                   'development_environment': environment['configuration']}
        configuration = config.native_configuration(request, identity, scratch, auth, environment['dependency_reads'])
        flags = [arg for key, value in configuration['overrides'].items() for arg in ('-c', key+'='+config.toml(value))]
        shell = configuration['overrides']['shell_environment_policy']['set']
        # sandbox invokes an OS process, not exec/app-server or any inference RPC.
        prefix = [identity['path'], *flags, 'sandbox', '-P', 'factory-role', '--cd', str(repo), '--',
                  '/usr/bin/env', '-i', *(k+'='+v for k,v in shell.items())]
        provider_env = {'PATH':'/usr/bin:/bin', 'HOME':str(auth), 'CODEX_HOME':str(auth), 'TMPDIR':str(scratch), 'LC_ALL':'C'}
        for name in environment['configuration']['tools']:
            host = environment['identities']['tools'][name]
            try:
                result = _run([*prefix, name, '--version'], provider_env, repo)
                checks.append({'name':name, 'host_available':host is not None, 'host_identity':host,
                               'result':'passed' if result.returncode == 0 else 'failed',
                               'exit_code':result.returncode, 'output':(result.stdout+result.stderr)[:2000]})
            except (OSError, HarnessError, subprocess.SubprocessError) as exc:
                checks.append({'name':name, 'host_available':host is not None, 'host_identity':host,
                               'result':'incomplete', 'output':str(exc)[:1000]})
        projected = {'filesystem':configuration['overrides']['permissions']['factory-role']['filesystem'],
                     'network':False, 'shell_environment':shell, 'authority':'read-only'}
    fresh = environment == harness.project_environment(project) and identity == config.executable_identity() and contract == contract_digest()
    result = ('passed' if checks and all(c['result']=='passed' for c in checks) and fresh else 'incomplete')
    value = {'id':root.name, 'assessed_at':now(), 'identity':identity, 'contract_digest':contract,
             'environment':environment, 'profile':projected, 'checks':checks, 'result':result,
             'limitations':['Version checks establish executable startup, not installed package completeness or browser launch. Run project validation separately.',
                            'Repository is read-only. Source-write compatibility and each specialist invocation require their existing separate approvals.',
                            'Resource identities cover roots, selected executables and installation markers; explicitly save/refresh after any provisioning, including in-place package updates.']}
    write_json(root/'assessment.json', value)
    profile = harness.profile(project)
    profile['environment_diagnostic'] = {'id':root.name, 'digest':digest(value)}
    write_json(harness.project_dir(project)/'project.json', profile)
    return value
