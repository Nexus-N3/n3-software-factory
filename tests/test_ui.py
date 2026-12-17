"""Local in-process UI boundary and end-to-end smoke tests; no network or live agent."""
import re
import json
from pathlib import Path
import pytest

pytest.importorskip('fastapi')
pytest.importorskip('httpx')
pytest.importorskip('markdown_it')
pytest.importorskip('jinja2')
from fastapi.testclient import TestClient
from engineering_harness.web import create_app
from engineering_harness.backends import ScriptedBackend
from engineering_harness.storage import digest
from conftest import ROOT

ORIGIN = 'http://127.0.0.1:8765'


@pytest.fixture
def ui(setup):
    h, repo, key = setup
    app = create_app(h.home, ROOT)
    with TestClient(app, base_url=ORIGIN) as client:
        response = client.get('/')
        assert response.status_code == 200
        assert "connect-src 'self'" in response.headers['content-security-policy']
        csrf = client.cookies['n3_session']
        def post(path, **data):
            return client.post(path, data={'csrf':csrf, **data}, headers={'Origin':ORIGIN}, follow_redirects=False)
        yield h, repo, key, app, client, post


def url(key):
    return '/projects/' + '/'.join(key)


def preview(post, key, **data):
    response = post(url(key) + '/preview', **data)
    assert response.status_code == 200, response.text
    return re.search(r'name="ticket" value="([^"]+)"', response.text).group(1)


def run(post, app, key, **data):
    token = preview(post, key, **data)
    assert post(url(key) + '/approve', ticket=token, approval='APPROVE').status_code == 303
    app.state.worker['future'].result(timeout=10)
    assert app.state.worker['error'] is None
    return token


def test_ui_engineering_and_shared_feedback(ui):
    h, repo, key, app, c, post = ui
    assert 'greeting' in c.get('/').text
    assert 'greeting' in c.get('/projects/demo').text
    assert 'Preview next action' in c.get(url(key)).text
    token = run(post, app, key)
    assert post(url(key)+'/approve', ticket=token, approval='APPROVE').status_code == 409
    root,s = h.state(*key)
    rec = s['artifacts']['implementation-plan.md']
    assert post(url(key)+'/action', action='feedback', report=digest(rec['path']), sha=rec['sha256'], anchor='Scope', text='Keep the change minimal').status_code == 303
    _,s = h.state(*key)
    assert s['feedback'][-1]['document']==rec['path']
    assert 'Keep the change minimal' in c.get(url(key)).text
    assert 'SIMULATED OUTPUT' in c.get(url(key)+'?report='+digest(rec['path'])).text
    assert h.state(*key)[1]['stage'] == 'planning'
    for _ in range(4):
        run(post, app, key)
    assert 'DEMO-01' in c.get(url(key)).text
    assert post(url(key)+'/action', action='decide', finding='DEMO-01', decision='approve').status_code==303
    assert post(url(key)+'/action', action='decide', finding='DEMO-02', decision='defer').status_code==303
    run(post, app, key); run(post, app, key)
    assert post(url(key)+'/action', action='close', reason='Synthetic walkthrough complete', confirmation='yes').status_code==303
    assert h.state(*key)[1]['status']=='closed'
    closed_page = c.get(url(key)).text
    assert '<h2>Owner closure report</h2>' in closed_page
    assert 'No further closure action is required.' in closed_page
    assert 'aria-current="step"' not in closed_page
    assert 'Hello, factory!' in (repo/'demo.py').read_text()


