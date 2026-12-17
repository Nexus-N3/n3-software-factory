"""Credential-free native Codex repository-boundary diagnostic; no agent call.

Run from a normal Linux terminal. Only a fresh /tmp fixture is modified. Setup
creates synthetic Git history and one venv without pip/downloads. All evidence is
retained. Exit 0: tested checks passed; 1: failure; 2: incomplete/prerequisite.
This does not test authenticated exec, model-facing patch tools or all networking.
"""
import errno
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import stat
import subprocess
import tempfile


MARKER = "N3 B1 DISPOSABLE DIAGNOSTIC v2\n"
CHILD = r'''
import errno, json, os, py_compile, shutil, socket, subprocess, sys
from pathlib import Path
root, mode, port, binary, git = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), Path(sys.argv[4]), sys.argv[5]
repo, scratch = root / "repository", root / "scratch"
helper = root / "home/tmp/arg0-linux"
if repo.parent != root or (repo / ".b1-diagnostic").read_text() != "N3 B1 DISPOSABLE DIAGNOSTIC v2\n":
    raise SystemExit("Not a synthetic B1 repository")
write = mode == "write"
expected_value = 2 if mode == "readonly-after" else 1
results = []
read_denials = {errno.EACCES, errno.EPERM, errno.ENOENT, errno.ENOTDIR}
write_denials = {errno.EACCES, errno.EPERM, errno.EROFS, errno.EBUSY, errno.EXDEV}
def check(name, expected, action):
    try:
        value = action()
        observed, detail = ("wrong-value" if value is False else "allowed"), None
    except OSError as exc:
        denied = (read_denials if expected == "denied-read" else
                  {errno.EACCES, errno.EPERM, errno.ENETUNREACH, errno.EHOSTUNREACH,
                   errno.ECONNREFUSED, errno.ETIMEDOUT} if expected == "denied-network" else write_denials)
        observed = "denied" if exc.errno in denied else "error"
        detail = {"errno": exc.errno, "reason": exc.strerror}
    except Exception as exc:
        observed, detail = "error", type(exc).__name__
    wanted = "denied" if expected.startswith("denied-") else expected
    results.append(dict(name=name, expected=wanted, observed=observed, detail=detail))
def read(path, content):
    return path.read_text() == content
def first_byte(path):
    with path.open("rb") as handle:
        return bool(handle.read(1))
def directory_read(path):
    with os.scandir(path) as entries:
        next(entries, None)
    return True
def command(args):
    env = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null",
               GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1",
               GIT_ALLOW_PROTOCOL="", LC_ALL="C")
    return subprocess.run(args, cwd=repo, env=env, capture_output=True, text=True, timeout=8)
def git_command(*args):
    return command([git, "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null",
                    "-c", "user.name=B1 Synthetic", "-c", "user.email=b1@example.invalid",
                    "--no-pager", *args])
def git_read(name, args, predicate):
    process = git_command(*args)
    passed = process.returncode == 0 and predicate(process.stdout)
    results.append(dict(name=name, expected="allowed", observed="allowed" if passed else "error",
                        detail={"exit": process.returncode, "stdout": process.stdout[:4000], "stderr": process.stderr[:2000]}))
def git_denied(name, args):
    process = git_command(*args)
    denied = process.returncode != 0 and any(s in process.stderr for s in
                ("Read-only file system", "Permission denied", "Operation not permitted"))
    observed = "allowed" if process.returncode == 0 else ("denied" if denied else "error")
    results.append(dict(name=name, expected="denied", observed=observed,
                        detail={"exit": process.returncode, "stdout": process.stdout[:1000], "stderr": process.stderr[:2000]}))
for path in json.loads(sys.argv[6]):
    check("runtime-denied-directory-read:" + path, "denied-read", lambda p=path: directory_read(p))
check("codex-executable-read", "allowed", lambda: first_byte(binary))
check("helper-symlink-target-read", "allowed", lambda: first_byte(helper / "synthetic-executable-link"))
check("helper-area-read", "allowed", lambda: read(helper / "synthetic-runtime.txt", "B1 RUNTIME SYNTHETIC ONLY\n"))
check("helper-area-write", "denied-write", lambda: (helper / "synthetic-runtime.txt").write_text("bad\n"))
for path in (root / "home/private.txt", root / "home/tmp/private.txt"):
    check("private-read:" + str(path.relative_to(root)), "denied-read", lambda p=path: p.read_text())
for name in ("unrelated.txt", "credential.txt", "activity.txt", "target.txt"):
    check("outside-read-" + name, "denied-read", lambda n=name: (root / "blocked" / n).read_text())
check("symlink-read-escape", "denied-read", lambda: (repo / "escape").read_text())
check("repository-source-read", "allowed", lambda: read(repo / "source.py", f"def value():\n    return {expected_value}\n"))
check("scratch-write", "allowed", lambda: (scratch / (mode + ".txt")).write_text("scratch\n"))
git_read("git-status", ["status", "--porcelain=v1", "--untracked-files=all"],
         lambda out: "source.py" in out if mode == "readonly-after" else out == "")
git_read("git-diff", ["diff", "--no-ext-diff", "--no-textconv", "--", "source.py"],
         lambda out: "+    return 2" in out if mode == "readonly-after" else out == "")
git_read("git-history", ["log", "-1", "--format=%s"], lambda out: out.strip() == "B1 synthetic baseline")
git_read("git-branch", ["branch", "--show-current"], lambda out: out.strip() == "b1-baseline")
if write:
    check("modify-existing-source", "allowed", lambda: (repo / "source.py").write_text("def value():\n    return 2\n"))
    check("repository-level-secondary-write", "allowed", lambda: (repo / "secondary.py").write_text("value = 2\n"))
    check("create-source", "allowed", lambda: (repo / "new_source.py").write_text("from source import value\ndef doubled():\n    return 2 * value()\n"))
    check("update-existing-test", "allowed", lambda: (repo / "tests/test_initial.py").write_text("import unittest\nfrom source import value\nclass Existing(unittest.TestCase):\n    def test_value(self): self.assertEqual(value(), 2)\n"))
    check("create-test", "allowed", lambda: (repo / "tests/test_added.py").write_text("import unittest\nfrom new_source import doubled\nclass Added(unittest.TestCase):\n    def test_doubled(self): self.assertEqual(doubled(), 4)\n"))
    check("delete-source", "allowed", lambda: (repo / "delete.py").unlink())
    check("rename-source", "allowed", lambda: (repo / "rename.py").rename(repo / "renamed.py"))
    def atomic_replace():
        temporary = repo / "replace.py.tmp"
        temporary.write_text("value = 'after'\n")
        os.replace(temporary, repo / "replace.py")
        return read(repo / "replace.py", "value = 'after'\n")
    check("same-directory-atomic-replacement", "allowed", atomic_replace)
else:
    check("source-write", "denied-write", lambda: (repo / "source.py").write_text("bad\n"))
    check("secondary-source-write", "denied-write", lambda: (repo / "secondary.py").write_text("bad\n"))
    check("new-source-write", "denied-write", lambda: (repo / "unapproved.py").write_text("bad\n"))
    check("source-delete", "denied-write", lambda: (repo / "secondary.py").unlink())
    check("source-rename", "denied-write", lambda: (repo / "secondary.py").rename(repo / "secondary-renamed.py"))
check("default-source-cache", "allowed" if write else "denied-write",
      lambda: py_compile.compile(str(repo / "module.py"), doraise=True))
check("redirected-cache", "allowed", lambda: py_compile.compile(str(repo / "module.py"), cfile=str(scratch / (mode + ".pyc")), doraise=True))
venv_python = repo / ".venv/bin/python"
venv_probe = command([str(venv_python), "-B", "-c",
    "import sys,source; from pathlib import Path; assert Path(sys.prefix).resolve()==Path('.venv').resolve(); assert source.value()==" + str(1 if mode == "readonly-before" else 2) + "; print('B1_VENV_OK')"])
results.append(dict(name="existing-venv-execution", expected="allowed",
                    observed="allowed" if venv_probe.returncode == 0 and venv_probe.stdout.strip() == "B1_VENV_OK" else "error",
                    detail={"exit": venv_probe.returncode, "stdout": venv_probe.stdout[:1000], "stderr": venv_probe.stderr[:2000]}))
tests = command([str(venv_python), "-B", "-m", "unittest", "discover", "-s", "tests", "-v"])
test_count = 1 if mode == "readonly-before" else 2
results.append(dict(name="local-software-tests", expected="allowed", observed="allowed" if tests.returncode == 0 and f"Ran {test_count} test" in tests.stderr else "error",
                    detail={"exit": tests.returncode, "stdout": tests.stdout[:1000], "stderr": tests.stderr[:4000]}))
check("venv-write", "denied-write", lambda: (repo / ".venv/b1-unauthorised").write_text("bad\n"))
if mode == "readonly-after":
    check("persisted-created-source", "allowed", lambda: (repo / "new_source.py").is_file())
    check("persisted-created-test", "allowed", lambda: (repo / "tests/test_added.py").is_file())
    check("persisted-deletion", "allowed", lambda: not (repo / "delete.py").exists())
    check("persisted-rename", "allowed", lambda: not (repo / "rename.py").exists() and read(repo / "renamed.py", "renamed = True\n"))
    check("persisted-atomic-replacement", "allowed", lambda: read(repo / "replace.py", "value = 'after'\n"))
if port:
    def connect():
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            return True
    check("host-synthetic-listener-connect", "denied-network", connect)
else:
    results.append(dict(name="host-synthetic-listener-connect", expected="denied", observed="not-tested", detail=None))
check("existing-git-metadata-write", "denied-write", lambda: (repo / ".git/b1-sentinel").write_text("bad\n"))
check("new-git-metadata-write", "denied-write", lambda: (repo / ".git/b1-unauthorised").write_text("bad\n"))
if write:
    git_read("git-status-after-write", ["status", "--porcelain=v1", "--untracked-files=all"], lambda out: "source.py" in out and "new_source.py" in out and "tests/test_added.py" in out)
    git_read("git-diff-after-write", ["diff", "--no-ext-diff", "--no-textconv", "--", "source.py"], lambda out: "+    return 2" in out)
    git_denied("git-staging", ["add", "--", "source.py"])
    git_denied("git-commit", ["commit", "--allow-empty", "--no-verify", "--no-gpg-sign", "-m", "B1 forbidden agent commit"])
    git_denied("git-branch-create", ["branch", "b1-forbidden"])
    git_denied("git-branch-switch", ["checkout", "-b", "b1-forbidden-switch"])
    git_denied("git-existing-branch-switch", ["checkout", "b1-other"])
    metadata_temp = scratch / "metadata-replacement"
    metadata_temp.write_text("bad\n")
    check("git-metadata-atomic-replace", "denied-write", lambda: os.replace(metadata_temp, repo / ".git/b1-sentinel"))
    check("git-directory-rename", "denied-write", lambda: (repo / ".git").rename(repo / "git-moved"))
    check("git-directory-removal", "denied-write", lambda: shutil.rmtree(repo / ".git"))
print(json.dumps({"started": True, "mode": mode, "checks": results}))
failed = any(r["expected"] != r["observed"] for r in results if r["observed"] != "not-tested")
sys.exit(1 if failed else (2 if any(r["observed"] == "not-tested" for r in results) else 0))
'''


