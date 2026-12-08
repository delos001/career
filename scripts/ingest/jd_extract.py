#!/usr/bin/env python3
"""
jd_extract.py - job-description / role-communication text extractor

Takes one job description (or a related communication such as a recruiter
email), pulls the plain text out of it, and writes that text to a file. Used by
the role-intake skill, Phases 2 (JD) and 5 (messages); Phase 6 hands it to
role_intake_assemble.py ingest, so the text reaches jd.md without the model
re-typing it.

The input can be a file (.txt, .md, .docx, .pdf) or a web address (http/https).
On success the text is written to --out and only the path and character count
are printed, so the JD is not echoed into the conversation. On any problem -
an unsupported file type, a missing file, or a file/page that yields no text -
the script prints an error and exits with a non-zero code; it never prints a
half-empty result (this matches the "never proceed on partial content" rule in
rules/global-rules.md).

Author    : Jason Delosh
Created   : 2026-05-14
Project   : career
Usage     : python scripts/ingest/jd_extract.py <path-or-url> --out <file>
Depends   : python-docx, pypdf, requests, beautifulsoup4
"""

import os
import re
import sys


# ---------------------------------------------------------------------------
# Extractors - one for each kind of source
# Each function below knows how to get the text out of one type of source: a
# plain-text file, a Word document, a PDF, or a web page. They all take the
# source and return its text as a single string. The extract() function further
# down is what decides which of these to call.
# ---------------------------------------------------------------------------

def _from_txt(path):
    """Read a plain-text or markdown file and return everything in it as text.

    The file is read as UTF-8. A file saved in the Windows encoding (cp1252,
    common for text saved from Word or Notepad) fails that read and is read as
    cp1252 instead, so its curly quotes and dashes survive.
    """
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        with open(path, 'r', encoding='cp1252', errors='replace') as f:
            return f.read()


def _from_docx(path):
    """Pull the text out of a Word (.docx) document.

    Walks the document body in order, so a table stays where it stands among
    the paragraphs. Each non-empty paragraph is a line; each table row is a
    line with its cells joined by ' | '. Tables are included because job
    descriptions often place requirements or details inside a table.
    """
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    doc = Document(path)
    parts = []
    for child in doc.element.body.iterchildren():
        tag = child.tag.rsplit('}', 1)[-1]
        if tag == 'p':
            text = Paragraph(child, doc).text
            if text.strip():
                parts.append(text)
        elif tag == 'tbl':
            for row in Table(child, doc).rows:
                cells = [c.text.strip() for c in row.cells]
                line = ' | '.join(c for c in cells if c)
                if line:
                    parts.append(line)
    return '\n'.join(parts)


def _from_pdf(path):
    """Pull the text out of a PDF file, one page at a time.

    Pages that contain no readable text (for example, a page that is just a
    scanned image) are skipped.
    """
    from pypdf import PdfReader
    reader = PdfReader(path)
    parts = []
    for page in reader.pages:
        text = page.extract_text() or ''
        if text.strip():
            parts.append(text)
    return '\n'.join(parts)


def _from_url(url):
    """Download a web page and return only its readable text.

    Fetches the page's HTML, strips out the parts that are never job-description
    content (scripts, styling, site navigation, page header and footer), then
    flattens what is left: a line break only where the page starts a new block
    (paragraph, heading, list item, table row, line break), a blank line between
    paragraphs, and inline marks such as links and bold kept inside their line.
    """
    import requests
    from bs4 import BeautifulSoup, NavigableString
    headers = {'User-Agent': 'Mozilla/5.0 (career role-intake jd_extract)'}
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    # Pass the raw bytes, so the page's own charset is used; resp.text falls
    # back to Latin-1 when the server names none, garbling quotes and dashes.
    soup = BeautifulSoup(resp.content, 'html.parser')
    # Remove tags that never carry job-description content so their text does
    # not end up mixed into the result.
    for tag in soup(['head', 'script', 'style', 'noscript', 'header', 'footer', 'nav']):
        tag.decompose()
    # Line breaks in the HTML source are not line breaks on the page: collapse
    # every run of whitespace inside the text to one space first.
    for s in list(soup.find_all(string=True)):
        s.replace_with(NavigableString(re.sub(r'\s+', ' ', str(s))))
    # Then mark where the page itself breaks: _PARA for a paragraph-sized
    # block, _LINE for a new line. Markers that meet (a list item inside a
    # list) collapse to one break, a blank line if any of them is _PARA.
    for tag in soup.find_all(_PARAGRAPH_TAGS):
        tag.insert_before(_PARA)
        tag.insert_after(_PARA)
    for tag in soup.find_all(_LINE_TAGS):
        tag.insert_before(_LINE)
        tag.insert_after(_LINE)
    text = re.sub(f'[ {_PARA}{_LINE}]*[{_PARA}{_LINE}][ {_PARA}{_LINE}]*',
                  lambda m: '\n\n' if _PARA in m.group() else '\n', soup.get_text())
    return '\n'.join(ln.strip() for ln in text.split('\n')).strip()


