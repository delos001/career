#!/usr/bin/env python3
"""
research_file.py - write and read an application's research file

Research is run by three agents, one per subject, for whichever skill needs
it (GitHub #105, decided 2026-12-10). Each run writes a draft in the scratch
folder; once the draft passes its checks, this script adds it to the one
research file, research.md, so later steps read one file and never a draft.

research.md is organized by subject: Industry, Company, Position, then one
Sources list. Under each subject, one '### ' entry per research run, headed
with the skill it was run for (and its topic and label, where it has them),
and dated with the agent that wrote it:

    ## Company

    ### role-classify
    **Added:** 2026-12-10 by company-research

    #### Summary
    ...

    #### Key facts
    - <fact> [c1]

A rerun for the same skill, topic and label replaces its entry; entries for
other skills are left alone. Each subject numbers its sources across all its
entries (Industry [i1], Company [c1], Position [j1]), in first-citation order; a
page already listed keeps its number, and a source no entry cites any more is
dropped.

A draft's '### Replaces' lists older facts it supersedes (rules/research/
shared.md, Conflicting facts). Each must appear in the subject's entries
exactly as written; the script marks it '(replaced <date> by <entry>)' and
keeps it, so the change stays traceable.

  add       Add one checked draft to research.md (creating the file from the
            template on the first add). The entry's identity comes from
            --subject, --skill, --topic and --label; the draft path is derived
            from them (see draft_paths), as every research script does.
  layout    Renumber research.md's sources after a hand edit.
  status    Print, for each subject a skill researches, whether its entry is
            added, drafted but not added, or missing, then the approval date.
  complete  Write the session log's Research Completed Date once the user
            approves role-classify's research.
  convert   Rewrite a research file in the 2026-11-17 layout (Industry,
            Company, Title, end Sources) into this one, its three blocks
            becoming role-classify entries added by the role-research skill
            (Title becomes Position, its [t] markers [j]).
            Older layouts are refused.

Files in the layouts before 2026-12-10 are still read (subject_summaries)
but never written to; convert one first.

Author    : Jason Delosh
Created   : 2026-12-10
Project   : career
Usage     : python scripts/research_file.py add --folder ... --subject company --skill role-classify
                [--topic ...] [--label ...] --date YYYY-MM-DD
            python scripts/research_file.py layout --folder ...
            python scripts/research_file.py status --folder ... --skill role-classify
            python scripts/research_file.py complete --folder ... --date YYYY-MM-DD
            python scripts/research_file.py convert --folder ...
Depends   : pyyaml (via _config)
"""

import argparse
import os
import re
import sys

import _config
import _util
import research_rules
from _artifact_parse import PENDING, _metadata_fields, _section_body


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Subjects in reading order (widest first), with each one's citation letter
# and agent. Position is the job opening as a whole; it is not called Role,
# which in this repo means the candidate's own roles (RL records), and not
# Title, which is narrower than what it holds (2026-12-10). Its letter is j
# (job) because p marks the prep sources of files from 2026-11-17 to
# 2026-12-10, which the renumbering must leave alone.
SUBJECTS = {'Industry': 'i', 'Company': 'c', 'Position': 'j'}
AGENTS = {'Industry': 'industry-research', 'Company': 'company-research', 'Position': 'position-research'}

# Subsections of a draft and of an entry.
DRAFT_PARTS = ('Summary', 'Key facts', 'Replaces', 'Sources')

_MARKER_RE = re.compile(r'\[([a-z])(\d+)\]')
_SOURCE_RE = re.compile(r'^- \[([a-z])(\d+)\] (https?://\S+)\s*$')
_DATE_RE = re.compile(r'\d{4}-\d{2}-\d{2}')

# Headings of the layouts before 2026-12-10: a subject section holding these
# directly is an old block, not entries.
_OLD_BLOCK_PARTS = {'Summary', 'Key facts', 'Sources'}


def subject_of(name):
    """Return the section name for a subject given in any case ('company' -> 'Company')."""
    for subject in SUBJECTS:
        if subject.lower() == name.lower():
            return subject
    raise ValueError(f'unknown subject {name!r}; subjects are {", ".join(s.lower() for s in SUBJECTS)}')


# ---------------------------------------------------------------------------
# Names
# One place derives an entry's heading and its scratch files, so the dispatch,
# check and add scripts all agree on them.
# ---------------------------------------------------------------------------

