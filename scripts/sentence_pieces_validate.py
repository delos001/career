#!/usr/bin/env python3
"""
sentence_pieces_validate.py - check, tidy and save the sentence pieces

jd-extract Phase 4 runs this after the sentence-pieces agent writes
scratch/sentence_pieces.md, its draft. The draft holds one '## <Unit ID>' block per kept unit
of scratch/jd_sentences.md, each piece on its own line:

    1. [main] <words>
    2. [1 what] <words>
    3. [1, 2 of what] <words> {repeated words}

The bracket holds the numbers of the pieces it links to (none for a main
piece) and the question it answers. Words in braces repeat words from the same
sentence that a piece needs to be read alone.

Three steps, each built from a script tested on the splitter's tuning runs
(design/jd_split_design.md; the originals are check_v4.py, tidy.py and front.py
in temp/jd_split_review/linguistic_split/):

1. Check. Fails when a kept unit has no block, a block is for a unit that is
   not kept, a word of the unit is lost or a word is added (the "and" or "or"
   between pieces may be left out), a question is not one the agent's tree
   names, a main piece has a link or another piece has none, a link points
   nowhere or at itself, a piece never leads to a main piece, or braces hold a
   word the unit does not have. On a failure it names each unit and exits 1;
   the skill reruns the splitter once.
2. Tidy. Decides nothing about meaning. An introducing word (preposition,
   "to", "how", "that") left at the end of a piece moves to the start of the
   next piece ("12+ years of" / "experience" becomes "12+ years" / "of
   experience"), unless the next piece is its equal (same link and question):
   then the word belongs to this verb alone ("engage with" / "support").
   Braces lose introducing words and articles at their start.
3. Front. A who, where/when, how or why piece that comes before a set of
   joined items and is linked to only some of them is linked to all ("This
   role is temporary and is based onsite"). A doer is not given to an item
   that has a doer of its own. Source: Treebank guidelines 8.1.

The result is checked again, so a fault in steps 2 and 3 cannot pass, and
written to scratch/sentence_pieces_validated.md.

Contractions are written out by scripts/jd_splitter.py, so the run and the
units hold the same words.

Author  : Jason Delosh
Created : 2026-12-16
Project : career
Usage   : python scripts/sentence_pieces_validate.py --folder <app_folder>
Depends : pyyaml (via _config)
"""

import argparse
import os
import re
import sys
from collections import Counter

import _config
import _util
import jd_splitter


# ---------------------------------------------------------------------------
# Vocabularies
# Closed sets: the questions are the ones .claude/agents/sentence-pieces.md
# names; the word sets are English's closed classes, not words from
# particular job descriptions.
# ---------------------------------------------------------------------------

QUESTIONS = {'main', 'label', 'how firm', 'how much', 'who', 'what', 'with', 'for', 'why', 'how', 'into what',
             'where/when', 'also does', 'does what', 'of what', 'such as', 'including', 'not', 'about'}

# Joining words the agent may leave out between pieces.
DROPPED = ('and', 'or', 'as', 'well', 'and/or')

# Questions whose own words a piece may leave out, since the question says them.
LABEL_WORDS = {'such as', 'including'}

# Words that introduce a phrase, moved by the tidy step.
INTRO = {'of', 'to', 'for', 'with', 'in', 'on', 'at', 'by', 'from', 'across', 'within', 'through', 'into',
         'as', 'about', 'over', 'under', 'between', 'toward', 'towards', 'how', 'that'}
ARTICLES = {'a', 'an', 'the'}

# Questions whose piece is shared by every joined item it comes before (front step).
SHARED = {'who', 'where/when', 'how', 'why'}

# Regex: a piece line, '3. [1, 2 of what] words {repeated}'.
_PIECE_RE = re.compile(r'^(\s*)(\d+)\. \[([^\]]+)\] (.+?)\s*$')

# Regex: a unit block's heading, '## S-004'.
_BLOCK_RE = re.compile(r'(?m)^## (.+?)\s*$')


# ---------------------------------------------------------------------------
# Reading a split
# ---------------------------------------------------------------------------

def words(text):
    """Return the lower-case words of a text; a curly and a straight apostrophe are the same.

    A slash separates words, so a slash list the agent splits ("IRT/eCOA" into
    "IRT" and "eCOA") keeps every word (2026-12-16, Fortrea APP-005).
    """
    return re.findall(r"[^\W_]+(?:[.'&-][^\W_]+)*\+?", text.lower().replace('’', "'"))


