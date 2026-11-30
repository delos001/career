#!/usr/bin/env python3
"""
jd_marks.py - mark JD units as employment conditions, organizational
competencies or boilerplate

role-extract Phases 2 and 3. The jd-marker agent judges each unit of
scratch/jd_sentences.md as keep, condition, organizational or boilerplate;
this script gives
it the answer file and moves the marked units into the appendix of
jd_sentences.md, so later steps parse only the units that matter. Nothing is
deleted. Two subcommands:

  prefill  Write scratch/jd_marks.md: one row per unit of jd_sentences.md, in
           file order, with blank Answer and Reason cells. The agent fills the
           cells and never types a Unit ID, so it cannot drop, repeat or
           mistype one.
  apply    Check the filled file (the same Unit IDs in the same order as
           jd_sentences.md, every Answer filled with one of ANSWERS, every
           answer but keep with a Reason), then rewrite jd_sentences.md from jd.md with the
           marked units in its appendix. Any failure writes nothing and names
           the Unit IDs to fix.

Author  : Jason Delosh
Created : 2026-11-26
Project : career
Usage   : python scripts/jd_marks.py prefill --folder <app_folder>
          python scripts/jd_marks.py apply   --folder <app_folder>
Depends : pyyaml (via _config)
"""

import argparse
import os
import re
import sys

import _config
import _util
import jd_sentences


# ---------------------------------------------------------------------------
# The answer file
# ---------------------------------------------------------------------------

# The answers the agent may give; every one but keep moves a unit.
ANSWERS = ('keep', 'condition', 'organizational', 'boilerplate')

# Reason: for every answer but keep, the step that decided it and the sentence
# words relied on. Writing it makes the agent work the steps instead of
# matching a sentence to an example (2026-11-26: APP-016 S-045 was marked
# boilerplate on one shared word with the company's values, and reversed
# itself once asked to walk the steps).
_HEADER = ['| Unit ID | Answer | Reason |', '|---------|--------|--------|']

# The four parts a Reason must carry (2026-11-26): role or company, the
# purpose, the deciding step with its words, and "sure". Writing "sure" is the
# agent's check that it had no doubt; APP-016 S-045 and APP-018 S-038 were
# both marked despite doubt the agent admitted once asked to walk the steps.
_REASON_PARTS = (
    ('about: role or about: company', re.compile(r'\babout:\s*(role|company)\b', re.I)),
    ('purpose:', re.compile(r'\bpurpose:', re.I)),
    ('the deciding step (2a, 2b or 2c)', re.compile(r'\b2[abc]\b')),
    ('sure', re.compile(r'\bsure\W*$', re.I)),
)


def missing_reason_parts(reason):
    """Return the names of the Reason parts that are missing (all of them for a blank Reason)."""
    return [name for name, pattern in _REASON_PARTS if not pattern.search(reason)]


def render_blank(unit_list):
    """Return the answer file text: every unit's ID with a blank Answer and Reason."""
    return '\n'.join(_HEADER + [f"| {u['id']} |  |  |" for u in unit_list]) + '\n'


def parse(text):
    """Return [(unit id, answer, reason)] from the answer file's rows, in file order."""
    rows = []
    for line in text.split('\n'):
        body = line.strip()
        if not body.startswith('|') or body in _HEADER:
            continue
        cells = [c.strip() for c in body.strip('|').split('|')]
        if cells[0] == 'Unit ID' or set(cells[0]) <= set('-: '):
            continue
        rows.append((cells[0], cells[1] if len(cells) > 1 else '', ' | '.join(cells[2:]).strip()))
    return rows


