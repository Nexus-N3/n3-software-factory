"""Versioned provider settings and native invocation construction.

This describes intended configuration, not authenticated tool-boundary acceptance.
"""
from pathlib import Path
import copy
import json
import shutil
import re
import platform
import os
import hashlib
from .storage import HarnessError, digest, read_json, write_json, sha
from .process import CONTRACTS

REVISION = "native-role-config-c2"
# Bundled ultra explicitly includes automatic task delegation. It is not an
# admitted specialist execution mode, irrespective of bundled/account support.
CATALOG = {"gpt-6.1-sol": ["low", "medium", "high", "xhigh", "max"]}
CATALOG_PROVENANCE = {"source": "Factory model contract; installed bundled metadata is verified by local compatibility assessment",
                      "account_availability": "unknown", "revision": 3,
                      "excluded": {"ultra": "automatic task delegation is outside initial specialist execution"}}
DEFAULTS = {"revision": 1, "factory": {"model": "gpt-6.1-sol", "reasoning": "medium"}, "specialists": {}}


def validate_choice(choice, partial=False):
    if not isinstance(choice, dict) or set(choice) - {"model", "reasoning"}:
        raise HarnessError("Invalid model configuration")
    if not partial and set(choice) != {"model", "reasoning"}:
        raise HarnessError("Model and reasoning are required")
    if "model" in choice and (not isinstance(choice["model"], str) or choice["model"] not in CATALOG):
        raise HarnessError("Unsupported model; no fallback")
    if "reasoning" in choice and (not isinstance(choice["reasoning"], str) or choice["reasoning"] not in {e for levels in CATALOG.values() for e in levels}):
        raise HarnessError("Unsupported reasoning effort; no fallback")
    if not partial and choice["reasoning"] not in CATALOG[choice["model"]]:
        raise HarnessError("Unsupported model reasoning combination")


def validate_settings(value):
    roles = {c[0] for c in CONTRACTS.values()}
    if (not isinstance(value, dict) or set(value) != {"revision", "factory", "specialists"}
            or type(value["revision"]) is not int or value["revision"] < 1
            or not isinstance(value["specialists"], dict) or set(value["specialists"]) - roles):
        raise HarnessError("Invalid execution settings")
    validate_choice(value["factory"])
    for choice in value["specialists"].values():
        validate_choice(choice, partial=True)
        validate_choice({**value["factory"], **choice})
    return value


def settings(home):
    path = Path(home) / "execution-settings.json"
    return validate_settings(read_json(path) if path.exists() else copy.deepcopy(DEFAULTS))


def save_settings(home, factory, specialists, expected_revision):
    """Caller holds the controller lock. Compare revision; never save invocation overrides."""
    current = settings(home)
    if current["revision"] != expected_revision:
        raise HarnessError("Settings revision changed")
    value = validate_settings({"revision": expected_revision + 1, "factory": factory, "specialists": specialists})
    write_json(Path(home) / "execution-settings.json", value)
    return value


def resolve(value, role, override=None):
    validate_settings(value)
    override = {} if override is None else override
    validate_choice(override, partial=True)
    selected, provenance = {}, {}
    for key in ("model", "reasoning"):
        for source, layer in (("invocation", override), ("specialist", value["specialists"].get(role, {})), ("factory", value["factory"])):
            if key in layer:
                selected[key], provenance[key] = layer[key], source
                break
    validate_choice(selected)
    return {**selected, "provenance": provenance, "settings_revision": value["revision"],
            "settings_digest": digest(value), "catalog": CATALOG_PROVENANCE, "catalog_digest": digest(CATALOG)}


def executable_identity(executable=None):
    path = Path(executable or shutil.which("codex") or "/nonexistent/codex").resolve(strict=True)
    if not path.is_file():
        raise HarnessError("Codex executable unavailable")
    package = path.parent.parent / "codex-package.json"
    if package.is_symlink() or package.stat().st_nlink != 1:
        raise HarnessError("Linked Codex package manifest is not supported")
    manifest = read_json(package)
    version = manifest.get("version")
    if (not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][\w.-]+)?", version)
            or manifest.get("entrypoint") != "bin/codex" or path != package.parent / "bin/codex"):
        raise HarnessError("Invalid Codex standalone package version or entrypoint")
    companions = {}
    for name in ("codex-exec-server", "codex-code-mode-host"):
        companion = path.parent / name
        if companion.is_symlink():
            raise HarnessError("Linked Codex package companion is not supported")
        if companion.exists():
            if not companion.is_file() or companion.stat().st_nlink != 1:
                raise HarnessError("Invalid Codex package companion")
            companions[name] = sha(companion.read_bytes())
    if manifest.get('layoutVersion') == 1 and set(companions) != {'codex-exec-server', 'codex-code-mode-host'}:
        raise HarnessError('Codex standalone package is missing required execution companions')
    info = path.stat()
    return {"package_sha256": sha(package.read_bytes()), "path": str(path), "sha256": sha(path.read_bytes()), "device": info.st_dev, "inode": info.st_ino,
            "version": version, "target": manifest.get("target"), "layout_version": manifest.get("layoutVersion"),
            "variant": manifest.get("variant"), "platform": platform.system(), "machine": platform.machine(),
            "companions": companions,
            "version_provenance": "local package manifest; executable and package hashes bound at preview"}


