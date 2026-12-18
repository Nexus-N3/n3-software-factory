"""Pure document/dashboard projections; these tests do not start an HTTP client."""
import copy
import os
import re
from types import SimpleNamespace

import pytest

pytest.importorskip('fastapi')
pytest.importorskip('markdown_it')
pytest.importorskip('jinja2')

from conftest import ROOT, advance
from jinja2 import Environment, FileSystemLoader
from starlette.datastructures import URL
from engineering_harness.web import (ASSETS, KINDS, activity_presentation, attention_activities,
                                     controls, markdown, reports, when, workflow_progress, human, known, provider_label, provenance_label)
from engineering_harness.workflow import finding_status
from engineering_harness.workflow import Harness
from engineering_harness.presentation import duration, token, usage


def test_closure_revision_chronology_and_legacy_records(setup, backend, monkeypatch):
    h, _, _ = setup
    key = ('demo', 'documentation', 'closure-revisions')
    h.create(*key, ROOT / 'examples/documentation.md')
    paths = []
    originals = {}
    for i, closure_id in enumerate(['f' * 32, 'e' * 32, '0' * 32]):
        if i:
            h.replan(*key, 'Refresh the documentation')
        advance(h, key, backend, 2)
        # UUID lexical order and file timestamps deliberately oppose chronology.
        with monkeypatch.context() as patch:
            patch.setattr('engineering_harness.workflow.uid', lambda: closure_id)
            h.close(*key, f'Acceptance decision {i + 1}')
        root, s = h.state(*key)
        path = s['artifacts']['closure-report.md']['path']
        paths.append(path)
        originals[path] = (root / path).read_bytes()
        os.utime(root / path, (300 - i * 100, 300 - i * 100))

    for legacy in [False, True]:
        record = copy.deepcopy(s)
        if legacy:
            for decision in record['decisions']:
                decision.pop('report', None)
            record['artifacts']['closure-report.md'].pop('created')
        docs = [d for d in reports(root, record) if d['logical'] == 'closure-report.md']
        assert [d['path'] for d in docs] == paths
        assert [d['revision'] for d in docs] == [1, 2, 3]
        # The activity navigation takes the final revision of each logical document.
        assert docs[-1]['path'] == record['artifacts']['closure-report.md']['path']
    assert all((root / path).read_bytes() == text for path, text in originals.items())
    # Incomplete legacy metadata still preserves every report and the current pointer.
    s['decisions'] = []
    docs = [d for d in reports(root, s) if d['logical'] == 'closure-report.md']
    assert {d['path'] for d in docs} == set(paths)
    assert docs[-1]['path'] == paths[-1]


def test_dashboard_attention_status_time_and_identity_order():
    def row(activity, status, at, project='demo'):
        return {'project': project, 'kind': 'engineering', 'id': activity,
                'status': status, 'updated': at, 'events': []}
    rows = [row('new', 'awaiting', '2026-12-15T12:00:00+00:00'),
            row('old', 'awaiting', '2026-12-14T12:00:00+00:00'),
            row('accepted', 'ready-to-close', '2026-12-15T12:00:00+00:00'),
            row('blocked', 'blocked', '2026-12-15T12:00:00+00:00'),
            row('done', 'closed', '2026-12-15T12:00:00+00:00'),
            row('active', 'running', '2026-12-15T12:00:00+00:00'),
            row('new', 'awaiting', '2026-12-15T12:00:00+00:00', 'another')]
    assert [(s['project'], s['id']) for s in attention_activities(rows)] == [
        ('demo', 'active'), ('demo', 'blocked'), ('demo', 'accepted'),
        ('demo', 'old'), ('another', 'new'), ('demo', 'new')]
    assert attention_activities(list(reversed(rows))) == attention_activities(rows)


