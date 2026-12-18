"""Bounded Linux subprocess supervision; no sandbox or command broker.

A short-lived child becomes a subreaper before launching the CLI. This keeps
orphaned/detached descendants attributable without changing the web process.
Events are projected; bounded agent-message and stderr evidence stays private.
"""
from __future__ import annotations
import ctypes
import json
import os
import re
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import time


class ExecutionFailure(Exception):
    pass


def activity_text(value, limit):
    """Conservative public projection. Never render raw tool payloads or reasoning."""
    if not isinstance(value, str):
        return None
    sensitive = r'(?i)(authorization|bearer\s|password|passwd|secret|token|api[_-]?key|credential|auth\.json|\.env\b|\.ssh\b|\.aws\b|sk-[a-z0-9]|://[^\s/]+:[^\s/]+@|-----BEGIN .*PRIVATE KEY)'
    if re.search(sensitive, value):
        return '[Withheld: potentially sensitive command or output]'
    value = ''.join(c for c in value if c in '\n\t' or ord(c) >= 32 and ord(c) != 127)
    return value[:limit] + ('\n[Truncated]' if len(value) > limit else '')


def project_event(value, seconds, starts):
    projected = {'type': value['type'], 'seconds': seconds}
    item = value.get('item')
    error = value.get('error')
    if value['type'] in {'error', 'turn.failed'}:
        error = error if error is not None else value
    elif isinstance(item, dict):
        error = item.get('error', item if item.get('type') == 'error' else None)
    if error is not None:
        # Allowlist only diagnostic scalars, never arbitrary provider payloads.
        error = {'message': error} if isinstance(error, str) else error
        details = {}
        if isinstance(error, dict):
            for field, limit in [('message', 4096), ('code', 160), ('category', 160), ('type', 160)]:
                if field == 'type' and error is value:
                    continue  # Event type is already projected, not an error category.
                raw = error.get(field)
                if field == 'code' and type(raw) is int:
                    raw = str(raw)
                text = activity_text(raw, limit)
                if text is not None:
                    details[field] = text
            for field in ('terminal', 'recoverable', 'retryable', 'will_retry'):
                raw = error.get(field, value.get(field))
                if type(raw) is bool:
                    details[field] = raw
        if value['type'] == 'turn.failed':
            details['terminal'] = True
        projected['error'] = details
    if not isinstance(item, dict):
        return projected
    kind = item.get('type')
    if kind in {'command_execution', 'file_change', 'agent_message', 'reasoning', 'mcp_tool_call', 'error'}:
        projected['item_type'] = kind
    if error is not None:
        identity = activity_text(item.get('id'), 120)
        if identity is not None:
            projected['item_id'] = identity
    if kind == 'command_execution':
        identity = item.get('id')
        if isinstance(identity, str) and len(identity) <= 120:
            projected['item_id'] = identity
            if value['type'] == 'item.started' and len(starts) < 200:
                starts[identity] = seconds
            elif value['type'] == 'item.completed' and identity in starts:
                projected['duration_seconds'] = round(max(0, seconds - starts.pop(identity)), 3)
        for field, limit in [('command', 4096), ('aggregated_output', 8192)]:
            text = activity_text(item.get(field), limit)
            if text is not None:
                projected[field] = text
        if type(item.get('exit_code')) is int:
            projected['exit_code'] = item['exit_code']
        if item.get('status') in {'in_progress', 'completed', 'failed', 'declined'}:
            projected['status'] = item['status']
    return projected


def process_identity(pid):
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        return {"pid": pid, "start": fields[19], "state": fields[0], "parent": int(fields[1])}
    except (OSError, ValueError, IndexError):
        return None


def same_process(identity):
    if not isinstance(identity, dict) or type(identity.get("pid")) is not int or not isinstance(identity.get("start"), str):
        return False
    current = process_identity(identity["pid"])
    return current and current["start"] == identity["start"] and current["state"] != "Z"


def terminate_supervisor(identity):
    """Never signal an unverified, potentially recycled PID."""
    if identity and same_process(identity):
        fd = os.pidfd_open(identity["pid"])
        try:
            if same_process(identity):
                signal.pidfd_send_signal(fd, signal.SIGTERM)
        finally:
            os.close(fd)
        return True
    return False


def _write(path, value):
    temp = path.with_suffix('.pending')
    with temp.open('w') as handle:
        os.fchmod(handle.fileno(), 0o600)
        json.dump(value, handle)
    temp.replace(path)


def _children():
    """All remaining descendants become our children as their parents are killed."""
    table = {}
    for path in Path('/proc').iterdir():
        if path.name.isdigit():
            info = process_identity(int(path.name))
            if info:
                table[info['pid']] = info
    owned = {os.getpid()}
    while True:
        extra = {pid for pid, info in table.items() if info['parent'] in owned} - owned
        if not extra:
            return [table[p] for p in owned if p != os.getpid()]
        owned |= extra


