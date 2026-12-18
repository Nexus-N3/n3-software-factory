"""Bounded local project inspection and controller-owned Git operations."""
from __future__ import annotations
import hashlib
import os
from pathlib import Path
import selectors
import shutil
import signal
import stat
import subprocess
import time
import tempfile
from .storage import HarnessError, safe_path, relative_path, sha, digest, read_text, atomic_write

GIT = shutil.which("git")
FIXTURE = ".harness-disposable-fixture"
GIT_STDOUT_LIMIT = 16_000_000
GIT_STDERR_LIMIT = 64_000
GIT_TIMEOUT = 15
ENVIRONMENT_DIRS = ('.venv', 'venv', 'node_modules')


def git_read(root, *args, allowed=(0,), index=None, input_file=None, output_limit=GIT_STDOUT_LIMIT, author=None):
    if not GIT:
        raise HarnessError("Git is required for repository-linked activities")
    env = {"PATH": os.defpath, "HOME": "/nonexistent", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
           "GIT_NO_REPLACE_OBJECTS": "1", "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": ""}
    if index is not None:
        env["GIT_INDEX_FILE"] = str(index)
    if author:
        for role in ('GIT_AUTHOR', 'GIT_COMMITTER'):
            env[role + '_NAME'], env[role + '_EMAIL'] = author['name'], author['email']
    # Trusted Git reads need byte collection, not the provider event protocol.
    # Use the same nonblocking pipe/deadline pattern; never collect unbounded
    # output with communicate()/capture_output before checking its length.
    proc = None
    buffers = {'stdout': bytearray(), 'stderr': bytearray()}
    limits = {'stdout': output_limit, 'stderr': GIT_STDERR_LIMIT}
    deadline = time.monotonic() + GIT_TIMEOUT
    try:
        proc = subprocess.Popen([GIT, "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null",
                                 "-c", "commit.gpgsign=false", "-c", "core.logAllRefUpdates=false",
                                 "-C", str(root), *args], env=env, stdin=input_file or subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                close_fds=True, start_new_session=True)
        with selectors.DefaultSelector() as selector:
            for pipe, name in ((proc.stdout, 'stdout'), (proc.stderr, 'stderr')):
                os.set_blocking(pipe.fileno(), False)
                selector.register(pipe, selectors.EVENT_READ, name)
            while selector.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise HarnessError('Git inspection timed out')
                for key, _ in selector.select(min(.05, remaining)):
                    chunk = os.read(key.fd, min(65536, limits[key.data] - len(buffers[key.data]) + 1))
                    if not chunk:
                        selector.unregister(key.fileobj)
                        continue
                    if len(buffers[key.data]) + len(chunk) > limits[key.data]:
                        raise HarnessError('Git inspection ' + key.data + ' exceeds output limit')
                    buffers[key.data].extend(chunk)
        proc.wait(timeout=max(.001, deadline - time.monotonic()))
        if proc.returncode not in allowed:
            raise HarnessError(f"Git inspection failed: {buffers['stderr'][:500].decode(errors='replace')}")
        return bytes(buffers['stdout'])
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise HarnessError(f"Git inspection failed: {exc}") from exc
    finally:
        if proc:
            # Also stop ordinary Git children which could still hold a pipe.
            # Git is controlled here (no hooks/filters), not an arbitrary agent.
            if proc.returncode is None:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired as exc:
                raise HarnessError('Git inspection cleanup could not be established') from exc
            finally:
                proc.stdout.close()
                proc.stderr.close()


