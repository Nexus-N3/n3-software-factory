"""Local-only presentation adapter. The Harness remains the authority."""
from __future__ import annotations

import datetime as dt
import difflib
import hmac
import json
import re
import shlex
from pathlib import Path
import secrets
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from urllib.parse import quote, urlencode

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from markdown_it import MarkdownIt
from markupsafe import Markup

from .workflow import load_backend
from .request_templates import REQUEST_TEMPLATES
from .configuration import resolve
from .presentation import duration, token, usage
from .process import CONTRACTS
from .documents import encoded_documents, document_body, PROVENANCE_MARKERS
from .repository import codex_repository
from .storage import HarnessError, digest, identifier, read_json, read_text, safe_path, sha, uid
from .workflow import (Harness, GROUPS, FINAL, RESPONSE_DIAGNOSTIC_FILES, RUN_ARTIFACTS, active_finding,
                       correction_decisions_pending, unresolved, finding_status, plan_accepted)
from .workflow import manager_disposed

ASSETS = Path(__file__).parent / 'ui'
MAX_BODY = 25_000_000
KINDS = {'engineering': 'Engineering', 'documentation': 'Documentation', 'operational-guidance': 'Operational guidance'}
OUTCOMES = {'planning': 'Assess the project and plan the work', 'plan-review': 'Commission independent plan review',
            'implementation': 'Commission implementation', 'independent-review': 'Commission independent implementation review',
            'correction': 'Commission selected corrections', 'acceptance': 'Commission final readiness review',
            'clarification': 'Ask for an explanation', 'draft': 'Commission documentation drafting',
            'doc-review': 'Commission independent documentation review', 'doc-revision': 'Commission selected documentation revisions',
            'guide': 'Commission an operational guide', 'guide-review': 'Commission independent guide review',
            'assistance': 'Commission operational assistance'}
MD = MarkdownIt('commonmark', {'html': False, 'linkify': False}).enable('table').disable(['image', 'link', 'autolink'])


def markdown(text):
    text = document_body(text)
    # Suppress only exact internal markers outside literal code examples.
    lines = text.splitlines(keepends=True)
    literal = {line for token in MD.parse(text) if token.type in {'fence', 'code_block'} and token.map
               for line in range(*token.map)}
    text = ''.join(line for i, line in enumerate(lines) if i in literal or line.strip() not in PROVENANCE_MARKERS)
    return Markup(MD.render(text))


