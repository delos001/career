#!/usr/bin/env python3
"""
sentence_pieces_validate.py - check, tidy and save the sentence pieces

jd-extract Phase 4 runs this after the sentence-pieces agent writes
scratch/sentence_pieces.md, its draft. The draft holds one '## <Unit ID>' block per kept unit
of scratch/jd_sentences.md, each piece on its own line:

    1. [main] <words>
    2. [1 what] <words>
    3. [1, 2 which] <words> {repeated words}
    choice: 2 | 3

The bracket holds the numbers of the pieces it links to (none for a main
piece) and the question it answers. Words in braces repeat words from the same
sentence that a piece needs to be read alone. A choice line names the options
an "or" offers, by piece number; "+" joins pieces that go together.

Four steps, each built from a script tested on the splitter's tuning runs
(design/jd_split_design.md; the originals are check_v4.py, tidy.py, front.py
and v19/finish.py in temp/jd_split_review/linguistic_split/):

1. Check. Fails when a kept unit has no block, a block is for a unit that is
   not kept, a word of the unit is lost or a word is added (the "and" or "or"
   between pieces may be left out), a question is not one the agent's tree
   names, a main piece has a link or another piece has none, a link points
   nowhere or at itself, a piece never leads to a main piece, braces hold a
   word the unit does not have (an introducing word at the start, a dropped
   "'s" and words of the unit joined by a hyphen are allowed), a choice names a piece that does not exist,
   or an "or" between pieces has no choice line (unless the piece after it is
   under a "not" piece or a piece with the word "not", which rules out both). On a failure it names each unit and exits 1;
   the skill reruns the splitter once.
2. Tidy. Decides nothing about meaning. An introducing word (preposition,
   "to", "how", "that") left at the end of a piece moves to the start of the
   next piece ("12+ years of" / "experience" becomes "12+ years" / "of
   experience"), unless the next piece is its equal (same link and question):
   then the word belongs to this verb alone ("engage with" / "support"). It
   also stays when the next piece has an introducing word of its own ("acted
   on" / "in weekly meetings") or neither piece belongs to the other.
   Braces lose introducing words and articles at their start.
3. Front. A who, where/when, how or why piece that comes before a set of
   joined items and is linked to only some of them is linked to all ("This
   role is temporary and is based onsite"). A doer is not given to an item
   with a subject of its own, nor past one. A label belongs to every main
   piece after it. Source: Treebank guidelines 8.1.
4. Alternatives. The agent names what each "or" offers a choice between; this
   step marks it with a group letter, so a later step knows any one option is
   enough. A piece that belongs to the whole group links to the letter:

       4. [group A how much] with a minimum of seven (7) years
       5. [main, group A: any one] of relevant pharmaceutical {experience}

   Options of several pieces are numbered ("group A: option 1"); pieces with
   the same option number go together. An "or" inside a piece is left alone.
   Source: CALM, and Ficler and Goldberg 2016 (design/linguistic_methods.md,
   section 5).

The result is checked again after steps 2 and 3, and the marked text must read
back to the same links, so a fault in steps 2 to 4 cannot pass. It is written
to scratch/sentence_pieces_validated.md.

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

QUESTIONS = {'main', 'label', 'how firm', 'how much', 'who or what', 'what', 'with', 'for', 'why', 'how', 'into what',
             'where/when', 'also does', 'does what', 'which', 'such as', 'including', 'not', 'about', 'connects', 'aside'}

# Joining words the agent may leave out between pieces.
DROPPED = ('and', 'or', 'as', 'well', 'and/or')

# Questions whose own words a piece may leave out, since the question says them.
LABEL_WORDS = {'such as': 'such as e.g', 'including': 'including'}

# Words that introduce a phrase, moved by the tidy step.
INTRO = {'of', 'to', 'for', 'with', 'in', 'on', 'at', 'by', 'from', 'across', 'within', 'through', 'into',
         'as', 'about', 'over', 'under', 'between', 'toward', 'towards', 'how', 'that'}
ARTICLES = {'a', 'an', 'the'}

# Questions whose piece is shared by every joined item it comes before (front step).
SHARED = {'who or what', 'where/when', 'how', 'why'}

# Regex: a piece line, '3. [1, 2 which] words {repeated}'.
_PIECE_RE = re.compile(r'^(\s*)(\d+)\. \[([^\]]+)\] (.+?)\s*$')

# Regex: a unit block's heading, '## S-004'.
_BLOCK_RE = re.compile(r'(?m)^## (.+?)\s*$')

# Regexes: the joining word that offers a choice; the agent's choice line; a
# piece's group mark (', group A: any one'); a link to a whole group
# ('group A how much').
_OR_RE = re.compile(r'(?<![\w-])(?:and/or|or)(?![\w-])', re.I)
_CHOICE_RE = re.compile(r'(?m)^\s*choice:[ \t]*(.*)\n?')
_MEMBER_RE = re.compile(r', group ([A-Z]): (?:any one|option \d+)')
_GROUP_LINK_RE = re.compile(r'^group ([A-Z])\b')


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
    counts see only the words copied from the unit. Marked text (step 4) reads
    the same as unmarked: a link to a group becomes its pieces' numbers.
    """
    parts = _BLOCK_RE.split(text)
    out = {}
    for uid, body in zip(parts[1::2], parts[2::2]):
        rows, members = {}, {}
        lines = [m for m in map(_PIECE_RE.match, body.splitlines()) if m]
        for m in lines:
            for letter in _MEMBER_RE.findall(m[3]):
                members.setdefault(letter, []).append(m[2])
        for m in lines:
            tag = _GROUP_LINK_RE.sub(lambda g: ', '.join(members.get(g[1], [])), _MEMBER_RE.sub('', m[3]))
            links = re.findall(r'\d+', tag)
            question = re.sub(r'^[\d,\s]+', '', tag).strip()
            # Introducing words at the start are left out here as tidy leaves them out of the
            # saved file, so "{to Math}" costs no rerun (Vertex APP-021).
            braces = ' '.join(re.findall(r'\{([^}]*)\}', re.sub(r'\{([^}]*)\}', _braces, m[4])))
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
        lost -= Counter(words(LABEL_WORDS.get(q, '')))
    if lost:
        out.append('words lost: ' + ', '.join(sorted(lost)))
    if extra:
        out.append('words added: ' + ', '.join(sorted(extra)))
    # Braces may borrow part of a hyphenated word: "executive- {level ...}"
    # from "board-level" (2026-12-17, WCT APP-022). They may also drop a word's
    # "'s", or join words of the sentence with a hyphen (2026-12-28).
    source = set(words(sentence)) | {part for w in words(sentence) for part in w.split('-')}
    source |= {w.removesuffix("'s") for w in source}
    for n, (_, links, q, braces) in rows.items():
        if q not in QUESTIONS:
            out.append(f'piece {n}: unknown question "{q}"')
        if (q == 'main') != (links == ['main']):
            out.append(f'piece {n}: link {", ".join(links)} with question "{q}"')
        not_from = sorted(w for w in set(words(braces)) - source if not set(w.split('-')) <= source)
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