def validate_repo(path):
    root = Path(path).expanduser().resolve(strict=True)
    if not root.is_dir() or not (root / ".git").is_dir() or (root / ".git").is_symlink():
        raise HarnessError("Initial release supports ordinary local Git checkouts only (no linked worktrees)")
    metadata = root / ".git"
    for name in ("config", "HEAD", "index", "objects", "refs"):
        if (metadata / name).is_symlink():
            raise HarnessError("Linked Git metadata is not supported")
    for name in ("commondir", "objects/info/alternates", "objects/info/http-alternates"):
        if (metadata / name).exists() or (metadata / name).is_symlink():
            raise HarnessError("Shared or alternate Git object storage is not supported")
    if not GIT:
        return root
    # Reject local config includes and settings which can invoke programs or refer outside the repo.
    raw = git_read(root, "config", "--local", "--no-includes", "--name-only", "--list").decode().splitlines()
    if any(k.lower().startswith(("include.", "includeif.", "filter.", "extensions.", "core.worktree")) or k.lower().endswith((".promisor", ".partialclonefilter"))
           for k in raw):
        raise HarnessError("Unsupported Git config (includes, filters, extensions, partial clone or redirected worktree)")
    if Path(os.fsdecode(git_read(root, "rev-parse", "--show-toplevel").rstrip())).resolve() != root:
        raise HarnessError("Register the actual repository root")
    return root


def project_root(path):
    root = Path(path).expanduser().resolve(strict=True)
    if not root.is_dir():
        raise HarnessError("Select an existing local project directory")
    if os.path.lexists(root / ".git"):
        return validate_repo(root)
    if any((parent / ".git").is_symlink() or (parent / ".git").is_file()
           or (parent / ".git/HEAD").exists() for parent in root.parents):
        raise HarnessError("Register the actual repository root or a standalone project directory")
    return root


def directory_snapshot(root, git_initialised):
    files = {}
    total = 0
    for folder, dirs, names in os.walk(root, followlinks=False):
        for name in sorted(dirs + names):
            path = Path(folder) / name
            relative = path.relative_to(root).as_posix()
            if name == '.git' and Path(folder) == root and git_initialised:
                dirs.remove(name)
                continue
            if name in ENVIRONMENT_DIRS and Path(folder) == root:
                if name in dirs:
                    dirs.remove(name)
                continue
            # Do not silently omit paths that the native role could change.
            relative_path(relative)
            if path.is_symlink():
                raise HarnessError(f"Linked project entry: {relative}")
            if name in dirs:
                continue
            path = safe_path(root, relative)
            info = path.stat()
            total += info.st_size
            if len(files) >= 20000 or info.st_size > 32_000_000 or total > 200_000_000:
                raise HarnessError("Project exceeds bounded inspection limit")
            files[relative] = {"sha256": sha(path.read_bytes()), "size": info.st_size,
                               "mode": "100755" if info.st_mode & stat.S_IXUSR else "100644"}
    return {"root": str(root), "head": None, "branch": None, "index": {},
            "files": files, "dirty": sorted(files), "git_available": bool(GIT), "git_initialised": git_initialised}


