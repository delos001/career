#!/usr/bin/env python3
"""
piece_labels.py - give the piece-labels agent its units, then check and save the labels

jd-extract Phase 5. Every main piece of scratch/sentence_pieces_validated.md
gets one label (O*NET's groups, plus this project's Leeway and Why) from the
piece-labels agent, which answers a fixed set of questions for each. The agent
only judges; this script builds what it reads and checks what it writes. Two
subcommands:

  units  Write scratch/piece_units.md: the employer's name from the session
         log, then one block per main piece, in a fixed shuffled order:

             ## M001

             Heading: Duties
                1. [2 who or what] You
             -> 2. [main] will lead
                3. [2 what] the analytics team

         The block holds the main piece (marked '->'), every piece that leads
         to it by its links, and the section heading the sentence stands
         under. The shuffle keeps the main pieces of one sentence apart, as in
         every test of the questions (design/jd_split_design.md). An earlier
         run's answers and labeled file are removed, so a run that stops
         leaves nothing stale.
  save   Check the agent's scratch/piece_labels.tsv, one tab-separated line
         per block: the block's ID, the answer to each question it passed
         through, then the label. Fails when a block has no line or two, a
         line names no block, an answer is not one the questions offer, or
         the label is not the one the answers lead to; it names each and
         exits 1, and the skill reruns the agent once. A run that holds is
         written to scratch/sentence_pieces_labeled.md: the validated pieces
         with the label in each main piece's tag,

             2. [main, label: Work Activities] will lead

         With --provisional (the skill's second failure) the lines that hold
         are saved, the file's second line says how many main pieces have no
         label, and the faults are appended to design/build_issues.md.

The labeled file with its labels taken out must read back to the validated
file, so saving cannot change a piece or a link.

Author  : Jason Delosh
Created : 2026-12-28
Project : career
Usage   : python scripts/piece_labels.py units --folder <app_folder>
          python scripts/piece_labels.py save  --folder <app_folder> [--provisional]
Depends : pyyaml (via _config)
"""

import argparse
import datetime
import os
import random
import re
import sys

import _config
import _util
import jd_splitter
import sentence_pieces_validate as spv
from _artifact_parse import _metadata_fields


# ---------------------------------------------------------------------------
# The questions' answers and the label each leads to
# Closed sets, as .claude/agents/piece-labels.md gives them; a test checks
# that every label here is one the agent's questions name, and the reverse.
# ---------------------------------------------------------------------------

# Q3's numbered answers.
Q3_LABELS = {'1': 'Education', '2': 'Licensing', '3': 'Experience and Training', '4': 'Work Styles',
             '5': 'Abilities', '6': 'Skills'}

# Q1 answers that give a label with no further question.
Q1_LABELS = {'C': 'Work Context', 'E': 'Leeway', 'F': 'Why'}

# Q2's two answers.
Q2_LABELS = {'yes': 'Work Activities', 'no': 'Tasks'}

NONE = 'None'
LABELS = sorted({*Q3_LABELS.values(), *Q1_LABELS.values(), *Q2_LABELS.values(), NONE})

# The order every run shuffles the blocks in.
SEED = 101

# Regexes: a piece line's number; a label in a saved tag; the provisional line.
_NUMBER_RE = re.compile(r'^\s*(\d+)\. \[')
_TAG_END_RE = re.compile(r'^(\s*\d+\. \[[^\]]+)(\].*)$')
_LABEL_RE = re.compile(r', label: ([^,\]]+)(?=\])')
_PROVISIONAL_RE = re.compile(r'(?m)^Provisional: .*\n\n')


# ---------------------------------------------------------------------------
# The units the agent reads
# ---------------------------------------------------------------------------

def _paths(folder, cfg):
    """Return the scratch paths this script reads and writes, by short name."""
    fn = cfg['filenames']
    scratch = os.path.join(folder, fn['scratch_subdir'])
    return {'sentences': os.path.join(scratch, fn['jd_sentences_file']),
            'pieces': os.path.join(scratch, fn['sentence_pieces_validated_file']),
            'units': os.path.join(scratch, fn['piece_units_file']),
            'answers': os.path.join(scratch, fn['piece_labels_file']),
            'labeled': os.path.join(scratch, fn['sentence_pieces_labeled_file']),
            'log': os.path.join(folder, fn['session_log_file'])}


def _employer(log_path):
    """Return the company name from the session log's metadata."""
    if not os.path.isfile(log_path):
        raise FileNotFoundError(f'{log_path} not found')
    company = (_metadata_fields(_util.read(log_path)) or {}).get('Company')
    if not company:
        raise ValueError(f'{log_path} has no Company in its metadata')
    return company


def _linked(rows, main):
    """Return the numbers of the main piece and every other piece that leads to it by its links."""
    keep, grew = {main}, True
    while grew:
        grew = False
        for n, (_, links, _, _) in rows.items():
            if n not in keep and links != ['main'] and any(int(x) in keep for x in links):
                keep.add(n)
                grew = True
    return keep


