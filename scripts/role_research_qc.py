#!/usr/bin/env python3
"""
role_research_qc.py - deterministic QC for the role-research skill's artifacts

Owns the mechanical checks that the qc-role-research judgment subagent must
not re-run: section and field presence, pending-marker detection, date
form, URL presence in Sources, and cross-file field equality. The judgment
agent keeps what a script cannot verify (whether claims trace to sources).
Named role_intake_qc.py until research moved out of role-intake into its own
skill (2026-11-16); the check IDs kept their I prefix.

The sections role-classify fills (Axis Classification, Axis Gaps, and the
Role Level and Industry metadata) are pending when role-research hands off,
so these checks skip them; scripts/role_classify_qc.py checks them. The
checks that moved there were I4, I5, I6, I7, I8, I3's axis half and I1's
requirements half. role_classify_qc.py, role_classify_assemble.py,
role_intake_qc.py, role_research_assemble.py, gap_context.py and
dispatch_prompt.py import this file's parsing helpers.

Checks:
  I1  Research file completeness: H1 + APP-NNN line;
      Industry / Company / Title sections ('Role' in files before 2026-11-17)
      each carrying non-empty Summary and
      Key facts, and sources with at least one URL: one `## Sources` list at
      the end of the file (since 2026-11-17, which also fixes the section
      order) or, in older files, a `### Sources` in each block. Where a block
      cites by marker (`[i1]`, `[c1]`, `[t1]`), every marker resolves to a
      source entry, every entry is cited and listed in first-citation order,
      every marker carries its section's letter, and no URL sits in Key
      facts. No pending markers outside role-classify's sections.
  I2  Session log completeness: every Metadata field line present, the
      required ones non-empty, dates well-formed (Research Completed Date may
      be pending until the user approves; JD Cleaned Date may not be
      pending, and is absent from logs older than 2026-12-04). No other pending markers outside
      role-classify's sections.
  I3  Cross-file consistency: company, role, and APP-NNN match between the
      two files.

Output: one `<ID>  PASS|FAIL  <detail>` line per check, then a RESULT
line. Exit 0 when all pass, 1 otherwise.

Author  : Jason Delosh
Created : 2026-07-14
Project : career
Usage   : python scripts/role_research_qc.py check --folder <app_folder>
Depends : pyyaml (via _config)
"""

import argparse
import os
import re
import sys

import _config
import _util


# ---------------------------------------------------------------------------
# Constants: artifact structure
# ---------------------------------------------------------------------------

# Research file: the three research blocks, each with these H3 subsections
# (sources are checked separately: one end list, or a `### Sources` in older files).
RESEARCH_BLOCKS = ['Industry', 'Company', 'Title']  # reading order since 2026-11-17
BLOCK_SUBSECTIONS = ['Summary', 'Key facts']

# '## Title' was '## Role' until 2026-11-17; earlier files keep the old name.
LEGACY_HEADINGS = {'Title': 'Role'}

# Session log Metadata: fields that must be present AND non-empty. Comms
# file/source must be present but may be blank (no comms ingested). Role Level
# and Industry must be present but are filled later, by role-classify.
METADATA_REQUIRED = ['APP-NNN', 'Company', 'Role',
                     'Session Start Date', 'Research Completed Date',
                     'JD file', 'JD source']
METADATA_OPTIONAL = ['Comms file', 'Comms source', 'Role Level', 'Industry']

# Metadata date fields that must be YYYY-MM-DD.
DATE_FIELDS = ['Session Start Date', 'JD Cleaned Date', 'Research Completed Date']

# The research-completed date stays pending until the user approves the
# research (2026-11-19), and these checks run before approval, so it may be
# pending; a value that is not pending must still be a date.
_COMPLETED_LINE_RE = re.compile(r'(?m)^- Research Completed Date:.*$')
PENDING = '_(pending)_'