def snapshot(path):
    root = project_root(path)
    if not GIT or not (root / ".git").exists():
        value = directory_snapshot(root, (root / ".git").exists())
        return {**value, "digest": digest(value)}
    head = git_read(root, "rev-parse", "--verify", "--quiet", "HEAD", allowed=(0, 1)).decode().strip() or None
    branch = git_read(root, "symbolic-ref", "--quiet", "--short", "HEAD", allowed=(0, 1)).decode().strip() or "HEAD"
    if not head and branch == "HEAD":
        raise HarnessError("Invalid Git HEAD")
    tracked = {}
    for item in git_read(root, "ls-files", "--stage", "-z").split(b"\0"):
        if not item:
            continue
        meta, name = item.split(b"\t", 1)
        mode, oid, stage = meta.decode().split()
        name = os.fsdecode(name)
        if stage != "0" or mode not in {"100644", "100755"}:
            raise HarnessError(f"Unsupported conflicted, linked or special index entry: {name}")
        relative_path(name)
        tracked[name] = {"mode": mode, "oid": oid}
    # HEAD tree comparison identifies staged changes without executing external diff/filter drivers.
    head_tree = {}
    for item in (git_read(root, "ls-tree", "-r", "-z", head).split(b"\0") if head else []):
        if item:
            meta, name = item.split(b"\t", 1)
            mode, kind, oid = meta.decode().split()
            head_tree[os.fsdecode(name)] = {"mode": mode, "oid": oid}
    dirty = {name for name in set(tracked) | set(head_tree) if tracked.get(name) != head_tree.get(name)}
    files = {}
    untracked = [os.fsdecode(x) for x in git_read(root, "ls-files", "--others", "--exclude-standard", "-z").split(b"\0") if x]
    if len(tracked) + len(untracked) > 20000:
        raise HarnessError("Repository exceeds initial snapshot file limit")
    size = 0
    for name in sorted(set(tracked) | set(untracked)):
        p = safe_path(root, name, allow_missing=True)
        if not p.exists():
            files[name] = None
            dirty.add(name)
            continue
        info = p.stat()
        size += info.st_size
        if info.st_size > 32_000_000 or size > 200_000_000:
            raise HarnessError("Repository exceeds initial snapshot byte limit")
        data = p.read_bytes()
        mode = "100755" if info.st_mode & stat.S_IXUSR else "100644"
        files[name] = {"sha256": sha(data), "mode": mode, "size": len(data)}
        # Git blob object hash, no filters or external programs.
        obj = b"blob " + str(len(data)).encode() + b"\0" + data
        idx = tracked.get(name)
        oid = (hashlib.sha256(obj) if idx and len(idx["oid"]) == 64 else hashlib.sha1(obj)).hexdigest()
        if idx != {"mode": mode, "oid": oid}:
            dirty.add(name)
    value = {"root": str(root), "head": head, "branch": branch, "index": tracked,
             "files": files, "dirty": sorted(dirty)}
    value["digest"] = digest(value)
    return value


def fixture_required(root):
    marker = safe_path(root, FIXTURE)
    if read_text(marker).strip() != "N3 HARNESS DISPOSABLE FIXTURE v1":
        raise HarnessError("Simulated writes are restricted to explicitly marked disposable fixtures")


def validate_changes(root, changes, allowed, protected, before):
    if not isinstance(changes, dict):
        raise HarnessError("Changes must be a mapping")
    if changes:
        fixture_required(root)
    for name, value in changes.items():
        relative_path(name)
        if name not in allowed or name in protected or name == FIXTURE:
            raise HarnessError(f"Unauthorised or protected change: {name}")
        path = safe_path(root, name, allow_missing=True)
        if name not in before["files"]:
            if path.exists():
                raise HarnessError(f"Refusing overwrite of uninspected/ignored file: {name}")
            if git_read(root, "check-ignore", "--no-index", "--", name, allowed=(0, 1)):
                raise HarnessError(f"New ignored file is outside the inspected snapshot: {name}")
        if value is not None and (not isinstance(value, str) or len(value.encode()) > 1_000_000):
            raise HarnessError(f"Invalid change content: {name}")
        if value is None and not path.exists():
            raise HarnessError(f"Cannot delete missing file: {name}")


def apply_fixture_changes(root, changes, allowed, protected, before, journal):
    """Only a trusted scripted fixture result is applied, never a real agent patch."""
    validate_changes(root, changes, allowed, protected, before)
    if snapshot(root)["digest"] != before["digest"]:
        raise HarnessError("Repository drift before applying candidate")
    done = []
    journal({"planned": sorted(changes), "applied": done, "complete": False})
    for name, value in sorted(changes.items()):
        path = safe_path(root, name, allow_missing=True)
        expected = before["files"].get(name)
        if path.exists():
            if expected is None or sha(path.read_bytes()) != expected["sha256"]:
                raise HarnessError(f"Source changed during application: {name}")
        elif expected is not None:
            raise HarnessError(f"Source disappeared: {name}")
        if value is None:
            path.unlink()
        else:
            mode = path.stat().st_mode & 0o777 if path.exists() else 0o644
            atomic_write(path, value.encode())
            path.chmod(mode)
        done.append(name)
        journal({"planned": sorted(changes), "applied": list(done), "complete": False})
    journal({"planned": sorted(changes), "applied": done, "complete": True})

