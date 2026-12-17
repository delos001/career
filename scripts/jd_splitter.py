#!/usr/bin/env python3
"""
jd_splitter.py - break jd.md into numbered units

Reads an application's jd.md and writes <app-folder>/scratch/jd_sentences.md:
the JD as numbered units under their section and subsection headings, so
every later step works from the same fixed breakdown instead of each agent
deciding where one requirement ends and the next begins. Used by jd-extract
Phase 1; the jd-marker agent reads it in Phase 2.

A unit is one sentence (S-046). Each unit carries the jd.md line it came from.
Until 2026-12-14 a sentence was also cut at each semicolon outside brackets
(S-046a, S-046b); a part could lose what it referred to ("examples include
..." in Faro APP-020), and the splitter finds several points in one sentence
by itself, so the cut was dropped. Readers still accept a part letter, so files
written before then still read.

The file is an outline: '## ' section and '### ' subsection headings, then one
'- <Unit ID> (L<line>) <text>' line per unit (2026-11-26; until then a table
per heading). Units the jd-marker agent marked as an employment condition, an
organizational competency or boilerplate are moved by scripts/jd_marks.py into
an appendix, one '### ' group per mark (MARK_GROUPS), without their headings,
so the main body holds only the units later steps parse.

Headings are never guessed. A section heading is a line marked '## ' and a
subheading one marked '### ', which only scripts/ingest/jd_headings.py writes,
for the headings and levels the user confirmed in jd-clean Phase 6 (a
heading the user added, tagged '[added] ', is named without the tag). Every
other non-empty line is JD text, however short. (Until 2026-11-24 a short line
with no full stop was taken as a heading, which silently dropped short
requirement lines such as "PMP certification preferred", and a heading ending
in ':' was always a subheading, which nested top-level "Requirements:" under
an unrelated section.)

Contractions with one meaning are written out ("You'll" becomes "You will";
'll, 're, 've and 'm after a pronoun), so the sentence-pieces can make the
doer and the verb separate pieces (2026-12-16). "It's" and "you'd" have two
meanings and stay. jd.md keeps the posting's words: jd-clean fixes errors, and
a contraction is not one.

Fails loudly, writing nothing, when jd.md is missing or holds no JD text.

Author  : Jason Delosh
Created : 2026-11-17
Project : career
Usage   : python scripts/jd_splitter.py --folder <app_folder>
Depends : pyyaml (via _config)
"""

import argparse
import functools
import os
import re
import sys

import _config
import _util
import jd_extraction_tables


# ---------------------------------------------------------------------------
# Patterns
# Layout patterns are fixed here because they describe text shape, not
# vocabulary.
# ---------------------------------------------------------------------------

# Regex: a list item's marker at the start of a line (bullet, dash, star, "1." or "1)").
_BULLET_RE = re.compile(r'^\s*(?:[•\-\*]|\d+[.)])\s+')

# Regex: a sentence end. Either end punctuation, whitespace, then a capital,
# '(' or a digit, or end punctuation glued straight onto a capitalized word,
# which a pasted JD leaves behind ("permitted by law.Benefits include"). "e.g.,"
# never matches, since a comma or lowercase word follows it. The digit was added
# 2026-12-14: "...or applied AI. 4+ years of leadership experience" (LexisNexis
# APP-004) stayed one unit holding two requirements; across the 26 live JDs it
# changes that sentence only.
_SENTENCE_END_RE = re.compile(r'(?<=[.!?])\s+(?=[A-Z(\d])|(?<=[a-z][.!?])(?=[A-Z][a-z])')

# Regex: a dotted abbreviation, letter groups each closed by a period ("U.S.",
# "e.g.", "Ph.D."). A sentence end found right after one is not a sentence end,
# so "the U.S. Medical team" stays one unit. Matched by shape, not by a list.
# Cost: a sentence that really ends on one ("based in the U.S. We offer")
# stays joined to the next, which keeps every word in one unit.
_DOTTED_ABBREV_RE = re.compile(r'\(?(?:[A-Za-z]{1,2}\.){2,}')

# Contractions written out, and the regex that finds them: a pronoun, an
# apostrophe (straight or curly), then one of the endings with one meaning.
_CONTRACTION_FULL = {'ll': 'will', 're': 'are', 've': 'have', 'm': 'am'}
_CONTRACTION_RE = re.compile(r"\b(I|you|we|they|he|she|it|that|who|there)['’](ll|re|ve|m)\b", re.I)

# The marks jd_headings.py puts in front of a confirmed section heading and a
# confirmed subheading.
HEADING_MARK = '## '
SUBHEADING_MARK = '### '

# Regex: either mark at the start of a line.
MARK_RE = re.compile(r'^#{2,3} ')

# The tag after the mark on a heading the user added at intake, one the posting
# itself does not have ('## [added] Compensation'); never part of the name.
ADDED_TAG = '[added] '


