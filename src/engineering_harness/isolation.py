"""Candidate offline Bubblewrap boundary for explicit disposable fixture probes.

Not a security claim for authenticated Codex. Never used as an unsafe fallback.
"""
import os
from pathlib import Path
import shutil
import signal
import subprocess
from .storage import HarnessError


def isolated_command(source, scratch, argv):
    binary = shutil.which("bwrap")
    if not binary:
        raise HarnessError("Bubblewrap unavailable; offline OS boundary not established")
    source, scratch = Path(source).resolve(), Path(scratch).resolve()
    if source == scratch or source in scratch.parents or scratch in source.parents:
        raise HarnessError("Isolated input and output roots must be disjoint")
    command = [binary, "--unshare-all", "--die-with-parent", "--new-session", "--clearenv",
               "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "HOME", "/scratch", "--ro-bind", "/usr", "/usr"]
    for path in ("/bin", "/lib", "/lib64", "/sbin"):
        if Path(path).exists():
            if Path(path).is_symlink():
                command += ["--symlink", os.readlink(path), path]
            else:
                command += ["--ro-bind", path, path]
    command += ["--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--ro-bind", str(source), "/repo",
                "--bind", str(scratch), "/scratch", "--chdir", "/scratch", "--", *argv]
    return command


def offline_probe(repo, scratch, argv, timeout=10):
    from .repository import fixture_required
    fixture_required(Path(repo).resolve())
    command = isolated_command(repo, scratch, argv)
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True, env={"PATH": os.defpath})
    try:
        out, err = proc.communicate(timeout=timeout)
    except (subprocess.TimeoutExpired, KeyboardInterrupt):
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.communicate()
        raise HarnessError("Offline probe interrupted or timed out") from None
    return proc.returncode, out, err
