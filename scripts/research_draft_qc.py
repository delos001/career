#!/usr/bin/env python3
"""
research_draft_qc.py - structure and citation checks for one research draft

A research agent writes a draft in the scratch folder; this script checks
its structure before the qc-research agent judges its substance, so the agent
never re-checks what a script can (GitHub #105, 2026-12-10). The draft is
found from --subject, --skill, --topic and --label, as every research script
finds it (research_file.draft_paths).

Checks:
  D1  Parts: Summary, Key facts and Sources present and non-empty; no part
      the draft format does not have (rules/research/shared.md, Output).
  D2  Citations: every Sources line is '- [<letter>N] <URL>' with the
      subject's letter; every marker resolves; every source is cited; every
      Key fact cites a source, [JD] or [user]; no URL in Key facts or the
      Summary. Source order is not checked: research_file.py add renumbers.
  D3  Replaces: each fact listed under Replaces appears, exactly as written,
      in the research file's entries for the subject.
  D4  Writing: no em dash.
  D5  Summary: each claim ends with the Key facts it restates, '(facts 2, 5)',
      those facts exist, and the claim keeps every qualifier they carry (the
      list on rules/research/shared.md's 'Qualifiers:' line). A failure names
      the qualifier to add, a hand fix; a claim naming no fact is a rerun.

Output: one '<ID>  PASS|FAIL  <detail>' line per check, then a RESULT line.
Exit 0 when all pass, 1 otherwise.

  log  Record one qc-research round's findings per check in the session log's
       '## Research QC' section, so a check that never catches anything can
       be cut on data (2026-12-09, moved from role_research_assemble.py). The
       check count comes from the agent file.

Author  : Jason Delosh
Created : 2026-12-10
Project : career
Usage   : python scripts/research_draft_qc.py check --folder ... --subject company --skill role-classify
              [--topic ...] [--label ...]
          python scripts/research_draft_qc.py log --folder ... --subject company --skill role-classify
              [--topic ...] [--label ...] --round N --checks 1,3 --date YYYY-MM-DD
Depends : pyyaml (via _config)
"""

import argparse
import os
import re
import sys

import _config
import _util
import research_file as rf


_URL_RE = re.compile(r'https?://\S+')
_CITE_RE = re.compile(r'\[(?:[a-z]\d+|JD|user)\]')


def check_draft(draft_text, subject, research_text, quals=None):
    """Return [(id, ok, detail)] for one draft; quals defaults to the rules' qualifier list."""
    findings = []
    letter = rf.SUBJECTS[subject]

    # D1: parts.
    try:
        parts = rf.parse_draft(draft_text)
        missing = [p for p in ('Summary', 'Key facts', 'Sources') if not (parts.get(p) or '').strip()]
        findings.append(('D1', not missing, f'missing or empty: {", ".join(missing)}' if missing else 'parts present'))
    except ValueError as e:
        parts = {}
        findings.append(('D1', False, str(e)))

    # D2: citations.
    problems = []
    summary, facts_body = parts.get('Summary', ''), parts.get('Key facts', '')
    facts = rf.bullets(facts_body)
    entries = []
    for line in filter(str.strip, parts.get('Sources', '').split('\n')):
        m = rf._SOURCE_RE.match(line.strip())
        if not m or m.group(1) != letter:
            problems.append(f'Sources line is not "- [{letter}N] <URL>": {line.strip()[:60]}')
        else:
            entries.append(m.group(2))
    cited = [n for lt, n in rf._MARKER_RE.findall(summary + '\n' + facts_body) if lt == letter]
    wrong = sorted({lt + n for lt, n in rf._MARKER_RE.findall(summary + '\n' + facts_body) if lt != letter})
    if wrong:
        problems.append(f'markers with another subject\'s letter: {", ".join(wrong)}')
    dangling = sorted(set(cited) - set(entries), key=int)
    if dangling:
        problems.append(f'markers with no Sources line: {", ".join(letter + n for n in dangling)}')
    unused = [n for n in entries if n not in cited]
    if unused:
        problems.append(f'sources never cited: {", ".join(letter + n for n in unused)}')
    uncited = [f for f in facts if not _CITE_RE.search(f) and not f.lower().startswith('no source found')]
    if uncited:
        problems.append(f'Key facts citing nothing: {uncited[0][:60]}' + (f' (+{len(uncited) - 1} more)' if len(uncited) > 1 else ''))
    if _URL_RE.search(summary + '\n' + facts_body):
        problems.append('a URL in the Summary or Key facts; cite it as a marker and list it under Sources')
    findings.append(('D2', not problems, '; '.join(problems) or 'citations resolve'))

    # D3: replaced facts exist in the research file as written.
    replaces = rf.bullets(parts.get('Replaces'))
    if replaces:
        lines = set()
        if research_text and rf.is_current(research_text):
            for _, body in rf.parse(research_text)[1][subject]:
                lines.update(ln[2:] for ln in body.split('\n') if ln.startswith('- '))
        absent = [r for r in replaces if r not in lines]
        findings.append(('D3', not absent, f'not in the {subject} research as written: {absent[0][:70]}' if absent
                         else f'{len(replaces)} replaced fact(s) found'))
    else:
        findings.append(('D3', True, 'nothing replaced'))

    # D4: no em dash.
    findings.append(('D4', '—' not in draft_text, 'em dash found' if '—' in draft_text else 'no em dash'))

    # D5: each Summary claim names the Key facts it restates and keeps their qualifiers.
    if quals is None:
        quals = rf.qualifiers(_config.load()[0])
    problems = rf.summary_problems(summary, facts, quals) if summary.strip() else []
    findings.append(('D5', not problems, '; '.join(problems) or 'Summary claims name their facts and keep their qualifiers'))
    return findings


