#!/usr/bin/env python3
"""
jd_removed.py - list the job description lines the user deleted, and put back
the ones they choose

role-intake copies jd_raw.txt to jd.md unchanged and, in jd-clean, the user deletes what is
not part of the posting. This lists every line of jd_raw.txt that is no longer
in jd.md, so the user can say which were needed. A line the user edited
(shortened or reworded) counts as removed. Blank lines and jd.md's identity
header are ignored. Lines are compared with spaces trimmed.

--restore puts the chosen lines back into jd.md, so the user only answers yes
or no and never has to find where a line belongs:
  - an edited line (a jd.md line whose words all appear, in order, in the
    jd_raw.txt line, or that mostly matches it) is replaced by its jd_raw.txt
    text, so the two versions never stand side by side;
  - a deleted line goes back right after the jd.md line that came before it
    in jd_raw.txt (at the start of the JD body if none did), in jd_raw.txt
    order when several go back to the same place, with the blank lines that
    sat directly above and below it in jd_raw.txt, in place of any blank
    lines left behind where it was deleted.
Each line put back is also added to the scratch restored file, so the leftover
check (ingest/jd_leftover.py) does not offer it for deletion again.

--done records that the user has answered every removed line, by writing the
lines still removed to the scratch done file; jd-clean's resume check reads
its presence, so a stopped run does not ask again. It may be given with
--restore in one call.

--ask L12 L15 prints the questions for the user (ingest/jd_ask.py form): one
for each named line, the ones that may be needed, then one listing the rest.

Run it before any layout fix (ingest/jd_normalize.py): a fix changes lines, which
would then show up here as removals.

Author    : Jason Delosh
Created   : 2026-12-04
Project   : career
Usage     : python scripts/ingest/jd_removed.py --folder <app_folder>
            python scripts/ingest/jd_removed.py --folder <app_folder> --ask L12 L15
            python scripts/ingest/jd_removed.py --folder <app_folder> --restore L12 L15 --done
Depends   : scripts/_config.py, scripts/_util.py, scripts/jd_sentences.py (body start), scripts/ingest/jd_ask.py
"""

import argparse
import difflib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _config  # noqa: E402
import _util  # noqa: E402
import jd_ask  # noqa: E402
import jd_sentences  # noqa: E402


# ---------------------------------------------------------------------------
# Comparing
# The non-blank lines of jd_raw.txt are aligned with the non-blank lines of
# jd.md's body. Each jd_raw.txt line then either has a jd.md line (kept as is,
# or edited: shortened or reworded by the user) or none (deleted).
# ---------------------------------------------------------------------------

# How alike a reworded jd.md line must be to its jd_raw.txt line (difflib ratio,
# 0 to 1) to count as the same line edited rather than a different line.
_SIMILAR = 0.6


def _edited(raw_line, jd_line):
    """True when jd_line is raw_line edited by the user.

    Shortened: jd_line's words all appear in raw_line, in order. Reworded: the
    two lines mostly match.
    """
    want = re.findall(r'\w+', jd_line.lower())
    have = iter(re.findall(r'\w+', raw_line.lower()))
    # 'w in have' advances the iterator, so this checks order as well as presence.
    if want and all(w in have for w in want):
        return True
    return difflib.SequenceMatcher(None, raw_line.lower(), jd_line.lower()).ratio() >= _SIMILAR


def _align(raw_text, jd_text):
    """Return (raw, place, body_start).

    raw is [(raw line number, stripped text)] for each non-blank jd_raw.txt line.
    place[k] is ('kept', jd.md index), ('edited', jd.md index) or
    ('deleted', None) for raw[k]. body_start is jd.md's first JD body index.
    """
    raw = [(n, line.strip()) for n, line in enumerate(raw_text.split('\n'), start=1) if line.strip()]
    jd_lines = jd_text.split('\n')
    start = jd_sentences._body_start(jd_lines)
    kept = [i for i in range(start, len(jd_lines)) if jd_lines[i].strip()]
    matcher = difflib.SequenceMatcher(None, [t for _, t in raw], [jd_lines[i].strip() for i in kept],
                                      autojunk=False)
    place = [None] * len(raw)
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        j = j1  # next jd.md line in this block not yet paired
        for k in range(i1, i2):
            if op == 'equal':
                place[k] = ('kept', kept[j1 + k - i1])
            elif op == 'replace' and j < j2 and _edited(raw[k][1], jd_lines[kept[j]].strip()):
                place[k] = ('edited', kept[j])
                j += 1
            else:
                place[k] = ('deleted', None)
    return raw, place, start