def _cleanup(proc):
    deadline = time.monotonic() + 5
    while True:
        for info in _children():
            try:
                fd = os.pidfd_open(info['pid'])
                try:
                    if same_process(info):
                        signal.pidfd_send_signal(fd, signal.SIGKILL)
                finally:
                    os.close(fd)
            except ProcessLookupError:
                pass
        while True:
            try:
                pid, _ = os.waitpid(-1, os.WNOHANG)
                if pid == 0:
                    break
            except ChildProcessError:
                proc.returncode = proc.returncode if proc.returncode is not None else -signal.SIGKILL
                return True
        if time.monotonic() > deadline:
            return False
        time.sleep(.01)


def _worker(job_path):
    job = json.loads(job_path.read_text())
    destination = job_path.parent
    started = time.monotonic()
    cancelled = False
    def stop(signum, frame):
        nonlocal cancelled
        cancelled = True
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    parent = os.getppid()
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(36, 1, 0, 0, 0) != 0 or libc.prctl(1, signal.SIGTERM, 0, 0, 0) != 0:
        raise ExecutionFailure('Linux subreaper/parent-death supervision unavailable')
    if os.getppid() != parent or parent == 1:
        cancelled = True
    record = {"outcome": "starting", "exit_code": None, "usage": None, "events": [], "reported_model": None,
              "reported_reasoning": None, "stdout_bytes": 0, "stderr_bytes": 0, "cleanup_complete": False}
    proc = None
    selector = selectors.DefaultSelector()
    pending = b''
    failed_event = False
    reported_error = False
    completed_turn = False
    authentication_error = False
    configuration_error = False
    stderr_hints = b''
    last_message = None
    stderr_tail = b''
    command_starts = {}
    def publish():
        record['seconds'] = round(time.monotonic() - started, 3)
        _write(destination / 'progress.json', record)
    def event(line):
        nonlocal failed_event, reported_error, completed_turn, authentication_error, configuration_error, last_message
        def unique(items):
            value = {}
            for key, item in items:
                if key in value:
                    raise ValueError('Duplicate event key')
                value[key] = item
            return value
        value = json.loads(line, object_pairs_hook=unique)
        if not isinstance(value, dict) or not isinstance(value.get('type'), str):
            raise ValueError('Invalid event')
        kind = value['type']
        projected = project_event(value, round(time.monotonic() - started, 3), command_starts)
        allowed = {'thread.started', 'turn.started', 'turn.completed', 'turn.failed', 'error', 'item.started', 'item.completed', 'item.updated'}
        if kind in {'turn.failed', 'error'}:
            reported_error = True
            failed_event |= kind == 'turn.failed' or projected.get('error', {}).get('terminal') is True
            error = value.get('error', value)
            if isinstance(error, dict):
                hint = str(error.get('code', '')) + ' ' + str(error.get('message', ''))
                hint = hint.lower()
                authentication_error |= any(s in hint for s in ('authentication', 'not logged in', 'unauthorized', '401'))
                configuration_error |= any(s in hint for s in ('config', 'unknown model', 'model is not'))
        if kind == 'turn.completed':
            completed_turn = True
        if kind == 'turn.completed' and isinstance(value.get('usage'), dict):
            record['usage'] = {k: v for k, v in value['usage'].items()
                               if k in {'input_tokens', 'cached_input_tokens', 'output_tokens'} and type(v) is int and v >= 0} or None
        # Keep the last completed agent message separately from public projections.
        item = value.get('item')
        if kind == 'item.completed' and isinstance(item, dict) and item.get('type') == 'agent_message' and isinstance(item.get('text'), str):
            data = item['text'].encode('utf-8')
            last_message = {'text': data[:job['limit']].decode('utf-8', errors='replace'),
                            'byte_length': len(data), 'truncated': len(data) > job['limit']}
        # Bounded command details only; message/reasoning text remains private.
        if kind in allowed:
            record['events'].append(projected)
            record['events'] = record['events'][-200:]
        for key, target in [('model', 'reported_model'), ('reasoning_effort', 'reported_reasoning')]:
            if key in value:
                if not isinstance(value[key], str) or len(value[key]) > 120:
                    raise ValueError('Invalid execution metadata')
                record[target] = value[key]
    try:
        publish()
        if cancelled:
            record['outcome'] = 'cancelled'
            return
        proc = subprocess.Popen(job['argv'], cwd=job['cwd'], env=job['env'], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, close_fds=True, start_new_session=True)
        # Nonblocking stdin participates in the same deadline/output loop.
        prompt = memoryview(job['prompt'].encode())
        os.set_blocking(proc.stdin.fileno(), False)
        selector.register(proc.stdin, selectors.EVENT_WRITE, 'stdin')
        for pipe, name in [(proc.stdout, 'stdout'), (proc.stderr, 'stderr')]:
            os.set_blocking(pipe.fileno(), False)
            selector.register(pipe, selectors.EVENT_READ, name)
        record['outcome'] = 'running'
        while selector.get_map():
            if cancelled or os.getppid() != parent:
                record['outcome'] = 'cancelled'
                break
            if time.monotonic() - started > job['timeout']:
                record['outcome'] = 'timeout'
                break
            if Path(job['final']).exists() and Path(job['final']).stat().st_size > job['limit']:
                record['outcome'] = 'output-limit'
                break
            for key, _ in selector.select(.05):
                if key.data == 'stdin':
                    try:
                        count = os.write(key.fd, prompt[:65536])
                        prompt = prompt[count:]
                    except BrokenPipeError:
                        prompt = memoryview(b'')
                    if not prompt:
                        selector.unregister(key.fileobj)
                        key.fileobj.close()
                    continue
                chunk = os.read(key.fd, 65536)
                if not chunk:
                    selector.unregister(key.fileobj)
                    key.fileobj.close()
                    continue
                record[key.data + '_bytes'] += len(chunk)
                if record['stdout_bytes'] + record['stderr_bytes'] > job['limit']:
                    raise OverflowError
                if key.data == 'stdout':
                    pending += chunk
                    while b'\n' in pending:
                        line, pending = pending.split(b'\n', 1)
                        if line.strip():
                            event(line)
                else:
                    stderr_hints = (stderr_hints + chunk)[-8192:].lower()
                    stderr_tail = (stderr_tail + chunk)[-65536:]
                publish()
            if proc.poll() is not None and not selector.get_map():
                break
        if record['outcome'] == 'running':
            if pending.strip():
                event(pending)
            record['exit_code'] = proc.wait(timeout=max(.01, job['timeout'] - (time.monotonic() - started)))
            if record['exit_code'] != 0 or failed_event:
                record['outcome'] = ('authentication' if authentication_error or any(s in stderr_hints for s in [b'not logged in', b'authentication', b'unauthorized', b'401'])
                                     else 'configuration' if configuration_error or any(s in stderr_hints for s in [b'config', b'unknown model', b'model is not'])
                                     else 'provider-failure' if failed_event or reported_error else 'unexpected-exit')
            else:
                record['outcome'] = 'transport-completed' if completed_turn else 'incomplete-events'
    except OverflowError:
        record['outcome'] = 'output-limit'
    except (ValueError, UnicodeError, RecursionError):
        record['outcome'] = 'invalid-events'
    except subprocess.TimeoutExpired:
        record['outcome'] = 'timeout'
    except OSError:
        record['outcome'] = 'transport-failure'
    finally:
        selector.close()
        if proc:
            record['cleanup_complete'] = _cleanup(proc)
            for pipe in (proc.stdin, proc.stdout, proc.stderr):
                if pipe and not pipe.closed:
                    pipe.close()
        else:
            record['cleanup_complete'] = True
        if not record['cleanup_complete']:
            record['outcome'] = 'cleanup-unknown'
        # Private transport evidence survives response-validation/controller failure.
        import base64
        _write(destination / 'native-diagnostics.json', {
            'final_agent_message': last_message,
            'stderr': {'base64': base64.b64encode(stderr_tail).decode('ascii'),
                       'byte_length': record['stderr_bytes'], 'retained_bytes': len(stderr_tail),
                       'truncated': record['stderr_bytes'] > len(stderr_tail), 'portion': 'tail'}})
        publish()
        _write(destination / 'transport.json', record)