# What role-classify fills after role-research hands off: whole sections, and
# metadata lines. Their pending markers are not role-research's to clear.
CLASSIFY_SECTIONS = ['Axis Classification', 'Axis Gaps']
_CLASSIFY_META_RE = re.compile(r'(?m)^- (?:Role Level|Industry):.*$')

# Pending markers and unfilled template tokens.
_PENDING_RE = re.compile(r'_\(pending\)_|\{\{[a-z_]+\}\}')

# Regex: a URL, for the Sources subsection check.
_URL_RE = re.compile(r'https?://\S+')

# Citation markers (2026-11-17): a Key fact cites `[c3]`, entry c3 of its
# section's Sources list (`- [c3] <URL>`); the letter is the section's initial.
# `[JD]` cites the job description. Files written before then carry inline
# URLs instead and are checked only for a URL in Sources.
BLOCK_PREFIX = {'Industry': 'i', 'Company': 'c', 'Title': 't'}
_MARKER_RE = re.compile(r'\[([a-z])(\d+)\]')
_SOURCE_ENTRY_RE = re.compile(r'^- \[([a-z])(\d+)\] https?://\S+\s*$')


# ---------------------------------------------------------------------------
# Parsing helpers
# ---------------------------------------------------------------------------

def research_heading(text, block):
    """Return the heading a research block carries in this file (current or older name)."""
    old = LEGACY_HEADINGS.get(block)
    if old and not re.search(rf'(?m)^## {block}[ \t]*$', text) and re.search(rf'(?m)^## {old}[ \t]*$', text):
        return old
    return block


def _section_body(text, heading, depth=2):
    """Return the body of a `## `/`### ` section, or None if absent."""
    marker = '#' * depth + ' ' + heading
    lines = text.split('\n')
    start = None
    for i, line in enumerate(lines):
        if line.strip() == marker:
            start = i + 1
            break
    if start is None:
        return None
    end = len(lines)
    for j in range(start, len(lines)):
        m = re.match(r'^(#+)\s', lines[j])
        if m and len(m.group(1)) <= depth:
            end = j
            break
    return '\n'.join(lines[start:end]).strip()


def _metadata_fields(log_text):
    """Return {label: value} from the session log's ## Metadata section."""
    body = _section_body(log_text, 'Metadata')
    if body is None:
        return None
    fields = {}
    for line in body.split('\n'):
        m = re.match(r'^- (.+?):\s*(.*)$', line)
        if m:
            fields[m.group(1).strip()] = m.group(2).strip()
    return fields


def _outside_classify(text):
    """Return text with role-classify's sections and metadata lines removed.

    Used only for the pending-marker scan: those parts are legitimately pending
    when role-research hands off.
    """
    for heading in CLASSIFY_SECTIONS:
        text = re.sub(rf'(?ms)^## {re.escape(heading)}[ \t]*\n.*?(?=^## |\Z)', '', text)
    return _CLASSIFY_META_RE.sub('', text)