def test_ui_documentation_and_operations(ui):
    h, repo, key, app, c, post = ui
    assert post('/projects/register',project='operations').status_code==303
    assert post('/projects/operations/create', kind='operational-guidance', activity='wireguard-demo', requirements='# Fictional guide').status_code==303
    ops=('operations','operational-guidance','wireguard-demo')
    run(post,app,ops)
    assert post(url(ops)+'/action', action='help', text='Synthetic blocked step').status_code==303
    run(post,app,ops)
    assert 'Synthetic blocked step' in c.get(url(ops)).text
    assert post(url(ops)+'/action', action='close', reason='Human reported only', confirmation='yes').status_code==303
    closed_page = c.get(url(ops)).text
    assert '<h2>Owner closure report</h2>' in closed_page
    assert 'Last execution stage: assistance' in closed_page
    assert 'aria-current="step"' not in closed_page
    assert post('/projects/demo/create',kind='documentation',activity='guide',requirements='# Tutorial').status_code==303
    docs=('demo','documentation','guide')
    run(post,app,docs); run(post,app,docs)
    assert post(url(docs)+'/action',action='close',reason='Simulated acceptance',confirmation='yes').status_code==303
    run(post,app,docs,action='transfer',mapping=json.dumps({'guide.md':'docs/guide.md'}))
    assert (repo/'docs/guide.md').exists()
    dashboard=c.get('/').text
    assert 'wireguard-demo' in dashboard and 'documentation-transferred' not in dashboard  # humanised event labels
    assert 'documentation transferred' in dashboard
    assert 'operations' in c.get('/?project=operations').text


def test_stale_preview_and_http_boundary(ui):
    h, repo, key, app, c, post = ui
    token = preview(post,key)
    with h.guard():
        h.feedback(*key,'New input after preview')
    assert post(url(key)+'/approve',ticket=token,approval='APPROVE').status_code==303
    app.state.worker['future'].result(timeout=10)
    assert 'stale' in app.state.worker['error'].lower()
    assert not h.state(*key)[1]['runs']
    assert c.post(url(key)+'/action',data={'csrf':c.cookies['n3_session'],'action':'pause'},headers={'Origin':'https://example.invalid'}).status_code==403
    assert c.post(url(key)+'/action',data={'csrf':'wrong','action':'pause'},headers={'Origin':ORIGIN}).status_code==403
    assert c.get('/',headers={'Host':'example.invalid'}).status_code==403
    assert c.get(url(key)+'/action').status_code==405
    assert c.get(url(key)+'?report=../../secret').status_code==409
    assert c.get('/settings').headers['Content-Security-Policy'].startswith("default-src 'none'")


def test_safe_render_and_interrupted_state(ui):
    h, repo, key, app, c, post = ui
    assert post('/projects/demo/create',kind='documentation',activity='unsafe',requirements='# Test\n<script>alert(1)</script>\n![remote](https://example.invalid/a.png)\n[x](javascript:alert(1))').status_code==303
    k=('demo','documentation','unsafe')
    html=c.get(url(k)).text
    assert '<script>alert(1)</script>' not in html
    document = html.split('<article class="markdown">', 1)[1].split('</article>', 1)[0]
    assert '<img ' not in document and 'href="javascript:' not in document
    header = html.split('<header>', 1)[1].split('</header>', 1)[0]
    assert '<img class="brand-logo" src="/assets/Nexus_icon_light_and_blue.png"' in header
    assert header.count('<img ') == 1
    with h.guard():
        root,s=h.state(*key);s['status']='running';h.save(root,s)
    assert 'Check interrupted run' in c.get(url(key)).text
    # GET must not alter persisted state.
    assert json.loads((root/'state.json').read_text())['status']=='running'
    assert post(url(key)+'/action',action='recover').status_code==303
    assert h.state(*key)[1]['status']=='blocked'
    assert post(url(key)+'/action',action='resume',reason='Inspected synthetic interruption').status_code==303
    assert h.state(*key)[1]['status']=='awaiting'


def test_ui_review_revision_and_shared_lock(ui):
    h, repo, key, app, c, post = ui
    run(post, app, key)
    root,s=h.state(*key)
    old=s['artifacts']['implementation-plan.md']
    assert post(url(key)+'/action',action='feedback',report=digest(old['path']),sha=old['sha256'],anchor='Scope',text='Simplify this plan').status_code==303
    assert post(url(key)+'/action',action='replan',reason='Owner requests a revision').status_code==303
    run(post,app,key)
    _,s=h.state(*key)
    new=s['artifacts']['implementation-plan.md']
    assert old['path']!=new['path'] and (root/old['path']).exists()
    assert 'Simplify this plan' in (root/new['path']).read_text()
    page=c.get(url(key)+'?report='+digest(new['path'])+'&compare='+digest(old['path']))
    assert page.status_code==200 and 'Compare document revisions' in page.text
    fid=s['feedback'][0]['id']
    assert post(url(key)+'/action',action='feedback-disposition',feedback=fid,disposition='deferred',reason='Owner disposition in fixture').status_code==303
    assert h.state(*key)[1]['feedback'][0]['disposition']=='deferred'
    with h.guard():
        assert post(url(key)+'/preview').status_code==409
        assert c.get(url(key)).status_code==200
    assert not h.state(*key)[1]['status']=='running'


