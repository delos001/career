#!/usr/bin/env python3
"""
sentence_parse.py - check the sentence parser's draft and save the pieces

jd-extract Phase 4 runs this after the sentence-parser agent writes
scratch/sentence_parse.md, its draft. The draft holds one '## <Unit ID>' block
per kept unit of scratch/jd_sentences.md, each piece on its own line with its
label, and a context line under a piece that has context:

    ## S-004
    1. [Tasks] Lead the analytics team
       context: across three sites
    2. [Skills] SQL

The agent only judges; this script checks the form of what it wrote and adds
what a script can know. Two steps:

1. Check. Fails when a kept unit has no block or a block with no piece, a
   block is for a unit that is not kept or comes twice, a piece's label is
   not one the agent's Labels section names, the piece numbers of a block do
   not run 1, 2, 3, a context line has no piece or a piece has two, or a line
   is in none of these forms. It names each unit and exits 1; the skill reruns
   the agent once. It does not judge the wording of a piece: the parser may
   reorder and repeat a sentence's words so a piece reads alone, so a word
   check would refuse sound pieces (probes/sentence_parser/README.md).
2. Save. Writes scratch/jd_pieces.md: the blocks in job-description order,
   each with the section heading its sentence stands under, so a need that is
   "preferred" only by its heading keeps that:

       ## S-004
       heading: Qualifications > Preferred
       1. [Tasks] Lead the analytics team
          context: across three sites

   The saved file is read back and must hold the same pieces as the draft, so
   saving cannot change one. With --provisional (the skill's second failure)
   the sentences that pass are saved, the file's third line says how many
   have no pieces, and the faults are appended to design/build_issues.md.

An earlier jd_pieces.md is removed before the check, so a run that fails
leaves nothing stale.

Author  : Jason Delosh
Created : 2026-12-29
Project : career
Usage   : python scripts/sentence_parse.py --folder <app_folder> [--provisional]
Depends : pyyaml (via _config)
"""

import argparse
import datetime
import os
import re
import sys

import _config
import _util
import jd_splitter


# ---------------------------------------------------------------------------
# Line forms
# ---------------------------------------------------------------------------

# Regexes: a block's heading ('## S-004'); a piece line ('2. [Skills] SQL');
# a context line; the saved file's heading line; its provisional line.
_BLOCK_RE = re.compile(r'^## (\S+)\s*$')
_PIECE_RE = re.compile(r'^\s*(\d+)\. \[([^\]]*)\]\s*(.*?)\s*$')
_CONTEXT_RE = re.compile(r'^\s+context:\s*(.*?)\s*$')
_HEADING_RE = re.compile(r'^heading: (.*?)\s*$')
_PROVISIONAL_RE = re.compile(r'^Provisional: ')

# Regex: a label bullet of the agent's Labels section ('- **Tasks:** ...').
_LABEL_BULLET_RE = re.compile(r'(?m)^- \*\*([^*:]+):\*\*')

NO_HEADING = '(no heading)'
TITLE = '# JD pieces'


# ---------------------------------------------------------------------------
# The labels the agent may write
# Read from the agent's own definition, so the two cannot differ.
# ---------------------------------------------------------------------------

def labels(agent_text):
    """Return the label names of the agent's '## Labels' section, in its order.

    Raises ValueError when the section or its bullets are missing.
    """
    m = re.search(r'(?ms)^## Labels\n(.*?)(?=^## |\Z)', agent_text)
    names = [n.strip() for n in _LABEL_BULLET_RE.findall(m.group(1))] if m else []
    if not names:
        raise ValueError('the sentence-parser agent has no "## Labels" section with "- **Name:**" bullets')
    return names


# ---------------------------------------------------------------------------
# Reading the draft and the saved file
# ---------------------------------------------------------------------------

def parse(text, allowed=None):
    """Return ({unit id: {'heading': str, 'pieces': [(label, piece, context)]}}, [(unit id or '', problem)]).

    Reads the agent's draft and the saved file alike; the draft has no heading
    lines, so its headings are ''. allowed is the label names a piece may
    carry; None skips that check (reading a saved file back).
    """
    out, faults, uid = {}, [], None
    for raw in text.lstrip('\ufeff').split('\n'):
        line = raw.rstrip()
        if not line.strip() or line.strip() == TITLE or _PROVISIONAL_RE.match(line):
            continue
        block = _BLOCK_RE.match(line)
        if block:
            uid = block.group(1)
            if uid in out:
                faults.append((uid, 'parsed twice'))
            else:
                out[uid] = {'heading': '', 'pieces': []}
            continue
        if uid is None:
            faults.append(('', f'text before the first sentence: "{line.strip()[:60]}"'))
            continue
        pieces = out[uid]['pieces']
        heading = _HEADING_RE.match(line)
        if heading and not pieces:
            out[uid]['heading'] = heading.group(1)
            continue
        context = _CONTEXT_RE.match(line)
        if context:
            if not pieces:
                faults.append((uid, 'a context line with no piece above it'))
            elif pieces[-1][2]:
                faults.append((uid, f'piece {len(pieces)}: two context lines'))
            elif not context.group(1):
                faults.append((uid, f'piece {len(pieces)}: an empty context line'))
            else:
                pieces[-1] = (pieces[-1][0], pieces[-1][1], context.group(1))
            continue
        piece = _PIECE_RE.match(line)
        if piece:
            number, label, words = int(piece.group(1)), piece.group(2).strip(), piece.group(3)
            if number != len(pieces) + 1:
                faults.append((uid, f'piece {number}: the numbers do not run 1, 2, 3'))
            if allowed is not None and label not in allowed:
                faults.append((uid, f'piece {number}: label "{label}" is not one of {", ".join(allowed)}'))
            if not words:
                faults.append((uid, f'piece {number}: no words'))
            pieces.append((label, words, ''))
            continue
        faults.append((uid, f'a line in no known form: "{line.strip()[:60]}"'))
    return out, faults


