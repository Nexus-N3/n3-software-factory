"""Disposable UI and approved-invocation scenarios for document-driven work."""
import base64
import io
import json
import re
import zipfile
import zlib

import pytest
from fastapi.testclient import TestClient

from conftest import ROOT, approve, create
from test_activation import activated
from test_execution import native
from test_realignment import factory_provider
from engineering_harness import compatibility as cp
from engineering_harness.backends import CodexBackend
from engineering_harness.repository import git_read
from engineering_harness.storage import HarnessError, digest, read_json
from engineering_harness.web import create_app
from engineering_harness.workflow import load_backend


BRIEF = 'The health endpoint must return a ready status.'
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jPwsAAAAASUVORK5CYII=')


def word(text):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('[Content_Types].xml', '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        archive.writestr('_rels/.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        archive.writestr('word/document.xml',
                         '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                         '<w:body><w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>'
                         '<w:r><w:t>Service requirements</w:t></w:r></w:p>'
                         f'<w:p><w:r><w:t>{text}</w:t></w:r></w:p>'
                         '<w:tbl><w:tr><w:tc><w:p><w:r><w:t>Route</w:t></w:r></w:p></w:tc>'
                         '<w:tc><w:p><w:r><w:t>/health</w:t></w:r></w:p></w:tc></w:tr></w:tbl>'
                         '</w:body></w:document>')
    return stream.getvalue()


def pdf(text=None):
    if text is None:
        pixels = zlib.compress(bytes.fromhex('ff0000 00ff00 0000ff ffffff'))
        resource = (f'<< /Type /XObject /Subtype /Image /Width 2 /Height 2 /ColorSpace /DeviceRGB '
                    f'/BitsPerComponent 8 /Filter /FlateDecode /Length {len(pixels)} >>\nstream\n').encode()
        resource += pixels + b'\nendstream'
        command = b'q 200 0 0 200 30 30 cm /Artwork Do Q'
        resource_map = '/XObject << /Artwork 4 0 R >>'
    else:
        resource = b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>'
        command = f'BT /F1 14 Tf 30 230 Td ({text}) Tj ET'.encode()
        resource_map = '/Font << /F1 4 0 R >>'
    objects = [
        b'<< /Type /Catalog /Pages 2 0 R >>',
        b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
        f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 290] /Resources << {resource_map} >> /Contents 5 0 R >>'.encode(),
        resource, f'<< /Length {len(command)} >>\nstream\n'.encode() + command + b'\nendstream',
    ]
    content = bytearray(b'%PDF-1.4\n')
    offsets = []
    for value in objects:
        offsets.append(len(content))
        content.extend(f'{len(offsets)} 0 obj\n'.encode() + value + b'\nendobj\n')
    xref = len(content)
    content.extend(b'xref\n0 6\n0000000000 65535 f \n')
    for offset in offsets:
        content.extend(f'{offset:010d} 00000 n \n'.encode())
    content.extend(f'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode())
    return bytes(content)


def documents(*files):
    return json.dumps([{'name': name, 'data': base64.urlsafe_b64encode(data).decode()} for name, data in files])


@pytest.fixture
def screen(factory_provider):
    h = factory_provider
    app = create_app(h.home, ROOT)
    origin = 'http://127.0.0.1:8765'
    with TestClient(app, base_url=origin) as client:
        client.get('/')
        csrf = client.cookies['n3_session']

        def post(url, **fields):
            return client.post(url, data={'csrf': csrf, **fields}, headers={'Origin': origin}, follow_redirects=False)

        yield h, app, client, post


def run_once(app, post, url, **options):
    preview = post(url + '/preview', **{'provider': 'codex', **options})
    assert preview.status_code == 200, preview.text
    ticket = re.search(r'name="ticket" value="([^"]+)"', preview.text)[1]
    assert post(url + '/approve', ticket=ticket).status_code == 409
    assert post(url + '/approve', ticket=ticket, approval='APPROVE').status_code == 303
    app.state.worker['future'].result(timeout=15)
    assert app.state.worker['error'] is None, app.state.worker['error']
    assert post(url + '/approve', ticket=ticket, approval='APPROVE').status_code == 409
    return preview.text


def test_word_pdf_and_markdown_briefs_and_activity_direction(screen, tmp_path):
    h, app, client, post = screen
    repo = tmp_path / 'project'
    repo.mkdir()
    original_project = word('Project documentation must retain the local route.')
    result = post('/projects/register', project='project', repo=str(repo), documents=documents(('project.docx', original_project)))
    assert result.status_code == 303, result.text
    project_record = h.profile('project')['documents'][0]
    assert client.get('/projects/project/documents/' + project_record['id']).content == original_project
    for extension, original in [('docx', word(BRIEF)), ('pdf', pdf(BRIEF)), ('md', ('# Requirements\n\n' + BRIEF).encode())]:
        response = post('/projects/project/create', kind='engineering', activity=extension, display_name=extension,
                        documents=documents(('brief.' + extension, original)))
        assert response.status_code == 303, response.text
        key = ('project', 'engineering', extension)
        url = response.headers['location']
        root, before = h.state(*key)
        record = before['documents'][0]
        assert record['revision'] == 1
        assert client.get(url + '/documents/' + record['id']).content == original
        if extension == 'docx':
            text = (root / record['extracted']).read_text()
            assert '# Service requirements' in text and 'Route | /health' in text
        run_once(app, post, url)
        _, after = h.state(*key)
        assert len(after['runs']) == 1 and after['stage'] == 'plan-review'
        request = read_json(root / 'evidence/runs' / after['runs'][0]['id'] / 'request.json')
        assert BRIEF in CodexBackend.candidate_prompt(request)
        assert 'Project documentation must retain the local route.' in CodexBackend.candidate_prompt(request)
        assert (extension == 'pdf') == bool(request['document_visuals'])

    url = '/projects/project/engineering/md'
    scan, brief = pdf(), word('Keep the response understandable.')
    response = post(url + '/action', action='direction', category='clarification', text='See the diagram and wording',
                    documents=documents(('diagram.pdf', scan), ('notes.docx', brief), ('screen.png', PNG)))
    assert response.status_code == 303, response.text
    root, state = h.state('project', 'engineering', 'md')
    assert state['stage'] == 'plan-review'
    for item, original in zip(state['direction'][-1]['documents'], (scan, brief, PNG), strict=True):
        assert client.get(url + '/documents/' + item['id']).content == original
    pending = h.preview('project', 'engineering', 'md', load_backend('codex'))
    assert [visual['label'] for visual in pending['document_visuals']] == ['Page 1', 'Original image']
    assert 'Page image supplied for visual interpretation' in CodexBackend.candidate_prompt(pending)
    assert 'Keep the response understandable.' in CodexBackend.candidate_prompt(pending)
    run_once(app, post, url)
    assert h.state('project', 'engineering', 'md')[1]['stage'] == 'implementation'


def test_pathless_correction_and_new_activity_preserve_evidence(screen, tmp_path):
    h, app, client, post = screen
    repo = create(tmp_path / 'established')
    (repo / 'private-notes.txt').write_text('Unrelated owner work')
    h.register('existing', repo)
    key = ('existing', 'engineering', 'work')
    h.create(*key, ROOT / 'examples/requirements.md')
    url = '/projects/existing/engineering/work'
    run_once(app, post, url)
    run_once(app, post, url)
    preparation = h.git_preview(*key, 'prepare-git')
    h.git_action(*key, 'prepare-git', preparation['digest'])
    assessment = cp.assess(h.home, str(repo))
    cp.accept(h.home, assessment['id'], 'Synthetic write acceptance', str(repo))
    run_once(app, post, url)
    root, before = h.state(*key)
    historical = {record['path']: (root / record['path']).read_bytes() for record in before['artifacts'].values()}
    original_branch = git_read(repo, 'rev-parse', 'main')
    response = post(url + '/action', action='direction', category='correction', text='Show 43 instead of 42.',
                    documents=documents(('screen.png', PNG)))
    assert response.status_code == 303, response.text
    corrected = h.state(*key)[1]
    assert corrected['stage'] == 'correction' and corrected['plan_binding'] == before['plan_binding']
    assert corrected['findings'][-1]['paths'] == []
    run_once(app, post, url)
    assert h.state(*key)[1]['stage'] == 'independent-review'
    run_once(app, post, url)
    run_once(app, post, url)
    after = h.state(*key)[1]
    assert after['status'] == 'ready-to-close' and after['findings'][-1]['status'] == 'resolved'
    assert [run['stage'] for run in after['runs']] == [
        'planning', 'plan-review', 'implementation', 'correction', 'independent-review', 'acceptance']
    assert '43' in (repo / 'src/app.py').read_text()
    assert git_read(repo, 'rev-parse', 'main') == original_branch
    assert (repo / 'private-notes.txt').read_text() == 'Unrelated owner work'
    for path, data in historical.items():
        assert (root / path).read_bytes() == data
    assert after['decisions'][:len(before['decisions'])] == before['decisions']
    assert all((root / 'evidence/runs' / run['id'] / 'request.json').is_file() for run in after['runs'])
    commissioning = client.get('/projects/existing?commission=1&related=work').text
    assert 'Commission a new activity' in commissioning
    result = post('/projects/existing/create', kind='engineering', display_name='Export health data',
                  related_activity='work', requirements='Add local export', documents=documents(('export.docx', word('Export to JSON.'))))
    assert result.status_code == 303
    new_key = ('existing', 'engineering', 'export-health-data')
    assert h.state(*new_key)[1]['related_activity'] == 'work'
    assert h.state(*key)[1] == after
    assert h.preview(*new_key, load_backend('codex'))['stage'] == 'planning'


def test_compact_contextual_question_and_follow_up(screen, tmp_path):
    h, app, client, post = screen
    repo = tmp_path / 'questions'
    repo.mkdir()
    h.register('question', repo)
    key = ('question', 'engineering', 'work')
    h.create(*key, ROOT / 'examples/requirements.md')
    url = '/projects/question/engineering/work'
    run_once(app, post, url)
    root, before = h.state(*key)
    plan = before['artifacts']['implementation-plan.md']
    response = run_once(app, post, url, action='ask', text='Why this design?', report=digest(plan['path']),
                        sha=plan['sha256'], anchor='Design')
    assert 'Approve one explanation' in response and 'Type APPROVE' not in response
    assert 'Implementation plan · revision 1' in response
    assert 'Answer for Why this design?' in client.get(url).text
    run_once(app, post, url, action='ask', text='What are the alternatives?', reference_kind='none')
    after = h.state(*key)[1]
    assert after['stage'] == before['stage'] and after['status'] == before['status']
    for name in ('revision', 'artifacts', 'plan_binding', 'findings', 'expected_snapshot'):
        assert after[name] == before[name]
    request = read_json(root / 'evidence/runs' / after['runs'][-1]['id'] / 'request.json')
    assert request['question']['earlier_exchanges'][0]['answer'] == 'Answer for Why this design?'
