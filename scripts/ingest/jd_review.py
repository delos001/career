#!/usr/bin/env python3
"""
jd_review.py - review the possible form problems jd_normalize.py flagged in jd.md

jd_normalize.py before-headings flags what a fixed rule cannot settle: a line
that may be broken in two, two sentences that may be missing their full stop, a
repeated line, a bracket left open. The jd-form-reviewer agent gives each
flag a verdict: fix (with an exact edit), dismiss (a false alarm) or ask (only
the user can tell from the posting, with the edits they could choose as
options). The user approves or rejects each proposed fix, picks an option for
each question or leaves the line as it is, or makes their own change;
dismissals are never shown, only recorded (jd-form-review-2026-12).

  items  write the flags not yet answered, each with the lines around it, as
         numbered items (R-001 ...) for the agent. 'Nothing to review.' when none.
  show   check the agent's verdicts (one per item, a known verdict, every fix
         and option an edit this script can apply to jd.md as it stands) and
         print the proposed fixes, then the questions with their options, as
         question blocks ready to show the user (ingest/jd_ask.py), after an
         answer key naming each block's item. Exit 1, listing what is wrong,
         when the verdicts cannot be used.
  apply  apply the approved fixes and chosen options together, record every
         item as answered, log each fix and the user's answer to the
         cross-application review log, and list the items left for the user's
         own change with their current line numbers.

Edits change line breaks and punctuation only. Before writing, apply checks that
the words of jd.md are unchanged, except a 'delete L<n>' or 'delete L<a>-L<b>'
edit, which may only remove a line or block that appears elsewhere in jd.md
(an accidental copy).

The user approves every proposed fix. apply logs each fix and the user's answer
in the review log, across applications.

Author    : Jason Delosh
Created   : 2026-12-04
Project   : career
Usage     : python scripts/ingest/jd_review.py items --folder <app_folder>
            python scripts/ingest/jd_review.py show  --folder <app_folder>
            python scripts/ingest/jd_review.py apply --folder <app_folder> [--approve R-001 ...] [--choose R-004:A ...] [--reject R-002 ...] [--own R-003 ...]
Depends   : scripts/_config.py, scripts/_util.py, scripts/ingest/jd_normalize.py, scripts/ingest/jd_ask.py
"""

import argparse
import csv
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _config  # noqa: E402
import _util  # noqa: E402
import jd_ask  # noqa: E402
import jd_normalize  # noqa: E402

VERDICTS = ('fix', 'dismiss', 'ask')
# A question's options are lettered in the order the agent gives them.
_LETTERS = 'ABCD'


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

def _paths(folder):
    repo_root, cfg = _config.load()
    fn = cfg['filenames']
    scratch = os.path.join(folder, fn['scratch_subdir'])
    return {
        'jd': os.path.join(folder, fn['jd_file']),
        'flags': os.path.join(scratch, fn['jd_flags_file']),
        'items': os.path.join(scratch, fn['jd_review_items_file']),
        'verdicts': os.path.join(scratch, fn['jd_review_verdicts_file']),
        'answered': os.path.join(scratch, fn['jd_review_answered_file']),
        'log': os.path.join(repo_root, cfg['paths']['personal'], fn['jd_review_log_file']),
    }


def _read_rows(path):
    if not os.path.isfile(path):
        return []
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def _key(step, why, text):
    """A flag's identity across re-runs: its kind, message and line text, not its line number."""
    return f'{step}|{why}|{text}'


# ---------------------------------------------------------------------------
# Items
# One block per open flag, for the agent: id, step, the flagged line number,
# the check's message, the flag's own text, then the flagged line(s) with one
# line of text either side (blank lines skipped). A flag naming two lines
# ('a / b') shows both. A repeated line or block shows every copy, each with a
# line of text either side and the likely heading it falls under, so the agent
# can tell copies in one section (delete the later) from copies in different
# sections (ask the user which section keeps it).
# ---------------------------------------------------------------------------