def parse(text):
    """Return {Unit ID: {number: (piece, links, question, braces)}} from split text.

    links is ['main'] for a main piece, else the linked numbers as strings.
    piece leaves out the words in braces, which are returned apart, so word
    counts see only the words copied from the unit.
    """
    parts = _BLOCK_RE.split(text)
    out = {}
    for uid, body in zip(parts[1::2], parts[2::2]):
        rows = {}
        for line in body.splitlines():
            m = _PIECE_RE.match(line)
            if not m:
                continue
            links = re.findall(r'\d+', m[3])
            question = re.sub(r'^[\d,\s]+', '', m[3]).strip()
            braces = ' '.join(re.findall(r'\{([^}]*)\}', m[4]))
            piece = re.sub(r'\s+', ' ', re.sub(r'\{[^}]*\}', ' ', m[4])).strip()
            rows[int(m[2])] = (piece, links or ['main'], question, braces)
        out[uid.strip()] = rows
    return out


# ---------------------------------------------------------------------------
# Step 1: the check
# ---------------------------------------------------------------------------

def unit_problems(rows, sentence):
    """Return the faults a script can see in one unit's split."""
    if not rows:
        return ['no pieces']
    out = []
    got = Counter(w for p, _, _, _ in rows.values() for w in words(p))
    want = Counter(words(sentence))
    lost, extra = want - got, got - want
    for w in DROPPED:
        lost.pop(w, None)
    # A list piece may leave out "such as" or "including": its question says it
    # (2026-12-17, Novartis APP-017, Gilead APP-011).
    for _, _, q, _ in rows.values():
        if q in LABEL_WORDS:
            lost -= Counter(words(q))
    if lost:
        out.append('words lost: ' + ', '.join(sorted(lost)))
    if extra:
        out.append('words added: ' + ', '.join(sorted(extra)))
    # Braces may borrow part of a hyphenated word: "executive- {level ...}"
    # from "board-level" (2026-12-17, WCT APP-022).
    source = set(words(sentence)) | {part for w in words(sentence) for part in w.split('-')}
    for n, (_, links, q, braces) in rows.items():
        if q not in QUESTIONS:
            out.append(f'piece {n}: unknown question "{q}"')
        if (q == 'main') != (links == ['main']):
            out.append(f'piece {n}: link {", ".join(links)} with question "{q}"')
        not_from = sorted(set(words(braces)) - source)
        if not_from:
            out.append(f'piece {n}: braces hold words not in the sentence: ' + ', '.join(not_from))
        if links != ['main'] and any(int(x) not in rows or int(x) == n for x in links):
            out.append(f'piece {n}: links to a piece that does not exist or to itself')
            continue
        seen, todo = set(), [n]                          # every piece must lead to a main piece
        while todo:
            k = todo.pop()
            if k in seen:
                continue
            seen.add(k)
            todo += [int(x) for x in rows[k][1] if x.isdigit() and int(x) in rows]
        if not any(rows[k][1] == ['main'] for k in seen):
            out.append(f'piece {n}: never leads to a main piece')
    return out


def problems(kept, split):
    """Return ['<Unit ID>: <problem>'] for a split against the kept units; [] when it holds."""
    found = [f'{uid}: not split' for uid in kept if uid not in split]
    found += [f'{uid}: split, but not a kept unit' for uid in split if uid not in kept]
    for uid, sentence in kept.items():
        if uid in split:
            found += [f'{uid}: {p}' for p in unit_problems(split[uid], sentence)]
    return found


# ---------------------------------------------------------------------------
# Step 2: tidy
# ---------------------------------------------------------------------------

def _braces(match):
    """Return a braces group without the introducing words and articles at its start."""
    kept = match[1].split()
    while kept and kept[0].lower() in INTRO | ARTICLES:
        kept.pop(0)
    return '{' + ' '.join(kept) + '}' if kept else ''


