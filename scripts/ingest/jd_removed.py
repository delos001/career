#!/usr/bin/env python3
"""
jd_removed.py - list the job description lines the user deleted

role-intake copies jd_raw.txt to jd.md unchanged and the user deletes what is
not part of the posting. This lists every line of jd_raw.txt that is no longer
in jd.md, so the user can put back any that were needed. A line the user only
shortened counts as removed. Blank lines and jd.md's identity header are
ignored. Lines are compared with spaces trimmed.

Run it before any layout fix (ingest/jd_form.py): a fix changes lines, which
would then show up here as removals.

Author    : Jason Delosh
Created   : 2026-12-04
Project   : career
Usage     : python scripts/ingest/jd_removed.py --folder <app_folder>
Depends   : scripts/_config.py, scripts/_util.py, scripts/jd_sentences.py (body start)
"""

import argparse
import difflib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _config  # noqa: E402
import _util  # noqa: E402
import jd_sentences  # noqa: E402


# ---------------------------------------------------------------------------
# Comparing
# ---------------------------------------------------------------------------

def removed(raw_text, jd_text):
    """Return [(raw line number, text)] for each non-blank jd_raw.txt line missing from jd.md, in order."""
    raw = [(n, line.strip()) for n, line in enumerate(raw_text.split('\n'), start=1) if line.strip()]
    jd_lines = jd_text.split('\n')
    kept = [line.strip() for line in jd_lines[jd_sentences._body_start(jd_lines):] if line.strip()]
    matcher = difflib.SequenceMatcher(None, [t for _, t in raw], kept, autojunk=False)
    out = []
    for op, i1, i2, _, _ in matcher.get_opcodes():
        if op in ('delete', 'replace'):
            out.extend(raw[i1:i2])
    return out


# ---------------------------------------------------------------------------
# Command-line entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='List the JD lines deleted from jd.md.')
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    _, cfg = _config.load()
    fn = cfg['filenames']
    paths = [os.path.join(args.folder, fn[k]) for k in ('jd_raw_file', 'jd_file')]
    for p in paths:
        if not os.path.isfile(p):
            print(f'Error: {p} not found', file=sys.stderr)
            return 1
    lines = removed(_util.read(paths[0]), _util.read(paths[1]))
    if not lines:
        print('No lines were removed.')
        return 0
    print(f'{len(lines)} line(s) removed:')
    for n, text in lines:
        print(f'  L{n}: {text}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