_ITEM_RE = re.compile(r'^## (R-\d{3}) \| (.+?) \| L(\d+)$')
# jd_normalize.py's repeated-lines message for a block: 'with the <n> line(s) after it'.
_BLOCK_RE = re.compile(r'with the (\d+) line\(s\) after it')


def _clip(text, n=220):
    return text if len(text) <= n else text[:n] + ' [...]'


def _norm(line):
    """A line as jd_normalize.py compares repeats: its words only, lower case."""
    return jd_normalize.repeat_key(line)


def _copies(lines, first, why):
    """Return [(first line, last line)] of every copy of the repeated block that starts at line first.

    A block is the flagged line and the non-blank lines after it that the
    message counts; blank lines between them belong to the copy.
    """
    m = _BLOCK_RE.search(why)
    size = 1 + (int(m.group(1)) if m else 0)
    nums = [k for k in range(_body_start(lines) + 1, len(lines) + 1) if lines[k - 1].strip()]
    keys = [_norm(lines[k - 1]) for k in nums]
    if first not in nums:
        return []
    at = nums.index(first)
    want = keys[at:at + size]
    return [(nums[i], nums[i + size - 1]) for i in range(len(nums) - size + 1) if keys[i:i + size] == want]


def _under(lines, first):
    """'Under: ...' for a copy starting at line first: the nearest likely heading above it.

    Headings are not marked until jd-clean Phase 6, so this is jd_normalize.py's
    likely-heading guess (whole lines only, not 'Label: text' run-ins).
    """
    start = _body_start(lines)
    heads = [(i + start + 1, name) for i, name, kind in jd_normalize.likely_headings(lines[start:])
             if kind == 'line' and i + start + 1 < first]
    return f'Under: "{heads[-1][1]}" (L{heads[-1][0]})' if heads else 'Under: no heading above'


def items(folder):
    p = _paths(folder)
    if not os.path.isfile(p['flags']):
        print(f'Error: no flags file at {p["flags"]}; run jd_normalize.py before-headings --write first',
              file=sys.stderr)
        return 1
    answered = {r['key'] for r in _read_rows(p['answered'])}
    lines = _util.read(p['jd']).split('\n')
    blocks, n, unplaced = [], 0, []
    for row in _read_rows(p['flags']):
        if _key(row['step'], row['why'], row['text']) in answered:
            continue
        near = int(row['line']) if row['line'].isdigit() else None
        first = jd_normalize.locate(lines, row['step'], row['text'], near) if near else None
        if first is None:
            unplaced.append(row['text'][:100])
            continue
        n += 1
        if row['step'] == jd_normalize.REPEATS:
            spans = _copies(lines, first, row['why']) or [(first, first)]
        else:
            spans = [(first, first + (1 if row['step'] in jd_normalize.TWO_LINE_STEPS else 0))]
        blocks += [f'## R-{n:03d} | {row["step"]} | L{first}',
                   f'Check says: {row["why"]}',
                   f'Flag text: {row["text"]}',
                   'Lines:']
        for s, (a, b) in enumerate(spans):
            if s:
                blocks.append('...')
            if row['step'] == jd_normalize.REPEATS:
                blocks.append(_under(lines, a))
            # Context is the nearest line of text either side, not a blank line.
            before = next((k for k in range(a - 1, 0, -1) if lines[k - 1].strip()), a)
            after = next((k for k in range(b + 1, len(lines) + 1) if lines[k - 1].strip()), b)
            for k in [before] * (before < a) + list(range(a, b + 1)) + [after] * (after > b):
                flagged = a <= k <= b
                if flagged and not lines[k - 1].strip():
                    continue
                blocks.append(f'L{k}: {lines[k - 1] if flagged else _clip(lines[k - 1])}'
                              + ('  <- flagged' if flagged else ''))
        blocks.append('')
    for text in unplaced:
        print(f'Warning: a flagged line was not found in jd.md, so it is not reviewed: {text}', file=sys.stderr)
    if not n:
        for stale in (p['items'], p['verdicts']):
            if os.path.isfile(stale):
                os.remove(stale)
        print('Nothing to review.')
        return 0
    _util.write(p['items'], '\n'.join(blocks))
    if os.path.isfile(p['verdicts']):
        os.remove(p['verdicts'])   # verdicts belong to the items they answered
    print(f'{n} item(s) to review: {p["items"]}')
    return 0