# ---------------------------------------------------------------------------
# Breaking the JD into units
# ---------------------------------------------------------------------------

def heading_mark(line):
    """Return the mark a line opens with (HEADING_MARK or SUBHEADING_MARK), or None for JD text."""
    for mark in (SUBHEADING_MARK, HEADING_MARK):
        if line.startswith(mark):
            return mark
    return None


def heading_text(line):
    """Return the heading on a marked line ('### Duties:' -> 'Duties:'), or None for JD text."""
    mark = heading_mark(line)
    return line[len(mark):].strip() if mark else None


@functools.lru_cache(maxsize=1)
def _abbreviations():
    """Return the single-period abbreviations from config sentence_abbreviations."""
    return frozenset(_config.load()[1]['sentence_abbreviations'])


def _is_abbreviation(token):
    """True when a token is a dotted abbreviation or a listed one ('U.S.', '(e.g.', 'Dr.')."""
    return bool(_DOTTED_ABBREV_RE.fullmatch(token)) or token.lstrip('(').rstrip('.') in _abbreviations()


def _sentences(text):
    """Return text cut at each sentence end, except one right after an abbreviation."""
    out, start = [], 0
    for m in _SENTENCE_END_RE.finditer(text):
        before = text[start:m.start()].split()
        if before and _is_abbreviation(before[-1]):
            continue
        out.append(text[start:m.start()])
        start = m.end()
    out.append(text[start:])
    return out


def expand(text):
    """Return text with its one-meaning contractions written out ("You'll" -> "You will")."""
    return _CONTRACTION_RE.sub(lambda m: f'{m[1]} {_CONTRACTION_FULL[m[2].lower()]}', text)


def _body_start(lines):
    """Return the index of the first JD line after the identity header.

    role_intake_assemble.py ingest writes '**Role:** / **Company:**' then a '---' rule
    before the verbatim JD; a file without the header starts at line 1.
    """
    for i, line in enumerate(lines[:6]):
        if line.strip() == '---':
            return i + 1
    return 0


def units(jd_text):
    """Return [unit dict] for the JD: id, line, section, subsection, text.

    Works line by line: a sentence hard-wrapped across lines is rejoined in
    jd.md itself in jd-clean (scripts/ingest/jd_normalize.py).
    """
    lines = jd_text.split('\n')
    section = subsection = ''
    out, n = [], 0
    for index in range(_body_start(lines), len(lines)):
        text = lines[index].strip()
        if not text:
            continue
        mark = heading_mark(text)
        if mark is not None:
            # The level is the confirmed mark; a trailing colon is only spelling.
            name = heading_text(text).removeprefix(ADDED_TAG).rstrip(':').strip()
            if mark == SUBHEADING_MARK:
                subsection = name
            else:
                section, subsection = name, ''
            continue
        for sentence in (s.strip() for s in _sentences(_BULLET_RE.sub('', text))):
            if not sentence:
                continue
            n += 1
            out.append({'id': f'S-{n:03d}', 'line': index + 1, 'section': section,
                        'subsection': subsection, 'text': expand(sentence)})
    return out


# ---------------------------------------------------------------------------
# Writing the file
# An outline in JD order; marked units in an appendix after it.
# ---------------------------------------------------------------------------

def sentence_id(unit_id):
    """Return the sentence a unit belongs to: 'S-046' for 'S-046b' or 'S-046'.

    A unit id written before 2026-12-14 is the sentence id plus a part letter
    when the sentence was split at semicolons, so dropping the letter links the
    parts back together; a newer id has no letter and comes back unchanged.
    """
    return re.match(r'S-\d+', unit_id).group(0)


# What a unit is, printed in the file's header for the agents that read it.
# This script is the one place that cuts units, so the definition lives here.
# (Until 2026-12-15 it was read from the SENTENCES section of
# rules/jd-processing.md, which was removed.)
UNIT_DEFINITION = 'one sentence of the job description, semicolons included (S-046).'


# The appendix heading, and each mark's group heading in the order printed.
APPENDIX_HEADING = 'Appendix: marked units'
MARK_GROUPS = {'condition': 'Employment conditions', 'organizational': 'Organizational competencies',
               'boilerplate': 'Boilerplate'}

# Regex: one unit line, '- S-046a (L51) text'.
_UNIT_LINE_RE = re.compile(r'^- (S-\d+[a-z]?) \(L(\d+)\) (.*)$')


def _unit_line(u):
    """Return a unit's outline line."""
    return f"- {u['id']} (L{u['line']}) {u['text']}"