def entry_heading(skill, topic=None, label=None):
    """Return an entry's heading: the skill, then ': topic', then ' (label)'."""
    return skill + (f': {topic}' if topic else '') + (f' ({label})' if label else '')


def _slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def draft_paths(folder, cfg, subject, skill, topic=None, label=None):
    """Return the scratch paths of one research run: draft, evidence, rules, report."""
    parts = ['research', subject_of(subject).lower(), skill] + ([topic] if topic else []) + \
            ([_slug(label)] if label else [])
    stem = os.path.join(folder, cfg['filenames']['scratch_subdir'], '_'.join(parts))
    return {'draft': stem + '.md', 'evidence': stem + '_evidence.md',
            'rules': stem + '_rules.md', 'report': stem + '_evidence_report.md',
            'context': stem + '_research.md'}


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def _h2_parts(text):
    """Return (header, [(heading, body)]) for a file's '## ' sections."""
    header, *parts = re.split(r'(?m)^(?=## )', text)
    return header.rstrip(), [(p.split('\n', 1)[0][3:].strip(), p.split('\n', 1)[1] if '\n' in p else '')
                             for p in parts]


def _h3_parts(body):
    """Return (opening, [(heading, body)]) for a section's '### ' parts."""
    opening, *parts = re.split(r'(?m)^(?=### )', body)
    return opening.strip(), [(p.split('\n', 1)[0][4:].strip(), (p.split('\n', 1)[1] if '\n' in p else '').strip())
                             for p in parts]


def is_current(text):
    """True when research.md is in this layout: subject sections holding entries, no '## Title'."""
    _, parts = _h2_parts(text)
    headings = [h for h, _ in parts]
    if 'Title' in headings or any(s not in headings for s in SUBJECTS):
        return False
    for heading, body in parts:
        if heading not in SUBJECTS:
            continue
        opening, subs = _h3_parts(body)
        # An entry section holds only entries, or its placeholder; text before
        # the first entry, or a Summary/Key facts/Sources part, is an old block.
        if (opening and opening != _placeholder(heading)) or any(h in _OLD_BLOCK_PARTS for h, _ in subs):
            return False
    return True


def parse(text):
    """Return (header, {subject: [(entry heading, entry body)]}, [(other heading, body)], [source lines])."""
    header, parts = _h2_parts(text)
    subjects = {s: [] for s in SUBJECTS}
    others, sources = [], []
    for heading, body in parts:
        if heading in SUBJECTS:
            subjects[heading] = _h3_parts(body)[1]
        elif heading == 'Sources':
            sources = [ln.strip() for ln in body.split('\n') if ln.strip()]
        else:
            others.append((heading, body.strip()))
    return header, subjects, others, sources


def without_entry(text, subject, heading):
    """Return research.md text without one entry, or None when the file has no such entry.

    A rerun replaces its own entry, so its agent must not read that entry: told
    to skip facts the file already holds, it would write a draft missing them,
    and add would then drop them (found 2026-12-11).
    """
    if not is_current(text):
        return None
    header, subjects, others, sources = parse(text)
    subject = subject_of(subject)
    if not any(h == heading for h, _ in subjects[subject]):
        return None
    subjects[subject] = [(h, b) for h, b in subjects[subject] if h != heading]
    return render(header, subjects, others, sources)


# ---------------------------------------------------------------------------
# Summary claims
# A draft's Summary claims end with the numbers of the Key facts they restate,
# '(facts 2, 5)', so a script can hold each claim to its facts' qualifiers;
# add turns the numbers into the facts' markers (2026-12-11: Summaries kept
# saying more than their facts, in every subject of the test).
# ---------------------------------------------------------------------------

FACT_REF_RE = re.compile(r'\s*\(facts? (\d+(?:\s*,\s*\d+)*)\)')
_ANY_MARKER_RE = re.compile(r'\[(?:[a-z]\d+|JD|user)\]')
# Words that say the same qualifier; the rules name the first of each pair.
_QUALIFIER_SYNONYMS = {'single source': ('single source', 'one source')}


def qualifiers(repo_root):
    """Return the qualifier list rules/research/shared.md gives on its 'Qualifiers:' line."""
    text = _util.read(os.path.join(repo_root, 'rules', 'research', 'shared.md'))
    m = re.search(r'(?m)^- Qualifiers: (.+?)\.?$', text)
    if not m:
        raise ValueError('rules/research/shared.md has no "- Qualifiers:" line')
    return [q.strip().lower() for q in m.group(1).split(',') if q.strip()]


