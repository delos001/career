#!/usr/bin/env python3
"""
research_evidence.py - confirm the research agents' quotes on the pages they cite

Each research agent saves, beside its draft, the exact words from each page
that support each Key fact (GitHub #103, decided 2026-12-09). An agent can
reword or invent a quote, and WebFetch hands it a small model's answer about a
page rather than the page itself, so even a careful agent may save a
paraphrase. This script downloads each cited page and confirms each quote
appears in it word for word. QC then judges each fact against its confirmed
quotes and opens a page only where this script could not confirm one, instead
of re-opening every source every round.

Since 2026-12-10 (GitHub #105) it checks one draft, before the draft joins
research.md. The draft, its evidence file and the report are found from
--subject, --skill, --topic and --label (research_file.draft_paths).

Evidence file (one per draft, written by its agent in the scratch folder):

    - Fact: <the Key fact line as written in the block, without "- ">
      - [c1] <URL> (read YYYY-MM-DD): <exact words from the page>
      - [JD]: <exact words from the job description>

Words that are not next to each other on the page are joined by " ... "; each
part is matched on its own.

Matching (see _norm): case, whitespace, curly quotes, dashes and markup are
ignored; every word must otherwise appear as written. A fact is matched to its
evidence by its text with citation markers removed. A fact edited by hand
after the agent wrote it (the edit may only cut words or add a qualifier)
takes the quotes of the closest evidence fact no other fact matched, labelled
as such, so QC judges the edited wording against them rather than re-opening
the page (2026-12-11). Rows are tied to the draft's sources by URL.

Downloaded page text is cached in <scratch>/pages/ so later QC rounds do not
download again; a page that failed is retried on the next run.

Output: writes the draft's evidence report, the per-fact report QC reads, and
prints its counts plus each page that could not be downloaded. Exit 0 when
the report is written (unconfirmed quotes are QC's to judge, not a script
failure); 1 when the draft is missing.

Author  : Jason Delosh
Created : 2026-12-09
Project : career
Usage   : python scripts/research_evidence.py check --folder <app_folder> --subject company
              --skill role-classify [--topic ...] [--label ...]
Depends : requests, beautifulsoup4, lxml, pypdf, pyyaml (via _config)
"""

import argparse
import hashlib
import io
import json
import os
import re
import sys
import unicodedata

import _config
import _util
import research_file as rf


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

PAGE_CACHE = 'pages'

# A generic browser identity; some sites refuse the default Python one.
_HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                          '(KHTML, like Gecko) Chrome/124.0 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9'}
_TIMEOUT = 25

_FACT_RE = re.compile(r'^- Fact:\s*(.+?)\s*$')
_ROW_RE = re.compile(r'^\s+- \[([a-z]\d+)\]\s+(https?://\S+)\s+\(read (\d{4}-\d{2}-\d{2})\):\s*(.+?)\s*$')
_JD_ROW_RE = re.compile(r'^\s+- \[JD\]:\s*(.+?)\s*$')
_CITE_RE = re.compile(r'\[(?:[a-z]\d+|JD|user)\]')
_MARKER_RE = re.compile(r'\[([a-z]\d+)\]')
_SOURCE_RE = re.compile(r'^- \[([a-z]\d+)\]\s+(https?://\S+)\s*$')

# Characters that differ between a page and a copy of it without changing a word.
# Given as code points: single quotes, double quotes, hyphens and dashes,
# then the soft hyphen and zero-width space, which are dropped.
_FOLD = str.maketrans({**{chr(c): "'" for c in (0x2018, 0x2019, 0x201A, 0x201B, 0x2032)},
                       **{chr(c): '"' for c in (0x201C, 0x201D, 0x201E, 0x2033)},
                       **{chr(c): '-' for c in (0x2010, 0x2011, 0x2012, 0x2013, 0x2014, 0x2015, 0x2212)},
                       chr(0x00AD): None, chr(0x200B): None})


# ---------------------------------------------------------------------------
# Normalizing and matching
# ---------------------------------------------------------------------------

def _norm(text):
    """Fold the differences a copy introduces without changing a word."""
    text = unicodedata.normalize('NFKC', text).translate(_FOLD).casefold()
    text = re.sub(r'\s*-\s*', '-', text)           # "2020 - 2024" vs "2020-2024"
    text = re.sub(r'\s+([,.;:!?%)\]])', r'\1', text)  # space before punctuation from markup
    text = re.sub(r'([(\[])\s+', r'\1', text)
    return re.sub(r'\s+', ' ', text).strip()