def choices(text):
    """Return {Unit ID: [choice]} from split text; a choice is a list of options, an option a list of piece numbers."""
    parts = _BLOCK_RE.split(text)
    return {uid.strip(): [[[int(x) for x in re.findall(r'\d+', o)] for o in line.split('|')]
                          for line in _CHOICE_RE.findall(body)]
            for uid, body in zip(parts[1::2], parts[2::2])}


def choice_problems(rows, sentence, found):
    """Return the faults a script can see in one unit's choices."""
    out = []
    for c in found:
        flat = [n for o in c for n in o]
        if len(c) < 2 or not all(c) or len(flat) != len(set(flat)) or any(n not in rows for n in flat):
            out.append('choice ' + ' | '.join(' + '.join(map(str, o)) for o in c)
                       + ': needs two or more options, each naming pieces that exist, once')
    sp = _spans(rows, sentence)
    if out or sp is None:
        return out
    for m in _OR_RE.finditer(sentence):
        left = max((n for n in sp if sp[n][1] <= m.start()), default=None)
        right = min((n for n in sp if sp[n][0] >= m.end()), default=None)
        if left is None or right is None or any(a <= m.start() < b for a, b in sp.values()):
            continue
        # An "or" under "not" rules out both, so it offers no choice: "not advise or review"
        # (Praxis S-006), "is not a BI or engineering role" (ThermoFisher APP-014).
        if any((rows[k][2] == 'not' or k != right and 'not' in words(rows[k][0])) and _belongs(rows, right, k)
               for k in rows):
            continue
        # The piece after the "or" belongs to an option, and an earlier option starts before the "or".
        if not any(any(_belongs(rows, right, t) for t in b) and min(a) <= left
                   for c in found for i, a in enumerate(c) for b in c[i + 1:]):
            out.append(f'"{m[0]}" between pieces {left} and {right} has no choice line')
    return out