def problems(rows, unit_list):
    """Return plain-English problems with the filled answers; empty when they can be applied."""
    expected = [u['id'] for u in unit_list]
    got = [uid for uid, _, _ in rows]
    found = []
    if got != expected:
        missing = [i for i in expected if i not in got]
        extra = [i for i in got if i not in expected]
        if missing:
            found.append(f"rows missing for: {', '.join(missing)}")
        if extra:
            found.append(f"rows for units jd_sentences.md does not have: {', '.join(extra)}")
        if not missing and not extra:
            found.append('the rows are repeated or out of order; run prefill again')
    blank = [uid for uid, a, _ in rows if not a]
    if blank:
        found.append(f"no answer for: {', '.join(blank)}")
    bad = [f'{uid} ({a})' for uid, a, _ in rows if a and a not in ANSWERS]
    if bad:
        found.append(f"answers other than {', '.join(ANSWERS)}: {', '.join(bad)}")
    unexplained = [uid for uid, a, r in rows if a in ANSWERS and a != 'keep' and not r]
    if unexplained:
        found.append(f"no reason for: {', '.join(unexplained)}")
    partial = [f"{uid} (missing {', '.join(missing_reason_parts(r))})" for uid, a, r in rows
               if a in ANSWERS and a != 'keep' and r and missing_reason_parts(r)]
    if partial:
        found.append(f"incomplete reason for: {'; '.join(partial)}")
    return found


# ---------------------------------------------------------------------------
# Subcommands
# ---------------------------------------------------------------------------

def _paths(folder, cfg):
    """Return (jd_sentences.md path, jd_marks.md path) in the scratch folder."""
    fn = cfg['filenames']
    scratch = os.path.join(folder, fn['scratch_subdir'])
    return os.path.join(scratch, fn['jd_sentences_file']), os.path.join(scratch, fn['jd_marks_file'])


def _jd_order(unit):
    """Sort key putting units back in JD order: 'S-046b' -> (46, 'b')."""
    uid = unit['id']
    sid = jd_sentences.sentence_id(uid)
    return int(sid[2:]), uid[len(sid):]


def _units_on_file(sentences):
    """Return the units of jd_sentences.md in JD order, failing when it is missing or empty.

    A file already marked lists its appendix last, so the units are sorted
    back into JD order by Unit ID.
    """
    if not os.path.isfile(sentences):
        raise FileNotFoundError(f'{sentences} not found; run jd_sentences.py first')
    unit_list = jd_sentences.read(_util.read(sentences))
    if not unit_list:
        raise ValueError(f'{sentences} holds no units; rerun jd_sentences.py')
    return sorted(unit_list, key=_jd_order)


def cmd_prefill(folder, repo_root, cfg):
    """Write the blank answer file, replacing any earlier one."""
    sentences, marks_path = _paths(folder, cfg)
    unit_list = _units_on_file(sentences)
    _util.write(marks_path, render_blank(unit_list))
    print(f'{marks_path} ({len(unit_list)} units)')


def cmd_apply(folder, repo_root, cfg):
    """Check the filled answer file and rewrite jd_sentences.md with the appendix."""
    sentences, marks_path = _paths(folder, cfg)
    on_file = _units_on_file(sentences)
    if not os.path.isfile(marks_path):
        raise FileNotFoundError(f'{marks_path} not found; run prefill and the jd-marker agent first')
    rows = parse(_util.read(marks_path))
    found = problems(rows, on_file)
    if found:
        raise ValueError('; '.join(found) + '; nothing written')
    dest, text, unit_list = jd_sentences.build(folder, repo_root, cfg,
                                               {uid: a for uid, a, _ in rows if a != 'keep'})
    # The agent judged the units on file; jd.md must still give the same ones.
    if [(u['id'], u['text']) for u in unit_list] != [(u['id'], u['text']) for u in on_file]:
        raise ValueError(f'jd.md no longer gives the units in {sentences}; '
                         'rerun jd_sentences.py, prefill and the jd-marker agent; nothing written')
    _util.write(dest, text)
    counts = {a: sum(1 for _, x, _ in rows if x == a) for a in ANSWERS}
    print(f"{dest} (" + ', '.join(f'{a} {n}' for a, n in counts.items()) + ')')


# ---------------------------------------------------------------------------
# Command-line entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='Mark JD units held back from the parse.')
    parser.add_argument('command', choices=['prefill', 'apply'])
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    repo_root, cfg = _config.load()
    try:
        {'prefill': cmd_prefill, 'apply': cmd_apply}[args.command](args.folder, repo_root, cfg)
    except (FileNotFoundError, ValueError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