def tidy(text):
    """Return split text with introducing words moved to the piece they introduce."""
    out, carry = [], ''
    lines = text.splitlines()
    tag = [re.search(r'\[[^\]]+\]', l)[0] if _PIECE_RE.match(l) else None for l in lines]   # '[4, 6 how]'
    kept = None                                          # tag of a piece that kept its introducing word
    for i, line in enumerate(lines):
        m = _PIECE_RE.match(line)
        if not m:
            kept = None
            if carry:                                    # no next piece to take the word: give it back
                last = max(j for j, l in enumerate(out) if _PIECE_RE.match(l))
                out[last] += ' ' + carry
                carry = ''
            out.append(line)
            continue
        piece = re.sub(r'\s+', ' ', re.sub(r'\{([^}]*)\}', _braces, m[4])).strip()
        if carry:
            piece, carry = f'{carry} {piece}', ''
        parts = piece.split()
        if len(parts) > 1 and parts[-1].lower() in INTRO:
            if tag[i] in (kept, tag[i + 1] if i + 1 < len(tag) else None):
                kept = tag[i]
            else:
                carry, parts = parts[-1], parts[:-1]
        out.append(f'{m[1]}{m[2]}. [{m[3]}] ' + ' '.join(parts))
    if carry:
        out[-1] += ' ' + carry
    return '\n'.join(out) + '\n'


# ---------------------------------------------------------------------------
# Step 3: front
# ---------------------------------------------------------------------------

def front_links(rows):
    """Return {number: links} for the pieces whose links widen to every joined item they come before."""
    sets, out = {}, {}
    for n, (_, links, q, _) in rows.items():
        sets.setdefault((tuple(links), q), []).append(n)
    doer = {int(x) for _, links, q, _ in rows.values() if q == 'who' for x in links if x.isdigit()}
    for (_, set_q), items in sets.items():
        if len(items) < 2 or set_q in ('who', 'label'):
            continue
        for n, (_, links, q, _) in rows.items():
            ids = {int(x) for x in links if x.isdigit()}
            if q in SHARED and ids and ids < set(items) and n < min(items):
                add = {x for x in items if not (q == 'who' and x in doer and x not in ids)}
                out[n] = [str(x) for x in sorted(ids | add)]
    return out


def front(text):
    """Return split text with front pieces linked to every joined item after them."""
    split, out, uid = parse(text), [], None
    wider = {u: front_links(rows) for u, rows in split.items()}
    for line in text.splitlines():
        if line.startswith('## '):
            uid = line[3:].strip()
        m = _PIECE_RE.match(line)
        if m and uid in wider and int(m[2]) in wider[uid]:
            question = re.sub(r'^[\d,\s]+', '', m[3]).strip()
            line = f"{m[1]}{m[2]}. [{', '.join(wider[uid][int(m[2])])} {question}] {m[4]}"
        out.append(line)
    return '\n'.join(out) + '\n'


# ---------------------------------------------------------------------------
# The whole run
# ---------------------------------------------------------------------------

def finish(folder, cfg):
    """Check the run, tidy it, widen front links, check again and write sentence_pieces_validated.md.

    Returns (output path, units, pieces). Raises ValueError naming every
    problem when the run fails the check, FileNotFoundError when an input is
    missing.
    """
    fn = cfg['filenames']
    scratch = os.path.join(folder, fn['scratch_subdir'])
    sentences_path = os.path.join(scratch, fn['jd_sentences_file'])
    run_path = os.path.join(scratch, fn['sentence_pieces_file'])
    for path in (sentences_path, run_path):
        if not os.path.isfile(path):
            raise FileNotFoundError(f'{path} not found')
    kept = {u['id']: u['text'] for u in jd_splitter.read(_util.read(sentences_path)) if not u['mark']}
    run = _util.read(run_path)
    found = problems(kept, parse(run))
    if found:
        raise ValueError('\n'.join(found))
    body = front(tidy(run[run.index('## '):] if '## ' in run else run))
    after = problems(kept, parse(body))
    if after:
        # The run passed, so the fault is in tidy or front, not the agent.
        raise RuntimeError('the tidy or front step broke a split that passed:\n' + '\n'.join(after))
    dest = os.path.join(scratch, fn['sentence_pieces_validated_file'])
    _util.write(dest, '# JD split\n\n' + body)
    return dest, len(kept), sum(len(r) for r in parse(body).values())


# ---------------------------------------------------------------------------
# Command-line entry point
# Reports failure to stderr with exit 1 so the calling skill halts per
# global-rules.md.
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Check, tidy and save the sentence-pieces's split.")
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    _, cfg = _config.load()
    try:
        dest, n_units, n_pieces = finish(os.path.abspath(args.folder), cfg)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    print(f'{dest} ({n_units} sentences, {n_pieces} pieces; nothing lost or added)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
