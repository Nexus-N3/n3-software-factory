"""Trusted local records. No agent process receives write access here."""
from __future__ import annotations
import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tempfile
import uuid


class HarnessError(Exception):
    pass


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def uid():
    return uuid.uuid4().hex


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}", value):
        raise HarnessError(f"Invalid identifier: {value!r}")
    return value


def relative_path(value):
    if not isinstance(value, str) or not value or "\\" in value or any(ord(c) < 32 for c in value):
        raise HarnessError("Invalid relative path")
    p = PurePosixPath(value)
    if not p.parts or p.is_absolute() or str(p) != value or any(s in ("..", ".", ".git") for s in p.parts):
        raise HarnessError(f"Unsafe path: {value}")
    if any(s.lower() in {".env", ".ssh", ".aws", ".codex", ".netrc", "auth.json", "credentials", "secrets", "id_rsa", "id_ed25519"}
           or s.lower().startswith(".env.") or s.lower().endswith((".pem", ".key")) for s in p.parts):
        raise HarnessError(f"Sensitive path excluded: {value}")
    return p


def safe_path(root, name, *, allow_missing=False):
    """Reject links and special files at every existing path component."""
    parts = relative_path(name).parts
    path = root
    for i, part in enumerate(parts):
        path = path / part
        try:
            info = path.lstat()
        except FileNotFoundError:
            if allow_missing:
                continue
            raise HarnessError(f"Missing path: {path}") from None
        if stat.S_ISLNK(info.st_mode):
            raise HarnessError(f"Symlink not supported: {path}")
        if i < len(parts) - 1:
            if not stat.S_ISDIR(info.st_mode):
                raise HarnessError(f"Not a directory: {path}")
            if (path / ".git").exists() or (path / ".git").is_symlink():
                raise HarnessError(f"Nested repository: {path}")
        elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise HarnessError(f"Not an ordinary single-link file: {path}")
    return path


def read_text(path, limit=2_000_000):
    with path.open("rb") as handle:
        data = handle.read(limit + 1)
    if len(data) > limit:
        raise HarnessError(f"Input exceeds size limit: {path}")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HarnessError(f"Not UTF-8 text: {path}") from exc


def read_json(path):
    try:
        return json.loads(read_text(path, 16_000_000))
    except (ValueError, OSError) as exc:
        raise HarnessError(f"Cannot read JSON record {path}: {exc}") from exc


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temp = tempfile.mkstemp(prefix=".pending-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
        dfd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def write_json(path, value):
    atomic_write(path, (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode())


def write_text(path, value):
    atomic_write(path, value.encode())


@contextlib.contextmanager
def lock(path):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise HarnessError("The application is processing another action. Return and retry manually when it finishes.") from None
        yield
    finally:
        os.close(fd)


def lock_busy(path):
    """Observe an existing guard without creating files or changing records."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    except FileNotFoundError:
        return False
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return False
        except BlockingIOError:
            return True
    finally:
        os.close(fd)


def private_root(path):
    path = Path(path).expanduser().resolve()
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    info = path.stat()
    if info.st_uid != os.getuid() or info.st_mode & 0o022:
        raise HarnessError(f"Workspace must be owned by you and not group/world writable: {path}")
    return path