def deliver_document_files(root, changes, before, journal):
    """Controller-approved new documentation only, independent of simulated patches."""
    if direct_snapshot(root) != before:
        raise HarnessError('Repository drift before documentation delivery')
    done = []
    for name in changes:
        path = safe_path(root, name, allow_missing=True)
        if (path.exists() or not name.endswith('.md') or name == FIXTURE
                or any(part in ENVIRONMENT_DIRS for part in Path(name).parts)
                or git_read(root, 'check-ignore', '--no-index', '--', name, allowed=(0, 1))):
            raise HarnessError('Documentation delivery permits new nonignored Markdown files only')
    journal({'planned': sorted(changes), 'applied': done, 'complete': False})
    for name, content in sorted(changes.items()):
        parts = relative_path(name).parts
        directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            for part in parts[:-1]:
                try:
                    os.mkdir(part, 0o755, dir_fd=directory)
                except FileExistsError:
                    pass
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
                os.close(directory)
                directory = child
            fd = os.open(parts[-1], os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_WRONLY, 0o644, dir_fd=directory)
        finally:
            os.close(directory)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(content.encode())
            stream.flush()
            os.fsync(stream.fileno())
        done.append(name)
        journal({'planned': sorted(changes), 'applied': list(done), 'complete': False})
    journal({'planned': sorted(changes), 'applied': done, 'complete': True})


def codex_repository(profile):
    if not profile.get('repo'):
        raise HarnessError('A registered local project directory is required')
    root = project_root(profile['repo'])
    if str(root) != profile['repo']:
        raise HarnessError('Registered project directory changed')
    if profile.get('directory_identity') and profile['directory_identity'] != directory_identity(root):
        raise HarnessError('Registered project directory identity changed')
    return root


def directory_identity(root):
    info = Path(root).stat()
    return {'device': info.st_dev, 'inode': info.st_ino}


def metadata_state(root):
    """Bounded full Git metadata comparison, including refs/config/objects/index."""
    result, total = {}, 0
    metadata = root / '.git'
    info = metadata.lstat()
    if not stat.S_ISDIR(info.st_mode):
        raise HarnessError('Git metadata directory replaced')
    result['.'] = {'device': info.st_dev, 'inode': info.st_ino, 'mode': stat.S_IMODE(info.st_mode)}
    for directory, dirs, names in os.walk(metadata, followlinks=False):
        for name in sorted(dirs + names):
            path = Path(directory) / name
            info = path.lstat()
            relative = str(path.relative_to(metadata))
            if stat.S_ISDIR(info.st_mode):
                result[relative] = {'type': 'directory', 'mode': stat.S_IMODE(info.st_mode)}
            elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                total += info.st_size
                if total > 200_000_000 or len(result) > 20000:
                    raise HarnessError('Git metadata exceeds bounded inspection limit')
                result[relative] = {'type': 'file', 'mode': stat.S_IMODE(info.st_mode), 'sha256': sha(path.read_bytes())}
            else:
                raise HarnessError('Unsafe Git metadata entry; owner reconciliation required')
    return result


def direct_snapshot(path):
    """Normal source state plus ignored source and full Git identity; no source copy."""
    value = snapshot(path)
    root = Path(value['root'])
    value['identity'] = directory_identity(root)
    value['git_metadata'] = metadata_state(root) if (root / '.git').exists() else None
    if value['git_metadata'] is None or not GIT:
        value['digest'] = digest({k: v for k, v in value.items() if k != 'digest'})
        return value
    ignored = [os.fsdecode(x) for x in git_read(
        root, 'ls-files', '--others', '--ignored', '--exclude-standard', '-z', '--', '.',
        *(':(top,exclude)' + name for name in ENVIRONMENT_DIRS)).split(b'\0') if x]
    total = sum(v['size'] for v in value['files'].values() if v)
    # Installed environments are native read-only grants, not maintained source.
    # Do not crawl/hash their contents per invocation.
    for name in ignored:
        p = safe_path(root, name)
        size = p.stat().st_size
        total += size
        if len(value['files']) >= 20000 or size > 32_000_000 or total > 200_000_000:
            raise HarnessError('Ignored source exceeds bounded inspection limit')
        value['files'][name] = {'sha256': sha(p.read_bytes()), 'mode': '100755' if p.stat().st_mode & stat.S_IXUSR else '100644', 'size': size}
    value['digest'] = digest({k: v for k, v in value.items() if k != 'digest'})
    return value