def _has_qualifier(text, qualifier):
    text = text.lower()
    return any(w in text for w in _QUALIFIER_SYNONYMS.get(qualifier, (qualifier,)))


def summary_claims(summary):
    """Return ([(claim text, [fact numbers])], text after the last claim)."""
    claims, start = [], 0
    for m in FACT_REF_RE.finditer(summary):
        text, end = summary[start:m.start()].strip(), m.end()
        # 'Claim (facts 2).' as well as 'Claim. (facts 2)': the stop goes with the claim.
        if summary[end:end + 1] in ('.', ';'):
            text, end = text + summary[end], end + 1
        claims.append((text, [int(n) for n in re.split(r'\s*,\s*', m.group(1))]))
        start = end
    return claims, summary[start:].strip()


def summary_problems(summary, facts, quals):
    """Return a problem line for each Summary claim that names no fact, a missing fact, or drops a qualifier."""
    claims, rest = summary_claims(summary)
    problems = []
    if rest.strip(' .'):
        problems.append(f'a Summary claim names no Key fact: "{rest[:60]}"')
    for text, numbers in claims:
        bad = [n for n in numbers if not 1 <= n <= len(facts)]
        if bad:
            problems.append(f'a Summary claim names a fact that does not exist ({", ".join(map(str, bad))}): "{text[-60:]}"')
            continue
        for q in quals:
            sources = [n for n in numbers if _has_qualifier(facts[n - 1], q)]
            if sources and not _has_qualifier(text, q):
                problems.append(f'add "{q}" to the Summary claim ending "{text[-60:]}" (fact {sources[0]} carries it)')
    return problems


def summary_with_markers(summary, facts):
    """Return the Summary with each '(facts N)' replaced by those facts' markers it does not already carry."""
    claims, rest = summary_claims(summary)
    out = []
    for text, numbers in claims:
        have = set(_ANY_MARKER_RE.findall(text))
        add = []
        for n in numbers:
            for marker in _ANY_MARKER_RE.findall(facts[n - 1]) if 1 <= n <= len(facts) else []:
                if marker not in have and marker not in add:
                    add.append(marker)
        end = re.search(r'[.;:!?]$', text)
        body, stop = (text[:-1], text[-1]) if end else (text, '')
        out.append((body + (' ' + ''.join(add) if add else '') + stop).strip())
    return ' '.join(out + ([rest] if rest else []))


def parse_draft(text):
    """Return {part: body} for a draft's '### ' parts; raise on an unknown part."""
    _, parts = _h3_parts(text)
    out = {}
    for heading, body in parts:
        if heading not in DRAFT_PARTS:
            raise ValueError(f'the draft has a part this script does not know: ### {heading}')
        out[heading] = body
    return out


def bullets(body):
    """Return a part's '- ' lines without the dash."""
    return [ln[2:].strip() for ln in (body or '').split('\n') if ln.startswith('- ')]


# ---------------------------------------------------------------------------
# Rendering and source numbering
# ---------------------------------------------------------------------------

def _placeholder(subject):
    return f'No {subject.lower()} research yet.'


def _renumber(subjects, sources):
    """Return (subjects, source lines) with each subject's sources numbered by first citation.

    A source no entry cites is dropped. Lines of no subject (older [pN]
    entries, plain URLs) are kept after the subjects' lines.
    """
    urls = {}
    for line in sources:
        m = _SOURCE_RE.match(line)
        if m:
            urls[(m.group(1), m.group(2))] = m.group(3)
    out_lines = []
    for subject, letter in SUBJECTS.items():
        order = []
        for _, body in subjects[subject]:
            for lt, num in _MARKER_RE.findall(body):
                if lt == letter and (lt, num) in urls and num not in order:
                    order.append(num)
        new = {old: str(i) for i, old in enumerate(order, 1)}

        def sub(m, letter=letter, new=new):
            return f'[{letter}{new[m.group(2)]}]' if m.group(1) == letter and m.group(2) in new else m.group(0)

        subjects[subject] = [(h, _MARKER_RE.sub(sub, body)) for h, body in subjects[subject]]
        out_lines += [f'- [{letter}{new[old]}] {urls[(letter, old)]}' for old in order]
    out_lines += [ln for ln in sources if not (_SOURCE_RE.match(ln) and _SOURCE_RE.match(ln).group(1) in SUBJECTS.values())]
    return subjects, out_lines