def problems(kept, split, found=None):
    """Return ['<Unit ID>: <problem>'] for a split, and its choices when given, against the kept units; [] when it holds."""
    faults = [f'{uid}: not split' for uid in kept if uid not in split]
    faults += [f'{uid}: split, but not a kept unit' for uid in split if uid not in kept]
    for uid, sentence in kept.items():
        if uid in split:
            faults += [f'{uid}: {p}' for p in unit_problems(split[uid], sentence)]
            if found is not None:
                faults += [f'{uid}: {p}' for p in choice_problems(split[uid], sentence, found.get(uid, []))]
    return faults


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
            after = _PIECE_RE.match(lines[i + 1]) if i + 1 < len(lines) else None
            apart = after and (after[4].split()[0].lower() in INTRO
                               or not (m[2] in re.findall(r'\d+', after[3]) or after[2] in re.findall(r'\d+', m[3])))
            if apart or tag[i] in (kept, tag[i + 1] if i + 1 < len(tag) else None):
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
    sets, own, out = {}, {}, {}
    for n, (_, links, q, _) in rows.items():
        sets.setdefault((tuple(links), q), []).append(n)
        # An item has its own subject when a doer is linked to it, or the thing acted on stands before it.
        for x in links:
            if x.isdigit() and (q == 'who or what' or q == 'what' and n < int(x)):
                own.setdefault(int(x), set()).add(n)
    for (_, set_q), items in sets.items():
        if len(items) < 2 or set_q in ('who or what', 'label'):
            continue
        for n, (_, links, q, _) in rows.items():
            ids = {int(x) for x in links if x.isdigit()}
            if q in SHARED and ids and ids < set(items) and n < min(items):
                add = set()
                for x in sorted(items):
                    if q == 'who or what' and own.get(x, set()) - {n}:
                        break                            # another subject starts a new clause
                    add.add(x)
                out[n] = [str(x) for x in sorted(ids | add)]
    mains = [n for n, r in rows.items() if r[1] == ['main']]
    for n, (_, links, q, _) in rows.items():
        if q == 'label':
            out[n] = [str(x) for x in mains if x > n] or links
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
# Step 4: alternatives
# ---------------------------------------------------------------------------

def _spans(rows, sentence):
    """Return {number: (start, end)} of each piece in the sentence, or None when one is not found in order."""
    out, pos = {}, 0
    sentence = sentence.replace('’', "'")                # the agent may straighten an apostrophe
    for n, (piece, _, _, _) in sorted(rows.items()):
        piece = piece.replace('’', "'")
        i = sentence.find(piece, pos)
        if i < 0:
            return None
        out[n] = (i, i + len(piece))
        pos = i + len(piece)
    return out


def _belongs(rows, n, top):
    """True when piece n leads to piece top by its links."""
    seen, todo = set(), [n]
    while todo:
        k = todo.pop()
        if k == top:
            return True
        if k not in seen:
            seen.add(k)
            todo += [int(x) for x in rows[k][1] if x.isdigit()]
    return False


def settle(found):
    """Return a unit's choices without repeats: nested ones made whole, and plain lists that share an option joined.

    Lists in a sentence are apart or wholly nested (CALM), so a choice partly
    inside an option belongs there entirely: "a PhD or PharmD with 8+ years".
    """
    found = [[list(o) for o in c] for c in found]
    for inner in found:
        pieces = [n for o in inner for n in o]
        for c in found:
            for o in c:
                if c is not inner and len(o) > 1 and set(o) & set(pieces):
                    o.extend(n for n in pieces if n not in o and not any(n in k for k in c))
                    o.sort()
    out = []
    for c in sorted(found, key=lambda c: -sum(map(len, c))):
        mine = {n for o in c for n in o}
        for k in out:
            theirs = {n for o in k for n in o}
            if mine & theirs and all(len(o) == 1 for o in c + k):
                k.extend(o for o in c if o not in k)
                k.sort()
                break
        else:
            out.append(c)
    return sorted(out, key=lambda c: min(map(min, c)))


def mark_groups(text, found):
    """Return split text, its choice lines already out, with each choice marked by a group letter."""
    split, out, uid = parse(text), [], None
    groups = {u: settle(c) for u, c in found.items()}
    for line in text.splitlines():
        if line.startswith('## '):
            uid = line[3:].strip()
        m = _PIECE_RE.match(line)
        if m and groups.get(uid):
            n, tag = int(m[2]), m[3]
            _, links, question, _ = split[uid][n]
            for i, c in enumerate(groups[uid]):
                if links == [str(x) for x in sorted(x for o in c for x in o)]:
                    tag = f'group {chr(65 + i)} {question}'
            for i, c in enumerate(groups[uid]):
                for j, o in enumerate(c, 1):
                    if n in o:
                        tag += f', group {chr(65 + i)}: ' + ('any one' if all(len(x) == 1 for x in c) else f'option {j}')
            line = f'{m[1]}{m[2]}. [{tag}] {m[4]}'
        out.append(line)
    return '\n'.join(out) + '\n'


# ---------------------------------------------------------------------------
# The whole run
# ---------------------------------------------------------------------------

def finish(folder, cfg):
    """Check the run, tidy it, widen front links, check again, mark alternatives and write sentence_pieces_validated.md.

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
    found = choices(run)
    faults = problems(kept, parse(run), found)
    if faults:
        raise ValueError('\n'.join(faults))
    run = _CHOICE_RE.sub('', run)
    body = front(tidy(run[run.index('## '):] if '## ' in run else run))
    after = problems(kept, parse(body))
    if after:
        # The run passed, so the fault is in tidy or front, not the agent.
        raise RuntimeError('the tidy or front step broke a split that passed:\n' + '\n'.join(after))
    marked = mark_groups(body, found)
    if parse(marked) != parse(body):
        raise RuntimeError('marking the alternatives changed a piece or a link')
    dest = os.path.join(scratch, fn['sentence_pieces_validated_file'])
    _util.write(dest, '# JD split\n\n' + marked)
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