def _load_items(path):
    """Return {id: {'step', 'line', 'why', 'text'}} from an items file."""
    out, cur = {}, None
    for line in _util.read(path).split('\n'):
        m = _ITEM_RE.match(line)
        if m:
            cur = out[m.group(1)] = {'step': m.group(2), 'line': int(m.group(3))}
        elif cur is not None and line.startswith('Check says: '):
            cur['why'] = line[len('Check says: '):]
        elif cur is not None and line.startswith('Flag text: '):
            cur['text'] = line[len('Flag text: '):]
    return out


# ---------------------------------------------------------------------------
# Edits
# The forms the agent may write after 'fix'. Marks are punctuation only, and an
# anchor ('after "<words>"') must occur exactly once on its line.
# ---------------------------------------------------------------------------

_MARK = r'"([^\w\s"]{1,3})"'
_EDIT_RES = (
    ('join', re.compile(r'^join L(\d+)\+L(\d+)$')),
    ('insert', re.compile(rf'^insert {_MARK} after "(.+)" on L(\d+)$')),
    ('delete-mark', re.compile(rf'^delete {_MARK} after "(.+)" on L(\d+)$')),
    ('replace', re.compile(rf'^replace {_MARK} with {_MARK} after "(.+)" on L(\d+)$')),
    ('delete-line', re.compile(r'^delete L(\d+)(?:-L(\d+))?$')),   # one line, or a block L<a>-L<b>
)


def _parse_edit(text):
    """Return (kind, groups) or None."""
    for kind, rx in _EDIT_RES:
        m = rx.match(text.strip())
        if m:
            return kind, m.groups()
    return None


def _edit_lines(kind, g):
    """The jd.md line numbers an edit touches."""
    if kind == 'join':
        return [int(g[0]), int(g[1])]
    if kind == 'delete-line':
        a = int(g[0])
        return list(range(a, int(g[1] or a) + 1))
    return [int(g[-1])]


def _body_start(lines):
    """0-based index of the first JD line below the identity header."""
    return jd_normalize.jd_sentences._body_start(lines)


def _apply_edit(lines, kind, g):
    """Return a new list of lines with the edit applied, or raise ValueError saying why it cannot be."""
    lines = list(lines)
    nums = _edit_lines(kind, g)
    if not nums:
        raise ValueError(f'L{g[0]}-L{g[1]} runs backwards')
    if any(n < 1 or n > len(lines) for n in nums):
        raise ValueError(f'line {max(nums)} is past the end of jd.md')
    if min(nums) <= _body_start(lines):
        raise ValueError(f'L{min(nums)} is in the identity header, not the JD')
    if kind == 'join':
        a, b = nums
        if b != a + 1 or not lines[a - 1].strip() or not lines[b - 1].strip():
            raise ValueError(f'L{a} and L{b} are not two adjacent non-blank lines')
        lines[a - 1] = lines[a - 1].rstrip() + ' ' + lines[b - 1].strip()
        del lines[b - 1]
        return lines
    if kind == 'delete-line':
        # The deleted lines must appear elsewhere in jd.md, in the same order
        # and compared as the repeat check compares them; blank lines between
        # them are ignored.
        a, b = nums[0], nums[-1]
        where = f'L{a}' if a == b else f'L{a}-L{b}'
        block = [_norm(l) for l in lines[a - 1:b] if l.strip()]
        rest = [_norm(l) for l in lines[:a - 1] + lines[b:] if l.strip()]
        if not block or not lines[a - 1].strip() or not lines[b - 1].strip():
            raise ValueError(f'{where} does not start and end on a line of text')
        if not any(rest[i:i + len(block)] == block for i in range(len(rest) - len(block) + 1)):
            raise ValueError(f'{where} appears only once in jd.md, so it is not an extra copy')
        del lines[a - 1:b]
        return lines
    n = nums[0]
    line, anchor = lines[n - 1], g[-2]
    if line.count(anchor) != 1:
        raise ValueError(f'"{anchor}" does not occur exactly once on L{n}')
    cut = line.index(anchor) + len(anchor)
    head, tail = line[:cut], line[cut:]
    if kind == 'insert':
        lines[n - 1] = head + g[0] + tail
    elif kind == 'delete-mark':
        if not tail.startswith(g[0]):
            raise ValueError(f'"{g[0]}" does not follow "{anchor}" on L{n}')
        lines[n - 1] = head + tail[len(g[0]):]
    else:  # replace
        if not tail.startswith(g[0]):
            raise ValueError(f'"{g[0]}" does not follow "{anchor}" on L{n}')
        lines[n - 1] = head + g[1] + tail[len(g[0]):]
    return lines