def _h1_company_role(text, prefix):
    """Parse `# <prefix>: <company> | <role>` from a file's H1, or None."""
    m = re.match(rf'^# {re.escape(prefix)}:\s*(.+?)\s*\|\s*(.+?)\s*$', text.split('\n')[0])
    return (m.group(1), m.group(2)) if m else None


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def _citation_problems(block, body, source_text):
    """Return citation problems for one research block (part of I1).

    `source_text` is the block's own Sources subsection (older layout) or its
    lines from the file's `## Sources` list. A block is in the marker style
    when any of those lines is a `- [x1] <URL>` entry; an older block with
    inline URLs is left to the plain URL check.
    """
    facts = _section_body(body, 'Key facts', depth=3) or ''
    summary = _section_body(body, 'Summary', depth=3) or ''
    sources = source_text.split('\n')
    if not any(_SOURCE_ENTRY_RE.match(line) for line in sources):
        return []
    prefix = BLOCK_PREFIX[block]
    problems = []
    entries = []
    for line in filter(str.strip, sources):
        m = _SOURCE_ENTRY_RE.match(line)
        if not m:
            problems.append(f'`## {block}` Sources line is not `- [{prefix}N] <URL>`: {line.strip()[:60]}')
        else:
            entries.append(m.group(1) + m.group(2))
    cited = [a + n for a, n in _MARKER_RE.findall(summary + '\n' + facts)]
    wrong = sorted({c for c in cited + entries if not c.startswith(prefix)})
    if wrong:
        problems.append(f'`## {block}` cites another section\'s sources: {", ".join(wrong)}')
    dangling = sorted(set(cited) - set(entries))
    if dangling:
        problems.append(f'`## {block}` markers that do not resolve to a Sources entry: {", ".join(dangling)}')
    unused = [e for e in entries if e not in cited]
    if unused:
        problems.append(f'`## {block}` Sources entries never cited: {", ".join(unused)}')
    first_cited = list(dict.fromkeys(c for c in cited if c in entries))
    if [e for e in entries if e in first_cited] != first_cited:
        problems.append(f'`## {block}` Sources not listed in citation order: '
                        f'listed {", ".join(entries)}, first cited {", ".join(first_cited)}')
    if _URL_RE.search(facts):
        problems.append(f'`## {block}` URL in Key facts; cite it as a marker and list it once in Sources')
    return problems


def check_research(research_text, findings):
    """I1: research file structure, block subsections, sources."""
    problems = []
    if _h1_company_role(research_text, 'Research') is None:
        problems.append('H1 is not `# Research: <company> | <role>`')
    m = re.search(r'^\*\*APP-NNN:\*\*\s*(.+)$', research_text, re.MULTILINE)
    if not m or not m.group(1).strip():
        problems.append('missing or empty **APP-NNN:** line')
    # Since 2026-11-17 the sources sit in one `## Sources` list at the end of
    # the file; older files carry a `### Sources` inside each block.
    file_sources = _section_body(research_text, 'Sources')
    current = {old: new for new, old in LEGACY_HEADINGS.items()}
    if file_sources is not None:
        order = [current.get(h, h) for h in re.findall(r'(?m)^## (.+?)\s*$', research_text)]
        order = [h for h in order if h in RESEARCH_BLOCKS]
        if order != RESEARCH_BLOCKS:
            problems.append(f'sections out of order: {", ".join(order)} (expected {", ".join(RESEARCH_BLOCKS)})')
    for block in RESEARCH_BLOCKS:
        body = _section_body(research_text, research_heading(research_text, block))
        if body is None:
            problems.append(f'missing `## {block}` section')
            continue
        for sub in BLOCK_SUBSECTIONS:
            if not _section_body(body, sub, depth=3):
                problems.append(f'`## {block}` missing or empty `### {sub}`')
        own = _section_body(body, 'Sources', depth=3)
        if own is not None or file_sources is None:
            source_text = own or ''
        else:
            prefix = BLOCK_PREFIX[block]
            source_text = '\n'.join(ln for ln in file_sources.split('\n')
                                    if (m := _SOURCE_ENTRY_RE.match(ln.strip())) and m.group(1) == prefix)
            cites_own = any(letter == prefix for letter, _n in _MARKER_RE.findall(body))
            marker_list = any(_SOURCE_ENTRY_RE.match(ln.strip()) for ln in file_sources.split('\n'))
            if not source_text and not cites_own and not marker_list and _URL_RE.search(file_sources):
                # An older inline-URL block moved into the file list carries no
                # markers. A block that cites its own markers, or a file whose
                # list uses markers, is checked as marker style (2026-12-09).
                source_text = None
        if source_text == '':
            problems.append(f'`## {block}` has no sources')
        elif source_text is not None and not _URL_RE.search(source_text):
            problems.append(f'`## {block}` Sources carries no URL')
        elif source_text is not None:
            problems += _citation_problems(block, body, source_text)
    if _PENDING_RE.search(_outside_classify(research_text)):
        problems.append('pending markers or unfilled template tokens remain')
    findings.append(('I1', not problems, '; '.join(problems) or 'research file complete'))


