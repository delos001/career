#!/usr/bin/env python3
"""
jd_headings.py - put a job description's section headings back on their own lines

A JD copied from a job board often loses the line break before (and sometimes
after) each section heading, so the heading ends up glued to the paragraph of
the section before it: "...business outcomes.  Duties & Responsibilities".
Every reader of jd.md then has to guess which section a sentence belongs to.

This script moves line breaks and marks headings, nothing else. The caller
names the headings (deciding what is a heading is a judgment the user confirms;
the script does not guess), and the script puts each one on its own line,
marked '## ' for a section heading or '### ' for a subheading (--subheading).
jd_sentences.py takes only marked lines as headings, at the marked level, so
the mark carries the user's confirmation forward to role-extract. It never adds, removes
or changes a word: before writing, it checks that the text with the marks and
all whitespace removed is identical to the input, and refuses to write if it
is not.

Rules for a heading match:
  - case-sensitive, and the heading must stand alone: the character before it
    is the line start, whitespace or punctuation, and the character after it
    is the line end, whitespace or punctuation;
  - a colon directly after the heading stays with it, so a run-in subheading
    keeps its colon whether or not the caller includes it;
  - longer headings are matched first, so "Additional Duties & Responsibilities"
    is not also counted as "Duties & Responsibilities";
  - each heading must occur exactly once. None means a typo and stops the run.
    More than one stops the run and lists each occurrence with its line, so the
    caller can pick the heading and re-run with --nth "<heading>" <N>.
--add / --add-sub insert a heading the posting does not have (text with no
heading of its own, such as pay, would otherwise fall under the heading above
it), as its own line '## [added] <heading>' before the given line. It is the
one change that adds words, so the tag keeps it visibly not from the posting
and the word check skips it. It shifts every later line number, so it is
refused once role-extract has written its sentence file, or research.md exists
(the skills from there on cite jd.md lines), unless a jd-clean rerun is
rebuilding jd.md (the session log's JD cleaned date is pending).

--unmark takes the mark off a line wrongly made a heading, leaving the line in
place (a line split out of a paragraph is not rejoined); a heading the user
added is deleted instead, refused like --add once research has run, and in
the same run as --add, whose line numbers it would shift.

A heading already on its own line is marked; one already marked at the level
asked for is left as it is, so a re-run to add a missed heading changes only
that heading, and a re-run with a heading's level changed re-marks it. On jd.md,
the identity header ingest writes above the '---' rule is not searched.

Without --write the script prints each split as before/after and changes
nothing. With --write it saves the file in place.

Author    : Jason Delosh
Created   : 2026-11-17
Project   : career
Usage     : python scripts/ingest/jd_headings.py <file> --heading "<text>" [--heading ...]
            [--subheading "<text>" ...] [--nth "<text>" <N> ...]
            [--add "<heading>" <LINE> ...] [--add-sub "<heading>" <LINE> ...]
            [--unmark "<heading>" ...] [--write]
Depends   : scripts/_util.py; scripts/jd_sentences.py (where jd.md's body starts)
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _config  # noqa: E402
import _util  # noqa: E402
import jd_sentences  # noqa: E402


# ---------------------------------------------------------------------------
# Finding the headings
# Each heading is located as a stand-alone run of text on one line. Matches are
# collected longest heading first, and a shorter heading's match that falls
# inside a longer one's span is discarded, so nested headings are not double
# counted.
# ---------------------------------------------------------------------------

def find_headings(lines, headings, start=0):
    """Return {heading: [(line_index, start, end), ...]} for every stand-alone match.

    'lines' is the file split on newlines; positions are character offsets in
    that line. A match counts only when it is bounded on both sides by the line
    edge, whitespace or punctuation (anything that is not a letter or digit).
    Lines before index 'start' (jd.md's identity header) are not searched. On a
    line already marked, only the text after the mark is searched.
    """
    taken = {}      # line_index -> list of (start, end) spans already claimed
    found = {h: [] for h in headings}
    for heading in sorted(headings, key=len, reverse=True):
        # ':?' keeps a run-in heading's colon with the heading even when the
        # caller leaves it off, so the colon is not left opening the body text.
        pattern = re.compile(r'(?<![^\W_])' + re.escape(heading) + r':?(?![^\W_])')
        for i, line in enumerate(lines):
            if i < start or _is_added(line):
                continue
            for m in pattern.finditer(line, _mark_end(line)):
                spans = taken.setdefault(i, [])
                if any(m.start() < e and s < m.end() for s, e in spans):
                    continue    # inside a longer heading already matched
                spans.append((m.start(), m.end()))
                found[heading].append((i, m.start(), m.end()))
    return found


def _is_added(line):
    """True for a heading line the user added ('## [added] Compensation')."""
    text = jd_sentences.heading_text(line)
    return text is not None and text.startswith(jd_sentences.ADDED_TAG)


def _mark_end(line):
    """Return where a line's text starts: after its heading mark, or 0 when unmarked."""
    mark = jd_sentences.heading_mark(line)
    return len(mark) if mark else 0


# ---------------------------------------------------------------------------
# Splitting the lines
# Each line holding a heading is cut at the heading's edges, and each heading
# piece is marked: '### ' for a subheading, '## ' for any other. Spaces at a
# cut are dropped (they were only there because the line break was lost);
# empty pieces are dropped, so a heading already alone on its line yields just
# itself, marked.
# ---------------------------------------------------------------------------

def split_lines(lines, found, subheadings=()):
    """Return (new_lines, changes); changes is [(line_number, before, [after lines])].

    subheadings: the headings to mark '### '; every other heading is marked '## '.
    """
    cuts = {}       # line_index -> sorted list of (start, end, mark)
    for heading, matches in found.items():
        mark = jd_sentences.SUBHEADING_MARK if heading in subheadings else jd_sentences.HEADING_MARK
        for i, s, e in matches:
            cuts.setdefault(i, []).append((s, e, mark))

    new_lines, changes = [], []
    for i, line in enumerate(lines):
        if i not in cuts:
            new_lines.append(line)
            continue
        # An existing mark is dropped here and put back on the heading piece.
        pieces, pos = [], _mark_end(line)
        for s, e, mark in sorted(cuts[i]):
            pieces.append(line[pos:s])
            pieces.append(mark + line[s:e])
            pos = e
        pieces.append(line[pos:])
        pieces = [p.strip() for p in pieces if p.strip()]
        new_lines.extend(pieces)
        if pieces != [line.strip()]:
            changes.append((i + 1, line, pieces))
    return new_lines, changes


def same_words(a, b):
    """True when a and b are identical once added headings, marks and whitespace are removed."""
    def bare(text):
        kept = '\n'.join(l for l in text.split('\n') if not _is_added(l))
        return re.sub(r'\s+', '', re.sub(r'(?m)' + jd_sentences.MARK_RE.pattern, '', kept))
    return bare(a) == bare(b)


# ---------------------------------------------------------------------------
# Adding headings
# Each added heading becomes its own line before the line the caller names,
# numbered as the file stands before this run. Inserted bottom-up so earlier
# numbers still hold.
# ---------------------------------------------------------------------------

def add_headings(lines, adds, start):
    """Return (new_lines, problems); adds is [(heading, line_number, mark)]."""
    problems = []
    for heading, n, _ in adds:
        if not (start < n <= len(lines)) or not lines[n - 1].strip():
            problems.append(f'--add "{heading}" {n}: line {n} is not a JD text line')
        elif jd_sentences.heading_mark(lines[n - 1].strip()):
            problems.append(f'--add "{heading}" {n}: line {n} is already a heading')
        elif any(_is_added(l) and jd_sentences.heading_text(l) == jd_sentences.ADDED_TAG + heading
                 for l in lines):
            problems.append(f'--add "{heading}": already added')
    if problems:
        return lines, problems
    new_lines = list(lines)
    for heading, n, mark in sorted(adds, key=lambda a: a[1], reverse=True):
        new_lines.insert(n - 1, mark + jd_sentences.ADDED_TAG + heading)
    return new_lines, []


# ---------------------------------------------------------------------------
# Unmarking headings
# A line wrongly marked a heading loses its mark and stays where it is; one the
# user added ('## [added] ...') is not from the posting, so it is deleted. A
# line that was split out of a paragraph when marked stays its own line:
# rejoining it would be a guess. Each name must match exactly one marked line,
# compared without the mark, the added tag and a closing colon.
# ---------------------------------------------------------------------------

def _plain_heading(line):
    """A marked line's heading as the caller names it: no mark, added tag or closing colon."""
    text = jd_sentences.heading_text(line)
    if text is None:
        return None
    if text.startswith(jd_sentences.ADDED_TAG):
        text = text[len(jd_sentences.ADDED_TAG):]
    return text.rstrip(':').strip()


def unmark_headings(lines, names, start):
    """Return (new_lines, changes, problems); changes is [(line_number, before, [after lines])]."""
    problems, hits = [], []
    for name in names:
        want = name.strip().rstrip(':').strip()
        at = [i for i in range(start, len(lines)) if _plain_heading(lines[i]) == want]
        if not at:
            problems.append(f'--unmark "{name}": no marked heading reads that way')
        elif len(at) > 1:
            problems.append(f'--unmark "{name}": {len(at)} marked headings read that way (lines '
                            f'{", ".join(str(i + 1) for i in at)})')
        else:
            hits.append(at[0])
    if problems:
        return lines, [], problems
    new_lines, changes = list(lines), []
    for i in sorted(set(hits), reverse=True):
        if _is_added(lines[i]):
            del new_lines[i]
            changes.append((i + 1, lines[i], []))
        else:
            new_lines[i] = lines[i][_mark_end(lines[i]):].strip()
            changes.append((i + 1, lines[i], [new_lines[i]]))
    return new_lines, sorted(changes), []


def _rebuilding(folder, cfg):
    """True when the folder's session log reads its JD cleaned date as pending."""
    log = os.path.join(folder, cfg['filenames']['session_log_file'])
    return os.path.isfile(log) and bool(
        re.search(r'(?m)^- JD Cleaned Date: _\(pending\)_\s*$', _util.read(log)))


# ---------------------------------------------------------------------------
# Reporting
# Each changed line is shown with its original line number, then the lines it
# becomes. Long paragraph text is shortened around the cut so the output stays
# readable; the file itself is never shortened.
# ---------------------------------------------------------------------------

def _clip(text, keep=60):
    """Shorten a long line to its first and last 'keep' characters."""
    return text if len(text) <= 2 * keep + 5 else f'{text[:keep]} ... {text[-keep:]}'


def report(changes):
    """Return the before/after text for every changed line."""
    out = []
    for number, before, after in changes:
        out.append(f'line {number} before: {_clip(before)}')
        for piece in after:
            out.append(f'        after:  {_clip(piece)}')
        if not after:
            out.append('        after:  (deleted)')
        out.append('')
    return '\n'.join(out).rstrip()


# ---------------------------------------------------------------------------
# Command-line entry point
# Reads the file, finds and checks every heading, splits, verifies that no word
# changed, then prints the before/after and writes only when --write is given.
# ---------------------------------------------------------------------------

def main():
    import argparse
    parser = argparse.ArgumentParser(description="put a JD's section headings on their own lines")
    parser.add_argument('file', help="the application's jd.md")
    parser.add_argument('--heading', action='append', default=[],
                        help='a section heading exactly as it appears; repeat for each one')
    parser.add_argument('--subheading', action='append', default=[],
                        help='a subheading exactly as it appears, marked one level below a heading; repeat for each one')
    parser.add_argument('--nth', action='append', nargs=2, default=[], metavar=('HEADING', 'N'),
                        help='a heading or subheading that appears more than once: use its Nth occurrence; '
                             'repeat for each one (a subheading is also named with --subheading)')
    parser.add_argument('--add', action='append', nargs=2, default=[], metavar=('HEADING', 'LINE'),
                        help='add a section heading the posting lacks, before line LINE; refused once research.md '
                             'exists, unless jd.md is being rebuilt')
    parser.add_argument('--add-sub', action='append', nargs=2, default=[], metavar=('HEADING', 'LINE'),
                        help='add a subheading the posting lacks, before line LINE; refused once research.md '
                             'exists, unless jd.md is being rebuilt')
    parser.add_argument('--unmark', action='append', default=[], metavar='HEADING',
                        help='take the mark off a line wrongly made a heading (an added heading is deleted, '
                             'refused once research.md exists); repeat for each one')
    parser.add_argument('--write', action='store_true',
                        help='save the change; without it the script only prints the before/after')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')

    if not os.path.isfile(args.file):
        print(f'Error: file not found: {args.file}', file=sys.stderr)
        return 1
    text = _util.read(args.file)
    trailing_newline = text.endswith('\n')
    lines = text.split('\n')
    if trailing_newline:
        lines = lines[:-1]

    # Each heading must occur exactly once unless --nth names the occurrence to
    # use; otherwise the run stops before any change.
    problems = []
    nth = {}
    for heading, n in args.nth:
        if not n.isdigit() or int(n) < 1:
            problems.append(f'--nth "{heading}" {n}: N must be a whole number from 1')
        else:
            nth[heading] = int(n)
    headings = list(dict.fromkeys(args.heading + args.subheading + list(nth)))
    adds = []
    for flag, pairs, mark in (('--add', args.add, jd_sentences.HEADING_MARK),
                              ('--add-sub', args.add_sub, jd_sentences.SUBHEADING_MARK)):
        for heading, n in pairs:
            if not n.isdigit():
                problems.append(f'{flag} "{heading}" {n}: LINE must be a line number')
            else:
                adds.append((heading.strip(), int(n), mark))
    if not headings and not adds and not args.unmark:
        parser.error('give at least one --heading, --subheading, --nth, --add or --unmark')
    both = set(args.heading) & set(args.subheading)
    if both:
        parser.error(f'named as both a heading and a subheading: {", ".join(sorted(both))}')
    marked_and_unmarked = {h.rstrip(':').strip() for h in headings} & {u.rstrip(':').strip() for u in args.unmark}
    if marked_and_unmarked:
        parser.error(f'named to mark and to unmark: {", ".join(sorted(marked_and_unmarked))}')
    # jd.md opens with the '**Role:** / **Company:**' header ingest writes; the
    # same body-start rule role-extract uses keeps it out of the search.
    start = jd_sentences._body_start(lines)
    # Unmarking runs first. Deleting an added heading shifts later lines, so
    # it is refused alongside --add, whose numbers name the file as it stands.
    unmark_changes = []
    if args.unmark:
        lines, unmark_changes, unmark_problems = unmark_headings(lines, args.unmark, start)
        problems += unmark_problems
    removes_line = any(not after for _, _, after in unmark_changes)
    if removes_line and adds:
        problems.append('--unmark of an added heading deletes a line, which would shift the --add line '
                        'numbers; run them separately')
    # An added or deleted line shifts every later line number, and the skills
    # after jd-clean cite jd.md lines, so either is refused once the first of
    # them has written a file: role-extract's sentence file since research
    # moved after role-extract (2026-12-10), or research.md in an application
    # researched before then. A jd.md being rebuilt by a jd-clean rerun is
    # exempt: the rebuild sets the session log's JD cleaned date back to
    # pending, and every later step must run again anyway.
    if adds or removes_line:
        _, cfg = _config.load()
        folder = os.path.dirname(os.path.abspath(args.file))
        fn = cfg['filenames']
        later = [os.path.join(folder, fn['scratch_subdir'], fn['jd_sentences_file']),
                 os.path.join(folder, fn['research_file'])]
        found_later = next((p for p in later if os.path.isfile(p)), None)
        if found_later and not _rebuilding(folder, cfg):
            flag = '--add' if adds else '--unmark of an added heading'
            problems.append(f'{flag} refused: {found_later} exists, so later steps may cite this file\'s line numbers')
    if adds and not problems:
        lines, add_problems = add_headings(lines, adds, start)
        problems += add_problems
    found = find_headings(lines, headings, start)
    for heading, matches in found.items():
        if not matches:
            problems.append(f'"{heading}" does not appear as a stand-alone heading')
        elif heading in nth:
            if nth[heading] > len(matches):
                problems.append(f'--nth "{heading}" {nth[heading]}: it appears only {len(matches)} time(s)')
            else:
                found[heading] = [matches[nth[heading] - 1]]
        elif len(matches) > 1:
            # List each occurrence with the text around it, so the caller can
            # pick the one that is the heading and re-run with --nth.
            problems.append(f'"{heading}" appears {len(matches)} times; re-run with --nth "{heading}" <N>:')
            for k, (i, s, e) in enumerate(matches, 1):
                problems.append(f'  {k}: line {i + 1}: ...{lines[i][max(0, s - 40):e + 40]}...')
    if problems:
        for p in problems:
            print(p if p.startswith('  ') else f'Error: {p}', file=sys.stderr)
        return 1

    new_lines, changes = split_lines(lines, found, set(args.subheading))
    new_text = '\n'.join(new_lines) + ('\n' if trailing_newline else '')

    # The guarantee this script exists to keep: line breaks moved, words untouched.
    if not same_words(text, new_text):
        print('Error: the split changed the text itself; nothing written', file=sys.stderr)
        return 1

    if not changes and not adds and not unmark_changes:
        print('No change: every heading is already on its own line and marked.')
        return 0
    if unmark_changes:
        print('unmarked:')
        print(report(unmark_changes))
    print(report(changes))
    for heading, n, mark in adds:
        print(f'added before line {n}: {mark}{jd_sentences.ADDED_TAG}{heading}')
    counts = f'{len(changes)} line(s) split, {len(adds)} heading(s) added, {len(unmark_changes)} unmarked'
    if args.write:
        _util.write(os.path.abspath(args.file), new_text)
        print(f'\nwritten {args.file} ({counts})')
    else:
        print(f'\n{counts}; nothing written (add --write to save)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