def render(header, subjects, others, sources):
    """Return research.md text in reading order with the sources renumbered."""
    subjects, sources = _renumber(subjects, sources)
    parts = [header]
    for subject in SUBJECTS:
        entries = subjects[subject]
        body = '\n\n'.join(f'### {h}\n{b}' for h, b in entries) if entries else _placeholder(subject)
        parts.append(f'## {subject}\n\n{body}')
    parts += [f'## {h}\n\n{b}' for h, b in others]
    parts.append('## Sources\n\n' + '\n'.join(sources))
    return '\n\n'.join(parts).rstrip() + '\n'


# ---------------------------------------------------------------------------
# Adding a draft
# ---------------------------------------------------------------------------

def add_entry(text, subject, heading, draft_text, date, agent):
    """Return research.md text with one draft added as an entry; raise on a bad draft."""
    header, subjects, others, sources = parse(text)
    letter = SUBJECTS[subject]
    draft = parse_draft(draft_text)
    for part in ('Summary', 'Key facts', 'Sources'):
        if not (draft.get(part) or '').strip():
            raise ValueError(f'the draft has no ### {part}')

    # Draft sources take the number a page already has in this subject, or the next free one.
    listed = {}
    for line in sources:
        m = _SOURCE_RE.match(line)
        if m and m.group(1) == letter:
            listed[m.group(3)] = int(m.group(2))
    mapping, next_n = {}, max(listed.values(), default=0) + 1
    for line in draft['Sources'].split('\n'):
        if not line.strip():
            continue
        m = _SOURCE_RE.match(line.strip())
        if not m or m.group(1) != letter:
            raise ValueError(f'draft Sources line is not "- [{letter}N] <URL>": {line.strip()[:70]}')
        url = m.group(3)
        if url not in listed:
            listed[url] = next_n
            sources.append(f'- [{letter}{next_n}] {url}')
            next_n += 1
        mapping[m.group(2)] = str(listed[url])

    def sub(m):
        if m.group(1) != letter or m.group(2) not in mapping:
            raise ValueError(f'draft marker {m.group(0)} has no Sources line')
        return f'[{letter}{mapping[m.group(2)]}]'

    summary = _MARKER_RE.sub(sub, summary_with_markers(draft['Summary'].strip(), bullets(draft['Key facts'])))
    facts = _MARKER_RE.sub(sub, draft['Key facts'].strip())

    # Superseded facts are marked, not deleted, so the change stays traceable.
    entries = [(h, b) for h, b in subjects[subject] if h != heading]
    for old in bullets(draft.get('Replaces')):
        target = f'- {old}'
        hits = [i for i, (_, b) in enumerate(entries) if target in b.split('\n')]
        if not hits:
            raise ValueError(f'a Replaces fact is not in the {subject} entries as written: {old[:80]}')
        i = hits[0]
        h, b = entries[i]
        lines = [ln + f' (replaced {date} by {heading})' if ln == target else ln for ln in b.split('\n')]
        entries[i] = (h, '\n'.join(lines))

    body = f'**Added:** {date} by {agent}\n\n#### Summary\n{summary}\n\n#### Key facts\n{facts}'
    old_index = next((i for i, (h, _) in enumerate(subjects[subject]) if h == heading), None)
    if old_index is None:
        entries.append((heading, body))
    else:
        # A rerun keeps its entry's place.
        entries.insert(min(old_index, len(entries)), (heading, body))
    subjects[subject] = entries
    return render(header, subjects, others, sources)


def _new_file(repo_root, cfg, meta):
    """Return a new research.md rendered from the template."""
    templates_dir = os.path.join(repo_root, cfg['paths']['templates'])
    skeleton = _util.skeleton(templates_dir, cfg['filenames']['research_file_template'])
    return _util.fill(skeleton, {'company': meta['Company'], 'role': meta['Role'], 'app_id': meta['APP-NNN']})


def _session_meta(folder, cfg):
    log = os.path.join(folder, cfg['filenames']['session_log_file'])
    if not os.path.isfile(log):
        raise FileNotFoundError(f'session log not found (run role-intake first): {log}')
    meta = _metadata_fields(_util.read(log)) or {}
    for field in ('APP-NNN', 'Company', 'Role'):
        if not meta.get(field):
            raise ValueError(f'session log has no {field} value: {log}')
    return log, meta