def observed_changes(before, after):
    records = []
    for name in sorted(set(before['files']) | set(after['files'])):
        old, new = before['files'].get(name), after['files'].get(name)
        if old != new:
            records.append({'path': name, 'kind': 'added' if old is None else 'deleted' if new is None else 'modified',
                            'before': old, 'after': new})
    deleted = [r for r in records if r['kind'] == 'deleted']
    added = [r for r in records if r['kind'] == 'added']
    for old in deleted:
        matches = [r for r in added if r['after'] == old['before']]
        if len(matches) == 1 and sum(r['before'] == old['before'] for r in deleted) == 1:
            old['renamed_to'] = matches[0]['path']
            matches[0]['renamed_from'] = old['path']
    return records


def direct_evidence(root, before, after, baseline):
    changes = observed_changes(before, after)
    cumulative = observed_changes(baseline, after)
    return {'changes': changes, 'cumulative': cumulative,
            'git_unchanged': all(before[k] == after[k] for k in ('identity', 'head', 'branch', 'index', 'git_metadata'))}


def direct_diff(root):
    # No external diff, textconv or temporary index. Limit inherited in git_read().
    if not GIT or not (root / '.git').exists() or not git_read(root, 'rev-parse', '--verify', '--quiet', 'HEAD', allowed=(0, 1)):
        return ''
    return git_read(root, 'diff', '--no-ext-diff', '--no-textconv', '--no-renames', 'HEAD', '--').decode(errors='replace')


def prepare_git(root, before, branch, *, keep_branch=False):
    if not GIT:
        raise HarnessError("Install Git locally before authorising project preparation")
    if not before['git_metadata']:
        git_read(root, 'init', '--template=', '--initial-branch=' + branch)
    elif not keep_branch and before['branch'] != branch:
        ref = 'refs/heads/' + branch
        if git_read(root, 'rev-parse', '--verify', '--quiet', ref, allowed=(0, 1)):
            raise HarnessError("The proposed feature branch already exists. Select it locally and reconcile, or use the current branch.")
        if before['head']:
            git_read(root, 'update-ref', ref, before['head'], '0' * len(before['head']))
        # HEAD and the new branch resolve to the same commit, so no checkout,
        # filters, index changes or working-tree resets are needed.
        git_read(root, 'symbolic-ref', 'HEAD', ref)


def candidate_changes(baseline, observed, adopted=()):
    return sorted({entry['path'] for entry in observed_changes(baseline, observed)} | set(adopted))


def materialize_delivery(root, destination, observed, paths):
    """Provide committed source plus the proposed changes for local assurance."""
    entries = {}
    if observed['head']:
        for item in git_read(root, 'ls-tree', '-r', '-z', observed['head']).split(b'\0'):
            if item:
                metadata, name = item.split(b'\t', 1)
                mode, kind, oid = metadata.decode().split()
                name = os.fsdecode(name)
                if mode not in {'100644', '100755'} or kind != 'blob':
                    raise HarnessError(f"Delivery verification requires ordinary files: {name}")
                entries[name] = (mode, oid)
    for name in paths:
        entry = observed['files'].get(name)
        if entry:
            entries[name] = (entry['mode'], None)
        else:
            entries.pop(name, None)
    destination.mkdir()
    total = 0
    dirty = set(observed['dirty'])
    for name, (mode, oid) in sorted(entries.items()):
        target = destination / relative_path(name)
        if oid is not None and name in dirty:
            data = git_read(root, 'cat-file', 'blob', oid, output_limit=32_000_000)
        else:
            expected = observed['files'].get(name)
            if expected is None:
                raise HarnessError(f"Missing proposed delivery source: {name}")
            data = safe_path(root, name).read_bytes()
            if sha(data) != expected['sha256']:
                raise HarnessError(f"Proposed delivery source changed: {name}")
        total += len(data)
        if total > 200_000_000:
            raise HarnessError('Proposed delivery exceeds bounded inspection limit')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        target.chmod(0o755 if mode == '100755' else 0o644)


