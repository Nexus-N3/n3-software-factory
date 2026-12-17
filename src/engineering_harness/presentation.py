"""Readable metrics without changing stored evidence."""
def duration(seconds, active=False):
    if seconds is None:
        return 'Unavailable'
    if active:
        total = max(0, int(float(seconds) + 0.5))
        minutes, seconds = divmod(total, 60)
        return f'{minutes}m {seconds}s' if minutes else f'{seconds}s'
    return f'{float(seconds):.1f}s'


def token(value, active=False):
    return ('Pending' if active else 'Unavailable') if value is None else f'{value:,}'


def usage(value, active=False):
    value = value or {}
    return ' · '.join(f'{label}: {token(value.get(key), active)}' for key, label in
                     [('input_tokens', 'Input'), ('cached_input_tokens', 'Cached input'), ('output_tokens', 'Output')])