# Edits that change which line a number names: joins and line deletions.
_MOVES = ('join', 'delete-line')


def _apply_all(lines, edits):
    """Return lines with every edit [(kind, groups)] applied, or raise ValueError saying why not.

    All line numbers name lines of the original. Mark edits change no line
    numbers, so they go first; joins and deletions then go from the bottom up,
    so each one's lines still hold their original numbers. A chain of joins
    (L5+L6, L6+L7: a title broken over three lines) works that way; two moves
    on one line in the same role (two joins starting there, or a deleted line
    another fix also moves) cannot both apply, and are refused. The words must
    come out unchanged, apart from the lines deleted as copies.
    """
    marks = [e for e in edits if e[0] not in _MOVES]
    moves = [e for e in edits if e[0] in _MOVES]
    firsts = Counter(int(g[0]) for k, g in moves if k == 'join')
    seconds = Counter(int(g[1]) for k, g in moves if k == 'join')
    touched = Counter(n for e in moves for n in _edit_lines(*e))
    deleted = {n for k, g in moves if k == 'delete-line' for n in _edit_lines(k, g)}
    clash = sorted({n for n, c in firsts.items() if c > 1} | {n for n, c in seconds.items() if c > 1}
                   | {n for n in deleted if touched[n] > 1})
    if clash:
        raise ValueError(f'two fixes join or delete L{clash[0]}, so they cannot both be applied')
    out = list(lines)
    for kind, g in marks:
        out = _apply_edit(out, kind, g)
    for kind, g in sorted(moves, key=lambda e: -max(_edit_lines(*e))):
        out = _apply_edit(out, kind, g)
    # The deleted lines are dropped by their own position, so a word that also
    # appears elsewhere in the JD is taken from the deleted copy, not from its
    # first appearance.
    expected = jd_normalize._words('\n'.join(l for n, l in enumerate(lines, 1) if n not in deleted))
    if jd_normalize._words('\n'.join(out)) != expected:
        raise ValueError('the fixes would change the words of jd.md')
    return out


# ---------------------------------------------------------------------------
# Verdicts
# ---------------------------------------------------------------------------

_VERDICT_RE = re.compile(r'^\s*(R-\d{3})\s*\|\s*(\w+)\s*\|\s*(.*)$')

# Regex: one edit, as it sits in a verdict line. The quoted words of an edit
# may hold ' | ' (a .docx table row is extracted with ' | ' between its cells),
# so a verdict line cannot be split on ' | ' alone. An edit ends at its line
# number, followed by a ' | ' divider or the end of the line.
_EDIT_SPAN = (r'(?:join L\d+\+L\d+|delete L\d+(?:-L\d+)?(?=\s*(?:\||$))'
              r'|(?:insert|delete|replace) .*? on L\d+(?=\s*(?:\||$)))')
_FIX_RE = re.compile(rf'^({_EDIT_SPAN})\s*(?:\|\s*(.*))?$')
_ASK_RE = re.compile(rf'^(.*?)\s*\|\s*((?:{_EDIT_SPAN})(?:\s*\|\s*(?:{_EDIT_SPAN}))*)\s*$')