def toml(value):
    if isinstance(value, dict):
        return "{ " + ", ".join(json.dumps(k) + " = " + toml(v) for k, v in value.items()) + " }"
    if isinstance(value, list):
        return "[" + ", ".join(toml(v) for v in value) + "]"
    return json.dumps(value, ensure_ascii=False)


def resource_identity(path):
    """Environment/dependency identity, without crawling installed packages."""
    path = Path(path).resolve(strict=True)
    info = path.stat()
    result = {"path": str(path), "device": info.st_dev, "inode": info.st_ino,
              "mode": info.st_mode, "mtime_ns": info.st_mtime_ns}
    if path.is_file():
        if info.st_nlink != 1:
            raise HarnessError("Linked dependency file identity is not supported")
        if info.st_size > 512_000_000:
            raise HarnessError("Dependency file exceeds bounded identity limit")
        with path.open("rb") as stream:
            result["sha256"] = hashlib.file_digest(stream, "sha256").hexdigest()
    return result


# Only path-valued resource hints; never loader flags, credentials or shell startup.
RESOURCE_VARIABLES = {'VIRTUAL_ENV', 'PYTHONPATH', 'NODE_PATH', 'PLAYWRIGHT_BROWSERS_PATH',
                      'PUPPETEER_EXECUTABLE_PATH', 'CYPRESS_CACHE_FOLDER', 'XDG_CACHE_HOME',
                      'npm_config_cache', 'PIP_CACHE_DIR', 'OPENSSL_CONF', 'SSL_CERT_FILE', 'SSL_CERT_DIR', 'FONTCONFIG_FILE', 'FONTCONFIG_PATH'}
ENVIRONMENT_DEFAULT = {'revision': 0, 'path': [], 'variables': {}, 'tools': [],
                       'provisioning_files': [], 'provisioning': ''}


def development_environment(value=None):
    value = copy.deepcopy(ENVIRONMENT_DEFAULT if value is None else value)
    if (not isinstance(value, dict) or set(value) != set(ENVIRONMENT_DEFAULT)
            or type(value['revision']) is not int or value['revision'] < 0
            or not isinstance(value['variables'], dict) or set(value['variables']) - RESOURCE_VARIABLES
            or not isinstance(value['provisioning'], str) or len(value['provisioning']) > 8000):
        raise HarnessError('Invalid project development environment')
    for key in ('path', 'tools', 'provisioning_files'):
        if (not isinstance(value[key], list) or len(value[key]) > 24
                or any(not isinstance(p, str) or not p or len(p) > 1000 for p in value[key])
                or len(set(value[key])) != len(value[key])):
            raise HarnessError('Invalid environment ' + key)
    for name in value['tools']:
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.+-]{0,79}', name):
            raise HarnessError('Diagnostics require executable names, not commands')
    from .storage import relative_path
    for name in value['provisioning_files']:
        relative_path(name)
    for path in [*value['path'], *value['variables'].values()]:
        if (not isinstance(path, str) or not path.startswith('/') or any(c in path for c in '*?[:\n\r')
                or str(Path(path).resolve(strict=True)) != path):
            raise HarnessError('Environment locations must be existing canonical absolute paths without patterns')
    if any(not Path(p).is_dir() for p in value['path']):
        raise HarnessError('Executable search paths must be directories')
    return value