def test_grouped_documents_latest_report_and_contextual_feedback(ui):
    h, repo, key, app, c, post = ui
    run(post, app, key)
    root, s = h.state(*key)
    original = s['artifacts']['implementation-plan.md']
    assert post(url(key) + '/action', action='feedback', report=digest(original['path']), sha=original['sha256'], text='Plan-specific feedback').status_code == 303
    assert post(url(key) + '/action', action='replan', reason='Owner revision reason').status_code == 303
    run(post, app, key)
    _, s = h.state(*key)
    latest = s['artifacts']['implementation-plan.md']
    page = c.get(url(key)).text
    navigation = page.split('aria-label="Document navigation"')[1].split('</aside>')[0]
    assert navigation.count('Implementation plan') == 1
    assert '<h2>Implementation plan</h2>' in page
    assert 'Plan-specific feedback' in page
    assert 'Owner revision reason' in page
    assert c.get(url(key) + '?report=' + digest(original['path'])).status_code == 200
    assert c.get(url(key) + '?report=' + digest(latest['path']) + '&compare=' + digest(s['artifacts']['assessment.md']['path'])).status_code == 409
    run(post, app, key)
    page = c.get(url(key)).text
    assert '<h2>Plan review</h2>' in page
    feedback = page.split('id="feedback-panel"')[1].split('</section>')[0]
    assert 'Plan-specific feedback' not in feedback
    assert 'id="activity-history"' in page
    assert '<details class="panel" id="activity-history"><summary>' in page

def test_dashboard_history_pagination_and_activity_names(ui):
    h, _, key, app, c, post = ui
    for i in range(18):
        h.feedback(*key, f'History entry {i}')
    response = c.get('/')
    recent = response.text.split('<h2>Recent factory activity</h2>')[1].split('</section>')[0]
    assert recent.count('class="event"') == 5
    history = c.get('/history?project=demo&activity=greeting&event=feedback')
    assert history.text.count('class="event"') == 15
    assert 'Page 1 of 2' in history.text
    second = c.get('/history?project=demo&activity=greeting&event=feedback&page_no=2')
    assert second.text.count('class="event"') == 3
    assert 'Page 2 of 2' in second.text
    assert 'No recorded events yet.' in c.get('/history?start=2999-01-01').text
    assert 'No recorded events yet.' in c.get('/history?event=absent').text
    assert post('/projects/demo/create', kind='documentation', activity='named-guide', display_name='Explain the greeting', requirements='# Fictional brief').status_code == 303
    named = ('demo', 'documentation', 'named-guide')
    assert '<h1>Explain the greeting</h1>' in c.get(url(named)).text
    assert 'Explain the greeting' in c.get('/projects/demo').text
    root, s = h.state(*named)
    s.pop('display_name')
    h.save(root, s)
    assert '<h1>named-guide</h1>' in c.get(url(named)).text
    for i in range(16):
        h.create('demo', 'documentation', f'guide-{i}', ROOT / 'examples/documentation.md')
    project = c.get('/projects/demo').text
    assert project.count('<tr>') == 16
    assert 'Page 1 of 2' in project
    assert c.get('/projects/demo?page_no=2').text.count('<tr>') == 4
    assert '<dialog id="register"' in response.text
    assert 'data-dialog="create-activity"' in project