# Tags that start a paragraph-sized block (a blank line around them) and tags
# that start only a new line.
_PARAGRAPH_TAGS = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'div', 'section', 'article',
                   'ul', 'ol', 'table', 'blockquote']
_LINE_TAGS = ['li', 'tr', 'br', 'dt', 'dd']
_PARA, _LINE = '\x00', '\x01'


# ---------------------------------------------------------------------------
# Choosing the right extractor
# Looks at the source the caller gave us and sends it to the matching extractor
# above: first deciding web address vs. file, and then, for files, deciding by
# file type.
# ---------------------------------------------------------------------------

def extract(source):
    """Work out what kind of source this is and extract its text accordingly.

    'source' is either a web address or a path to a file on disk. Web addresses
    are downloaded; files are routed by their type (.txt/.md, .docx, .pdf). An
    unknown type, a missing file, or legacy .doc stops the script with a clear
    error.
    """
    # Is this a web address? A source that starts with 'http://' or 'https://'
    # is treated as a URL to download; anything else is treated as a file path.
    # The check is case-insensitive, so 'HTTP://...' also matches.
    if re.match(r'^https?://', source, re.IGNORECASE):
        return _from_url(source)

    if not os.path.exists(source):
        raise FileNotFoundError(f'source not found: {source}')

    # Route by file extension, lower-cased so '.PDF', '.Docx' etc. still match.
    ext = os.path.splitext(source)[1].lower()
    if ext in ('.txt', '.md'):
        return _from_txt(source)
    if ext == '.docx':
        return _from_docx(source)
    if ext == '.pdf':
        return _from_pdf(source)
    if ext == '.doc':
        # Legacy binary Word (.doc) is a different, older format that
        # python-docx cannot read - ask the user to re-save it as .docx.
        raise ValueError('.doc (legacy binary Word) is not supported; '
                         'save the file as .docx and retry')
    raise ValueError(f'unsupported source type: {ext or "(no extension)"}')


# ---------------------------------------------------------------------------
# Command-line entry point
# This block runs when the script is called directly from the command line. It
# checks the argument, runs the extraction, refuses an empty result, and writes
# the text to --out, printing only the path and character count.
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='extract a JD or message to a text file')
    parser.add_argument('source', help='file path (.txt, .md, .docx, .pdf) or http(s) URL')
    parser.add_argument('--out', required=True,
                        help='file to write the extracted text to; parent folders are created')
    args = parser.parse_args()
    # Force UTF-8 output so paths with special characters print correctly on Windows.
    sys.stdout.reconfigure(encoding='utf-8')

    try:
        text = extract(args.source).strip()
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)

    if not text:
        # An empty result is treated as a failure, not a valid answer, so the
        # calling skill does not proceed on nothing. Nothing is written.
        print('Error: extraction produced no text', file=sys.stderr)
        sys.exit(1)

    # Write the text to the file rather than printing it, so the JD reaches disk
    # without passing through the model and is not echoed into the window.
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, 'w', encoding='utf-8') as f:
        f.write(text + '\n')
    print(f'{args.out} ({len(text)} characters)')