def _split_rest(verdict, rest):
    """Return (text, rest) for one verdict: for fix, the edit and the reason;
    for ask, the question and its option edits; for dismiss, the reason and ''.

    Edits are found by their form, so ' | ' inside quoted words stays in the
    edit. A line no form fits is split on ' | ', and its malformed edit is then
    reported by the edit check.
    """
    rest = rest.strip()
    if verdict == 'fix':
        m = _FIX_RE.match(rest)
        if m:
            return m.group(1), (m.group(2) or '').strip()
    elif verdict == 'ask':
        m = _ASK_RE.match(rest)
        if m:
            return m.group(1).strip(), re.findall(_EDIT_SPAN, m.group(2))
    else:
        return rest, ''
    parts = [s.strip() for s in rest.split(' | ')]
    if verdict == 'ask':
        return parts[0], [s for s in parts[1:] if s]
    return parts[0], ' | '.join(parts[1:])


def _load_verdicts(p):
    """Return (items, verdicts, problems).

    verdicts: {id: (verdict, text, rest)}: for fix, the edit and the reason;
    for ask, the question and its list of option edits (A, B ... in order,
    possibly none); for dismiss, the reason and ''.
    """
    problems = []
    if not os.path.isfile(p['items']):
        return {}, {}, ['no items file; run items first']
    its = _load_items(p['items'])
    if not os.path.isfile(p['verdicts']):
        return its, {}, [f'no verdicts file at {p["verdicts"]}']
    verdicts = {}
    for line in _util.read(p['verdicts']).split('\n'):
        m = _VERDICT_RE.match(line)
        if not m:
            continue
        rid, verdict, rest = m.groups()
        if rid in verdicts:
            problems.append(f'{rid}: answered more than once')
        if verdict not in VERDICTS:
            problems.append(f'{rid}: "{verdict}" is not fix, dismiss or ask')
            continue
        verdicts[rid] = (verdict, *_split_rest(verdict, rest))
    for rid in its:
        if rid not in verdicts:
            problems.append(f'{rid}: no verdict')
    for rid in verdicts:
        if rid not in its:
            problems.append(f'{rid}: not an item')
    jd_lines = _util.read(p['jd']).split('\n')
    for rid, it in its.items():
        if jd_normalize.locate(jd_lines, it['step'], it['text'], it['line']) != it['line']:
            problems.append(f'{rid}: L{it["line"]} of jd.md has changed since the items were written; run items again')
    for rid, (verdict, text, rest) in verdicts.items():
        edits = [('', text)] if verdict == 'fix' else list(zip(_LETTERS, rest)) if verdict == 'ask' else []
        if verdict == 'ask' and len(rest) > len(_LETTERS):
            problems.append(f'{rid}: more than {len(_LETTERS)} options')
        for letter, edit in edits:
            where = f'{rid} option {letter}' if letter else rid
            parsed = _parse_edit(edit)
            if not parsed:
                problems.append(f'{where}: the edit "{edit}" is not one of the allowed forms')
                continue
            try:
                _apply_edit(jd_lines, *parsed)
            except ValueError as e:
                problems.append(f'{where}: {e}')
    # Each fix applies on its own; check they also apply together, as the user may approve them all.
    fixes = [_parse_edit(v[1]) for v in verdicts.values() if v[0] == 'fix']
    if not problems and fixes:
        try:
            _apply_all(jd_lines, fixes)
        except ValueError as e:
            problems.append(f'the proposed fixes cannot all be applied together: {e}')
    return its, verdicts, problems


# ---------------------------------------------------------------------------
# Show
# Each fix and question is printed as a question block in jd_ask.py's form,
# trimmed to the words around the change, ready for the skill to show one per
# message. An answer key above the blocks maps each block to its item id for
# apply; the user never sees the ids.
# ---------------------------------------------------------------------------