def dependency_paths(paths, repo, auth_home, scratch, forbidden=()):
    if not isinstance(paths, (list, tuple)) or len(paths) > 24 or any(not isinstance(p, str) for p in paths):
        raise HarnessError('Explicit dependency read paths required (at most 24)')
    result = []
    for path in paths:
        if not Path(path).is_absolute() or any(ord(c) < 32 for c in path):
            raise HarnessError('Dependency reads require absolute paths without control characters')
        p = Path(path).resolve(strict=True)
        if any(c in str(p) for c in '*?['):
            raise HarnessError('Dependency read patterns are not permitted')
        if any(part.lower() in {'.ssh', '.aws', '.codex', '.env', 'credentials', 'secrets', 'auth.json', 'id_rsa', 'id_ed25519'} for part in p.parts):
            raise HarnessError('Sensitive dependency read is not permitted')
        if any((parent / '.git').is_file() or (parent / '.git/HEAD').exists() for parent in (p, *p.parents)):
            raise HarnessError('Another repository is not a dependency execution grant')
        if p.parent == Path('/home') or p in {Path('/root'), Path('/var/lib'), Path('/var/cache'), Path('/usr/local'), Path('/usr'), Path('/home'), Path('/var'), Path('/run'), Path('/opt'), Path('/tmp'), Path('/'), Path.home(), Path.home()/'.local', Path.home()/'.cache'}:
            raise HarnessError('Dependency read must be narrow')
        protected = [Path(auth_home), Path(scratch).parent, Path('/etc'), Path('/nix/store'), Path('/run/current-system/sw'),
                     Path.home()/'.ssh', Path.home()/'.aws', Path.home()/'.config', *map(Path, forbidden)]
        if repo:
            protected.append(Path(repo))
        if any(p == f or p in f.parents or f in p.parents for f in protected):
            raise HarnessError('Dependency read overlaps protected roots')
        if not (p.is_dir() or p.is_file()):
            raise HarnessError('Dependencies must be regular files or directories')
        result.append(str(p))
    return result


def environment_locations(environment, repo, dependencies):
    roots = [Path(p) for p in dependencies] + [Path('/usr'), Path('/bin')]
    if repo:
        roots += [Path(repo)/name for name in ('.venv', 'venv', 'node_modules')]
    for path in [*environment['path'], *environment['variables'].values()]:
        p = Path(path).resolve(strict=True)
        if not any(p == root or root in p.parents for root in roots):
            raise HarnessError('Environment location requires an approved dependency read or project environment: ' + path)
    return environment


def environment_resources(repo, dependencies, environment):
    paths = [Path(p) for p in dependencies]
    if repo:
        paths += [Path(repo)/name for name in ('.venv', 'venv', 'node_modules') if (Path(repo)/name).exists()]
    resources = []
    for p in paths:
        if p.is_symlink():
            raise HarnessError('Linked environment roots require a canonical external dependency grant')
        record = resource_identity(p)
        if any((p/name).is_symlink() for name in ('pyvenv.cfg', 'package.json', '.package-lock.json')):
            raise HarnessError('Linked installation markers are not supported')
        record['markers'] = [resource_identity(p/name) for name in
                             ('pyvenv.cfg', 'package.json', '.package-lock.json') if p.is_dir() and (p/name).is_file()]
        resources.append(record)
    search = ':'.join([*environment['path'], '/usr/bin', '/bin'])
    tools = {}
    roots = [Path(p) for p in paths] + [Path('/usr'), Path('/bin')]
    for name in environment['tools']:
        found = shutil.which(name, path=search)
        target = Path(found).resolve(strict=True) if found else None
        if target and not any(target == root or root in target.parents for root in roots):
            raise HarnessError('Executable resolves outside approved resource roots: ' + name)
        tools[name] = resource_identity(target) if target else None
    return {'resources': resources, 'tools': tools,
            'locations': [resource_identity(p) for p in [*environment['path'], *environment['variables'].values()]]}