def render(unit_list, jd_path, marks=None):
    """Return the jd_sentences.md text for the units.

    marks maps a Unit ID to a
    MARK_GROUPS key (jd_marks.py apply); those units go to the
    appendix instead of the outline, in JD order within their group.
    """
    marks = marks or {}
    sentences = len({sentence_id(u['id']) for u in unit_list})
    out = ['# JD sentences', '',
           f'From `{jd_path}`: {sentences} sentences, {len(unit_list)} units.', '',
           'How to read this file:', '',
           f'- **Unit:** {UNIT_DEFINITION}',
           '- **Unit ID:** every unit has its own line and Unit ID; drop the letter to get the sentence. '
           'Units are listed in job-description order, under their section heading.',
           '- **Line:** the `jd.md` line the unit came from, in parentheses.',
           f'- **{APPENDIX_HEADING}:** units marked as an employment condition, an organizational '
           'competency or boilerplate, moved out of the outline.']
    section = subsection = None
    for u in unit_list:
        if u['id'] in marks:
            continue
        if u['section'] != section:
            section, subsection = u['section'], ''
            out += ['', f'## {section or "(no heading)"}', '']
        if u['subsection'] != subsection:
            subsection = u['subsection']
            out += ([] if out[-1] == '' else ['']) + [f'### {subsection}', '']
        out.append(_unit_line(u))
    if marks:
        out += ['', f'## {APPENDIX_HEADING}']
        for mark, group in MARK_GROUPS.items():
            members = [u for u in unit_list if marks.get(u['id']) == mark]
            if members:
                out += ['', f'### {group}', ''] + [_unit_line(u) for u in members]
    return '\n'.join(out) + '\n'


def build(folder, repo_root, cfg, marks=None):
    """Return (destination path, file text, units) for an application's jd_sentences.md.

    The units always come from jd.md, so a rewrite with marks re-derives the
    outline instead of editing the old file. Raises FileNotFoundError or
    ValueError, writing nothing, when jd.md is missing or empty.
    """
    fn = cfg['filenames']
    jd_path = os.path.join(folder, fn['jd_file'])
    if not os.path.isfile(jd_path):
        raise FileNotFoundError(f'{jd_path} not found; role-intake writes it')
    unit_list = units(_util.read(jd_path))
    if not unit_list:
        raise ValueError(f'{jd_path} holds no JD text after its headings; nothing written')
    dest = os.path.join(folder, fn['scratch_subdir'], fn['jd_sentences_file'])
    return dest, render(unit_list, jd_path, marks), unit_list


# ---------------------------------------------------------------------------
# Reading the file
# jd_marks.py reads the units back from this file, so the marks apply to the
# units exactly as the marker saw them.
# ---------------------------------------------------------------------------

def read(text):
    """Return [unit dict] from jd_sentences.md text: id, line (int), heading, mark, text.

    heading is 'Section > Subsection' (or the section alone; '' for
    '(no heading)' and for appendix units). mark is the MARK_GROUPS key of
    a unit in the appendix, '' otherwise. Units come back in
    file order: the outline, then the appendix.

    A table file (written before 2026-11-26) is still read: its '## ' heading
    is the whole heading, and a file written before 2026-11-20 also has From
    and Hints columns, which are skipped.
    """
    group_marks = {group: mark for mark, group in MARK_GROUPS.items()}
    heading, section, mark, appendix, out = '', '', '', False, []
    for line in text.split('\n'):
        if line.startswith('## '):
            name = line[3:].strip()
            appendix = name == APPENDIX_HEADING
            section = '' if name == '(no heading)' or appendix else name
            heading, mark = section, ''
            continue
        if line.startswith('### '):
            name = line[4:].strip()
            if appendix:
                mark = group_marks.get(name, '')
            else:
                heading = f'{section} > {name}' if section else name
            continue
        m = _UNIT_LINE_RE.match(line.strip())
        if m:
            out.append({'id': m.group(1), 'line': int(m.group(2)), 'heading': heading,
                        'mark': mark, 'text': m.group(3)})
            continue
        body = line.strip()
        if not body.startswith('|'):
            continue
        cells = [c.strip() for c in body.strip('|').split('|')]
        if len(cells) < 3 or not jd_extraction_tables.UNIT_ID_RE.match(cells[0]):
            continue
        # The older layout puts From ('bullet' or 'paragraph') third.
        text_at = 4 if len(cells) >= 5 and cells[2] in ('bullet', 'paragraph') else 2
        out.append({'id': cells[0], 'line': int(cells[1].lstrip('L')), 'heading': heading,
                    'mark': '', 'text': ' | '.join(cells[text_at:])})
    return out


# ---------------------------------------------------------------------------
# Command-line entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='Break jd.md into numbered units.')
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    repo_root, cfg = _config.load()
    try:
        dest, text, unit_list = build(args.folder, repo_root, cfg)
    except (FileNotFoundError, ValueError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    _util.write(dest, text)
    print(f'{dest} ({len(unit_list)} units)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