def _now_then(lines, edit):
    """(line numbers, now, then) for one edit, cut to the words it changes."""
    kind, g = _parse_edit(edit)
    nums = _edit_lines(kind, g)
    if kind == 'delete-line':
        more = len([n for n in nums if lines[n - 1].strip()]) - 1
        now = f'"{jd_ask.clip(lines[nums[0] - 1])}"' + (f' and {more} more line(s)' if more > 0 else '')
        return nums, now, '(deleted)'
    after = _apply_edit(lines, kind, g)
    if kind == 'join':
        # The line break is shown as ' / ' so the join reads as one change.
        before = f'{lines[nums[0] - 1].rstrip()} / {lines[nums[1] - 1].strip()}'
    else:
        before = lines[nums[0] - 1]
    now, then = jd_ask.excerpt(before, after[nums[0] - 1])
    return nums, now, then


def _sentence(text):
    """The agent's reason or question as one sentence, with its full stop or question mark."""
    text = text.strip()
    return text if text[-1:] in '.?!' else text + '.'


def show(folder):
    p = _paths(folder)
    its, verdicts, problems = _load_verdicts(p)
    if problems:
        print('The verdicts cannot be used:')
        print('\n'.join(f'  {x}' for x in problems))
        return 1
    lines = _util.read(p['jd']).split('\n')
    fixes = [(r, v) for r, v in verdicts.items() if v[0] == 'fix']
    asks = [(r, v) for r, v in verdicts.items() if v[0] == 'ask']
    dismissed = sum(1 for v in verdicts.values() if v[0] == 'dismiss')
    total = len(fixes) + len(asks)
    print(f'Proposed fixes ({len(fixes)}), questions ({len(asks)}); '
          f'dismissed as false alarms: {dismissed} (not shown).')
    if not total:
        return 0
    key = [f'{k} = {rid} ({"fix" if v[0] == "fix" else "question"})'
           for k, (rid, v) in enumerate(fixes + asks, 1)]
    print('Answer key: ' + ', '.join(key))
    k = 0
    for rid, (_, edit, reason) in fixes:
        k += 1
        nums, now, then = _now_then(lines, edit)
        print()
        print(jd_ask.block(k, total, f'{jd_ask.line_ref(nums)}: {_sentence(reason)}',
                           [('now', now), ('then', then)],
                           'Make this change? (yes / no / your own edit)'))
    for rid, (_, question, options) in asks:
        k += 1
        line = its[rid]['line']
        rows = []
        for letter, edit in zip(_LETTERS, options):
            nums, now, then = _now_then(lines, edit)
            if then == '(deleted)':
                rows.append((letter, f'delete {jd_ask.line_ref(nums).lower()}: {now}'))
            else:
                if not rows:
                    rows.append(('now', now))
                rows.append((letter, then))
        if not options:
            rows.append(('now', f'"{jd_ask.clip(lines[line - 1])}"'))
        answers = ' / '.join(list(_LETTERS[:len(options)]) + ['leave it', 'your own edit'])
        print()
        print(jd_ask.block(k, total, f'{jd_ask.line_ref([line])}: {_sentence(question)}', rows,
                           f'{"Which one?" if options else "What should change?"} ({answers})'))
    return 0


# ---------------------------------------------------------------------------
# Apply
# Approved edits are applied together by _apply_all. Every item is then
# recorded as answered, and every fix, with the user's answer, goes to the
# review log.
# ---------------------------------------------------------------------------

def _chosen(choose, verdicts):
    """Return ({id: option edit} for --choose 'R-004:A' answers, [errors])."""
    out, errors = {}, []
    for answer in choose:
        rid, _, letter = answer.partition(':')
        v = verdicts.get(rid)
        options = v[2] if v and v[0] == 'ask' else []
        letter = letter.strip().upper()
        at = _LETTERS.index(letter) if len(letter) == 1 and letter in _LETTERS else -1
        if not options or at < 0 or at >= len(options):
            errors.append(answer)
        else:
            out[rid] = options[at]
    return out, errors