def cmd_add(args, repo_root, cfg):
    subject = subject_of(args.subject)
    if not _DATE_RE.fullmatch(args.date):
        raise ValueError(f'--date must be YYYY-MM-DD: {args.date!r}')
    research = os.path.join(args.folder, cfg['filenames']['research_file'])
    log, meta = _session_meta(args.folder, cfg)
    text = _util.read(research) if os.path.isfile(research) else _new_file(repo_root, cfg, meta)
    if not is_current(text):
        raise ValueError(f'{research} is in a layout from before 2026-12-10; run convert first')
    paths = draft_paths(args.folder, cfg, subject, args.skill, args.topic, args.label)
    if not os.path.isfile(paths['draft']):
        raise FileNotFoundError(f'draft not found: {paths["draft"]}')
    heading = entry_heading(args.skill, args.topic, args.label)
    _util.write(research, add_entry(text, subject, heading, _util.read(paths['draft']), args.date, AGENTS[subject]))
    # New research for role-classify is not approved research.
    if args.skill == 'role-classify':
        _set_completed(log, PENDING)
    print(research)


# ---------------------------------------------------------------------------
# Reading (for later steps)
# ---------------------------------------------------------------------------

def subject_summaries(text, subject):
    """Return [(entry heading, summary)] for one subject, in either layout.

    An older file's block (its title section is '## Title', or '## Role' before
    2026-11-17) gives one item with an empty heading: its '### Summary', or the
    whole block when it has none.
    """
    subject = subject_of(subject)
    if is_current(text):
        _, subjects, _, _ = parse(text)
        return [(h, (_section_body(b, 'Summary', depth=4) or '').strip()) for h, b in subjects[subject]]
    names = ['Title', 'Role'] if subject == 'Position' else [subject]
    for name in names:
        body = _section_body(text, name)
        if body is not None:
            return [('', (_section_body(body, 'Summary', depth=3) or body).strip())]
    return []


# ---------------------------------------------------------------------------
# Approval date (session log)
# ---------------------------------------------------------------------------

def _set_completed(session_log, value):
    """Write `value` as the session log's Research Completed Date, adding the line if absent."""
    line = f'- Research Completed Date: {value}'
    text = _util.read(session_log)
    new, count = re.subn(r'(?m)^- Research Completed Date:.*$', lambda _m: line, text, count=1)
    if not count:
        # Regex: the Metadata heading and its run of '- ' lines; the new line goes last.
        new, count = re.subn(r'(?m)^(## Metadata[ \t]*\n(?:[ \t]*\n|- .*\n)*- .*)$',
                             lambda m: m.group(1) + '\n' + line, text, count=1)
    if not count:
        raise ValueError(f'the session log has no Metadata list to add the research date to: {session_log}')
    _util.write(session_log, new)


def cmd_complete(args, repo_root, cfg):
    if not _DATE_RE.fullmatch(args.date):
        raise ValueError(f'--date must be YYYY-MM-DD: {args.date!r}')
    research = os.path.join(args.folder, cfg['filenames']['research_file'])
    if not os.path.isfile(research):
        raise FileNotFoundError(f'research file not found: {research}')
    log, _ = _session_meta(args.folder, cfg)
    _set_completed(log, args.date)
    print(log)


# ---------------------------------------------------------------------------
# Status (resume check)
# ---------------------------------------------------------------------------

def cmd_status(args, repo_root, cfg):
    """Print '<subject>: added|drafted|missing' for each subject the skill researches, then the approval."""
    research = os.path.join(args.folder, cfg['filenames']['research_file'])
    text = _util.read(research) if os.path.isfile(research) else None
    if text is not None and not is_current(text):
        print('old-layout')
        return
    subjects = parse(text)[1] if text else {s: [] for s in SUBJECTS}
    wanted = [s for s in SUBJECTS if any(args.skill in skills for skills, _ in research_rules.sections(
        research_rules.load_subject(repo_root, cfg, s.lower()))[1])]
    for subject in wanted:
        draft = draft_paths(args.folder, cfg, subject, args.skill)['draft']
        added = any(h == args.skill for h, _ in subjects[subject])
        newer = os.path.isfile(draft) and (not added or os.path.getmtime(draft) > os.path.getmtime(research))
        print(f'{subject.lower()}: {"drafted" if newer else "added" if added else "missing"}')
    _, meta = _session_meta(args.folder, cfg)
    print(f'approval: {meta.get("Research Completed Date") or PENDING}')


# ---------------------------------------------------------------------------
# Layout and convert
# ---------------------------------------------------------------------------