def test_browser_form_security_and_decision_replay(ui):
    h, _, key, app, c, post = ui
    response = c.get('/')
    assert response.headers['referrer-policy'] == 'same-origin'
    assert post('/projects/register', project='browser-form').status_code == 303
    assert c.post('/projects/register', data={'project': 'no-origin', 'csrf': c.cookies['n3_session']}).status_code == 403
    assert c.post('/projects/register', data={'project': 'bad-csrf', 'csrf': 'invalid'}, headers={'Origin': ORIGIN}).status_code == 403
    session = c.cookies['n3_session']
    c.cookies.clear()
    assert c.post('/projects/register', data={'project': 'no-session', 'csrf': session}, headers={'Origin': ORIGIN}).status_code == 403
    c.cookies.set('n3_session', session)
    for _ in range(4):
        run(post, app, key)
    assert post(url(key) + '/action', action='decide', finding='DEMO-01', decision='approve').status_code == 303
    before = len(h.state(*key)[1]['decisions'])
    assert post(url(key) + '/action', action='decide', finding='DEMO-01', decision='approve').status_code == 409
    assert len(h.state(*key)[1]['decisions']) == before
    page = c.get(url(key)).text
    finding = page.split('<strong>DEMO-01')[1].split('<div class="finding')[0]
    assert 'Decision: Approve correction' in finding
    assert '<summary>Change decision</summary>' in finding
    assert 'Original evidence and impact' in finding
    assert post(url(key) + '/action', action='close', reason='Premature', confirmation='yes').status_code == 409
    assert post(url(key) + '/action', action='pause', reason='Review first').status_code == 303
    page = c.get(url(key)).text
    assert 'data-dialog="control-resume"' in page and 'data-dialog="control-close"' not in page
    assert post(url(key) + '/action', action='decide', finding='DEMO-01', decision='defer', reason='Paused').status_code == 409


def test_closure_navigation_selects_current_report(ui, monkeypatch):
    h, _, _, app, c, post = ui
    key = ('demo', 'documentation', 'closure-navigation')
    assert post('/projects/demo/create', kind='documentation', activity=key[2], requirements='# Guide').status_code == 303
    paths = []
    for i, closure_id in enumerate(['f' * 32, '0' * 32]):
        if i:
            assert post(url(key) + '/action', action='replan', reason='Refresh guide').status_code == 303
        run(post, app, key)
        run(post, app, key)
        with monkeypatch.context() as patch:
            patch.setattr('engineering_harness.workflow.uid', lambda: closure_id)
            assert post(url(key) + '/action', action='close', reason=f'Owner acceptance {i + 1}', confirmation='yes').status_code == 303
        paths.append(h.state(*key)[1]['artifacts']['closure-report.md']['path'])
    page = c.get(url(key)).text
    navigation = page.split('aria-label="Document navigation"')[1].split('</aside>')[0]
    assert '?report=' + digest(paths[-1]) in navigation
    assert 'Latest · revision 2' in navigation
    viewer = page.split('<article class="markdown">')[1].split('</article>')[0]
    assert 'Owner acceptance 2' in viewer
    previous = c.get(url(key) + '?report=' + digest(paths[0])).text
    viewer = previous.split('<article class="markdown">')[1].split('</article>')[0]
    assert 'Owner acceptance 1' in viewer


def test_b3_settings_progress_and_cancel_http_security(ui):
    h, _, key, app, c, post = ui
    c.get('/')
    assert 'Factory and specialist defaults' in c.get('/settings').text
    assert c.post('/settings', data={'csrf':'invalid'}, headers={'Origin':ORIGIN}).status_code == 403
    form = {'revision':'1', 'factory_model':'gpt-6.1-sol', 'factory_reasoning':'high'}
    assert post('/settings', **form).status_code == 303
    assert post('/settings', **form).status_code == 409
    assert c.get(url(key)+'/progress').status_code == 200
    assert c.post(url(key)+'/cancel', data={'csrf':c.cookies['n3_session'],'run':'stale'}).status_code == 403
    assert post(url(key)+'/cancel', run='stale').status_code == 409
    assert post(url(key)+'/preview', provider='simulated', reasoning='ultra').status_code == 409
    assert post(url(key)+'/preview', provider='codex').status_code == 409