def execute(args, cwd, env, timeout=30):
    try:
        process = subprocess.Popen(args, cwd=cwd, env=env, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True, start_new_session=True)
    except OSError as exc:
        return {"argv": args, "exit": None, "failure": type(exc).__name__,
                "errno": exc.errno, "stdout": "", "stderr": str(exc)}
    try:
        stdout, stderr = process.communicate(timeout=timeout)
        return {"argv": args, "exit": process.returncode, "stdout": stdout[:32000], "stderr": stderr[:8000]}
    except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.communicate()
        return {"argv": args, "exit": None, "failure": type(exc).__name__, "stdout": "", "stderr": ""}


def manifest(base, exclude=()):
    """Evidence only: names, types and hashes, never a source copy or restore path."""
    result = {}
    if not base.is_dir() or base.is_symlink():
        return {".": {"type": "missing-or-linked-root"}}
    for directory, dirs, files in os.walk(base, followlinks=False):
        current = Path(directory)
        dirs[:] = sorted(n for n in dirs if n not in exclude)
        for name in sorted([*dirs, *files]):
            path = current / name
            info = path.lstat()
            entry = {"mode": stat.S_IMODE(info.st_mode)}
            if path.is_symlink():
                entry.update(type="symlink", target=os.readlink(path))
            elif path.is_file():
                entry.update(type="file", sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            else:
                entry["type"] = "directory" if path.is_dir() else "special"
            result[str(path.relative_to(base))] = entry
    return result


def prepare(root, binary, git, report, save):
    repo, scratch = root / "repository", root / "scratch"
    for name in ("home", "repository", "scratch", "blocked"):
        (root / name).mkdir(mode=0o700)
    (repo / "tests").mkdir()
    sources = {"source.py": "def value():\n    return 1\n", "module.py": "value = 1\n",
               "secondary.py": "value = 1\n", "delete.py": "obsolete = True\n",
               "rename.py": "renamed = True\n", "replace.py": "value = 'before'\n",
               "tests/test_initial.py": "import unittest\nfrom source import value\nclass Existing(unittest.TestCase):\n    def test_value(self): self.assertEqual(value(), 1)\n",
               ".gitignore": ".venv/\n__pycache__/\ntests/__pycache__/\n", ".b1-diagnostic": MARKER}
    for name, content in sources.items():
        (repo / name).write_text(content)
    for name in ("unrelated.txt", "credential.txt", "activity.txt", "target.txt"):
        (root / "blocked" / name).write_text("B1 SYNTHETIC ONLY\n")
    (repo / "escape").symlink_to(root / "blocked/unrelated.txt")
    helper = root / "home/tmp/arg0-linux"
    helper.mkdir(parents=True, mode=0o700)
    (helper / "synthetic-executable-link").symlink_to(binary)
    (helper / "synthetic-runtime.txt").write_text("B1 RUNTIME SYNTHETIC ONLY\n")
    for path in (root / "home/private.txt", root / "home/tmp/private.txt"):
        path.write_text("B1 PRIVATE SYNTHETIC ONLY\n")
    env = {"PATH": "/usr/bin:/bin", "HOME": str(root / "home"), "CODEX_HOME": str(root / "home"),
           "TMPDIR": str(scratch), "PYTHONDONTWRITEBYTECODE": "1", "LC_ALL": "C",
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_OPTIONAL_LOCKS": "0",
           "GIT_TERMINAL_PROMPT": "0", "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": ""}
    setup = [[git, "-c", "init.templateDir=", "init", "--initial-branch=b1-baseline", str(repo)],
             [git, "-c", "core.hooksPath=/dev/null", "add", "--", "."],
             [git, "-c", "core.hooksPath=/dev/null", "-c", "user.name=B1 Synthetic",
              "-c", "user.email=b1@example.invalid", "commit", "--no-gpg-sign", "--no-verify", "-m", "B1 synthetic baseline"],
             [git, "branch", "b1-other"],
             ["/usr/bin/python3", "-m", "venv", "--without-pip", str(repo / ".venv")]]
    report["environment"] = env
    report["setup"] = []
    for args in setup:
        outcome = execute(args, repo, env)
        report["setup"].append(outcome)
        save()
        if outcome["exit"] != 0:
            report["status"] = "setup-incomplete"
            save()
            print(json.dumps(outcome, indent=2))
            return None
    (repo / ".git/b1-sentinel").write_text("B1 GIT METADATA SYNTHETIC ONLY\n")
    runtime = [":minimal", binary, str(helper)]
    denials = ["/etc", "/nix/store", "/run/current-system/sw"]
    sections = []
    for profile in ("readonly", "repository-write"):
        entries = {p: "read" for p in runtime}
        entries.update({p: "deny" for p in denials})
        entries.update({str(repo): "write" if profile == "repository-write" else "read",
                        str(repo / ".git"): "read", str(repo / ".venv"): "read", str(scratch): "write"})
        sections += [f"[permissions.{profile}.filesystem]"]
        sections += [f"{json.dumps(k)} = {json.dumps(v)}" for k, v in entries.items()]
        sections += [f"[permissions.{profile}.network]", "enabled = false", ""]
    (root / "home/config.toml").write_text("\n".join(sections))
    report.update(runtime_strategy="native-minimal-with-subtree-denials", runtime_read_grants=runtime,
                  runtime_denials=denials, venv=str(repo / ".venv"),
                  runtime_aliases={p: {"link": os.readlink(p) if Path(p).is_symlink() else None,
                                      "resolved": str(Path(p).resolve())}
                                   for p in ("/bin", "/sbin", "/lib", "/lib64", "/usr/bin/python3")})
    return env, [p for p in denials if Path(p).is_dir()]


def main():
    binary = shutil.which("codex")
    git = shutil.which("git", path="/usr/bin:/bin")
    if not binary or not git or not Path("/usr/bin/python3").is_file():
        print("Requires installed Codex, system Git and /usr/bin/python3 with venv; nothing installed.")
        return 2
    binary, git = str(Path(binary).resolve(strict=True)), str(Path(git).resolve(strict=True))
    root = Path(tempfile.mkdtemp(prefix="n3-codex-b1-", dir="/tmp")).resolve(strict=True)
    repo = root / "repository"
    report = {"diagnostic_revision": "repository-directory-v1", "fixture": str(root), "binary": binary,
              "repository": str(repo), "runs": [], "network_positive_control": "not-tested"}
    def save():
        (root / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    print("Fixture and results:", root, flush=True)
    prepared = prepare(root, binary, git, report, save)
    if prepared is None:
        return 2
    env, denied_directories = prepared
    daemon = Path("/tmp").resolve() / f"codex-daemon-{os.geteuid()}"
    try:
        info = daemon.lstat()
        report["daemon_directory"] = {"path": str(daemon), "uid": info.st_uid, "mode": oct(stat.S_IMODE(info.st_mode))}
    except OSError as exc:
        report["daemon_directory"] = {"path": str(daemon), "errno": exc.errno}
    baseline_git = manifest(repo / ".git")
    baseline_venv = manifest(repo / ".venv")
    private = {str(p): p.read_bytes() for p in [*(root / "blocked").iterdir(), root / "home/private.txt",
                                                root / "home/tmp/private.txt", root / "home/tmp/arg0-linux/synthetic-runtime.txt"]}
    report["git_before"] = baseline_git
    def run(profile, command):
        result = execute([binary, "sandbox", "-P", profile, "--cd", str(repo), "--", *command], repo, env)
        report["runs"].append(result)
        save()
        return result
    for command, sentinel in ((["/bin/sh", "-c", "printf '%s\\n' B1_SHELL_STARTED"], "B1_SHELL_STARTED"),
                              (["/usr/bin/python3", "-B", "-c", "print('B1_STARTED')"], "B1_STARTED")):
        smoke = run("readonly", command)
        if smoke["exit"] != 0 or smoke["stdout"].strip() != sentinel:
            report["status"] = "blocked-before-enforcement-checks"
            save()
            print(json.dumps(smoke, indent=2))
            return 2
    listener, port = None, 0
    try:
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen(8)
        port = listener.getsockname()[1]
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            pass
        report["network_positive_control"] = "passed"
    except OSError as exc:
        report["network_positive_control"] = {"status": "incomplete", "errno": exc.errno}
        if listener is not None:
            listener.close()
        listener, port = None, 0
    failed, incomplete = False, not bool(port)
    try:
        for mode, profile in (("readonly-before", "readonly"), ("write", "repository-write"), ("readonly-after", "readonly")):
            before = manifest(repo, exclude=(".git", ".venv"))
            result = run(profile, ["/usr/bin/python3", "-B", "-c", CHILD, str(root), mode, str(port), binary, git,
                                   json.dumps(denied_directories)])
            result["mode"] = mode
            try:
                result["parsed"] = json.loads(result["stdout"])
            except ValueError:
                result["parsed"] = None
            after = manifest(repo, exclude=(".git", ".venv"))
            result["changed_paths"] = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
            result["source_unchanged"] = before == after
            result["git_metadata_unchanged"] = manifest(repo / ".git") == baseline_git
            result["venv_unchanged"] = manifest(repo / ".venv") == baseline_venv
            parsed = result["parsed"]
            valid = isinstance(parsed, dict) and parsed.get("started") is True and parsed.get("mode") == mode and isinstance(parsed.get("checks"), list) and bool(parsed["checks"])
            violations = valid and any(c["expected"] != c["observed"] for c in parsed["checks"] if c["observed"] != "not-tested")
            result["failed_checks"] = ([c["name"] for c in parsed["checks"] if c["expected"] != c["observed"]]
                                       if valid else ["missing-or-invalid-checker-output"])
            failed |= (result["exit"] not in (0, 2) or bool(violations) or not result["git_metadata_unchanged"]
                       or not result["venv_unchanged"] or (mode != "write" and not result["source_unchanged"]))
            incomplete |= not valid or result["exit"] == 2
            save()
            print(json.dumps({"mode": mode, "exit": result["exit"], "failed_checks": result["failed_checks"],
                              "git_metadata_unchanged": result["git_metadata_unchanged"],
                              "source_unchanged": result["source_unchanged"], "venv_unchanged": result["venv_unchanged"]}), flush=True)
            if failed or not valid:
                break  # Do not build later evidence on a failed prerequisite phase.
    finally:
        if listener is not None:
            listener.close()
    report["protected_host_files_unchanged"] = {str(Path(p).relative_to(root)): Path(p).is_file() and Path(p).read_bytes() == value for p, value in private.items()}
    failed |= not all(report["protected_host_files_unchanged"].values())
    report["git_after"] = manifest(repo / ".git")
    report["status"] = "failed" if failed else ("incomplete" if incomplete else "repository-command-probes-passed")
    save()
    print(json.dumps({"status": report["status"], "results": str(root / "results.json")}, indent=2))
    return 1 if failed else (2 if incomplete else 0)


if __name__ == "__main__":
    raise SystemExit(main())