def accepted_commit(root, before, paths, message, record, *, author=None):
    """Commit exact, approved bytes using an isolated index and a ref CAS.

    The real index receives only the accepted entries. An exclusive Git index
    lock keeps other Git processes from changing it during publication.
    """
    metadata = root / '.git'
    index = metadata / 'index'
    index_lock = metadata / 'index.lock'
    for name in ('MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'rebase-merge', 'rebase-apply', 'sequencer', 'BISECT_LOG'):
        if os.path.lexists(metadata / name):
            raise HarnessError("Git operation in progress. Complete it locally before delivery.")
    if before['branch'] in (None, 'HEAD'):
        raise HarnessError("Delivery requires a named Git branch")
    # Resolve identity before creating any objects. Hooks, signing and global
    # executable configuration are disabled by the controlled Git environment.
    for role in ('GIT_AUTHOR_IDENT', 'GIT_COMMITTER_IDENT'):
        git_read(root, 'var', role, author=author)
    object_format = git_read(root, 'rev-parse', '--show-object-format').strip()
    empty_oid = b'0' * (64 if object_format == b'sha256' else 40)
    with tempfile.TemporaryDirectory(prefix='factory-index-') as name, tempfile.TemporaryFile() as entries:
        delivery = Path(name) / 'delivery'
        staged = Path(name) / 'staged'
        for path in paths:
            file = safe_path(root, path, allow_missing=True)
            expected = before['files'].get(path)
            if expected:
                with tempfile.TemporaryFile() as blob:
                    data = file.read_bytes()
                    if sha(data) != expected['sha256'] or file.stat().st_size != expected['size']:
                        raise HarnessError(f"Accepted source changed: {path}")
                    blob.write(data)
                    blob.seek(0)
                    oid = git_read(root, 'hash-object', '-w', '--stdin', input_file=blob).strip()
                mode = expected['mode'].encode()
            else:
                if file.exists():
                    raise HarnessError(f"Accepted deletion changed: {path}")
                oid, mode = empty_oid, b'0'
            entries.write(mode + b' ' + oid + b'\t' + os.fsencode(path) + b'\0')
        try:
            descriptor = os.open(index_lock, os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_WRONLY, 0o600)
        except FileExistsError:
            raise HarnessError("Git index is locked by another operation") from None
        index_published = False
        try:
            with os.fdopen(descriptor, 'wb') as locked:
                for target in (delivery, staged):
                    if target == staged and index.exists():
                        shutil.copyfile(index, target)
                    else:
                        git_read(root, 'read-tree', before['head'] or '--empty', index=target)
                    entries.seek(0)
                    git_read(root, 'update-index', '-z', '--index-info', index=target, input_file=entries)
                tree = git_read(root, 'write-tree', index=delivery).strip().decode()
                if before['head'] and tree == git_read(root, 'rev-parse', 'HEAD^{tree}').strip().decode():
                    raise HarnessError("Proposed contents match the current commit")
                parents = ['-p', before['head']] if before['head'] else []
                commit = git_read(root, 'commit-tree', tree, *parents, '-m', message, author=author).strip().decode()
                locked.write(staged.read_bytes())
                locked.flush()
                os.fsync(locked.fileno())
                record(commit)
                if git_read(root, 'symbolic-ref', 'HEAD').strip().decode() != 'refs/heads/' + before['branch']:
                    raise HarnessError("Current branch changed before delivery")
                git_read(root, 'update-ref', '--no-deref', 'refs/heads/' + before['branch'], commit,
                         before['head'] or empty_oid.decode())
                os.replace(index_lock, index)
                index_published = True
        finally:
            if not index_published:
                index_lock.unlink(missing_ok=True)
    return commit