def removed(raw_text, jd_text):
    """Return [(raw line number, text)] for each non-blank jd_raw.txt line missing from jd.md, in order."""
    raw, place, _ = _align(raw_text, jd_text)
    return [raw[k] for k in range(len(raw)) if place[k][0] != 'kept']


# ---------------------------------------------------------------------------
# Restoring
# Replacements change no line positions, so they are applied first; insertions
# are then applied from the bottom of the file up, so an earlier insertion
# never shifts the anchor of a later one. A deleted line takes its jd_raw.txt
# blank lines with it: the user deletes a section's blank lines along with its
# text, and the layout steps read a blank line as a break between two lines
# (jd_normalize.py never joins across one), so a line put back without it
# could be joined onto the line above (Veeva APP-002, 2026-12-07). A deletion
# can also leave its blank lines behind (a rerun replaying deletions does), so
# those are replaced rather than added to, or a run of blank lines builds up.
# ---------------------------------------------------------------------------

def _blank(lines, i):
    """True when lines[i] exists and is blank."""
    return 0 <= i < len(lines) and not lines[i].strip()


def _block(raw_lines, numbers):
    """Return (above, lines, below) for the jd_raw.txt lines 'numbers' (sorted, 1-based).

    'lines' holds the lines, with one blank line between two that a blank line
    separated in jd_raw.txt; 'above' and 'below' are True when a blank line sat
    directly above the first or below the last in jd_raw.txt.
    """
    out = []
    for prev, n in zip([None] + numbers, numbers):
        if prev is not None and (_blank(raw_lines, prev) or _blank(raw_lines, n - 2)):
            out.append('')
        out.append(raw_lines[n - 1].rstrip())
    return _blank(raw_lines, numbers[0] - 2), out, _blank(raw_lines, numbers[-1])



def restore(raw_text, jd_text, numbers):
    """Return jd_text with the jd_raw.txt lines numbered in 'numbers' put back.

    Raises ValueError for a number that is not a removed line.
    """
    raw_lines = raw_text.split('\n')
    raw, place, start = _align(raw_text, jd_text)
    index_of = {n: k for k, (n, _) in enumerate(raw)}
    lines = jd_text.split('\n')
    # The '' after a final newline is not a blank line; it is put back at the end.
    ends_newline = len(lines) > 1 and lines[-1] == ''
    if ends_newline:
        lines.pop()
    inserts = {}  # jd.md index to insert after -> [jd_raw.txt line numbers, in order]
    for n in sorted(set(numbers)):
        k = index_of.get(n)
        if k is None or place[k][0] == 'kept':
            raise ValueError(f'L{n} is not a removed line')
        text = raw_lines[n - 1].rstrip()
        if place[k][0] == 'edited':
            lines[place[k][1]] = text
            continue
        # Anchor: the nearest earlier jd_raw.txt line still in jd.md; with
        # none, the line goes just before the first non-blank body line.
        anchor = next((i for i in range(start, len(lines)) if lines[i].strip()), len(lines)) - 1
        for prev in range(k - 1, -1, -1):
            if place[prev][0] != 'deleted':
                anchor = place[prev][1]
                break
        inserts.setdefault(anchor, []).append(n)
    for anchor in sorted(inserts, reverse=True):
        above, block, below = _block(raw_lines, inserts[anchor])
        # The blank lines already between the anchor and the next line (left
        # behind when the text was deleted) are replaced, so the gaps above and
        # below the block hold one blank line each at most, never a run.
        end = anchor + 1
        while _blank(lines, end):
            end += 1
        left = end > anchor + 1
        if above and not _blank(lines, anchor):
            block = [''] + block
        if (below or left) and end < len(lines):
            block = block + ['']
        lines[anchor + 1:end] = block
    return '\n'.join(lines + [''] if ends_newline else lines)


