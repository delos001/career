#!/usr/bin/env python3
"""
jd_split_check.py - check the jd-splitter's statements against the JD units

role-extract runs this after the jd-splitter agent writes
scratch/jd_split.md. The file holds one '## <Unit ID>' block per kept unit:
an optional 'Label:' line, statements with no head, then 'Head:' lines each
followed by the statements that start with it. A statement line is
'- NN <text>', its full ID the unit's ID plus NN (03 under S-001 is
S-001-03); with a head, the statement is the head followed by its text.

It compares the statements with the kept units of scratch/jd_sentences.md
(those above the appendix) and fails when the split lost or invented
anything, or the file does not follow that form:

  - a line the form does not allow;
  - a kept unit with no block, a unit given two blocks, or a block for a unit
    that is not kept (an appendix unit or an unknown ID);
  - statement IDs that are not the unit's ID numbered 01, 02 and on, in order;
  - a blank statement, or a head with no statement under it;
  - a Label that is not the exact start of its unit's text;
  - an added word: a statement word not in its unit, other than the linking
    words the splitter is allowed to add (ALLOWED);
  - a dropped word: a content word of the unit found in neither its
    statements nor its Label.

Words are compared after a light stem, so verb and plural forms match
(lead/leads, oversee/oversees). A failure names each unit and its words,
writes them to scratch/jd_split_problems.md for the splitter's rerun, and
exits 1. A pass removes that file.

Author  : Jason Delosh
Created : 2026-12-01
Project : career
Usage   : python scripts/jd_split_check.py --folder <app_folder>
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
# Words
# ---------------------------------------------------------------------------

# Words the split prompt lets a statement add: the linking words, and
# "include" from its example-list wording ("The languages include SAS").
ALLOWED = {'the', 'is', 'are', 'has', 'requires', 'require', 'a', 'an', 'include', 'includes',
           'to'}   # "to" writes a "that" clause as a purpose ("The suites are to empower"; 2026-12-02)

# Function words a unit may lose without losing meaning. Negation and modal
# words (not, may, must, should, can) are not among them: dropping one turns
# "must not share" into "shares" or "may include" into "includes". "will" is:
# in a JD "will develop" and "develops" state the same duty (2026-12-01, APP-026).
STOP = set("""a an the and or of to in on for with by as at from into within across
this that these those is are be been being will which who whom whose
its it their our your we you they such including e g etc but also well both
other any all each per via than then so while them""".split())

# Irregular forms the suffix rules cannot reach.
IRREGULAR = {'led': 'lead'}


def words(text):
    """Return the lower-case words of a text (letters and digits, apostrophe kept)."""
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower().replace('’', "'"))


def stem(w):
    """Return a light stem so verb and plural forms match.

    The suffix is cut first, then one final 'e', so a form ending in 'es'
    keeps matching its base: oversees -> oversee -> overse, and
    oversee -> overse. (The probe cut 'es' whole, so oversees became 'overs'
    and never matched oversee.) A base of two or three letters is cut too, so
    goes -> goe -> go matches go, and using -> us matches uses -> use -> us
    (2026-12-01, APP-026).
    """
    w = IRREGULAR.get(w, w)
    w = re.sub(r"'s$", '', w)
    for suf in ('ings', 'ing', 'ies', 'ied', 'ed', 's'):
        # A final s after u, s or i is not a plural: focus, process, analysis
        # (focus -> focu never matched focusing -> focus; 2026-12-02, APP-026).
        if suf == 's' and w.endswith(('us', 'ss', 'is')):
            continue
        # The rest must keep a vowel, so a base that ends in the suffix is
        # not cut: bring -> br never matched bringing -> bring (2026-12-03, APP-017).
        if w.endswith(suf) and len(w) - len(suf) >= 2 and re.search('[aeiouy]', w[:-len(suf)]):
            w = w[:-len(suf)] + ('y' if suf in ('ies', 'ied') else '')
            break
    if len(w) >= 3 and w.endswith('e'):
        w = w[:-1]
    return re.sub(r'([b-df-hj-np-tv-z])\1$', r'\1', w)   # spann -> span


# ---------------------------------------------------------------------------
# The split file
# ---------------------------------------------------------------------------

_UNIT_RE = re.compile(r'^## (S-\d+[a-z]?)$')
_LABEL_RE = re.compile(r'^Label:\s*(.*)$')
_HEAD_RE = re.compile(r'^Head:\s*(.*)$')
_STATEMENT_RE = re.compile(r'^- (\d+)(?:\s+(.*))?$')


def parse(text):
    """Return (units, problems) from jd_split.md text.

    units is [{'id', 'label', 'heads', 'statements'}] in file order, where
    statements is [(statement id, head, text)] and heads counts the statements
    under each head. problems lists lines the form does not allow.
    """
    units, found = [], []
    unit, head = None, ''
    for n, raw in enumerate(text.split('\n'), 1):
        line = raw.strip()
        if not line or line == '# JD split':
            continue
        m = _UNIT_RE.match(line)
        if m:
            unit, head = {'id': m.group(1), 'label': '', 'heads': {}, 'statements': []}, ''
            units.append(unit)
            continue
        if unit is None:
            found.append(f'line {n}: text before the first unit block: {line}')
            continue
        m = _LABEL_RE.match(line)
        if m and not unit['statements'] and not head and not unit['label']:
            unit['label'] = m.group(1).strip()
            continue
        m = _HEAD_RE.match(line)
        if m:
            head = m.group(1).strip()
            if not head:
                found.append(f'{unit["id"]}: a blank head')
            unit['heads'][head] = unit['heads'].get(head, 0)
            continue
        m = _STATEMENT_RE.match(line)
        if m:
            # The unit heading supplies the rest of the ID: 03 under S-001 is S-001-03.
            sid = f'{unit["id"]}-{m.group(1)}'
            unit['statements'].append((sid, head, (m.group(2) or '').strip()))
            if head:
                unit['heads'][head] += 1
            continue
        found.append(f'{unit["id"]}: a line the form does not allow: {line}')
    return units, found


# ---------------------------------------------------------------------------
# The check
# ---------------------------------------------------------------------------

# Written into scratch on a failure, removed on a pass.
PROBLEMS_FILE = 'jd_split_problems.md'


def problems(kept, units, found=None):
    """Return the problems found, each naming its unit; [] when the split holds.

    kept maps each kept Unit ID to its text; units and found are parse()'s output.
    """
    found = list(found or [])
    ids = [u['id'] for u in units]
    missing = [u for u in kept if u not in ids]
    if missing:
        found.append('no statement for: ' + ', '.join(missing))
    extra = [u for u in ids if u not in kept]
    if extra:
        found.append('statements for units that are not kept: ' + ', '.join(extra))
    twice = sorted({u for u in ids if ids.count(u) > 1})
    if twice:
        found.append('units with two blocks: ' + ', '.join(twice))

    for unit in units:
        uid, text = unit['id'], kept.get(unit['id'])
        if text is None:
            continue
        rows = unit['statements']
        if not rows:
            found.append(f'no statement for: {uid}')
            continue
        expected = [f'{uid}-{i:02d}' for i in range(1, len(rows) + 1)]
        if [sid for sid, _, _ in rows] != expected:
            found.append(f'{uid}: statements are not numbered 01 to {len(rows):02d} in order')
        if any(not s for _, _, s in rows):
            found.append(f'{uid}: a blank statement')
        empty = [h for h, count in unit['heads'].items() if h and not count]
        if empty:
            found.append(f'{uid}: a head with no statement: ' + '; '.join(empty))
        label = unit['label']
        if label and not (text.startswith(label) and len(label) < len(text)):
            found.append(f'{uid}: label is not the start of the unit: {label}')

        statements = [f'{h} {s}'.strip() for _, h, s in rows]
        source = {stem(w) for w in words(text)}
        added = sorted({w for s in statements for w in words(s)
                        if w not in ALLOWED and stem(w) not in source})
        if added:
            found.append(f'{uid}: words not in the unit: ' + ', '.join(added))
        said = {stem(w) for w in words(' '.join(statements + [label]))}
        dropped = sorted({w for w in words(text) if w not in STOP and stem(w) not in said})
        if dropped:
            found.append(f'{uid}: unit words in no statement or label: ' + ', '.join(dropped))
    return found


def check(folder, cfg):
    """Check one application's split; return (statements, kept units). Raises on a problem."""
    fn = cfg['filenames']
    scratch = os.path.join(folder, fn['scratch_subdir'])
    sentences_path = os.path.join(scratch, fn['jd_sentences_file'])
    split_path = os.path.join(scratch, fn['jd_split_file'])
    for path in (sentences_path, split_path):
        if not os.path.isfile(path):
            raise FileNotFoundError(f'{path} not found')
    problems_path = os.path.join(scratch, PROBLEMS_FILE)
    kept = {u['id']: u['text'] for u in jd_sentences.read(_util.read(sentences_path)) if not u['mark']}
    units, unreadable = parse(_util.read(split_path))
    found = problems(kept, units, unreadable)
    if found:
        # The skill hands this file to the splitter's rerun, so the problems
        # reach the agent without the orchestrator retyping them.
        _util.write(problems_path, '# Split problems\n\n' + ''.join(f'- {p}\n' for p in found))
        raise ValueError('\n'.join(found) + f'\nProblems written to {problems_path}')
    if os.path.isfile(problems_path):
        os.remove(problems_path)
    return sum(len(u['statements']) for u in units), len(kept)


# ---------------------------------------------------------------------------
# Command-line entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Check the jd-splitter's statements against the JD units.")
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    _, cfg = _config.load()
    try:
        n_rows, n_units = check(args.folder, cfg)
    except (FileNotFoundError, ValueError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    print(f'{n_rows} statements for {n_units} kept units; nothing lost or added')
    return 0


if __name__ == '__main__':
    sys.exit(main())