def native_configuration(request, identity, scratch, auth_home, dependency_reads=()):
    role, authority, _, _ = CONTRACTS[request["stage"]]
    if (role, authority) != (request["role"], request["authority"]):
        raise HarnessError("Specialist authority does not match fixed contract")
    access = "none" if authority == "context-only" else "write" if authority == "scoped-write" else "read"
    scratch, auth_home = Path(scratch).resolve(), Path(auth_home).resolve()
    fs = {":minimal": "read", identity["path"]: "read", str(auth_home / "tmp/arg0-linux"): "read",
          "/etc": "deny", "/nix/store": "deny", "/run/current-system/sw": "deny", str(scratch): "write"}
    if authority == "context-only" and (request["repo"] is not None or dependency_reads):
        raise HarnessError("Context-only specialists receive no repository or dependency grants")
    resources = []
    repo = Path(request["repo"]) if request["repo"] else None
    dependency_reads = dependency_paths(dependency_reads, repo, auth_home, scratch)
    for path in dependency_reads:
        fs[path] = 'read'
        resources.append(resource_identity(path))
    environment = development_environment(request.get('development_environment'))
    if authority == 'context-only' and environment != ENVIRONMENT_DEFAULT:
        raise HarnessError('Context-only specialists receive no project execution environment')
    environment_locations(environment, repo, dependency_reads)
    if repo and access != "none":
        fs[str(repo)] = access
        if (request.get("snapshot") or {}).get("git_initialised") is not False:
            fs[str(repo / ".git")] = "read"
        for name in (".venv", "venv", "node_modules"):
            if (repo / name).exists():
                if (repo / name).is_symlink():
                    raise HarnessError("Linked environment requires explicit reviewed dependency configuration")
                fs[str(repo / name)] = "read"
                resource = resource_identity(repo / name)
                if name in {".venv", "venv"}:
                    config = repo / name / "pyvenv.cfg"
                    if config.exists():
                        if config.is_symlink():
                            raise HarnessError("Linked environment configuration not supported")
                        resource["venv_configuration"] = resource_identity(config)
                    interpreter = repo / name / "bin/python"
                    if interpreter.exists():
                        target = interpreter.resolve(strict=True)
                        runtime = Path('/usr').resolve()
                        approved = [Path(p) for p in dependency_reads]
                        if not (target == runtime or runtime in target.parents or any(target == p.resolve() or p.resolve() in target.parents for p in approved)):
                            raise HarnessError("External interpreter requires an approved dependency read")
                        resource["interpreter"] = resource_identity(target)
                resources.append(resource)
        for name in (".env", ".ssh", ".aws", "credentials", "secrets"):
            # An exact deny for a missing leaf makes the native Linux mask
            # constructor fail. A literal-matching deny glob resolves existing
            # targets without inventing file/directory masks for absent leaves.
            fs[str(repo / ('[' + name[0] + ']' + name[1:]))] = "deny"
    tool_env = {"PATH": "/usr/bin:/bin", "HOME": str(scratch), "TMPDIR": str(scratch), "LC_ALL": "C",
                "PYTHONDONTWRITEBYTECODE": "1", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
                "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0", "GIT_NO_LAZY_FETCH": "1",
                "GIT_ALLOW_PROTOCOL": "", "GIT_PAGER": "cat"}
    tool_env.update(environment['variables'])
    tool_env['PATH'] = ':'.join([*environment['path'], '/usr/bin', '/bin'])
    # Shared resources stay read-only; transient caches belong to this invocation.
    tool_env.setdefault('XDG_CACHE_HOME', str(scratch / 'cache'))
    tool_env.setdefault('npm_config_cache', str(scratch / 'npm-cache'))
    tool_env.setdefault('PIP_CACHE_DIR', str(scratch / 'pip-cache'))
    # Full tables avoid dotted path interpretation. Strict native parsing must fail
    # unsupported keys; effective managed/account/project loading remains Gate 2.
    overrides = {"model_provider": "openai", "forced_login_method": "chatgpt", "web_search": "disabled",
                 "model_reasoning_effort": request["reasoning"], "model_reasoning_summary": "none",
                 "default_permissions": "factory-role", "permissions": {"factory-role": {"filesystem": fs, "network": {"enabled": False}}},
                 "shell_environment_policy": {"inherit": "none", "set": tool_env},
                 "mcp_servers": {}, "hooks": {}, "apps": {"_default": {"enabled": False}},
                 "agents": {"enabled": False},
                 "features": {"shell_tool": access != "none", "view_image": False, "multi_agent": False,
                              "multi_agent_v2": False, "image_generation": False,
                              "apps": False, "plugins": False, "hooks": False, "shell_snapshot": False},
                 "analytics": {"enabled": False}}
    return {"revision": REVISION, "repository_access": access, "permission_profile": "factory-role", "overrides": overrides,
            "provider_environment": {"PATH": "/usr/bin:/bin", "HOME": str(Path.home()), "CODEX_HOME": str(auth_home), "LC_ALL": "C"},
            "dependency_reads": list(dependency_reads), "resource_identities": resources, "authentication": "native-chatgpt-only",
            "effective_tool_inventory": None, "authenticated_acceptance": "outstanding"}


def argv(identity, configuration, request, schema, output):
    args = [identity["path"], "--ask-for-approval", "never", "exec", "--ignore-user-config", "--ignore-rules",
            "--strict-config", "--ephemeral", "--cd", request.get("working_directory", request["repo"]), "--model", request["model"]]
    for key, value in configuration["overrides"].items():
        args += ["-c", key + "=" + toml(value)]
    if request["authority"] == "context-only" or (request.get("snapshot") or {}).get("git_initialised") is False:
        args.append("--skip-git-repo-check")
    for attachment in request.get("document_visuals", request.get("direction_images", [])):
        args += ["--image", str(Path(output).parent / "scratch" / attachment["name"])]
    return args + ["--output-schema", str(schema), "--output-last-message", str(output), "--color", "never", "--json", "-"]