# ---------------------------------------------------------------------------
# Command-line entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='List the JD lines deleted from jd.md, or put chosen ones back.')
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    parser.add_argument('--restore', nargs='+', metavar='LINE',
                        help='jd_raw.txt line numbers to put back, as listed (L12 or 12)')
    parser.add_argument('--done', action='store_true',
                        help='the user has answered every removed line: record the check as finished')
    parser.add_argument('--ask', nargs='*', metavar='LINE',
                        help='print the questions for the user: one for each line named (those that may be '
                             'needed), then one listing the rest; give no lines when none may be needed')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    _, cfg = _config.load()
    fn = cfg['filenames']
    paths = [os.path.join(args.folder, fn[k]) for k in ('jd_raw_file', 'jd_file')]
    for p in paths:
        if not os.path.isfile(p):
            print(f'Error: {p} not found', file=sys.stderr)
            return 1
    if args.restore:
        try:
            numbers = [int(a.upper().removeprefix('L')) for a in args.restore]
            text = restore(_util.read(paths[0]), _util.read(paths[1]), numbers)
        except ValueError as e:
            print(f'Error: {e}', file=sys.stderr)
            return 1
        _util.write(paths[1], text)
        # Record what went back, so the leftover check never offers it again.
        raw_lines = _util.read(paths[0]).split('\n')
        restored_path = os.path.join(args.folder, fn['scratch_subdir'], fn['jd_restored_file'])
        before = _util.read(restored_path) if os.path.isfile(restored_path) else ''
        _util.write(restored_path, before + ''.join(raw_lines[n - 1].strip() + '\n' for n in sorted(set(numbers))))
        print(f'Put back {len(set(numbers))} line(s): ' + ', '.join(f'L{n}' for n in sorted(set(numbers))))
    if args.done:
        # The resume check reads this file's presence: without it, a run
        # stopped after the check would ask every question again, and a
        # rerun's replayed deletions would delete the lines put back.
        left = removed(_util.read(paths[0]), _util.read(paths[1]))
        done_path = os.path.join(args.folder, fn['scratch_subdir'], fn['jd_removed_done_file'])
        _util.write(done_path, ''.join(f'L{n}: {text}\n' for n, text in left))
        print(f'Deletion check recorded as done; {len(left)} line(s) stay removed.')
    if args.restore or args.done:
        return 0
    lines = removed(_util.read(paths[0]), _util.read(paths[1]))
    if not lines:
        print('No lines were removed.')
        return 0
    if args.ask is not None:
        return ask(lines, args.ask)
    print(f'{len(lines)} line(s) removed:')
    for n, text in lines:
        print(f'  L{n}: {text}')
    return 0


# ---------------------------------------------------------------------------
# Questions
# --ask prints the questions for the user in jd_ask.py's form: one block for
# each removed line the skill judged may be needed, then one block listing
# the rest to scan. Numbers are jd_raw.txt line numbers, as --restore takes.
# ---------------------------------------------------------------------------

def ask(lines, named):
    try:
        wanted = {int(a.upper().removeprefix('L')) for a in named}
    except ValueError:
        print('Error: --ask takes line numbers such as L12', file=sys.stderr)
        return 1
    listed = {n for n, _ in lines}
    if wanted - listed:
        print('Error: not a removed line: ' + ', '.join(f'L{n}' for n in sorted(wanted - listed)), file=sys.stderr)
        return 1
    needed = [(n, t) for n, t in lines if n in wanted]
    rest = [(n, t) for n, t in lines if n not in wanted]
    total = len(needed) + (1 if rest else 0)
    blocks = [jd_ask.block(k, total, 'You deleted this line, but it may be part of the job.',
                           [('line', f'"{jd_ask.clip(t)}"')], 'Put it back? (yes / no)')
              for k, (n, t) in enumerate(needed, 1)]
    if rest:
        what = 'You also deleted these lines.' if needed else 'You deleted these lines.'
        blocks.append(jd_ask.block(total, total, what, [(str(n), f'"{jd_ask.clip(t)}"') for n, t in rest],
                                   'Should any go back? (their numbers / none)'))
    print(f'{len(lines)} line(s) removed; {len(needed)} may be needed.')
    if needed:
        print('Answer key: ' + ', '.join(f'{k} = L{n}' for k, (n, _) in enumerate(needed, 1)))
    print()
    print('\n\n'.join(blocks))
    return 0


if __name__ == '__main__':
    sys.exit(main())
