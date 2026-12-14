#!/usr/bin/env python3
"""
jd_leftover.py - show the lines the jd-leftover-reviewer agent found that are
not part of the job ad, and delete the ones the user chooses

The user is asked to delete what is not part of the posting (job-site panels,
buttons, other listings, contact details). They may not. After their deletions
are checked, the jd-leftover-reviewer agent reads jd.md and lists each line it
thinks was added by the job site, one per line: 'L<n> | <plain reason>', or
'none'. This checks that list and prints it; the user answers delete or keep
for each line; --delete removes the chosen lines (jd-leftover-review-2026-12).

  show    check the agent's list (each line number names a non-blank line of
          the JD body, none twice) and print each line with its reason as a
          question block ready to show the user (ingest/jd_ask.py),
          leaving out any line the user chose to put back earlier
          (ingest/jd_removed.py --restore). Saves each shown line's number,
          text and reason to scratch. Exit 1, listing what is wrong, when the
          list cannot be used. Run again after a stop, it shows the saved lines
          still in jd.md, at their current numbers, so a resumed run never
          re-lists a line already deleted.
  delete  remove the named lines from jd.md. Only lines show printed can be
          named. Each is found by the text show saved, so a hand edit to
          jd.md in between that moves lines does not delete the wrong one; a
          line changed or repeated since is refused.

Run it before any layout fix (ingest/jd_normalize.py): line numbers are those
of jd.md when the agent read it.

Author    : Jason Delosh
Created   : 2026-12-04
Project   : career
Usage     : python scripts/ingest/jd_leftover.py show --folder <app_folder>
            python scripts/ingest/jd_leftover.py delete --folder <app_folder> --lines L3 L7
Depends   : scripts/_config.py, scripts/_util.py, scripts/jd_sentences.py (body start), scripts/ingest/jd_ask.py
"""

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _config  # noqa: E402
import _util  # noqa: E402
import jd_ask  # noqa: E402
import jd_sentences  # noqa: E402

# Regex: one line of the agent's list, 'L<n> | <reason>'.
_ROW_RE = re.compile(r'^L(\d+)\s*\|\s*(.+)$')


# ---------------------------------------------------------------------------
# Reading the agent's list
# ---------------------------------------------------------------------------

def found(list_text, jd_lines):
    """Return ([(line number, reason)], [problems]) for the agent's list against jd.md's lines."""
    rows, problems = [], []
    body = [l.strip() for l in list_text.split('\n') if l.strip() and not l.strip().startswith('```')]
    if len(body) == 1 and body[0].rstrip('.').casefold() == 'none':
        return [], []
    start = jd_sentences._body_start(jd_lines)
    seen = set()
    for line in body:
        m = _ROW_RE.match(line)
        if not m:
            problems.append(f'not in the form "L<n> | <reason>": {line[:80]}')
            continue
        n = int(m.group(1))
        if n <= start or n > len(jd_lines) or not jd_lines[n - 1].strip():
            problems.append(f'L{n} is not a line of the job ad')
        elif n in seen:
            problems.append(f'L{n} is listed twice')
        else:
            seen.add(n)
            rows.append((n, m.group(2).strip()))
    return sorted(rows), problems


# ---------------------------------------------------------------------------
# Command-line entry point, then the two subcommands
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='Show or delete the lines the leftover reviewer found in jd.md.')
    parser.add_argument('command', choices=('show', 'delete'))
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    parser.add_argument('--lines', nargs='+', metavar='LINE', help='with delete: the lines to remove (L3 or 3)')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    _, cfg = _config.load()
    fn = cfg['filenames']
    scratch = os.path.join(args.folder, fn['scratch_subdir'])
    jd_path = os.path.join(args.folder, fn['jd_file'])
    list_path = os.path.join(scratch, fn['jd_leftover_file'])
    shown_path = os.path.join(scratch, fn['jd_leftover_shown_file'])
    restored_path = os.path.join(scratch, fn['jd_restored_file'])
    for p in (jd_path, list_path):
        if not os.path.isfile(p):
            print(f'Error: {p} not found', file=sys.stderr)
            return 1
    lines = _util.read(jd_path).split('\n')
    if args.command == 'show':
        return show(lines, _util.read(list_path), shown_path, restored_path)
    return delete(lines, jd_path, shown_path, args.lines)


