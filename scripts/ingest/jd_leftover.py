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
          the JD body, none twice) and print each line with its reason. Exit 1,
          listing what is wrong, when the list cannot be used.
  delete  remove the named lines from jd.md. Only lines on the agent's list can
          be named.

Run it before any layout fix (ingest/jd_normalize.py): line numbers are those
of jd.md when the agent read it.

Author    : Jason Delosh
Created   : 2026-12-04
Project   : career
Usage     : python scripts/ingest/jd_leftover.py show --folder <app_folder>
            python scripts/ingest/jd_leftover.py delete --folder <app_folder> --lines L3 L7
Depends   : scripts/_config.py, scripts/_util.py, scripts/jd_sentences.py (body start)
"""

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _config  # noqa: E402
import _util  # noqa: E402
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
    if body == ['none']:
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
# Command-line entry point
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
    jd_path = os.path.join(args.folder, fn['jd_file'])
    list_path = os.path.join(args.folder, fn['scratch_subdir'], fn['jd_leftover_file'])
    for p in (jd_path, list_path):
        if not os.path.isfile(p):
            print(f'Error: {p} not found', file=sys.stderr)
            return 1
    lines = _util.read(jd_path).split('\n')
    rows, problems = found(_util.read(list_path), lines)
    if problems:
        print('The list cannot be used:\n' + '\n'.join(f'  {p}' for p in problems), file=sys.stderr)
        return 1

    if args.command == 'show':
        if not rows:
            print('Nothing found.')
            return 0
        print(f'{len(rows)} line(s) that may not be part of the job ad:')
        for n, reason in rows:
            print(f'  L{n}: {lines[n - 1].strip()}\n      ({reason})')
        return 0

    if not args.lines:
        print('Error: delete needs --lines', file=sys.stderr)
        return 1
    try:
        chosen = {int(a.upper().removeprefix('L')) for a in args.lines}
    except ValueError:
        print('Error: --lines takes line numbers such as L3', file=sys.stderr)
        return 1
    listed = {n for n, _ in rows}
    if chosen - listed:
        print('Error: not on the reviewer\'s list: ' + ', '.join(f'L{n}' for n in sorted(chosen - listed)),
              file=sys.stderr)
        return 1
    _util.write(jd_path, '\n'.join(l for i, l in enumerate(lines, 1) if i not in chosen))
    print(f'Deleted {len(chosen)} line(s): ' + ', '.join(f'L{n}' for n in sorted(chosen)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