def check_session_log(log_text, meta, findings):
    """I2: metadata fields and date form."""
    problems = []
    if meta is None:
        findings.append(('I2', False, 'session log has no ## Metadata section'))
        return
    for field in METADATA_REQUIRED:
        if not meta.get(field):
            problems.append(f'metadata field {field!r} missing or empty')
    for field in METADATA_OPTIONAL:
        if field not in meta:
            problems.append(f'metadata field {field!r} line missing')
    for field in DATE_FIELDS:
        value = meta.get(field, '')
        if value and value != PENDING and not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            problems.append(f'{field} malformed: {value!r}')
    if _PENDING_RE.search(_COMPLETED_LINE_RE.sub('', _outside_classify(log_text))):
        problems.append('pending markers or unfilled template tokens remain')
    findings.append(('I2', not problems, '; '.join(problems) or 'session log complete'))


def check_consistency(research_text, meta, findings):
    """I3: company/role/APP-NNN equality across files."""
    problems = []
    if meta is None:
        findings.append(('I3', False, 'session log has no ## Metadata section'))
        return
    h1 = _h1_company_role(research_text, 'Research')
    if h1 is None:
        problems.append('research H1 unparseable; company/role comparison skipped')
    else:
        if meta.get('Company', '') != h1[0]:
            problems.append(f"company diverges: session log {meta.get('Company')!r} vs research {h1[0]!r}")
        if meta.get('Role', '') != h1[1]:
            problems.append(f"role diverges: session log {meta.get('Role')!r} vs research {h1[1]!r}")
    m = re.search(r'^\*\*APP-NNN:\*\*\s*(\S+)', research_text, re.MULTILINE)
    if m and meta.get('APP-NNN', '') != m.group(1):
        problems.append(f"APP-NNN diverges: session log {meta.get('APP-NNN')!r} vs research {m.group(1)!r}")
    findings.append(('I3', not problems, '; '.join(problems) or 'cross-file fields consistent'))


# ---------------------------------------------------------------------------
# Command: check
# ---------------------------------------------------------------------------

def cmd_check(args, repo_root, cfg):
    """Run all checks against one application folder; print report; return exit code."""
    fn = cfg['filenames']
    app_folder = args.folder

    research_text = _read(os.path.join(app_folder, fn['research_file']))
    log_text = _read(os.path.join(app_folder, fn['session_log_file']))
    if research_text is None or log_text is None:
        missing = fn['research_file'] if research_text is None else fn['session_log_file']
        print(f'FATAL  {missing} not found in {app_folder}')
        return 1

    meta = _metadata_fields(log_text)

    findings = []
    check_research(research_text, findings)
    check_session_log(log_text, meta, findings)
    check_consistency(research_text, meta, findings)

    failed = [f for f in findings if not f[1]]
    for check, ok, detail in findings:
        print(f"{check}  {'PASS' if ok else 'FAIL'}  {detail}")
    print(f"RESULT  {'PASS' if not failed else 'FAIL'}  "
          f"{len(findings) - len(failed)}/{len(findings)} checks passed")
    return 0 if not failed else 1


def _read(path):
    """Read a file, or return None if it does not exist."""
    if not os.path.isfile(path):
        return None
    return _util.read(path)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description='Deterministic QC for role-research artifacts.')
    sub = parser.add_subparsers(dest='command', required=True)
    p_check = sub.add_parser('check', help='validate one application folder')
    p_check.add_argument('--folder', required=True,
                         help='absolute path to the application folder')
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding='utf-8')
    repo_root, cfg = _config.load()
    if args.command == 'check':
        sys.exit(cmd_check(args, repo_root, cfg))


if __name__ == '__main__':
    main()