def _fact_key(fact):
    """A fact's identity for matching: its text without citation markers."""
    return _norm(_CITE_RE.sub('', fact))


# How alike an edited fact and its original wording must be to share quotes.
_EDITED_MIN_RATIO = 0.6


def match_edited(fact_keys, evidence):
    """Return {draft fact key: evidence fact key} for facts edited by hand.

    Each draft fact with no exact evidence match takes the most alike evidence
    fact that no draft fact matched exactly, if alike enough; each is used once.
    """
    import difflib
    unmatched = [k for k in fact_keys if k not in evidence]
    spare = [k for k in evidence if k not in set(fact_keys)]
    pairs = sorted(((difflib.SequenceMatcher(None, d, e).ratio(), d, e) for d in unmatched for e in spare),
                   reverse=True)
    out, used = {}, set()
    for ratio, d, e in pairs:
        if ratio >= _EDITED_MIN_RATIO and d not in out and e not in used:
            out[d] = e
            used.add(e)
    return out


def quote_found(quote, page_norm):
    """True when every ' ... ' part of the quote is on the (normalized) page."""
    quote = quote.strip().strip('"“”').strip()
    parts = [p.strip(' "“”') for p in re.split(r'\s*(?:\.\.\.|…)\s*', quote)]
    parts = [_norm(p) for p in parts if p.strip(' "')]
    return bool(parts) and all(p in page_norm for p in parts)


# ---------------------------------------------------------------------------
# Reading the files
# ---------------------------------------------------------------------------

def parse_evidence(text):
    """Return {fact key: (fact text, [rows])}; a row is (marker, url, date, quote), url None for [JD]."""
    facts, current = {}, None
    for line in text.split('\n'):
        m = _FACT_RE.match(line)
        if m:
            # Same-worded facts (one file holds Company and Industry) share
            # their rows; each row is matched to its source by URL.
            current = facts.setdefault(_fact_key(m.group(1)), (m.group(1), []))
            continue
        if current is None:
            continue
        m = _ROW_RE.match(line)
        if m:
            current[1].append((m.group(1), m.group(2), m.group(3), m.group(4)))
            continue
        m = _JD_ROW_RE.match(line)
        if m:
            current[1].append(('JD', None, None, m.group(1)))
    return facts


def draft_facts(draft_text):
    """Return ([Key fact lines], {marker: url}) from a research draft."""
    parts = rf.parse_draft(draft_text)
    urls = {}
    for ln in (parts.get('Sources') or '').split('\n'):
        m = _SOURCE_RE.match(ln.strip())
        if m:
            urls[m.group(1)] = m.group(2)
    return rf.bullets(parts.get('Key facts')), urls


# ---------------------------------------------------------------------------
# Downloading pages
# ---------------------------------------------------------------------------

def _extract(content, content_type, url):
    """Return the readable text of a downloaded page (HTML or PDF)."""
    if 'pdf' in content_type or url.lower().split('?')[0].endswith('.pdf') or content[:5] == b'%PDF-':
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(content))
        return ' '.join(page.extract_text() or '' for page in reader.pages)
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(content, 'lxml')
    for tag in soup(['script', 'style', 'noscript', 'template']):
        tag.decompose()
    return soup.get_text(' ')


def fetch(url):
    """Download a page; return (text, None) or (None, why it could not be read)."""
    import requests
    try:
        resp = requests.get(url, headers=_HEADERS, timeout=_TIMEOUT, allow_redirects=True)
    except requests.RequestException as e:
        return None, f'could not connect ({type(e).__name__})'
    if resp.status_code >= 400:
        return None, f'the site answered {resp.status_code}'
    try:
        text = _extract(resp.content, resp.headers.get('Content-Type', '').lower(), url)
    except Exception as e:  # a broken PDF or odd encoding: QC opens it instead
        return None, f'its text could not be read ({type(e).__name__})'
    if not text.strip():
        return None, 'the page had no readable text'
    return text, None


def cached_fetch(url, cache_dir, fetcher):
    """fetch(), keeping each page's text in the cache folder; failures are not cached."""
    path = os.path.join(cache_dir, hashlib.sha1(url.encode('utf-8')).hexdigest()[:16] + '.json')
    if os.path.isfile(path):
        return json.loads(_util.read(path))['text'], None
    text, why = fetcher(url)
    if text is not None:
        _util.write(path, json.dumps({'url': url, 'text': text}))
    return text, why


