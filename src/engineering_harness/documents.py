"""Retain local originals and prepare bounded text and visual input for specialists."""

import base64
import binascii
import io
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import shutil
import signal
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile

from .isolation import isolated_command
from .storage import HarnessError, atomic_write, safe_path, sha, uid

MAX_FILE = 8_000_000
MAX_TEXT = 160_000
MAX_UPLOAD = 12_000_000
MAX_DOCUMENTS = 8
FORMATS = {
    '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    '.pdf': 'application/pdf', '.md': 'text/markdown', '.txt': 'text/plain',
    '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
}
PNG = b'\x89PNG\r\n\x1a\n'
JPEG = b'\xff\xd8\xff'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def local_documents(paths):
    uploads = []
    total = 0
    for value in paths:
        path = Path(value)
        with path.open('rb') as stream:
            data = stream.read(MAX_FILE + 1)
        total += len(data)
        if len(uploads) >= MAX_DOCUMENTS or len(data) > MAX_FILE or total > MAX_UPLOAD:
            raise HarnessError('Choose up to eight documents, at most 8 MB each and 12 MB together')
        uploads.append((path.name, data))
    return uploads


def encoded_documents(items):
    if not isinstance(items, list) or len(items) > MAX_DOCUMENTS:
        raise HarnessError('Choose up to eight documents per submission')
    uploads = []
    total = 0
    for item in items:
        if not isinstance(item, dict) or set(item) != {'name', 'data'} or not isinstance(item['data'], str):
            raise HarnessError('Invalid document upload')
        if len(item['data']) > (MAX_FILE + 2) // 3 * 4:
            raise HarnessError('Each document must be at most 8 MB')
        try:
            data = base64.b64decode(item['data'], altchars=b'-_', validate=True)
        except (ValueError, binascii.Error):
            raise HarnessError('Invalid document upload') from None
        total += len(data)
        if len(data) > MAX_FILE or total > MAX_UPLOAD:
            raise HarnessError('Choose documents at most 8 MB each and 12 MB together')
        uploads.append((item['name'], data))
    return uploads


def _image_extension(data):
    if data.startswith(PNG):
        return '.png'
    if data.startswith(JPEG):
        return '.jpg'
    return ''


def _word(data):
    notes, images, sections = [], [], []
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        files = archive.infolist()
        names = {entry.filename for entry in files}
        if (len(files) > 1024 or len(names) != len(files)
                or sum(entry.file_size for entry in files) > 48_000_000):
            raise HarnessError('Word document exceeds the safe archive limits')

        def part(name):
            info = archive.getinfo(name)
            if info.file_size > 4_000_000:
                raise HarnessError('Word XML exceeds the safe extraction limit')
            text = archive.read(info).decode('utf-8-sig')
            if '<!DOCTYPE' in text or '<!ENTITY' in text:
                raise HarnessError('Word XML contains a prohibited declaration')
            return ET.fromstring(text)

        def content(node, relationships):
            out = []
            for item in node.iter():
                if item.tag == W + 't' and item.text:
                    out.append(item.text)
                elif item.tag == W + 'tab':
                    out.append('\t')
                elif item.tag == W + 'br':
                    out.append('\n')
                elif item.tag == A + 'blip':
                    reference = relationships.get(item.get(R + 'embed'))
                    asset = archive.read(reference) if reference and reference in names else b''
                    extension = _image_extension(asset)
                    if extension and len(asset) <= 4_000_000 and len(images) < 20:
                        images.append((f'Image {len(images) + 1}', extension, asset))
                        out.append(f' [Image {len(images)}] ')
                    else:
                        notes.append('Some embedded images could not be included (linked, unsupported or over the visual limit).')
            return ''.join(out).strip()

        ancillary = [name for name in sorted(names)
                     if re.fullmatch(r'word/(?:header\d+|footer\d+|footnotes|endnotes|comments)\.xml', name)]
        for name in ['word/document.xml', *ancillary]:
            node = part(name)
            rel_path = 'word/_rels/' + PurePosixPath(name).name + '.rels'
            relationships = {}
            if rel_path in names:
                for rel in part(rel_path):
                    target = rel.get('Target', '')
                    resolved = posixpath.normpath(posixpath.join('word', target)).lstrip('/')
                    if rel.get('TargetMode') != 'External' and resolved.startswith('word/media/'):
                        relationships[rel.get('Id')] = resolved
            if name != 'word/document.xml':
                sections.append(f'## {PurePosixPath(name).stem.capitalize()}')
            parents = {child: parent for parent in node.iter() for child in parent}
            for element in node.iter():
                if element.tag == W + 'p':
                    parent = parents.get(element)
                    while parent is not None and parent.tag != W + 'tbl':
                        parent = parents.get(parent)
                    if parent is not None:
                        continue
                    text = content(element, relationships)
                    if text:
                        style = element.find(f'{W}pPr/{W}pStyle')
                        match = re.fullmatch(r'Heading([1-6])', style.get(W + 'val', ''), re.I) if style is not None else None
                        if match:
                            text = '#' * int(match[1]) + ' ' + text
                        elif element.find(f'{W}pPr/{W}numPr') is not None:
                            text = '- ' + text
                        sections.append(text)
                elif element.tag == W + 'tbl':
                    rows = [' | '.join(content(cell, relationships) for cell in row.findall(W + 'tc'))
                            for row in element.findall(W + 'tr')]
                    sections.append('Table:\n' + '\n'.join(rows))
            if (any(element.tag.rsplit('}', 1)[-1] in {'object', 'altChunk', 'chart', 'pict', 'oleObject', 'graphicFrame', 'oMath'}
                    for element in node.iter())
                    or any(drawing.find('.//' + A + 'blip') is None for drawing in node.iter(W + 'drawing'))):
                notes.append('Some drawn or embedded objects could not be interpreted. Inspect the original Word document.')
    return '\n\n'.join(sections), images, list(dict.fromkeys(notes))