@pytest.mark.parametrize('kind,review_stage,executed', [
    ('engineering', 'acceptance', ['planning', 'plan-review', 'implementation', 'independent-review', 'acceptance']),
    ('documentation', 'doc-review', ['draft', 'doc-review']),
    ('operational-guidance', 'guide', ['guide']),
])
@pytest.mark.parametrize('lifecycle', ['closed', 'ready', 'abandoned'])
def test_terminal_lifecycle_across_activity_and_registers(kind, review_stage, executed, lifecycle):
    status = ('human-action' if kind == 'operational-guidance' else 'ready-to-close') if lifecycle == 'ready' else lifecycle
    stage = review_stage
    if lifecycle == 'abandoned':
        # Abandon before the next stage executes; later stages must stay unexecuted.
        executed = executed[:1] if kind != 'operational-guidance' else []
        stage = {'engineering': 'plan-review', 'documentation': 'doc-review', 'operational-guidance': 'guide'}[kind]
    s = {'project': 'demo', 'kind': kind, 'id': 'lifecycle', 'status': status, 'stage': stage,
         'updated': '2026-12-15T12:00:00+00:00', 'message': 'Recorded owner/reviewer outcome',
         'requirements_hash': 'sealed', 'findings': [], 'feedback': [], 'decisions': [], 'events': [],
         'runs': [{'stage': st, 'outcome': 'ready' if st in {'acceptance', 'doc-review', 'plan-review', 'independent-review'} else 'completed'} for st in executed]}
    before = copy.deepcopy(s)
    env = Environment(loader=FileSystemLoader(ASSETS / 'templates'), autoescape=True)
    env.filters.update(markdown=markdown, when=when, finding_status=finding_status,
                       activity_presentation=activity_presentation, workflow_progress=workflow_progress, human=human, known=known, provider_label=provider_label, provenance_label=provenance_label,
                       duration=duration, token=token, usage=usage, validation_options=Harness.validation_options, document_id=lambda value:value)
    p = {'id': 'demo', 'repo': None if kind == 'operational-guidance' else '/disposable', 'activities': [s]}
    from engineering_harness.request_templates import REQUEST_TEMPLATES
    common = {'request_templates': REQUEST_TEMPLATES, 'csrf': 'unit-test', 'kinds': KINDS, 'rows': [s], 'all_rows': [s], 'events': [],
              'request': SimpleNamespace(url=URL('http://127.0.0.1:8765/')), 'number': 1, 'pages': 1}
    pages = [env.get_template('dashboard.html').render(**common, projects=[p], shown_projects=[p],
                project_number=1, project_pages=1, selected=('', '', ''), busy=False, attention=attention_activities([s])),
             env.get_template('project.html').render(**common, project=p, search='', baseline=None)]
    allowed = controls(s, fixture=True)
    activity = env.get_template('activity.html').render(**common, s=s, url='/projects/demo/' + kind + '/lifecycle',
               docs=[], chosen=None, comparison=None, diff=None, snapshot=None, running=False,
               documents=[], revisions=[], feedback=[], timeline=[], controls=allowed,
               position={'objective':'Fixture objective','stage':s['stage'],'message':s['message'],'environment':{},'execution':{},'readiness':{},'actions':{}},
               correction_selected=False, findings=[], worker_error=None, progress={}, evidence=[], readiness={'reasons': [], 'compatibility': 'Disabled'})
    pages.append(activity)
    label = {'closed': 'Accepted', 'ready': 'Awaiting closure', 'abandoned': 'Abandoned'}[lifecycle]
    stage_label = 'Stage at abandonment' if lifecycle == 'abandoned' else 'Last execution stage'
    for html in pages:
        assert label in html and stage_label in html
    for html in pages[:2]:
        assert '<th>Status</th><th>Activity stage</th>' in html
    steps = workflow_progress(s)
    for step in steps[1:-1]:
        if step['id'] not in executed:
            assert step['state'] == ''
            assert f'data-stage="{step["id"]}" class="">{step["title"]}<small>No recorded execution' in activity
    closure = re.search(r'<li data-stage="closure".*?</li>', activity).group()
    if lifecycle == 'closed':
        assert 'No further closure action is required.' in activity
        assert 'class="completed"' in closure and '<small>Completed</small>' in closure
        assert 'aria-current="step"' not in activity
        # A documentation transfer worker does not reopen the activity lifecycle.
        assert activity_presentation(s, running=True)['label'] == ('Accepted' if kind == 'operational-guidance' else 'Accepted but not delivered')
        if kind == 'documentation':
            assert 'data-dialog="control-replan"' in activity
            assert 'data-dialog="control-transfer"' in activity
    elif lifecycle == 'ready':
        assert 'Owner decision required:' in activity
        assert 'aria-current="step"' in closure
        assert activity.count('aria-current="step"') == 1
        assert 'data-dialog="control-close"' in activity
        if kind == 'operational-guidance':
            assert 'Guide generation does not establish operational success.' in activity
        else:
            assert 'Agent review complete.' in activity
        awaiting = dict(s, status='awaiting')
        assert [step['id'] for step in workflow_progress(awaiting) if step['current']] == [stage]
    else:
        assert 'Activity abandoned without acceptance.' in activity
        assert 'class="abandoned"' in closure and 'class="completed"' not in closure
        assert 'aria-current="step"' not in activity
    if lifecycle != 'ready':
        assert 'data-dialog="control-close"' not in activity
    assert s == before  # Presentation never rewrites persisted stages or lifecycle state.