def supervise(argv, cwd, env, prompt, transport, final, timeout=120, limit=4_000_000, cancel=None, progress=None):
    """Trusted adapter entry; transport is private and outside all tool write grants."""
    if not (type(timeout) in (int, float) and 0 < timeout <= 3600 and type(limit) is int and 1024 <= limit <= 16_000_000):
        raise ExecutionFailure('Invalid execution limits')
    transport = Path(transport)
    job = transport / 'job.json'
    _write(job, {'argv': argv, 'cwd': str(cwd), 'env': env, 'prompt': prompt, 'timeout': timeout, 'limit': limit, 'final': str(final)})
    worker = None
    try:
        worker = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), str(job)], close_fds=True,
                                  start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                  env={'PATH': os.defpath, 'LC_ALL': 'C'})
        identity = process_identity(worker.pid)
        _write(transport / 'process.json', identity)
        stopping = False
        deadline = time.monotonic() + timeout + 8
        while worker.poll() is None:
            if time.monotonic() > deadline:
                terminate_supervisor(identity)
                worker.wait(timeout=8)
                raise ExecutionFailure('Supervisor deadline exceeded; owner reconciliation required')
            if cancel is not None and cancel.is_set() and not stopping and (transport / 'progress.json').exists():
                terminate_supervisor(identity)
                stopping = True
            if progress and (transport / 'progress.json').exists():
                progress(json.loads((transport / 'progress.json').read_text()))
            time.sleep(.03)
        path = transport / 'transport.json'
        if not path.exists():
            raise ExecutionFailure('Supervisor interrupted; descendant/source state unknown')
        record = json.loads(path.read_text())
        if progress:
            progress(record)
        return record
    except BaseException:
        if worker and worker.poll() is None:
            terminate_supervisor(process_identity(worker.pid))
            worker.wait(timeout=8)
        raise
    finally:
        job.unlink(missing_ok=True)


if __name__ == '__main__':
    _worker(Path(sys.argv[1]))