def _pdf(data):
    if not all(shutil.which(name) for name in ('bwrap', 'prlimit', 'pdfinfo', 'pdftotext', 'pdftoppm')):
        raise HarnessError('PDF support requires Poppler utilities, Bubblewrap and prlimit on the Factory host')
    with tempfile.TemporaryDirectory(prefix='factory-pdf-') as name:
        work = Path(name)
        source, scratch = work / 'source', work / 'scratch'
        source.mkdir()
        scratch.mkdir()
        (source / 'input.pdf').write_bytes(data)

        def poppler(*argv):
            command = isolated_command(source, scratch, [
                '/usr/bin/prlimit', '--as=805306368', '--cpu=25', '--fsize=4000000', '--', *argv])
            with tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as errors:
                process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=output, stderr=errors,
                                           start_new_session=True, env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C'})
                try:
                    code = process.wait(timeout=35)
                except (subprocess.TimeoutExpired, KeyboardInterrupt):
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait()
                    raise HarnessError('Isolated PDF processing was interrupted or exceeded its time limit') from None
                if code:
                    errors.seek(0)
                    detail = errors.read(300).decode(errors='replace').strip()
                    raise HarnessError('PDF processing failed in the local sandbox. ' + detail)
                output.seek(0)
                return output.read(256_000).decode(errors='replace')

        info = poppler('/usr/bin/pdfinfo', '/repo/input.pdf')
        match = re.search(r'^Pages:\s+(\d+)\s*$', info, flags=re.M)
        if not match or int(match[1]) == 0:
            raise HarnessError('Could not establish the PDF page count')
        pages = int(match[1])
        text_pages, visual_pages = min(pages, 60), min(pages, 20)
        notes, images, text = [], [], []
        poppler('/usr/bin/pdftotext', '-enc', 'UTF-8', '-layout', '-l', str(text_pages),
                '/repo/input.pdf', '/scratch/extracted.txt')
        extracted = (scratch / 'extracted.txt').read_text(encoding='utf-8').split('\f')
        for number in range(1, text_pages + 1):
            page = extracted[number - 1].strip() if number <= len(extracted) else ''
            if not page:
                page = ('Page image supplied for visual interpretation.' if number <= visual_pages
                        else 'No extractable text or page image is available.')
            text.append(f'## Page {number}\n\n{page}')
        if pages > visual_pages:
            notes.append(f'Pages {visual_pages + 1}–{pages} have no rendered images. Scans and graphics on those pages may require inspection of the original.')
        if pages > text_pages:
            notes.append(f'Text beyond page {text_pages} was not extracted.')
        try:
            poppler('/usr/bin/pdftoppm', '-jpeg', '-jpegopt', 'quality=83', '-scale-to', '1800',
                    '-l', str(visual_pages), '/repo/input.pdf', '/scratch/page')
        except HarnessError as exc:
            notes.append(f'Page rendering was incomplete. {exc}')
        rendered = set()
        for path in sorted(scratch.glob('page-*.jpg')):
            page_no = int(path.stem.split('-')[-1])
            image = path.read_bytes()
            if image.startswith(JPEG) and len(image) <= 4_000_000:
                images.append((f'Page {page_no}', '.jpg', image))
                rendered.add(page_no)
        missing = sorted(set(range(1, visual_pages + 1)) - rendered)
        if missing:
            notes.append('No usable page image for page(s) ' + ', '.join(map(str, missing)) + '. Inspect the original if these pages are material.')
            for page_no in missing:
                text[page_no - 1] = text[page_no - 1].replace('Page image supplied for visual interpretation.',
                                                              'No extractable text or page image is available.')
        return '\n\n'.join(text), images, notes