def apply(folder, approve, choose, reject, own):
    p = _paths(folder)
    its, verdicts, problems = _load_verdicts(p)
    if problems:
        print('The verdicts cannot be used:', file=sys.stderr)
        print('\n'.join(f'  {x}' for x in problems), file=sys.stderr)
        return 1
    # Every fix is approved, rejected or left for the user's own change; every
    # question gets an option, is left as it is (--reject) or left for the
    # user's own change.
    fixes = {r for r, v in verdicts.items() if v[0] == 'fix'}
    asks = {r for r, v in verdicts.items() if v[0] == 'ask'}
    options, bad_choices = _chosen(choose, verdicts)
    chose = [a.partition(':')[0] for a in choose]
    named = approve + chose + reject + own
    wrong = [r for r in approve if r not in fixes] + [r for r in reject + own if r not in fixes | asks]
    dup = sorted({r for r in named if named.count(r) > 1})
    missing = sorted((fixes | asks) - set(named))
    if wrong or bad_choices or dup or missing:
        for label, ids in (('not a proposed fix or question', wrong),
                           ('not a question and one of its option letters', bad_choices),
                           ('given more than one answer', dup), ('left with no answer', missing)):
            if ids:
                print(f'Error: {label}: {" ".join(ids)}', file=sys.stderr)
        return 1

    edits = [verdicts[r][1] for r in approve] + list(options.values())
    try:
        lines = _apply_all(_util.read(p['jd']).split('\n'), [_parse_edit(e) for e in edits])
    except ValueError as e:
        print(f'Error: {e}; nothing written', file=sys.stderr)
        return 1
    _util.write(p['jd'], '\n'.join(lines))

    answered = _read_rows(p['answered'])
    keys = {r['key'] for r in answered}
    rows = ['key\tverdict'] + [f'{r["key"]}\t{r["verdict"]}' for r in answered]
    for rid, (verdict, _, _) in verdicts.items():
        it = its[rid]
        k = _key(it['step'], it['why'], it['text'])
        if k not in keys:
            rows.append(f'{k}\t{verdict}')
    _util.write(p['answered'], '\n'.join(rows) + '\n')

    log = _read_rows(p['log'])
    out = ['date\tapplication\titem\tcheck\tedit\tanswer']
    out += ['\t'.join(r[c] for c in ('date', 'application', 'item', 'check', 'edit', 'answer')) for r in log]
    app = os.path.basename(os.path.normpath(folder))
    # Only proposed fixes are logged: the log is the record of how often the
    # user accepts the reviewer's fixes.
    answers = [(r, 'approved') for r in approve] + [(r, 'rejected') for r in reject] + [(r, 'own') for r in own]
    for rid, answer in answers:
        if rid in fixes:
            out.append('\t'.join((_util.today_iso(), app, rid, its[rid]['step'], verdicts[rid][1], answer)))
    _util.write(p['log'], '\n'.join(out) + '\n')

    print(f'Applied {len(approve)} fix(es) and {len(options)} chosen option(s); '
          f'{len(reject)} left as they are; {len(own)} left for the user\'s own change.')
    for rid in own:
        n = jd_normalize.locate(lines, its[rid]['step'], its[rid]['text'], its[rid]['line'])
        print(f'  Own change: {rid} (L{n if n else "?"})')
    return 0


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='Review the possible form problems flagged in jd.md.')
    parser.add_argument('command', choices=('items', 'show', 'apply'))
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    parser.add_argument('--approve', nargs='*', default=[], help='apply: proposed fixes the user approved')
    parser.add_argument('--choose', nargs='*', default=[],
                        help='apply: the option the user chose for a question, as <id>:<letter> (R-004:A)')
    parser.add_argument('--reject', nargs='*', default=[],
                        help='apply: proposed fixes the user rejected, and questions left as they are')
    parser.add_argument('--own', nargs='*', default=[],
                        help='apply: fixes and questions the user will settle with a change of their own')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    if not os.path.isfile(os.path.join(args.folder, _config.load()[1]['filenames']['jd_file'])):
        print(f'Error: no jd.md in {args.folder}', file=sys.stderr)
        return 1
    if args.command == 'items':
        return items(args.folder)
    if args.command == 'show':
        return show(args.folder)
    return apply(args.folder, args.approve, args.choose, args.reject, args.own)


if __name__ == '__main__':
    sys.exit(main())