def cmd_check(args, cfg):
    subject = rf.subject_of(args.subject)
    paths = rf.draft_paths(args.folder, cfg, subject, args.skill, args.topic, args.label)
    if not os.path.isfile(paths['draft']):
        print(f'FATAL  draft not found: {paths["draft"]}')
        return 1
    research = os.path.join(args.folder, cfg['filenames']['research_file'])
    research_text = _util.read(research) if os.path.isfile(research) else None
    findings = check_draft(_util.read(paths['draft']), subject, research_text)
    failed = [f for f in findings if not f[1]]
    for check, ok, detail in findings:
        print(f"{check}  {'PASS' if ok else 'FAIL'}  {detail}")
    print(f"RESULT  {'PASS' if not failed else 'FAIL'}  {len(findings) - len(failed)}/{len(findings)} checks passed")
    return 0 if not failed else 1


# ---------------------------------------------------------------------------
# Subcommand: log
# One line per qc-research round: how many findings each check produced.
# ---------------------------------------------------------------------------

def _qc_check_count(repo_root):
    """Return how many numbered checks qc-research.md lists under '## Checks'."""
    agent = _util.read(os.path.join(repo_root, '.claude', 'agents', 'qc-research.md'))
    checks = re.search(r'(?ms)^## Checks[ \t]*\n(.*?)(?=^## |\Z)', agent)
    count = len(re.findall(r'(?m)^\d+\. \*\*', checks.group(1))) if checks else 0
    if not count:
        raise ValueError('qc-research.md lists no numbered checks under ## Checks')
    return count


def cmd_log(args, repo_root, cfg):
    session_log = os.path.join(args.folder, cfg['filenames']['session_log_file'])
    if not os.path.isfile(session_log):
        raise ValueError(f'session log not found: {session_log}')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', args.date):
        raise ValueError(f'--date must be YYYY-MM-DD: {args.date!r}')
    total = _qc_check_count(repo_root)
    raw = [] if args.checks.strip().lower() == 'none' else [c.strip() for c in args.checks.split(',')]
    if any(not c.isdigit() or not 1 <= int(c) <= total for c in raw):
        raise ValueError(f'--checks takes check numbers 1 to {total}, comma-separated, or none: {args.checks!r}')
    counts = ', '.join(f'check {n}: {raw.count(str(n))}' for n in range(1, total + 1))
    entry = f'{rf.subject_of(args.subject).lower()} for {rf.entry_heading(args.skill, args.topic, args.label)}'
    line = f'- {args.date} {entry} round {args.round}: {counts}'
    text = _util.read(session_log).rstrip('\n')
    section = re.search(r'(?ms)^## Research QC[ \t]*\n.*?(?=^## |\Z)', text)
    if section:
        rest = text[section.end():].lstrip('\n')
        text = (text[:section.start()] + section.group(0).rstrip('\n') + '\n' + line
                + ('\n\n' + rest if rest else ''))
    else:
        text += f'\n\n## Research QC\n\n{line}'
    _util.write(session_log, text.rstrip('\n') + '\n')
    print(line)


def main():
    parser = argparse.ArgumentParser(description='structure and citation checks for one research draft')
    sub = parser.add_subparsers(dest='command', required=True)
    for name, help_text in (('check', 'check one draft'), ('log', "record one qc-research round's findings")):
        p = sub.add_parser(name, help=help_text)
        p.add_argument('--folder', required=True, help='the application folder')
        p.add_argument('--subject', required=True, help='company, industry or position')
        p.add_argument('--skill', required=True)
        p.add_argument('--topic', default=None)
        p.add_argument('--label', default=None)
        if name == 'log':
            p.add_argument('--round', required=True, help='the QC round number')
            p.add_argument('--checks', required=True,
                           help='the check number of each finding, comma-separated (1,1,3), or none')
            p.add_argument('--date', required=True, help='YYYY-MM-DD')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        repo_root, cfg = _config.load()
        if args.command == 'check':
            sys.exit(cmd_check(args, cfg))
        cmd_log(args, repo_root, cfg)
    except ValueError as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