def prepare_documents(uploads):
    if len(uploads) > MAX_DOCUMENTS or sum(len(data) for _, data in uploads) > MAX_UPLOAD:
        raise HarnessError('Choose up to eight documents and at most 12 MB together')
    prepared = []
    for name, data in uploads:
        if (not isinstance(name, str) or not name or Path(name).name != name or '\\' in name
                or len(name) > 160 or any(ord(char) < 32 or ord(char) == 127 for char in name)):
            raise HarnessError('Invalid document filename')
        extension = Path(name).suffix.lower()
        if extension not in FORMATS or not 0 < len(data) <= MAX_FILE:
            raise HarnessError('Choose a Word, PDF, Markdown, plain text, PNG or JPEG file up to 8 MB')
        images, notes = [], []
        try:
            if extension in {'.md', '.txt'}:
                text = data.decode('utf-8-sig')
                if '\0' in text:
                    raise HarnessError('Text documents must contain UTF-8 text')
            elif extension == '.docx':
                text, images, notes = _word(data)
            elif extension == '.pdf' and data.startswith(b'%PDF-'):
                text, images, notes = _pdf(data)
            elif FORMATS[extension].startswith('image/') and _image_extension(data) == ('.jpg' if extension == '.jpeg' else extension):
                text = ''
                images = [('Original image', _image_extension(data), data)]
            else:
                raise HarnessError('Document contents do not match the filename extension')
        except (zipfile.BadZipFile, ET.ParseError, UnicodeError, KeyError, RuntimeError) as exc:
            raise HarnessError(f'Could not read {name}. Check that it is a supported, unencrypted document.') from exc
        if not text.strip() and not images:
            notes.append('No usable text or image was extracted. Consult the original before relying on this input.')
        if len(text.encode()) > MAX_TEXT:
            text = text.encode()[:MAX_TEXT].decode(errors='ignore')
            notes.append('Extracted text was shortened at the per-document limit. Consult the original for the remainder.')
        prepared.append((name, data, extension, text, images, notes))
    return prepared


def retain_documents(root, prepared, *, revision=None):
    records = []
    for name, data, extension, text, images, notes in prepared:
        identifier = uid()
        prefix = 'documents/' + identifier + '/'
        original = prefix + 'original' + extension
        atomic_write(root / original, data)
        record = {'id': identifier, 'name': name, 'file': original, 'sha256': sha(data),
                  'media_type': FORMATS[extension], 'notices': notes, 'visuals': []}
        if revision is not None:
            record['revision'] = revision
        if text:
            converted = prefix + 'extracted.txt'
            atomic_write(root / converted, text.encode())
            record.update(extracted=converted, extracted_sha256=sha(text.encode()))
        for index, (label, suffix, image) in enumerate(images, start=1):
            path = original if record['media_type'].startswith('image/') else prefix + f'visual-{index:03d}' + suffix
            if path != original:
                atomic_write(root / path, image)
            record['visuals'].append({'path': path, 'name': f'{identifier}-{index:03d}' + suffix,
                                       'label': label, 'size': len(image), 'sha256': sha(image)})
        records.append(record)
    return records


def document_inputs(root, records, placement):
    documents, visuals = [], []
    for record in records:
        if sha(safe_path(root, record['file']).read_bytes()) != record['sha256']:
            raise HarnessError('A supplied original document changed after submission')
        text = ''
        if record.get('extracted'):
            data = safe_path(root, record['extracted']).read_bytes()
            if sha(data) != record['extracted_sha256']:
                raise HarnessError('A supplied document extraction changed after submission')
            text = data.decode('utf-8')
        for image in record['visuals']:
            if sha(safe_path(root, image['path']).read_bytes()) != image['sha256']:
                raise HarnessError('A supplied document image changed after submission')
            visuals.append({**image, 'placement': placement})
        documents.append({**record, 'placement': placement, 'text': text})
    return documents, visuals


PROVENANCE_MARKERS = (
    '<!-- Codex output; owner acceptance required. -->',
    '<!-- Simulated provider output; not live engineering evidence. -->',
    '<!-- Manager-authored revision; acceptance required. -->',
)


def document_body(text):
    """Remove only Factory prefix markers, never comments in document examples."""
    remaining = text.lstrip('\ufeff\r\n')
    changed = False
    while True:
        marker = next((marker for marker in PROVENANCE_MARKERS
                       if remaining == marker or remaining.startswith((marker + '\n', marker + '\r\n'))), None)
        if marker is None:
            return remaining if changed else text
        remaining = remaining[len(marker):].lstrip('\r\n')
        changed = True