def blocks(paths):
    """Return [block dict] for every main piece, shuffled: id, sentence, main (piece number), heading, lines.

    Raises FileNotFoundError when an input is missing and ValueError when a
    sentence of the pieces file is not in jd_sentences.md.
    """
    for key in ('sentences', 'pieces'):
        if not os.path.isfile(paths[key]):
            raise FileNotFoundError(f'{paths[key]} not found')
    text = _util.read(paths['pieces'])
    headings = {u['id']: u['heading'] for u in jd_splitter.read(_util.read(paths['sentences']))}
    raw, uid = {}, None                                   # each piece line as saved, by sentence and number
    for line in text.splitlines():
        if line.startswith('## '):
            uid = line[3:].strip()
        m = _NUMBER_RE.match(line)
        if m and uid:
            raw.setdefault(uid, {})[int(m[1])] = line.strip()
    out = []
    for uid, rows in spv.parse(text).items():
        if uid not in headings:
            raise ValueError(f'{uid} is in {paths["pieces"]} but not in {paths["sentences"]}')
        for n in sorted(rows):
            if rows[n][1] != ['main']:
                continue
            keep = _linked(rows, n)
            out.append({'sentence': uid, 'main': n, 'heading': headings[uid] or '(no heading)',
                        'lines': [('-> ' if k == n else '   ') + raw[uid][k] for k in sorted(keep)]})
    if not out:
        raise ValueError(f'{paths["pieces"]} holds no main piece')
    random.Random(SEED).shuffle(out)
    width = max(3, len(str(len(out))))
    for i, block in enumerate(out, 1):
        block['id'] = f'M{i:0{width}d}'
    return out


def render(block_list, employer):
    """Return the units file text."""
    out = ['# Units', '', f'Employer: {employer}', '']
    for b in block_list:
        out += [f"## {b['id']}", '', f"Heading: {b['heading']}"] + b['lines'] + ['']
    return '\n'.join(out)


# ---------------------------------------------------------------------------
# The answers the agent writes
# ---------------------------------------------------------------------------

def derive(fields):
    """Return (label, None) for one line's fields after the block ID, or (None, problem).

    The line's last field is the label the agent wrote; the others are its
    answers. The label returned is the one the answers lead to.
    """
    if len(fields) < 3:
        return None, 'too few fields'
    q1, wrote = fields[0].upper(), fields[-1]
    label = None
    if q1 == 'A':
        if len(fields) != 4 or fields[2].lower() not in Q2_LABELS:
            return None, 'for A: the term (or a hyphen), then Yes or No, then the label'
        if (fields[2].lower() == 'yes') != (fields[1] == '-'):
            return None, 'for A: Yes goes with a hyphen, No with the term'
        label = Q2_LABELS[fields[2].lower()]
    elif q1 == 'B':
        if len(fields) != 3 or fields[1] not in Q3_LABELS:
            return None, 'for B: the Q3 answer (1 to 6), then the label'
        label = Q3_LABELS[fields[1]]
    elif q1 in Q1_LABELS:
        if len(fields) != 3 or fields[1] != '-':
            return None, f'for {q1}: a hyphen, then the label'
        label = Q1_LABELS[q1]
    elif q1 == 'D':
        if len(fields) != 4 or fields[1] not in ('1', '2', '3', '4', '5'):
            return None, 'for D: the Q4 answer (1 to 5), one more field, then the label'
        q4, more = fields[1], fields[2]
        if q4 == '3':
            if more not in Q3_LABELS:
                return None, 'for D with Q4 answer 3: the Q3 answer (1 to 6)'
            label = Q3_LABELS[more]
        elif q4 == '4':
            label = Q2_LABELS['yes' if more == '-' else 'no']
        elif more != '-':
            return None, f'for D with Q4 answer {q4}: a hyphen'
        else:
            label = 'Work Context' if q4 == '2' else NONE
    else:
        return None, f'Q1 answer "{fields[0]}" is not A to F'
    if wrote.lower() != label.lower():
        return None, f'the answers lead to {label}, the line says {wrote}'
    return label, None


def read_answers(text, ids):
    """Return ({block id: label}, [problem]) for the agent's answers against the block IDs."""
    labels, faults, seen = {}, [], set()
    for no, line in enumerate(text.lstrip('\ufeff').splitlines(), 1):
        if not line.strip():
            continue
        fields = [f.strip() for f in line.split('\t')]
        uid = fields[0]
        if uid not in ids:
            faults.append(f'line {no}: "{uid}" is not a unit')
            continue
        if uid in seen:
            faults.append(f'{uid}: answered twice')
            labels.pop(uid, None)
            continue
        seen.add(uid)
        label, problem = derive(fields[1:])
        if problem:
            faults.append(f'{uid}: {problem}')
        else:
            labels[uid] = label
    faults += [f'{uid}: no answer' for uid in ids if uid not in seen]
    return labels, faults


# ---------------------------------------------------------------------------
# The labeled file
# ---------------------------------------------------------------------------

