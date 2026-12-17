"""Account-level usage via the installed native diagnostic protocol; no model turns."""
from datetime import datetime, timezone
from pathlib import Path
import tempfile

from .storage import HarnessError, now, read_json, write_json, safe_path


def project_usage(value):
    if not isinstance(value, dict):
        raise HarnessError('Invalid native usage response')
    buckets = value.get('rateLimitsByLimitId')
    if buckets is None:
        buckets = {'codex': value.get('rateLimits')}
    if not isinstance(buckets, dict) or len(buckets) > 40:
        raise HarnessError('Invalid native usage buckets')
    windows = []
    blocked = value.get('ordinaryUsageAllowed') is False
    for key, bucket in buckets.items():
        if not isinstance(bucket, dict):
            continue
        blocked |= bucket.get('spendControlReached') is True or bool(bucket.get('rateLimitReachedType'))
        for field in ('primary', 'secondary'):
            window = bucket.get(field)
            if window is None:
                continue
            if not isinstance(window, dict):
                raise HarnessError('Invalid native usage window')
            used, minutes, reset = (window.get(k) for k in ('usedPercent', 'windowDurationMins', 'resetsAt'))
            if (type(used) is not int or not 0 <= used <= 100
                    or minutes is not None and (type(minutes) is not int or minutes <= 0)
                    or reset is not None and (type(reset) is not int or not 0 <= reset <= 253402300799)):
                raise HarnessError('Invalid native usage values')
            windows.append({'bucket': str(key)[:120], 'window': field, 'minutes': minutes,
                            'remaining_percent': 100 - used,
                            'resets_at': datetime.fromtimestamp(reset, timezone.utc).isoformat() if reset is not None else None,
                            'low': used >= 80})
    return {'windows': windows, 'provider_blocked': blocked,
            'status': 'available' if windows else 'unavailable',
            'message': 'Provider-reported result of the last successful status check. Checked only when requested.' if windows else
                       'Native provider supplied no usage windows. Remaining capacity is unavailable.'}


def status(home):
    unavailable = {'status': 'unavailable', 'windows': [], 'last_success': None,
                   'message': 'Saved account status is unavailable. Use Settings to check native account capacity.'}
    try:
        value = read_json(safe_path(Path(home), 'codex-capacity.json'))
        if (not isinstance(value, dict) or value.get('status') not in {'available', 'unavailable'}
                or not isinstance(value.get('windows'), list) or len(value['windows']) > 80
                or not isinstance(value.get('message'), str) or len(value['message']) > 1000
                or type(value.get('provider_blocked', False)) is not bool):
            return unavailable
        def timestamp(text):
            return text is None or (isinstance(text, str) and datetime.fromisoformat(text).tzinfo is not None)
        if (not timestamp(value.get('last_success')) or not timestamp(value.get('attempted_at'))
                or value['status'] == 'available' and (not value.get('last_success') or not value['windows'])
                or value['status'] == 'unavailable' and value['windows']):
            return unavailable
        for window in value['windows']:
            if (not isinstance(window, dict) or not isinstance(window.get('bucket'), str)
                    or len(window['bucket']) > 120 or window.get('window') not in {'primary', 'secondary'}
                    or type(window.get('remaining_percent')) is not int or not 0 <= window['remaining_percent'] <= 100
                    or type(window.get('low')) is not bool or window['low'] != (window['remaining_percent'] <= 20)
                    or window.get('minutes') is not None and (type(window['minutes']) is not int or window['minutes'] <= 0)
                    or not timestamp(window.get('resets_at'))):
                return unavailable
        return value
    except (HarnessError, OSError, ValueError, TypeError):
        return unavailable


def refresh(home):
    from . import compatibility, configuration
    previous = status(home)
    try:
        identity = configuration.executable_identity()
        # Reuse the fixed context-only configuration; never start a thread,
        # model turn, credential flow, tool inventory or target repository access.
        with tempfile.TemporaryDirectory(prefix='n3-usage-') as scratch:
            config = configuration.native_configuration(
                {'stage': 'guide', 'role': 'operational-assistant', 'authority': 'context-only',
                 'repo': None, 'reasoning': 'low'}, identity, scratch, Path.home() / '.codex')
            args = [arg for key, value in config['overrides'].items()
                    for arg in ('-c', key + '=' + configuration.toml(value))]
            before, usage, after = compatibility.native_rpc(identity['path'], args, config['provider_environment'], scratch,
                [('account/read', {'refreshToken': False}), ('account/rateLimits/read', {}),
                 ('account/read', {'refreshToken': False})])
            def account(value):
                if not isinstance(value, dict):
                    raise HarnessError('Invalid native account response')
                routing = value.get('workspaceRouting') or {}
                account = value.get('account') or {}
                if (not isinstance(account, dict) or not isinstance(routing, dict)
                        or account.get('type') != 'chatgpt' or not isinstance(routing.get('chatgptAccountId'), str)
                        or not routing['chatgptAccountId']):
                    raise HarnessError('Native ChatGPT account identity unavailable')
                return routing['chatgptAccountId']
            if not isinstance(usage, dict) or account(before) != account(after) or usage.get('accountId') not in {None, account(before)}:
                raise HarnessError('Native usage account changed')
            result = project_usage(usage)
            result.update(last_success=now(), version=identity['version'])
    except (HarnessError, OSError, ValueError, KeyError, TypeError):
        # Do not expose raw provider/config/auth errors or stale percentages.
        result = {'status': 'unavailable', 'windows': [], 'last_success': previous.get('last_success'),
                  'message': 'The current account status check was unsuccessful. Capacity is unavailable; check again manually. The last successful check time below is historical.'}
    result['attempted_at'] = now()
    write_json(Path(home) / 'codex-capacity.json', result)
    return result