def _read_shown(shown_path):
    """Return [(line number, text, reason)] saved by an earlier show."""
    out = []
    for row in _util.read(shown_path).split('\n'):
        if row:
            n, _, rest = row.partition('\t')
            text, _, reason = rest.rpartition('\t')
            out.append((int(n), text, reason))
    return out


def _locate(lines, start, n, text):
    """Return the line number now holding a shown line: n if it is still there,
    else the one body line with that text; None when it is gone or repeated."""
    if n <= len(lines) and lines[n - 1].strip() == text:
        return n
    at = [i for i in range(start + 1, len(lines) + 1) if lines[i - 1].strip() == text]
    return at[0] if len(at) == 1 else None


def show(lines, list_text, shown_path, restored_path):
    if os.path.isfile(shown_path):
        # A resumed run: the list was already shown and some lines may be
        # deleted. Show what is still in jd.md, at its current line number.
        start = jd_sentences._body_start(lines)
        rows = []
        for n, text, reason in _read_shown(shown_path):
            now = _locate(lines, start, n, text)
            if now:
                rows.append((now, reason))
    else:
        rows, problems = found(list_text, lines)
        if problems:
            print('The list cannot be used:\n' + '\n'.join(f'  {p}' for p in problems), file=sys.stderr)
            return 1
        restored = set(_util.read(restored_path).split('\n')) if os.path.isfile(restored_path) else set()
        rows = [(n, reason) for n, reason in rows if lines[n - 1].strip() not in restored]
    _util.write(shown_path, ''.join(f'{n}\t{lines[n - 1].strip()}\t{reason}\n' for n, reason in rows))
    if not rows:
        print('Nothing found.')
        return 0
    print(f'{len(rows)} line(s) that may not be part of the job ad:')
    for k, (n, reason) in enumerate(rows, 1):
        reason = reason.strip()
        reason = reason[:1].upper() + reason[1:] + ('' if reason[-1:] in '.?!' else '.')
        print()
        print(jd_ask.block(k, len(rows), f'{jd_ask.line_ref([n])}: {reason}',
                           [('line', f'"{jd_ask.clip(lines[n - 1].strip())}"')],
                           'Delete it? (yes / no)'))
    return 0


def delete(lines, jd_path, shown_path, args_lines):
    if not args_lines:
        print('Error: delete needs --lines', file=sys.stderr)
        return 1
    try:
        chosen = {int(a.upper().removeprefix('L')) for a in args_lines}
    except ValueError:
        print('Error: --lines takes line numbers such as L3', file=sys.stderr)
        return 1
    if not os.path.isfile(shown_path):
        print('Error: run show first', file=sys.stderr)
        return 1
    shown = {n: text for n, text, _ in _read_shown(shown_path)}
    if chosen - set(shown):
        print('Error: not among the lines shown: ' + ', '.join(f'L{n}' for n in sorted(chosen - set(shown))),
              file=sys.stderr)
        return 1
    # Find each line by the text shown: at its number if still there, else the
    # one body line with that text. Anything else is refused, never guessed.
    start = jd_sentences._body_start(lines)
    drop, problems = set(), []
    for n in sorted(chosen):
        text = shown[n]
        now = _locate(lines, start, n, text)
        if now:
            drop.add(now)
        else:
            problems.append(f'L{n} ("{text[:60]}") was changed or appears more than once in jd.md since '
                            f'it was shown; delete it by hand')
    if problems:
        print('Error: nothing deleted:\n' + '\n'.join(f'  {p}' for p in problems), file=sys.stderr)
        return 1
    _util.write(jd_path, '\n'.join(l for i, l in enumerate(lines, 1) if i not in drop))
    print(f'Deleted {len(drop)} line(s): ' + ', '.join(f'L{n}' for n in sorted(chosen)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