def check(units, blocks):
    """Return [(unit id, problem)] for the draft's blocks against the kept units of jd_sentences.md."""
    kept = [u['id'] for u in units if not u['mark']]
    faults = [(uid, 'not parsed') for uid in kept if uid not in blocks]
    faults += [(uid, 'no pieces') for uid in kept if uid in blocks and not blocks[uid]['pieces']]
    faults += [(uid, 'parsed, but not a kept sentence') for uid in blocks if uid not in kept]
    return faults


# ---------------------------------------------------------------------------
# The saved file
# ---------------------------------------------------------------------------

def render(units, blocks, missing=0):
    """Return the saved file's text: the blocks given, in unit order, each with its heading."""
    out = [TITLE, '']
    if missing:
        out += [f'Provisional: {missing} sentences have no pieces; see design/build_issues.md.', '']
    for u in units:
        if u['id'] not in blocks:
            continue
        out += [f"## {u['id']}", f"heading: {u['heading'] or NO_HEADING}"]
        for n, (label, words, context) in enumerate(blocks[u['id']]['pieces'], 1):
            out.append(f'{n}. [{label}] {words}')
            if context:
                out.append(f'   context: {context}')
        out.append('')
    return '\n'.join(out)


def _paths(folder, repo_root, cfg):
    """Return the paths this script reads and writes, by short name."""
    fn = cfg['filenames']
    scratch = os.path.join(folder, fn['scratch_subdir'])
    return {'sentences': os.path.join(scratch, fn['jd_sentences_file']),
            'draft': os.path.join(scratch, fn['sentence_parse_file']),
            'saved': os.path.join(scratch, fn['jd_pieces_file']),
            'agent': os.path.join(repo_root, cfg['paths']['agents'], fn['sentence_parser_agent'])}


def _log_provisional(log_root, cfg, folder, faults):
    """Append the faults of a provisional save to the build issues log."""
    path = os.path.join(log_root, cfg['paths']['design'], cfg['filenames']['build_issues_log'])
    record = (f'\n## jd-extract {os.path.basename(folder)}: pieces saved provisional - '
              f'{datetime.date.today().isoformat()}\n\n'
              'The sentence-parser agent failed the check twice. Sentences named below have no pieces in '
              '`scratch/jd_pieces.md`; the agent\'s draft is `scratch/sentence_parse.md`.\n\n'
              + '\n'.join(f'- {uid + ": " if uid else ""}{problem}' for uid, problem in faults) + '\n')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    _util.write(path, (_util.read(path) if os.path.isfile(path) else '# Build Issues\n') + record)
    return path


def save(folder, repo_root, cfg, provisional=False, log_root=None):
    """Check the draft and write the saved file; return (path, sentences saved, {label: count}, faults).

    Raises ValueError naming every fault when the draft fails the check and
    provisional is not set; FileNotFoundError when an input is missing.
    log_root is where a provisional save's log goes; the repo root when None.
    """
    paths = _paths(folder, repo_root, cfg)
    for key in ('sentences', 'draft', 'agent'):
        if not os.path.isfile(paths[key]):
            raise FileNotFoundError(f'{paths[key]} not found')
    if os.path.isfile(paths['saved']):
        os.remove(paths['saved'])
    allowed = labels(_util.read(paths['agent']))
    units = jd_splitter.read(_util.read(paths['sentences']))
    blocks, faults = parse(_util.read(paths['draft']), allowed)
    faults += check(units, blocks)
    if faults and not provisional:
        raise ValueError('\n'.join(f'{uid + ": " if uid else ""}{problem}' for uid, problem in faults))
    kept = [u for u in units if not u['mark']]
    bad = {uid for uid, _ in faults if uid}
    good = {u['id']: blocks[u['id']] for u in kept if u['id'] in blocks and u['id'] not in bad}
    text = render(kept, good, len(kept) - len(good))
    back, back_faults = parse(text)
    if back_faults or {k: v['pieces'] for k, v in back.items()} != {k: v['pieces'] for k, v in good.items()}:
        raise RuntimeError('saving changed a piece')
    _util.write(paths['saved'], text)
    if faults:
        _log_provisional(log_root or repo_root, cfg, folder, faults)
    counts = {name: sum(1 for b in good.values() for label, _, _ in b['pieces'] if label == name) for name in allowed}
    return paths['saved'], len(good), {k: v for k, v in counts.items() if v}, faults


def read(text):
    """Return {unit id: {'heading': str, 'pieces': [(label, piece, context)]}} from jd_pieces.md text, for later steps."""
    return parse(text)[0]


# ---------------------------------------------------------------------------
# Command-line entry point
# Reports failure to stderr with exit 1 so the calling skill reruns or halts
# per global-rules.md.
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Check the sentence parser's draft and save the pieces.")
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    parser.add_argument('--provisional', action='store_true',
                        help='keep the sentences that pass and log the rest (second failure)')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    repo_root, cfg = _config.load()
    try:
        path, sentences, counts, faults = save(os.path.abspath(args.folder), repo_root, cfg, args.provisional)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    note = f'; PROVISIONAL, {len(faults)} problems logged' if faults else ''
    print(f'{path} ({sentences} sentences, {sum(counts.values())} pieces: '
          + ', '.join(f'{k} {v}' for k, v in counts.items()) + f'{note})')
    return 0


if __name__ == '__main__':
    sys.exit(main())