def document_pages(text, target=10000):
    """Use parser block boundaries so tables, lists and fenced code stay intact."""
    lines = text.splitlines(keepends=True)
    tokens = MD.parse(text)
    blocks = sorted({t.map[0] for t in tokens if t.level == 0 and t.map} | {0, len(lines)})
    pages, page = [], ''
    for start, end in zip(blocks, blocks[1:]):
        block = ''.join(lines[start:end])
        if page and (len(page) + len(block) > target or block.startswith(('# ', '## ')) and len(page) > target // 2):
            pages.append(page)
            page = ''
        page += block
    if page or not pages:
        pages.append(page)
    return pages


def when(value):
    try:
        return dt.datetime.fromisoformat(value).astimezone().strftime('%d %b %Y, %H:%M:%S %Z')
    except (ValueError, TypeError):
        return value or ''


def human(value):
    return str(value or 'Unknown').replace('-', ' ').replace('_', ' ').capitalize()


def known(value):
    from jinja2 import Undefined
    return 'Unknown' if value is None or isinstance(value, Undefined) or value == '' else value


def provider_label(value):
    return {'codex-restricted': 'Codex', 'codex-disabled': 'Codex', 'codex': 'Codex',
            'simulated': 'Simulated'}.get(value, value)


def provenance_label(value):
    return {'factory': 'Factory default', 'specialist': 'Specialist default',
            'invocation': 'This invocation'}.get(value, human(value))


def compatibility_label(value):
    return 'Awaiting approval' if value == 'awaiting-acceptance' else human(value)


# Presentation names are independent of persistence filenames.
DOCUMENTS = {
    'requirements.md': ('Requirements', 'Requirements'),
    'assessment.md': ('Planning', 'Repository assessment'),
    'implementation-plan.md': ('Planning', 'Implementation plan'),
    'plan-review.md': ('Planning', 'Plan review'),
    'implementation-report.md': ('Implementation', 'Implementation report'),
    'validation.md': ('Practical verification', 'Try it'),
    'inspection.md': ('Practical verification', 'Inspect it'),
    'explanation.md': ('Clarifications', 'Explanation'),
    'review.md': ('Review', 'Independent review'),
    'corrections-report.md': ('Review', 'Corrections report'),
    'acceptance-review.md': ('Acceptance', 'Acceptance review'),
    'closure-report.md': ('Acceptance', 'Owner closure report'),
    'tutorial.md': ('Documentation', 'Tutorial'),
    'example.md': ('Documentation', 'Practical example'),
    'guide.md': ('Guidance', 'Guide'),
    'documentation-review.md': ('Review', 'Documentation review'),
    'guide-review.md': ('Review', 'Guide review'),
    'assistance.md': ('Guidance', 'Operational assistance'),
}


def paginate(rows, number, size=15):
    pages = max(1, (len(rows) + size - 1) // size)
    number = min(max(1, number), pages)
    return rows[(number-1)*size:number*size], number, pages


def activity_presentation(state, running=False):
    status = 'running' if running and state['status'] not in FINAL else state['status']
    closing = status == 'ready-to-close' or (state['kind'] == 'operational-guidance'
               and status == 'human-action' and not unresolved(state))
    label = 'Awaiting closure' if closing else status.replace('-', ' ').capitalize()
    stage_label = 'Last execution stage' if status == 'closed' or closing else 'Execution stage'
    notice = ''
    if status == 'closed':
        notice = 'Activity closed. No further closure action is required.'
        delivered = any(all(state.get('artifacts', {}).get(name, {}).get('sha256') == rec['sha256']
                            and state.get('artifacts', {}).get(name, {}).get('path') == rec['path']
                            for name, rec in delivery['artifacts'].items()) for delivery in state.get('document_deliveries', []))
        label = ('Delivered · local commit' if state.get('delivery_commit') else 'Delivered · selected files copied'
                 if delivered else 'Accepted but not delivered'
                 if state['kind'] in {'engineering', 'documentation'} else 'Accepted')
    elif status == 'blocked' and (state.get('clarification_request') or state.get('runs') and state['runs'][-1]['outcome'] == 'needs-clarification'):
        label = 'Awaiting clarification'
        status = 'clarification'
    elif status == 'awaiting':
        label = 'Awaiting Manager action'
    if status == 'blocked' and state.get('runs') and state['runs'][-1]['outcome'] == 'failed':
        label = 'Failed · action required'
    elif status == 'abandoned':
        stage_label = 'Stage at abandonment'
        notice = 'Activity abandoned without acceptance. This does not indicate successful completion.'
    elif closing:
        notice = ('Owner decision required: accept and close when the human-led work is complete, or continue guidance. '
                  'Guide generation does not establish operational success.' if state['kind'] == 'operational-guidance'
                  else 'Manager review recorded. Accept and close, or request further work.' if state.get('manager_review')
                  else 'Agent review complete. Owner decision required: accept and close, or request further work.')
    return {'status': status, 'label': label, 'stage_label': stage_label, 'notice': notice, 'closing': closing}


def workflow_progress(state, running=False):
    stages = {'engineering': ['planning', 'plan-review', 'implementation', 'independent-review', 'correction', 'acceptance'],
              'documentation': ['draft', 'doc-review', 'doc-revision'],
              'operational-guidance': ['guide', 'guide-review', 'assistance']}[state['kind']]
    hygiene = state.get('purpose') == 'hygiene'
    if hygiene:
        stages = stages[3:]
    view = activity_presentation(state, running)
    latest = {r['stage']: r for r in state.get('runs', [])}
    steps = [{'id': 'requirements', 'title': 'Requirements', 'state': 'executed' if state.get('requirements_hash') else '',
              'current': False, 'detail': 'Editable draft' if state.get('initial_draft') else 'Sealed' if state.get('requirements_hash') else 'Not sealed'}]
    for stage in stages:
        run = latest.get(stage)
        skipped = any(d['action'] == 'skip-review' and d['approval']['stage'] == stage
                      and d['approval']['requirements'] == state.get('requirements_hash')
                      and all(state.get('artifacts', {}).get(name) == rec for name, rec in d['approval']['artifacts'].items()
                              if name in {'guide.md', 'tutorial.md', 'example.md', 'implementation-report.md', 'corrections-report.md'})
                      and not any(e['action'] == 'run-started' and e.get('stage') == stage and e['at'] > d['at'] for e in state['events'])
                      for d in state.get('decisions', []))
        current = state['status'] not in FINAL and not view['closing'] and state['stage'] == stage
        steps.append({'id': stage, 'title': 'Hygiene assessment' if hygiene and stage == 'independent-review' else stage.replace('-', ' ').capitalize(),
                      'state': 'skipped' if skipped else 'executed' if run else '', 'current': current,
                      'detail': 'Skipped by Manager' if skipped or stage == 'plan-review' and state.get('plan_review_disposition') == 'skipped-by-manager' else
                                ('Clarification resolved · awaiting continuation' if stage == state['stage'] and state['status']=='awaiting' and run['outcome']=='needs-clarification' else 'Last run: ' + run['outcome'].replace('-', ' ')) if run else 'No recorded execution'})
    closed = state['status'] == 'closed'
    abandoned = state['status'] == 'abandoned'
    steps.append({'id': 'closure', 'title': 'Closure', 'state': 'completed' if closed else 'abandoned' if abandoned else '',
                  'current': view['closing'], 'detail': 'Completed' if closed else 'Abandoned without acceptance' if abandoned
                  else 'Awaiting owner decision' if view['closing'] else 'Not closed'})
    return steps


def attention_activities(rows):
    # Running first, then impediments and owner decisions; oldest waiting first.
    priority = {'running': 0, 'blocked': 1, 'ready-to-close': 2, 'human-action': 3,
                'awaiting-requirements': 4, 'awaiting': 5}
    def key(s):
        at = s['updated']
        if s['status'] == 'running':
            at = next((e['at'] for e in reversed(s['events']) if e['action'] == 'run-started'), at)
        return priority[s['status']], at, s['project'], s['kind'], s['id']
    return sorted((s for s in rows if s['status'] in priority), key=key)


def reports(root, state):
    # Enumerate only conventional report/revision locations, not arbitrary evidence or files.
    rows = []
    paths = []
    history = root / 'requirements-history'
    if history.is_dir() and not history.is_symlink():
        paths.extend(history.glob('r[0-9]*.md'))
    folder = root / 'reports'
    if folder.is_dir() and not folder.is_symlink():
        for run in folder.iterdir():
            if run.is_dir() and not run.is_symlink():
                paths.extend(run.glob('*.md'))
    for p in sorted(paths, key=lambda x: str(x)):
        rel = p.relative_to(root).as_posix()
        content = read_text(safe_path(root, rel))
        logical = 'requirements.md' if rel.startswith('requirements-history/') else p.name
        group, title = DOCUMENTS.get(logical, ('Other documents', p.stem.replace('-', ' ').capitalize()))
        if state.get('purpose') == 'hygiene' and logical == 'review.md':
            title = 'Hygiene assessment'
        rows.append({'id': digest(rel), 'path': rel, 'name': title, 'logical': logical, 'group': group, 'sha': sha(content.encode()), 'content': content})

    closures = {d['path']: d for d in rows if d['logical'] == 'closure-report.md'}
    closure_times = {}
    # New records link the report directly. Older decisions retain their owner
    # reason: match that exact report prefix without rewriting historical files.
    for decision in sorted(state.get('decisions', []), key=lambda d: d['at']):
        if decision['action'] not in {'closed', 'abandoned'}:
            continue
        path = decision.get('report')
        if not path:
            prefix = f"# {decision['action'].title()}\n\nOwner decision: {decision['reason']}\n\nEvidence:"
            candidates = [p for p, d in closures.items() if p not in closure_times and d['content'].startswith(prefix)]
            path = min(candidates, key=lambda p: ((root / p).stat().st_mtime_ns, p), default=None)
        if path in closures:
            closure_times[path] = decision['at']
    current = state.get('artifacts', {}).get('closure-report.md', {}).get('path')
    order = {e['run']: i for i, e in enumerate(state['events']) if e['action'] == 'run-started'}
    edits = {e['document']: i for i, e in enumerate(state['events']) if e['action'] == 'document-edited'}
    def key(d):
        if d['logical'] == 'closure-report.md':
            recorded = closure_times.get(d['path'])
            stamp = dt.datetime.fromisoformat(recorded).timestamp() if recorded else (root / d['path']).stat().st_mtime
            # The authoritative pointer wins even for incomplete legacy records.
            return 2, d['path'] == current, stamp, d['path']
        return (0 if d['logical'] == 'requirements.md' else 1,
                edits.get(d['path'], order.get(d['path'].split('/')[-2], -1)), d['path'])
    rows.sort(key=key)
    counts = {}
    for d in rows:
        counts[d['logical']] = counts.get(d['logical'], 0) + 1
        d['revision'] = counts[d['logical']]
    return rows


def timeline(state, docs):
    rows = [dict(e) for e in state['events'] if e['action'] not in {'feedback-disposition', 'closed', 'abandoned', 'observation-recorded'}]
    rows.extend(dict(d) for d in state['decisions'])
    rows.extend({**n, 'action': 'human observation'} for n in state['notes'])
    comments = {f.get('id'): f for f in state['feedback'] if f.get('id')}
    runs = {r['id']: r for r in state['runs']}
    for e in rows:
        if e['action'] == 'feedback':
            comment = comments.get(e.get('feedback')) or next((f for f in state['feedback'] if f['at'] == e['at']), None)
            if comment:
                e.update(text=comment['text'], document=comment.get('document'))
        run = runs.get(e.get('run'))
        if run and e['action'] in {'run-completed', 'run-failed'}:
            e['execution'] = run
        e['reports'] = [d for d in docs if (e.get('run') and d['path'].split('/')[-2] == e['run']) or (e.get('document') and d['path'] == e['document'])]
    return sorted(rows, key=lambda e: e['at'], reverse=True)


def document_assurance(root, state, chosen, docs):
    if not chosen or chosen['logical'] not in {'guide.md', 'tutorial.md', 'example.md'}:
        return ''
    name = chosen['logical']
    def matches(rec):
        return rec.get('path') == chosen['path'] and rec.get('sha256') == chosen['sha']
    if matches(state.get('document_reviews', {}).get(name, {})):
        return 'Independently reviewed'
    # Legacy and historical reports can establish their exact reviewed input
    # from retained request evidence, without migrating or changing records.
    starts = {event['run']: i for i, event in enumerate(state['events']) if event['action'] == 'run-started'}
    order = {run['id']: starts.get(run['id'], i) for i, run in enumerate(state['runs'])}
    order.update({event['document'].split('/')[-2]: i for i, event in enumerate(state['events']) if event['action'] == 'document-edited'})
    for run in reversed(state['runs']):
        if run['stage'] not in {'doc-review', 'guide-review'} or run['outcome'] != 'ready':
            continue
        predecessors = [d for d in docs if d['logical'] == name and d['path'].split('/')[-2] in order
                        and order[d['path'].split('/')[-2]] < order[run['id']]]
        if not predecessors or predecessors[-1]['path'] != chosen['path']:
            continue
        try:
            request = read_json(safe_path(root, f"evidence/runs/{identifier(run['id'])}/request.json"))
            reviewed = request.get('prior_reports', {}).get(name)
            if reviewed is not None and sha(reviewed.encode()) == chosen['sha']:
                return 'Independently reviewed'
        except (HarnessError, OSError):
            continue
    for decision in state['decisions']:
        if decision['action'] == 'skip-review' and matches(decision['approval']['artifacts'].get(name, {})):
            return 'Accepted following Manager review · independent review skipped by Manager decision'
    if state['status'] == 'closed' and matches(state['artifacts'].get(name, {})):
        return 'Accepted following Manager review'
    return 'Review outstanding'


def controls(state, running=False, fixture=False):
    status = state['status']; kind = state['kind']
    if running or status == 'running':
        return []
    if status in FINAL:
        return ['replan', 'transfer'] if status == 'closed' and kind == 'documentation' else []
    actions = ['abandon']
    if status in {'paused', 'blocked'}:
        if not state.get('reconciliation_required') and not (status=='blocked' and Harness.clarification(state)):
            actions += ['resume']
    if status != 'paused':
        actions += ['pause']
    if status not in {'paused', 'awaiting-requirements'}:
        if not state.get('reconciliation_required'):
            actions += ['replan', 'revise']
    if status == 'awaiting' and state['stage'] in {'correction', 'doc-revision'} and not unresolved(state) and not correction_decisions_pending(state):
        actions += ['proceed']
    if status == 'ready-to-close' or (status == 'human-action' and kind == 'operational-guidance'):
        actions += ['close']
    if status == 'human-action' and kind == 'operational-guidance':
        actions += ['note', 'help', 'review']
    return actions


def create_app(home, process_root, port=8765):
    h = Harness(home, process_root)
    host = f'127.0.0.1:{port}'
    origin = f'http://{host}'
    capability = secrets.token_urlsafe(32)
    mutex = threading.Lock()
    worker = {'future': None, 'key': None, 'error': None, 'error_run': None}
    # One-use preview tokens, bounded and local to this server process.
    tickets = {}
    executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix='factory')

    @asynccontextmanager
    async def lifespan(app):
        yield
        executor.shutdown(wait=True, cancel_futures=True)

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    app.mount('/assets', StaticFiles(directory=ASSETS / 'static'), name='assets')
    templates = Jinja2Templates(directory=ASSETS / 'templates')
    templates.env.filters.update(markdown=markdown, when=when, document_id=digest, finding_status=finding_status,
                                 activity_presentation=activity_presentation, workflow_progress=workflow_progress,
                                 human=human, known=known, provider_label=provider_label,
                                 duration=duration, token=token, usage=usage, validation_options=Harness.validation_options,
                                 provenance_label=provenance_label, compatibility_label=compatibility_label)

    def page(request, template, status=200, **values):
        from .capacity import status as capacity_status
        return templates.TemplateResponse(request=request, name=template, context={
            'request_templates': REQUEST_TEMPLATES, 'csrf': capability, 'kinds': KINDS, 'outcomes': OUTCOMES, 'capacity': capacity_status(h.home), **values}, status_code=status)

    @app.middleware('http')
    async def boundary(request, call_next):
        if request.headers.get('host') != host:
            return Response('Invalid local host', 403)
        if request.method not in {'GET', 'HEAD', 'POST'}:
            return Response('Method not permitted', 405)
        cookie = request.cookies.get('n3_session', '')
        trusted = hmac.compare_digest(cookie, capability)
        if request.method == 'POST':
            if not trusted or request.headers.get('origin') != origin:
                return Response('Invalid local session or origin', 403)
            if request.headers.get('transfer-encoding') or not request.headers.get('content-type', '').startswith('application/x-www-form-urlencoded'):
                return Response('Unsupported form encoding', 415)
            try:
                length = int(request.headers.get('content-length', '-1'))
            except ValueError:
                length = -1
            if not 0 <= length <= MAX_BODY:
                return Response('Form too large or missing length', 413)
            body = bytearray()
            async for chunk in request.stream():
                if len(body) + len(chunk) > MAX_BODY:
                    return Response('Form too large', 413)
                body.extend(chunk)
            from urllib.parse import parse_qs
            try:
                fields = parse_qs(body.decode('utf-8'), keep_blank_values=True, max_num_fields=40, errors='strict')
            except (ValueError, UnicodeError):
                return Response('Invalid form', 400)
            if any(len(v) != 1 for v in fields.values()) or not hmac.compare_digest(fields.get('csrf', [''])[0], capability):
                return Response('Invalid form or CSRF token', 403)
            request.state.fields = {k: v[0] for k, v in fields.items()}
        response = await call_next(request)
        if request.method == 'GET' and not trusted and response.status_code < 400:
            response.set_cookie('n3_session', capability, httponly=True, samesite='strict', path='/')
        response.headers.update({'Content-Security-Policy': "default-src 'none'; connect-src 'self'; style-src 'self'; script-src 'self'; img-src 'self'; font-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'", 'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY', 'Referrer-Policy': 'same-origin', 'Cache-Control': 'no-store'})
        return response

    @app.exception_handler(HarnessError)
    @app.exception_handler(OSError)
    @app.exception_handler(ValueError)
    async def error(request, exc):
        message = str(exc)
        processing = message.startswith('The application is processing another action')
        operation = None
        if processing and busy() and worker['key']:
            operation = 'Current UI invocation: ' + ' / '.join(worker['key'])
        params = request.path_params
        back = '/settings' if request.url.path.startswith('/settings') else '/'
        if all(name in params for name in ('project', 'kind', 'activity')):
            back = key_path(tuple(params[name] for name in ('project', 'kind', 'activity')))
        return page(request, 'error.html', 409, error=message, processing=processing,
                    operation=operation, back=back)

    def key_path(key):
        p, k, a = key
        identifier(p); identifier(a)
        if k not in GROUPS:
            raise HarnessError('Unknown activity type')
        return f'/projects/{p}/{k}/{a}'

    def raw(key):
        # Read-only atomic state snapshot with web path validation.
        # Interruption recovery is available only through the explicit guarded command.
        p, k, a = key
        key_path(key)
        path = safe_path(h.home, f'projects/{p}/{GROUPS[k]}/{a}/state.json')
        state = read_json(path)
        if (state.get('project'), state.get('kind'), state.get('id'), state.get('version')) != (*key, 1):
            raise HarnessError('Invalid activity record')
        return path.parent, state

    def profiles():
        result = []
        for p in sorted(h.projects.iterdir()):
            if p.is_symlink() or not p.is_dir() or not (p / 'project.json').is_file():
                continue
            profile = read_json(safe_path(h.home, f'projects/{identifier(p.name)}/project.json'))
            if profile.get('id') != p.name or profile.get('version') != 1:
                raise HarnessError('Invalid project record')
            result.append(profile)
        return result

    def activities(project):
        rows = []
        for k, group in GROUPS.items():
            folder = h.projects / identifier(project) / group
            if folder.is_symlink():
                raise HarnessError('Linked activity group')
            if folder.is_dir():
                for a in folder.iterdir():
                    if a.is_dir() and (a / 'state.json').is_file():
                        rows.append(raw((project, k, a.name))[1])
        return sorted(rows, key=lambda s: s['updated'], reverse=True)

    def rows_and_events(projects):
        rows = [s for p in projects for s in activities(p['id'])]
        for state in rows:
            state['manager_position'] = h.current_activity(state['project'],state['kind'],state['id'])
        events = [{**e, 'record_id': e.get('id'), 'project': s['project'], 'kind': s['kind'], 'id': s['id'], 'status': s['status']} for s in rows for e in timeline(s, [])]
        return rows, sorted(events, key=lambda e: e['at'], reverse=True)

    def busy():
        f = worker['future']
        return f is not None and not f.done()

    def ticket(key, action, binding, payload=None):
        token = secrets.token_urlsafe(24)
        with mutex:
            for old, entry in list(tickets.items()):
                if entry[:2] == (key, action):
                    del tickets[old]
            if len(tickets) >= 128:
                tickets.pop(next(iter(tickets)))
            tickets[token] = (key, action, binding, payload)
        return token

    @app.get('/', response_class=HTMLResponse)
    def dashboard(request: Request, project: str = '', status: str = '', kind: str = '', page_no: int = 1, project_page: int = 1):
        projects = profiles()
        rows, events = rows_and_events(projects)
        filtered = [s for s in rows if (not project or s['project'] == project) and (not status or s['status'] == status) and (not kind or s['kind'] == kind)]
        summary = [{**p, 'activities': [s for s in rows if s['project'] == p['id']]} for p in projects]
        visible, number, pages = paginate(filtered, page_no)
        shown_projects, pn, pp = paginate(summary, project_page, 12)
        return page(request, 'dashboard.html', projects=summary, shown_projects=shown_projects, project_number=pn, project_pages=pp, rows=visible, number=number, pages=pages, events=events[:5], all_rows=rows, attention=attention_activities(rows), selected=(project,status,kind), busy=busy())

    @app.get('/projects/{project}', response_class=HTMLResponse)
    def project_view(request: Request, project: str, page_no: int = 1, search: str = '',
                     commission: bool = False, related: str = ''):
        p = next((p for p in profiles() if p['id'] == project), None)
        if p is None:
            raise HarnessError('Unknown project')
        rows, events = rows_and_events([p])
        baseline = next((s.get('expected_snapshot') for s in rows if s.get('expected_snapshot')), None)
        visible, number, pages = paginate([s for s in rows if search.lower() in (s.get('display_name', s['id']) + ' ' + s['id']).lower()], page_no)
        if related and not any(s['id'] == related and s['kind'] == 'engineering' for s in rows):
            raise HarnessError('Unknown related engineering activity')
        return page(request, 'project.html', project=p, rows=visible, all_rows=rows, number=number, pages=pages,
                    search=search, events=events[:5], baseline=baseline, commission=commission, related=related)

    def uploads(fields):
        return encoded_documents(json.loads(fields.get('documents', '[]')))

    def original_document(root, records, entry):
        item = next((record for record in records if record['id'] == entry), None)
        if not item:
            raise HarnessError('Unknown supplied document')
        data = safe_path(root, item['file']).read_bytes()
        if sha(data) != item['sha256']:
            raise HarnessError('Supplied document changed after submission')
        return Response(data, media_type=item['media_type'],
                        headers={'Content-Disposition': "attachment; filename*=UTF-8''" + quote(item['name'], safe='')})

    @app.get('/projects/{project}/documents/{entry}')
    def project_document(request: Request, project: str, entry: str):
        profile = h.profile(project)
        return original_document(h.project_dir(project), profile.get('documents', []), entry)

    @app.post('/projects/register')
    def register(request: Request):
        f = request.state.fields
        with h.guard():
            h.register(f.get('project',''), f.get('repo') or None, f.get('fixture') == 'yes', documents=uploads(f))
        return RedirectResponse('/projects/' + identifier(f['project']), 303)

    @app.post('/projects/{project}/create')
    def create(request: Request, project: str):
        f = request.state.fields
        kind = f.get('kind','')
        purpose = 'hygiene' if kind == 'hygiene' else None
        if purpose:
            kind = 'engineering'
        with h.guard():
            name, activity = f.get('display_name', '').strip(), f.get('activity', '')
            if not activity and name:
                slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')[:60].strip('-')
                activity = slug or 'activity-' + uid()[:8]
                if h.activity_dir(project, kind, activity).exists():
                    activity += '-' + uid()[:8]
            key = (project, kind, activity)
            url = key_path(key)
            safe_path(h.home, f'projects/{identifier(project)}/project.json')
            group = h.projects / project / GROUPS[key[1]]
            if group.is_symlink():
                raise HarnessError('Linked activity group')
            h.create(*key, display_name=name or None, objective=f.get('requirements', ''), documents=uploads(f),
                     related_activity=f.get('related_activity') or None, purpose=purpose)
        return RedirectResponse(url, 303)

    @app.get('/projects/{project}/{kind}/{activity}/diagnostics/{run}/{name}')
    def response_diagnostic(request: Request, project: str, kind: str, activity: str, run: str, name: str):
        root, state = raw((project, kind, activity))
        if name not in RESPONSE_DIAGNOSTIC_FILES or run not in {r['id'] for r in state['runs']}:
            raise HarnessError('Unknown private response diagnostic')
        path = safe_path(root, 'evidence/runs/' + identifier(run) + '/transport/' + name)
        with path.open('rb') as handle:
            data = handle.read(25_000_001)
        if len(data) > 25_000_000:
            raise HarnessError('Private diagnostic exceeds content bound')
        return Response(data, media_type='application/octet-stream', headers={
            'Content-Disposition': 'attachment; filename="' + name + '"',
            'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff'})

    @app.get('/projects/{project}/{kind}/{activity}/evidence/{run}/{name}')
    def retained_evidence(request: Request, project: str, kind: str, activity: str, run: str, name: str):
        root,state = raw((project,kind,activity))
        if name not in RUN_ARTIFACTS or run not in {r['id'] for r in state['runs']}:
            raise HarnessError('Unknown retained execution artifact')
        path = safe_path(root,f'evidence/runs/{identifier(run)}/{name}')
        with path.open('rb') as handle:
            data = handle.read(32_000_001)
        if len(data)>32_000_000:
            raise HarnessError('Artifact exceeds full export bound; retained evidence remains in the private workspace')
        return Response(data,media_type='application/octet-stream',headers={'Content-Disposition':f'attachment; filename="{name}"'})

    @app.get('/projects/{project}/{kind}/{activity}', response_class=HTMLResponse)
    def activity_view(request: Request, project: str, kind: str, activity: str, report: str = '', compare: str = '', document_page: int = 1, current: bool = False):
        key = (project, kind, activity)
        root, s = raw(key)
        docs = reports(root, s)
        evidence = h.invocation_history(*key, include_evidence=False)
        evidence_revisions = {}
        for run in evidence:
            if 'final-response.bin' in run['diagnostics']:
                rel = 'evidence/runs/' + run['id'] + '/transport/final-response.bin'
                doc_id = digest(rel)
                content = 'Private rejected response. Open this document explicitly to inspect it. It is not an accepted engineering outcome.'
                if report == doc_id:
                    with safe_path(root, rel).open('rb') as handle:
                        data = handle.read(200_001)
                    content = 'REJECTED SPECIALIST RESPONSE — not accepted or applied. Treat as untrusted diagnostic evidence.\n\n' + data[:200_000].decode('utf-8', errors='replace')
                    if len(data) > 200_000:
                        content += '\n[Display truncated at 200,000 bytes; download retained response for inspection]'
                docs.append({'id': doc_id, 'path': rel, 'name': 'Rejected response · ' + run['id'],
                             'logical': 'rejected:' + run['id'], 'group': 'Rejected specialist responses',
                             'sha': sha(content.encode()), 'content': content, 'preformatted': True, 'revision': 1})
            for name, artifact in run['evidence'].items():
                rel = 'evidence/runs/' + run['id'] + '/' + name
                selected_artifact = h.invocation_artifact(*key, run['id'], name) if report == digest(rel) else artifact
                content = selected_artifact['text']
                if selected_artifact['truncated']:
                    content += '\n[Display truncated at 200,000 characters]'
                evidence_revisions[name] = evidence_revisions.get(name, 0) + 1
                docs.append({'id': digest(rel), 'path': rel, 'name': name,
                             'logical': 'evidence:' + name, 'group': 'Execution evidence',
                             'sha': sha(content.encode()), 'content': content, 'preformatted': True,
                             'revision': evidence_revisions[name]})
        chosen = next((d for d in docs if d['id'] == report), None) if report else None
        if report and chosen is None:
            raise HarnessError('Unknown report revision')
        if not chosen and not current and s.get('clarifications') and s['runs'] and s['runs'][-1]['id'] == s['clarifications'][-1]['run']:
            chosen = next((d for d in docs if d['path'] == s['clarifications'][-1]['answer']), None)
        if not chosen and s['artifacts']:
            latest_run = next((r['id'] for r in reversed(s['runs']) if r['stage'] != 'clarification'), None)
            current = [rec for rec in s['artifacts'].values() if rec.get('run') == latest_run]
            primary = next((rec for name, rec in s['artifacts'].items()
                            if rec in current and name not in {'validation.md', 'inspection.md', 'assessment.md'}), None)
            last = (s['artifacts'].get('closure-report.md') if s['status'] in FINAL and 'closure-report.md' in s['artifacts']
                    else primary or (current[-1] if current else list(s['artifacts'].values())[-1]))['path']
            chosen = next((d for d in docs if d['path'] == last), None)
        if not chosen and docs:
            chosen = docs[-1]
        comparison = next((d for d in docs if d['id'] == compare), None) if compare else None
        if compare and (not comparison or not chosen or comparison['logical'] != chosen['logical']):
            raise HarnessError('Compare revisions of the same logical document')
        diff = ''.join(difflib.unified_diff(comparison['content'].splitlines(keepends=True), chosen['content'].splitlines(keepends=True), fromfile=comparison['path'], tofile=chosen['path'])) if chosen and comparison else None
        latest = {}
        for d in docs:
            latest[d['logical']] = d
        revisions = [d for d in docs if chosen and d['logical'] == chosen['logical']]
        feedback = [f for f in s['feedback'] if not f.get('document') or any(d['path'] == f['document'] for d in revisions)]
        doc_runs = {d['path'].split('/')[-2] for d in revisions if d['logical'] != 'requirements.md'}
        findings = [f for f in s['findings'] if s.get('purpose') == 'hygiene' or f.get('origin') or manager_disposed(f)
                    or f['decision'] == 'pending' or not chosen or chosen['logical'] in {'acceptance-review.md', 'closure-report.md'}
                    or f['run'] in doc_runs or f.get('resolution_run') in doc_runs]
        snapshot = s.get('expected_snapshot')
        running = busy() and worker['key'] == key
        config = h.execution_settings()
        effective = resolve(config['settings'], CONTRACTS[s['stage']][0])
        progress = h.progress(*key)
        readiness = h.provider_readiness(*key)
        profile = h.profile(project)
        pages = document_pages(document_body(chosen['content'])) if chosen and not chosen.get('preformatted') else [chosen['content'] if chosen else '']
        document_page = max(1, min(len(pages), document_page))
        uncommissioned = not any(d['action'] == 'approve-run' for d in s['decisions'])
        position = h.current_activity(*key)
        clarification = position['request']
        questions = [d for d in docs if clarification and d['path'].split('/')[-2] == clarification['run'] and d['group'] != 'Execution evidence']
        review_eligible = (s['status'] == 'awaiting' and s['stage'] in {
            'doc-review', 'guide-review', 'independent-review', 'acceptance'}
            and not unresolved(s) and not correction_decisions_pending(s)
            and not s.get('reconciliation_required') and not s.get('git_operation_pending'))
        provider = 'codex' if progress.get('provider', '').startswith('codex') or readiness['available'] else 'simulated'
        return page(request, 'activity.html', position=position, config=config, effective=effective, readiness=readiness, progress=progress,
                    selected_exchange=next((e for e in s.get('clarifications',[]) if chosen and e['answer']==chosen['path']),None),
                    assurance=document_assurance(root, s, chosen, docs),
                    document_content=pages[document_page-1], document_page=document_page, document_count=len(pages),
                    cd_command='cd ' + shlex.quote(profile['repo']) if snapshot else None,
                    uncommissioned=uncommissioned, requirements=read_text(root / 'requirements.md') if (root / 'requirements.md').exists() else '',
                    clarification=clarification, clarification_documents=questions, review_eligible=review_eligible,
                    context_choices=[d for d in h.project_documents(project) if (d['kind'],d['activity']) != (kind,activity)],
                    startup=worker.get('startup') or {}, accepted_plan=plan_accepted(s),
                    selected_provider=provider, evidence=evidence, recovery=h.recovery_readiness(*key), s=s,
                    url=key_path(key), docs=docs, chosen=chosen,
                    document_editable=bool(chosen and h.editable_document(s, chosen['logical']) and s['artifacts'][chosen['logical']]['path']==chosen['path'] and not running), comparison=comparison, diff=diff, snapshot=snapshot,
                    running=running, documents=list(latest.values()), latest=latest, revisions=revisions,
                    feedback=feedback, timeline=timeline(s, docs), controls=controls(s, running, profile['fixture']),
                    repo=profile['repo'], fixture=profile['fixture'], correction_selected=any(active_finding(f) for f in s['findings']),
                    findings=sorted(findings, key=lambda f: (f["decision"] != "pending", f["id"])),
                    worker_error=worker['error'] if worker['key'] == key and s['status'] != 'running'
                    and worker['error_run'] == (s.get('active_run') or (s['runs'][-1]['id'] if s['runs'] else None)) else None)

    @app.get('/projects/{project}/{kind}/{activity}/edit/{name}')
    def document_edit(request: Request, project: str, kind: str, activity: str, name: str):
        key = (project, kind, activity)
        root, state = raw(key)
        if not h.editable_document(state, name):
            raise HarnessError('Choose a generated documentation deliverable')
        rec = state['artifacts'][name]
        return page(request, 'edit.html', url=key_path(key), name=name, sha=rec['sha256'],
                    text=document_body(read_text(safe_path(root, rec['path']))), preview=False,
                    plan_contract=h.plan_contract(state) if kind=='engineering' else None, preserve_contract=False)

    @app.get('/projects/{project}/{kind}/{activity}/export/{name}')
    def document_export(request: Request, project: str, kind: str, activity: str, name: str):
        root, state = raw((project, kind, activity))
        if state['status'] != 'closed' or kind != 'documentation' or name not in {'guide.md', 'tutorial.md', 'example.md'}:
            raise HarnessError('Select accepted user documentation to export')
        content = h._inputs(root, state)[1].get(name)
        if content is None:
            raise HarnessError('Missing accepted document')
        return Response(content.encode(), media_type='text/markdown', headers={'Content-Disposition': f'attachment; filename="{name}"'})

    @app.get('/projects/{project}/{kind}/{activity}/direction/{entry}')
    def direction_document(request: Request, project: str, kind: str, activity: str, entry: str):
        root, state = raw((project, kind, activity))
        item = next((item for item in state.get('direction', []) if item['id'] == entry and item.get('file')), None)
        if not item:
            raise HarnessError('Unknown supporting document')
        data = safe_path(root, item['file']).read_bytes()
        if sha(data) != item['sha256']:
            raise HarnessError('Supporting document changed after submission')
        return Response(data, media_type=item.get('media_type') or 'text/plain')

    @app.get('/projects/{project}/{kind}/{activity}/documents/{entry}')
    def activity_document(request: Request, project: str, kind: str, activity: str, entry: str):
        root, state = raw((project, kind, activity))
        records = [*state.get('documents', []), *(doc for item in state.get('direction', []) for doc in item.get('documents', []))]
        return original_document(root, records, entry)

    @app.get('/history', response_class=HTMLResponse)
    def history_view(request: Request, project: str = '', activity: str = '', event: str = '', start: str = '', end: str = '', page_no: int = 1):
        projects = profiles()
        rows, events = rows_and_events(projects)
        filtered = [e for e in events if (not project or e['project'] == project) and (not activity or e['id'] == activity) and (not event or e['action'] == event) and (not start or e['at'][:10] >= start) and (not end or e['at'][:10] <= end)]
        visible, number, pages = paginate(filtered, page_no)
        return page(request, 'history.html', projects=projects, activities=sorted({s['id'] for s in rows if not project or s['project'] == project}), event_types=sorted({e['action'] for e in events}), events=visible, number=number, pages=pages, selected=(project, activity, event, start, end))

    @app.get('/settings', response_class=HTMLResponse)
    def settings(request: Request, project: str = ''):
        if project:
            return RedirectResponse('/projects/'+identifier(project)+'/settings',303)
        from .compatibility import status
        return page(request,'settings.html',config=h.execution_settings(),compatibility=status(h.home),
                    compatibility_project='',home=str(h.home),process=str(h.process_root))

    @app.get('/projects/{project}/settings', response_class=HTMLResponse)
    def project_settings(request: Request, project: str, activity: str = '', kind: str = 'engineering', report: str = '', overlay: bool = False):
        from .compatibility import status, environment_status
        profile = h.profile(project)
        target = str(codex_repository(profile)) if profile['repo'] else None
        activity_context = None
        if activity:
            root,state = raw((project,kind,activity))
            if report and not any(d['id']==report for d in reports(root,state)):
                raise HarnessError('Unknown activity document context')
            activity_context = {'activity':activity,'kind':kind,'report':report}
        environment = None
        environment_config = None
        if target:
            from .configuration import ENVIRONMENT_DEFAULT
            profile = h.profile(project)
            environment_config = profile.get('development_environment', ENVIRONMENT_DEFAULT)
            try:
                environment = environment_status(h, project)
            except (HarnessError, OSError, ValueError) as exc:
                environment = {'status':'verification-required', 'current':False, 'assessment':None, 'error':str(exc)}
        return page(request, 'project_configuration.html' if overlay and target else 'project_settings.html', profile=profile,
                    activity_context=activity_context, environment=environment, environment_config=environment_config,
                    dependency_reads=h.profile(project).get('dependency_reads', []) if project else [],
                    config=h.execution_settings(), compatibility=status(h.home, target),
                    compatibility_project=project, home=str(h.home), process=str(h.process_root))

    def configuration_return(fields):
        project = identifier(fields['project']) if fields.get('project') else ''
        if fields.get('activity'):
            key = (project,fields.get('kind',''),fields['activity'])
            root,state = raw(key)
            report = fields.get('report','')
            if report and not any(d['id']==report for d in reports(root,state)):
                raise HarnessError('Unknown activity document context')
            return key_path(key) + '?' + urlencode({'report':report,'configuration':'open'})
        return '/projects/'+project+'/settings' if project else '/settings'

    @app.post('/settings/environment/save')
    def save_environment(request: Request):
        f = request.state.fields
        destination = configuration_return(f)
        if f.get('approval') != 'APPROVE':
            raise HarnessError('Explicit Manager approval of development resource grants required')
        value = {'revision':int(f.get('revision', '-1')), 'path':f.get('path', '').splitlines(),
                 'variables':json.loads(f.get('variables', '{}')), 'tools':f.get('tools', '').splitlines(),
                 'provisioning_files':f.get('provisioning_files', '').splitlines(), 'provisioning':f.get('provisioning', '')}
        with h.guard():
            h.save_project_environment(f.get('project', ''), value, f.get('dependency_reads', '').splitlines(),
                                       value['revision'], f.get('reason', ''))
        return RedirectResponse(destination,303)

    @app.post('/settings/environment/diagnose')
    def diagnose_environment(request: Request):
        f = request.state.fields
        destination = configuration_return(f)
        if f.get('confirmation') != 'yes':
            raise HarnessError('Explicit local diagnostic request required')
        with h.guard():
            h.environment_diagnostics(f.get('project', ''))
        return RedirectResponse(destination,303)

    @app.post('/settings/codex/verify')
    def verify_codex(request: Request):
        from .compatibility import assess
        project = request.state.fields.get('project', '')
        destination = configuration_return(request.state.fields)
        with h.guard():
            target = str(codex_repository(h.profile(project))) if project else None
            assess(h.home, target) if target else assess(h.home)
        return RedirectResponse(destination,303)

    @app.post('/settings/codex/capacity')
    def refresh_capacity(request: Request):
        from .capacity import refresh
        with h.guard():
            refresh(h.home)
        return RedirectResponse('/settings#codex-capacity', 303)

    @app.post('/settings/codex/accept')
    def accept_codex(request: Request):
        from .compatibility import accept
        f = request.state.fields
        destination = configuration_return(f)
        if f.get('acceptance') != 'ACCEPT':
            raise HarnessError('Explicit owner compatibility acceptance required')
        project = f.get('project', '')
        with h.guard():
            target = str(codex_repository(h.profile(project))) if project else None
            accept(h.home, f.get('assessment', ''), f.get('reason', ''), target)
        return RedirectResponse(destination,303)

    @app.post('/settings')
    def save_settings(request: Request):
        f = request.state.fields
        with h.guard():
            config = h.execution_settings()
            specialists = {role: {field: f[role + '_' + field] for field in ('model', 'reasoning') if f.get(role + '_' + field)}
                           for role in config['effective']}
            h.save_execution_settings({'model': f.get('factory_model', ''), 'reasoning': f.get('factory_reasoning', '')},
                                      specialists, int(f.get('revision', '0')))
        return RedirectResponse('/settings', 303)

    @app.get('/projects/{project}/{kind}/{activity}/progress')
    def progress_view(request: Request, project: str, kind: str, activity: str):
        key = (project, kind, activity)
        raw(key)
        return JSONResponse(h.progress(*key))

    @app.post('/projects/{project}/{kind}/{activity}/cancel')
    def cancel(request: Request, project: str, kind: str, activity: str):
        key = (project, kind, activity)
        raw(key)
        run = request.state.fields.get('run', '')
        if not run:
            raise HarnessError('An active invocation identity is required')
        h.cancel(*key, expected_run=run)
        return page(request, 'error.html', error='Cancellation requested. Process termination is not confirmed; inspect progress and the terminal outcome.', status=202)

    @app.post('/projects/{project}/{kind}/{activity}/preview')
    def preview(request: Request, project: str, kind: str, activity: str):
        key = (project, kind, activity)
        url = key_path(key)
        f = request.state.fields
        action = f.get('action', 'run')
        question_label = None
        # A newly selected execution configuration supersedes prior run previews,
        # including a selection which fails readiness/validation.
        if action in {'run', 'ask'}:
            with mutex:
                for old, entry in list(tickets.items()):
                    if entry[:2] == (key, action):
                        del tickets[old]
        with h.guard():
            raw(key)
            if action in {'run', 'ask'}:
                root, state = raw(key)
                question = None
                if action == 'ask':
                    question = {'text': f.get('text',''), 'anchor': f.get('anchor','')}
                    if f.get('followup'):
                        question['followup'] = identifier(f['followup'])
                    if f.get('report') and f.get('reference_kind') != 'none':
                        doc = next((d for d in reports(root, state) if d['id'] == f['report'] and d['sha'] == f.get('sha')), None)
                        if not doc:
                            raise HarnessError('Question document revision changed')
                        question.update(document=doc['path'], revision=doc['sha'])
                        question_label = doc['name'] + ' · revision ' + str(doc['revision'])
                payload = {'provider': f.get('provider', 'codex' if action == 'ask' else 'simulated'),
                           'overrides': {k: f[k] for k in ('model', 'reasoning') if f.get(k)},
                           'question': question, 'budget': int(f['budget']) if f.get('budget') else None}
                payload['manager_instructions'] = f.get('manager_instructions', '')
                supplied = uploads(f)
                if f.get('manager_direction', '').strip():
                    h.add_direction(*key, 'clarification', f['manager_direction'], documents=supplied)
                elif supplied:
                    h.add_direction(*key, 'clarification', 'Manager-supplied supporting context', documents=supplied)
                if f.get('commands') is not None:
                    commands = json.loads(f['commands'])
                    current_validation = h.validation_options(state)
                    if commands != current_validation['commands']:
                        h.select_validation(*key, commands, current_validation['digest'], f.get('validation_reason', ''), manager_amended=True)
                backend = load_backend(payload['provider'], overrides=payload['overrides'])
                backend.manager_instructions = payload['manager_instructions']
                req = h.preview(*key, backend,
                                question=question, budget=payload['budget'])
                payload['startup'] = {k: req[k] for k in ('role', 'stage', 'model', 'reasoning')}
                binding = req['digest']
            elif action in {'prepare-git', 'commit', 'confirm-git-state'}:
                payload = {'keep_branch': f.get('keep_branch') == 'yes', 'message': f.get('message', ''),
                           'author_name': f.get('author_name', ''), 'author_email': f.get('author_email', '')}
                req = h.git_preview(*key, action, **payload)
                binding = req['digest']
            elif action == 'reconcile':
                req = h.reconciliation_preview(*key)
                binding = req['digest']; payload = None
            elif action in {'recover-response', 'skip-plan-review'}:
                method = h.response_recovery_preview if action == 'recover-response' else h.plan_bypass_preview
                req = method(*key)
                binding = req['digest']; payload = None
            elif action == 'confirm-provisioning':
                payload = {'resolve':f.get('resolve')=='yes'}
                req = h.provisioning_preview(*key, **payload)
                binding = req['digest']
            elif action == 'resolve-clarification':
                req = h.resolution_preview(*key)
                binding = req['digest']; payload = None
            elif action == 'environment-proposal':
                payload = {'exchange_run':f.get('exchange','')}
                req = h.environment_proposal(*key, **payload)
                binding = req['digest']
            elif action == 'skip-review':
                req = h.review_bypass_preview(*key)
                binding = req['digest']; payload = None
            elif action == 'transfer' and kind == 'documentation':
                payload = (json.loads(f['mapping']) if f.get('mapping') else
                           {name: f.get('destination-' + name, '') for name in ('guide.md', 'tutorial.md', 'example.md')
                            if f.get('deliver-' + name) == 'yes'})
                captured = []
                h.transfer(project, activity, payload, lambda r: captured.append(r) or False)
                req = captured[0]; binding = digest(req)
            else:
                raise HarnessError('Unknown preview action')
        executable = action not in {'run', 'ask'} or payload['provider'] == 'simulated' or h.provider_readiness(*key, question=action == 'ask')['available']
        token = ticket(key, action, binding, payload) if executable else None
        return page(request, 'preview.html', url=url, req=req, token=token, action=action, binding=binding,
                    config=h.execution_settings(),
                    executable=executable, question_label=question_label, decision_readiness=h.provider_readiness(*key))

    def worker_failure(key, message):
        try:
            _, state = raw(key)
            run = state.get('active_run') or (state['runs'][-1]['id'] if state['runs'] else None)
        except (HarnessError, OSError, ValueError):
            run = None
        worker.update(error=message, error_run=run)

    def execute(key, action, binding, payload):
        try:
            with h.guard():
                raw(key)
                if action in {'run', 'ask'}:
                    if payload['provider'] == 'codex':
                        readiness = h.provider_readiness(*key, question=action == 'ask')
                        if not readiness['available']:
                            raise HarnessError('; '.join(readiness['reasons']))
                    backend = load_backend(payload['provider'], overrides=payload['overrides'])
                    backend.manager_instructions = payload.get('manager_instructions', '')
                    ok = h.next(*key, backend,
                                lambda req: hmac.compare_digest(req['digest'], binding),
                                question=payload['question'], budget=payload['budget'])
                elif action in {'prepare-git', 'commit', 'confirm-git-state'}:
                    ok = h.git_action(*key, action, binding, **payload)
                else:
                    ok = h.transfer(key[0], key[2], payload, lambda req: hmac.compare_digest(digest(req), binding))
                if not ok:
                    raise HarnessError('Preview became stale; review the new action')
        except (HarnessError, OSError, ValueError) as exc:
            worker_failure(key, str(exc))
        except Exception:
            worker_failure(key, 'Unexpected local execution failure; inspect the retained state and evidence.')

    @app.post('/projects/{project}/{kind}/{activity}/approve')
    def approve(request: Request, project: str, kind: str, activity: str):
        key = (project, kind, activity)
        url = key_path(key)
        f = request.state.fields
        if f.get('approval') != 'APPROVE':
            raise HarnessError('Explicit approval is required')
        with mutex:
            entry = tickets.pop(f.get('ticket',''), None)
            if not entry or entry[0] != key or busy():
                raise HarnessError('Expired/used preview or another invocation is active')
            _, action, binding, payload = entry
            if action in {'reconcile', 'recover-response', 'skip-plan-review', 'skip-review', 'confirm-provisioning','resolve-clarification','environment-proposal'}:
                with h.guard():
                    method = {'reconcile': h.reconcile, 'recover-response': h.recover_response,
                              'skip-plan-review': h.bypass_plan_review, 'skip-review': h.bypass_review, 'confirm-provisioning': h.confirm_provisioning, 'resolve-clarification':h.resolve_clarification, 'environment-proposal':h.accept_environment_proposal}[action]
                    if action == 'environment-proposal':
                        method(*key,payload['exchange_run'],binding,f.get('reason',''))
                    else:
                        method(*key, binding, f.get('reason', ''), **(payload or {}))
                return RedirectResponse(url, 303)
            worker.update(key=key, error=None, error_run=None, startup=(payload or {}).get('startup'))
            worker['future'] = executor.submit(execute, key, action, binding, payload)
        return RedirectResponse(url, 303)

    @app.post('/projects/{project}/{kind}/{activity}/action')
    def action(request: Request, project: str, kind: str, activity: str):
        key = (project, kind, activity)
        url = key_path(key)
        f = request.state.fields
        op = f.get('action','')
        reason = f.get('reason','')
        text = f.get('text','')
        with h.guard():
            raw(key)  # validate all workspace path components before mutation
            if op == 'feedback':
                root, s = raw(key)
                doc = next((d for d in reports(root,s) if d['id'] == f.get('report') and d['sha'] == f.get('sha')), None)
                if not doc:
                    raise HarnessError('Report revision changed or missing')
                h.feedback(*key, text, document=doc['path'], revision=doc['sha'], anchor=f.get('anchor',''))
            elif op == 'edit-initial':
                h.edit_initial(*key, text, int(f.get('version', '-1')), documents=uploads(f),
                               keep_documents=[name[5:] for name, value in f.items() if name.startswith('keep-') and value == 'yes'])
            elif op == 'classify-clarification':
                h.classify_clarification(*key, {k:f.get(k,'') for k in ('kind','subject','instructions')}, int(f.get('version','-1')), reason)
            elif op == 'respond-clarification':
                h.respond_to_clarification(*key, text, int(f.get('version', '-1')), documents=uploads(f))
            elif op == 'select-context':
                h.select_project_documents(*key, [name[8:] for name, value in f.items() if name.startswith('context-') and value == 'yes'], int(f.get('version', '-1')))
            elif op in {'preview-document', 'save-document'}:
                root, state = raw(key)
                name = f.get('name', '')
                if (not h.editable_document(state, name) or state['artifacts'][name]['sha256'] != f.get('sha')
                        or not text.strip() or len(text.encode()) > 1_000_000):
                    raise HarnessError('Select a current editable document revision')
                if op == 'preview-document':
                    return page(request, 'edit.html', url=url, name=name, sha=f.get('sha'), text=text, preview=True,
                                plan_contract=h.plan_contract(state) if kind=='engineering' else None,
                                preserve_contract=f.get('preserve_contract')=='yes')
                h.edit_document(*key, name, text, f.get('sha', ''), preserve_contract=f.get('preserve_contract')=='yes')
                _, updated = raw(key)
                return RedirectResponse(url+'?report='+digest(updated['artifacts'][name]['path']), 303)
            elif op == 'feedback-disposition':
                h.feedback_disposition(*key, f.get('feedback',''), f.get('disposition',''), reason)
            elif op == 'direction':
                h.add_direction(*key, f.get('category', ''), text, filename=f.get('filename', ''),
                                encoded=f.get('attachment', ''), documents=uploads(f))
            elif op == 'owner-finding':
                h.owner_finding(*key, text, f.get('impact', ''), f.get('resolution', ''),
                                f.get('paths', '').splitlines(), f.get('severity', 'blocker'))
            elif op == 'decide':
                h.decide(*key, f.get('finding',''), f.get('decision',''), reason,
                         addresses_blocking=f.get('addresses_blocking') == 'yes')
            elif op == 'validation':
                h.select_validation(*key, json.loads(f.get('commands', '[]')), f.get('validation_digest', ''),
                                    reason, legacy_reviewed=f.get('legacy_reviewed') == 'yes')
            elif op == 'seal':
                h.seal(*key)
            elif op == 'pause':
                h.pause(*key, reason)
            elif op == 'resume':
                h.resume(*key, reason)
            elif op == 'confirm-stopped':
                if f.get('stop_statement') != 'STOPPED':
                    raise HarnessError('Explicit statement that all invocation processes stopped is required')
                if not f.get('run') or not f.get('execution_digest'):
                    raise HarnessError('Process-stop statement must identify the invocation and execution evidence')
                h.confirm_processes_stopped(*key, reason, expected_run=f['run'], expected_execution_digest=f['execution_digest'])
            elif op == 'recover':
                h.recover_interrupted(*key)
            elif op in {'replan','revise'}:
                if op == 'revise':
                    h.replan(*key, reason, objective=text, documents=uploads(f))
                else:
                    h.replan(*key, reason, instructions=f.get('text'))
            elif op in {'note','help','review'}:
                h.note(*key, text, question=op == 'help', review=op == 'review')
            elif op == 'proceed':
                h.proceed(*key, reason)
            elif op in {'close','abandon'}:
                if f.get('confirmation') != 'yes':
                    raise HarnessError('Explicit outcome confirmation required')
                h.close(*key, reason, abandon=op == 'abandon')
            else:
                raise HarnessError('Unknown action')
        return RedirectResponse(url, 303)

    app.state.worker = worker  # tests may wait for local worker; not a public endpoint
    return app


def serve(home, process_root, port=8765):
    import uvicorn
    if not 1024 <= port <= 65535:
        raise HarnessError('Choose a local unprivileged port (1024–65535)')
    uvicorn.run(create_app(home, process_root, port), host='127.0.0.1', port=port, access_log=False, proxy_headers=False)