def labels(text):
    """Return {sentence id: {piece number: label}} from labeled-file text, for the steps that read it."""
    out, uid = {}, None
    for line in text.splitlines():
        if line.startswith('## '):
            uid = line[3:].strip()
        n, found = _NUMBER_RE.match(line), _LABEL_RE.search(line)
        if n and found and uid:
            out.setdefault(uid, {})[int(n[1])] = found[1]
    return out


def unlabeled(text):
    """Return labeled-file text as the validated file it was built from."""
    return _PROVISIONAL_RE.sub('', '\n'.join(_LABEL_RE.sub('', line) if _NUMBER_RE.match(line) else line
                                             for line in text.split('\n')))


def _labeled_text(pieces_text, by_piece, missing):
    """Return the pieces text with each main piece's label in its tag, marked provisional when some are missing."""
    out, uid = [], None
    for line in pieces_text.split('\n'):
        if line.startswith('## '):
            uid = line[3:].strip()
        n, m = _NUMBER_RE.match(line), _TAG_END_RE.match(line)
        if n and m and (uid, int(n[1])) in by_piece:
            line = f'{m[1]}, label: {by_piece[(uid, int(n[1]))]}{m[2]}'
        out.append(line)
    text = '\n'.join(out)
    if missing:
        head, sep, rest = text.partition('\n\n')
        text = (f'{head}{sep}Provisional: {missing} main pieces have no label; see design/build_issues.md.\n\n{rest}')
    return text


def _log_provisional(repo_root, cfg, folder, faults):
    """Append the faults of a provisional save to the build issues log."""
    path = os.path.join(repo_root, cfg['paths']['design'], cfg['filenames']['build_issues_log'])
    record = (f'\n## jd-extract {os.path.basename(folder)}: piece labels saved provisional - '
              f'{datetime.date.today().isoformat()}\n\n'
              'The piece-labels agent failed the check twice. Main pieces named below have no label in '
              '`scratch/sentence_pieces_labeled.md`; the agent\'s lines are in `scratch/piece_labels.tsv`.\n\n'
              + '\n'.join(f'- {f}' for f in faults) + '\n')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    _util.write(path, (_util.read(path) if os.path.isfile(path) else '# Build Issues\n') + record)
    return path


# ---------------------------------------------------------------------------
# Subcommands
# ---------------------------------------------------------------------------

def write_units(folder, cfg):
    """Write the units file, removing an earlier run's answers and labeled file; return (path, blocks)."""
    paths = _paths(folder, cfg)
    block_list = blocks(paths)
    text = render(block_list, _employer(paths['log']))
    for key in ('answers', 'labeled'):
        if os.path.isfile(paths[key]):
            os.remove(paths[key])
    _util.write(paths['units'], text)
    return paths['units'], len(block_list)


def save(folder, repo_root, cfg, provisional=False):
    """Check the answers and write the labeled file; return (path, {label: count}, faults).

    Raises ValueError naming every fault when the answers fail the check and
    provisional is not set, or when the pieces changed after the units were
    written; FileNotFoundError when an input is missing.
    """
    paths = _paths(folder, cfg)
    for key in ('units', 'answers'):
        if not os.path.isfile(paths[key]):
            raise FileNotFoundError(f'{paths[key]} not found')
    block_list = blocks(paths)
    if render(block_list, _employer(paths['log'])) != _util.read(paths['units']):
        raise ValueError(f'the pieces, headings or employer changed after {paths["units"]} was written; '
                         'run units and the piece-labels agent again')
    by_id, faults = read_answers(_util.read(paths['answers']), [b['id'] for b in block_list])
    if faults and not provisional:
        raise ValueError('\n'.join(faults))
    by_piece = {(b['sentence'], b['main']): by_id[b['id']] for b in block_list if b['id'] in by_id}
    pieces_text = _util.read(paths['pieces'])
    text = _labeled_text(pieces_text, by_piece, len(block_list) - len(by_piece))
    if unlabeled(text) != pieces_text:
        raise RuntimeError('adding the labels changed a piece or a link')
    _util.write(paths['labeled'], text)
    if faults:
        _log_provisional(repo_root, cfg, folder, faults)
    counts = {name: sum(1 for v in by_piece.values() if v == name) for name in LABELS}
    return paths['labeled'], {k: v for k, v in counts.items() if v}, faults


# ---------------------------------------------------------------------------
# Command-line entry point
# Reports failure to stderr with exit 1 so the calling skill reruns or halts
# per global-rules.md.
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Build the piece-labels agent's units, then check and save its labels.")
    parser.add_argument('command', choices=['units', 'save'])
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    parser.add_argument('--provisional', action='store_true',
                        help='save only: keep the labels that pass and log the rest (second failure)')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    repo_root, cfg = _config.load()
    folder = os.path.abspath(args.folder)
    try:
        if args.command == 'units':
            path, n = write_units(folder, cfg)
            print(f'{path} ({n} main pieces)')
        else:
            path, counts, faults = save(folder, repo_root, cfg, args.provisional)
            note = f'; PROVISIONAL, {len(faults)} problems logged' if faults else ''
            print(f'{path} (' + ', '.join(f'{k} {v}' for k, v in counts.items()) + f'{note})')
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
