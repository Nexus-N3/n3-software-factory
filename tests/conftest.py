from pathlib import Path
import sys
import pytest
from engineering_harness.workflow import Harness
from engineering_harness.backends import ScriptedBackend

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'examples'))
from create_fixture import create

@pytest.fixture
def setup(tmp_path):
    repo = create(tmp_path / 'target')
    h = Harness(tmp_path / 'workspace', ROOT)
    h.register('demo', repo, fixture=True)
    key = ('demo', 'engineering', 'greeting')
    h.create(*key, ROOT / 'examples/requirements.md')
    return h, repo, key

@pytest.fixture
def backend():
    return ScriptedBackend()


def approve(req):
    return True  # test-only stand-in for interactive owner, never a CLI bypass


def advance(h, key, backend, count):
    for _ in range(count):
        assert h.next(*key, backend, approve)


def call_ui(app, route_name, fields=None, **params):
    """Exercise maintained endpoint/worker/template contracts without HTTP middleware.

    This is not a substitute for the normal-terminal HTTP security suite.
    """
    from starlette.requests import Request
    route = next(r for r in app.routes if r.name == route_name)
    request = Request({'type': 'http', 'method': 'POST' if fields is not None else 'GET',
                       'path': route.path, 'headers': [], 'scheme': 'http',
                       'server': ('127.0.0.1', 8765), 'app': app, 'router': app.router,
                       'query_string': b''})
    request.state.fields = fields or {}
    return route.endpoint(request, **params)


def synthetic_policy_rpc(binary, overrides, env, cwd, requests):
    """Trusted no-process policy fixture; production checker remains in use."""
    import tomllib
    import copy
    from engineering_harness.storage import digest
    config = tomllib.loads('\n'.join(overrides[1::2]))
    account = {'account': {'type': 'chatgpt', 'planType': 'team'}, 'userId': 'synthetic-user',
               'workspaceRouting': {'chatgptAccountId': 'synthetic-workspace', 'backendOrigin': 'synthetic-origin'}}
    responses = {'account/read': account,
                 'config/read': {'config': config, 'layers': [
                     {'name': {'type': 'sessionFlags'}, 'version': digest(config), 'config': config}]},
                 'configRequirements/read': {'requirements': None}}
    return [copy.deepcopy(responses[method]) for method, _ in requests]