def cmd_layout(args, repo_root, cfg):
    research = os.path.join(args.folder, cfg['filenames']['research_file'])
    text = _util.read(research)
    if not is_current(text):
        raise ValueError(f'{research} is in a layout from before 2026-12-10; run convert first')
    _util.write(research, render(*parse(text)))
    log, _ = _session_meta(args.folder, cfg)
    # A hand-edited file is not approved research.
    _set_completed(log, PENDING)
    print(research)


def convert(text, added):
    """Return a 2026-11-17-layout research file rewritten into this layout; raise on an older one."""
    header, parts = _h2_parts(text)
    named = dict(parts)
    title = 'Title' if 'Title' in named else 'Role'
    if 'Sources' not in named or any(s not in named for s in ('Industry', 'Company', title)):
        raise ValueError('only a file with Industry, Company and Title sections and one end Sources list '
                         'can be converted')
    subjects = {s: [] for s in SUBJECTS}
    for subject, old, old_letter in (('Industry', 'Industry', 'i'), ('Company', 'Company', 'c'), ('Position', title, 't')):
        opening, subs = _h3_parts(named[old])
        if opening or [h for h, _ in subs] != ['Summary', 'Key facts']:
            raise ValueError(f'the {old} section is not just Summary and Key facts; convert it by hand')
        body = dict(subs)
        new_letter = SUBJECTS[subject]
        block = (f'**Added:** {added} by the role-research skill\n\n#### Summary\n{body["Summary"]}\n\n'
                 f'#### Key facts\n{body["Key facts"]}')
        block = re.sub(rf'\[{old_letter}(\d+)\]', lambda m: f'[{new_letter}{m.group(1)}]', block)
        # The old blocks were researched for classification, so they become
        # role-classify's entries and its resume check finds them.
        subjects[subject] = [('role-classify', block)]
    sources = []
    for line in named['Sources'].split('\n'):
        line = line.strip()
        if line.startswith('- [t'):
            line = '- [j' + line[4:]
        if line:
            sources.append(line)
    others = [(h, b.strip()) for h, b in parts if h not in ('Industry', 'Company', title, 'Sources')]
    # An empty Interview prep section has nothing to keep.
    others = [(h, b) for h, b in others if not (h == 'Interview prep' and b == 'No interview prep research yet.')]
    return render(header, subjects, others, sources)


def cmd_convert(args, repo_root, cfg):
    research = os.path.join(args.folder, cfg['filenames']['research_file'])
    text = _util.read(research)
    if is_current(text):
        print(f'already current: {research}')
        return
    _, meta = _session_meta(args.folder, cfg)
    date = meta.get('Research Completed Date', '')
    _util.write(research, convert(text, date if _DATE_RE.fullmatch(date) else 'before 2026-12-10'))
    print(research)


# ---------------------------------------------------------------------------
# Command-line entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="write and read an application's research file")
    sub = parser.add_subparsers(dest='command', required=True)

    p_add = sub.add_parser('add', help='add one checked draft to research.md')
    p_add.add_argument('--folder', required=True, help='the application folder')
    p_add.add_argument('--subject', required=True, help='company, industry or position')
    p_add.add_argument('--skill', required=True, help='the skill the research was run for')
    p_add.add_argument('--topic', default=None, help="the rules section's topic, where it has topics")
    p_add.add_argument('--label', default=None, help='what tells repeated runs of one topic apart (an interviewer name)')
    p_add.add_argument('--date', required=True, help='YYYY-MM-DD')
    p_add.set_defaults(func=cmd_add)

    p_lay = sub.add_parser('layout', help='renumber sources after a hand edit')
    p_lay.add_argument('--folder', required=True)
    p_lay.set_defaults(func=cmd_layout)

    p_sta = sub.add_parser('status', help='per subject: added, drafted or missing; then the approval date')
    p_sta.add_argument('--folder', required=True)
    p_sta.add_argument('--skill', required=True)
    p_sta.set_defaults(func=cmd_status)

    p_com = sub.add_parser('complete', help="write the approval date for role-classify's research")
    p_com.add_argument('--folder', required=True)
    p_com.add_argument('--date', required=True, help='YYYY-MM-DD')
    p_com.set_defaults(func=cmd_complete)

    p_con = sub.add_parser('convert', help='rewrite a 2026-11-17-layout research file into this layout')
    p_con.add_argument('--folder', required=True)
    p_con.set_defaults(func=cmd_convert)

    args = parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        repo_root, cfg = _config.load()
        args.func(args, repo_root, cfg)
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