# ---------------------------------------------------------------------------
# The check
# ---------------------------------------------------------------------------

def build_report(app_folder, cfg, paths, fetcher=fetch):
    """Check every Key fact's quotes in one draft; return (report text, summary lines)."""
    fn = cfg['filenames']
    scratch = os.path.join(app_folder, fn['scratch_subdir'])
    jd_path = os.path.join(app_folder, fn['jd_file'])
    jd_norm = _norm(_util.read(jd_path)) if os.path.isfile(jd_path) else None
    pages, dead = {}, {}

    def page(url):
        if url not in pages:
            pages[url] = cached_fetch(url, os.path.join(scratch, PAGE_CACHE), fetcher)
            if pages[url][0] is None:
                dead[url] = pages[url][1]
        return pages[url]

    report = ['# Evidence check', '',
              'For each Key fact: the words its research agent saved from each cited page, and whether '
              'they were found on that page. "confirmed" means found word for word.', '']
    facts, urls = draft_facts(_util.read(paths['draft']))
    evidence = parse_evidence(_util.read(paths['evidence'])) if os.path.isfile(paths['evidence']) else {}
    counts = dict.fromkeys(('confirmed', 'not on the page', 'page not downloaded', 'no quote saved'), 0)
    if not evidence:
        report += ['(no evidence file for this draft: check each fact against its page)', '']
    edited = match_edited([_fact_key(f) for f in facts if '[user]' not in f], evidence)
    for fact in facts:
        report.append(f'- Fact: {fact}')
        if '[user]' in fact:
            report.append("  - [user]: the user's own word; not checked")
            continue
        key = _fact_key(fact)
        if key in edited:
            original = evidence[edited[key]][0]
            report.append(f'  - edited by hand; quotes saved for its original wording: {original}')
            key = edited[key]
        rows = evidence.get(key, (None, []))[1]
        cited = list(dict.fromkeys(_MARKER_RE.findall(fact)))
        if '[JD]' in fact:
            cited.append('JD')
        for marker in cited:
            url = urls.get(marker) if marker != 'JD' else None
            quotes = [r[3] for r in rows if (r[0] == 'JD' if marker == 'JD' else r[1] == url)]
            if not quotes:
                counts['no quote saved'] += 1
                report.append(f'  - [{marker}] no quote saved')
                continue
            if marker == 'JD':
                text, why = (jd_norm, None) if jd_norm is not None else (None, 'jd.md is missing')
            else:
                text, why = page(url)
            for quote in quotes:
                if text is None:
                    counts['page not downloaded'] += 1
                    report.append(f'  - [{marker}] page not downloaded ({why}): {quote}')
                elif quote_found(quote, text if marker == 'JD' else _norm(text)):
                    counts['confirmed'] += 1
                    report.append(f'  - [{marker}] confirmed: {quote}')
                else:
                    counts['not on the page'] += 1
                    report.append(f'  - [{marker}] not on the page: {quote}')
    summary = [', '.join(f'{n} {label}' for label, n in counts.items())]
    for url, why in dead.items():
        summary.append(f'could not download {url} ({why})')
    return '\n'.join(report).rstrip() + '\n', summary


def cmd_check(args, cfg):
    """Write the evidence report for one draft and print its summary."""
    paths = rf.draft_paths(args.folder, cfg, args.subject, args.skill, args.topic, args.label)
    if not os.path.isfile(paths['draft']):
        print(f"FATAL  draft not found: {paths['draft']}")
        return 1
    report, summary = build_report(args.folder, cfg, paths)
    out = paths['report']
    _util.write(out, report)
    print(f'written {out}')
    for line in summary:
        print(line)
    return 0


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Confirm the research agents' quotes on the pages they cite.")
    sub = parser.add_subparsers(dest='command', required=True)
    p_check = sub.add_parser('check', help='check one research draft')
    p_check.add_argument('--folder', required=True, help='absolute path to the application folder')
    p_check.add_argument('--subject', required=True, help='company, industry or position')
    p_check.add_argument('--skill', required=True, help='the skill the research was run for')
    p_check.add_argument('--topic', default=None)
    p_check.add_argument('--label', default=None)
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding='utf-8')
    _repo_root, cfg = _config.load()
    if args.command == 'check':
        sys.exit(cmd_check(args, cfg))


if __name__ == '__main__':
    main()
