"""Validation proposals are data, never an execution or approval mechanism."""
from .storage import HarnessError, digest


def commands(value):
    if (not isinstance(value, list) or len(value) > 30
            or any(not isinstance(c, str) or not c.strip() or c != c.strip()
                   or len(c) > 2000 or any(ord(x) < 32 for x in c) for c in value)
            or len(set(value)) != len(value)):
        raise HarnessError('Validation commands must be unique nonblank single-line strings (maximum 30)')
    return list(value)


def options(state):
    references = {n: state['artifacts'][n] for n in ('implementation-plan.md', 'plan-review.md')
                  if n in state['artifacts']}
    reviewed = state.get('reviewed_validation')
    if reviewed and reviewed['references'] != references:
        reviewed = None
    selection = state.get('validation_selection')
    if selection and selection['references'] != references:
        selection = None
    value = {'references': references, 'reviewed': reviewed,
             'proposed': state.get('proposed_test_commands'), 'selection': selection,
             'commands': (selection or reviewed or {}).get('commands', [])}
    value['digest'] = digest(value)
    return value
