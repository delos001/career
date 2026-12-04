#!/usr/bin/env python3
"""
jd_rerun.py - keep a cleaned jd.md before a jd-clean rerun rebuilds it, and
replay the user's earlier deletions and headings from it

A jd-clean rerun rebuilds jd.md from jd_raw.txt, so every rerun shows what the
current scripts and agents do from the same start. What the user decided last
time (which lines were not the posting, which lines are headings) can be
reused instead of done again, at the user's choice, one choice each.

  save       Copy jd.md to the scratch saved copy, before ingest rebuilds it.
             Refused while a rerun is under way (the saved copy exists and the
             session log's JD cleaned date is pending), so a resumed rerun
             never saves a half-cleaned jd.md over the cleaned one.
  deletions  Delete from the rebuilt jd.md each jd_raw.txt line the saved copy
             left out. Run right after ingest, before any layout fix.
  headings   Mark in jd.md the headings and subheadings the saved copy
             marked, and add the ones the user added. Run after the
             before-headings layout pass, in place of the heading questions.
             Prints each one it could not place, for the user to decide.

How the saved copy is read:
  - A deletion is a jd_raw.txt line whose words are mostly missing from the
    saved copy. Words, not lines, are compared, because the layout fixes
    joined, split and re-punctuated lines without changing words. A line with
    no words (a lone bullet) is never a deletion. Repeated text the review
    step deleted counts as a deletion too.
  - A heading is placed only when it appears the same number of times in jd.md
    as in the saved copy, using the same occurrence; an added heading only when
    the line it stood before is found exactly once. Anything else is listed.

Author    : Jason Delosh
Created   : 2026-12-04
Project   : career
Usage     : python scripts/ingest/jd_rerun.py save --folder <app_folder>
            python scripts/ingest/jd_rerun.py deletions --folder <app_folder>
            python scripts/ingest/jd_rerun.py headings --folder <app_folder>
Depends   : scripts/_config.py, scripts/_util.py, scripts/jd_sentences.py,
            scripts/ingest/jd_removed.py, scripts/ingest/jd_headings.py
"""

import argparse
import difflib
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _config  # noqa: E402
import _util  # noqa: E402
import jd_sentences  # noqa: E402
import jd_headings  # noqa: E402
import jd_removed  # noqa: E402


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

def _paths(folder, cfg):
    """Return (jd.md, jd_raw.txt, saved copy, session log) for an application folder."""
    fn = cfg['filenames']
    return (os.path.join(folder, fn['jd_file']), os.path.join(folder, fn['jd_raw_file']),
            os.path.join(folder, fn['scratch_subdir'], fn['jd_before_rerun_file']),
            os.path.join(folder, fn['session_log_file']))


def _words(text):
    """Return the lower-cased words of text."""
    return re.findall(r'\w+', text.lower())


# ---------------------------------------------------------------------------
# save
# ---------------------------------------------------------------------------

def save(folder, cfg):
    """Copy jd.md to the saved copy; raise while a rerun is under way."""
    jd, _, saved, log = _paths(folder, cfg)
    if not os.path.isfile(jd):
        raise FileNotFoundError(f'{jd} not found')
    pending = os.path.isfile(log) and re.search(r'(?m)^- JD Cleaned Date: _\(pending\)_\s*$', _util.read(log))
    if os.path.isfile(saved) and pending:
        raise ValueError(f'a rerun is already under way (its saved copy is {saved}); resume it instead')
    os.makedirs(os.path.dirname(saved), exist_ok=True)
    shutil.copyfile(jd, saved)
    return saved


# ---------------------------------------------------------------------------
# deletions
# The words of jd_raw.txt are aligned with the words of the saved copy's body
# (added headings left out). A jd_raw.txt line with fewer than half its words
# matched was deleted. The rebuilt jd.md still holds jd_raw.txt's lines as
# they are, so jd_removed's line alignment finds each one to delete.
# ---------------------------------------------------------------------------

def saved_deletions(raw_text, saved_text):
    """Return the 1-based jd_raw.txt line numbers the saved copy left out."""
    lines = saved_text.split('\n')
    start = jd_sentences._body_start(lines)
    kept = [w for line in lines[start:] if not jd_headings._is_added(line) for w in _words(line)]
    raw_words, owner = [], []
    for n, line in enumerate(raw_text.split('\n'), start=1):
        for w in _words(line):
            raw_words.append(w)
            owner.append(n)
    matched = {}
    matcher = difflib.SequenceMatcher(None, raw_words, kept, autojunk=False)
    for block in matcher.get_matching_blocks():
        for i in range(block.a, block.a + block.size):
            matched[owner[i]] = matched.get(owner[i], 0) + 1
    total = {}
    for n in owner:
        total[n] = total.get(n, 0) + 1
    return [n for n in sorted(total) if matched.get(n, 0) * 2 < total[n]]


def delete_saved(raw_text, jd_text, saved_text):
    """Return (new jd text, number of lines deleted)."""
    numbers = set(saved_deletions(raw_text, saved_text))
    raw, place, _ = jd_removed._align(raw_text, jd_text)
    # Lines ingest already left out (a site label, a web address) have no
    # place in jd.md and need no deletion.
    drop = {place[k][1] for k, (n, _) in enumerate(raw) if n in numbers and place[k][0] == 'kept'}
    lines = jd_text.split('\n')
    return '\n'.join(l for i, l in enumerate(lines) if i not in drop), len(drop)


# ---------------------------------------------------------------------------
# headings
# Read from the saved copy: each marked line (with its level and which
# occurrence of its text it was), and each added heading (with the words of
# the line it stood before). Applied to jd.md through jd_headings' own
# functions, so the same word check guards the write.
# ---------------------------------------------------------------------------

def saved_headings(saved_text):
    """Return (marks, adds).

    marks: [(heading, is_sub, occurrence N, occurrences in the saved copy)].
    adds:  [(heading, is_sub, words of the next text line)].
    """
    lines = saved_text.split('\n')
    start = jd_sentences._body_start(lines)
    own, adds = [], []
    for i in range(start, len(lines)):
        mark = jd_sentences.heading_mark(lines[i])
        if not mark:
            continue
        is_sub = mark == jd_sentences.SUBHEADING_MARK
        if jd_headings._is_added(lines[i]):
            text = jd_sentences.heading_text(lines[i])[len(jd_sentences.ADDED_TAG):].strip()
            after = next((l for l in lines[i + 1:] if l.strip() and not jd_sentences.heading_mark(l)), '')
            adds.append((text, is_sub, _words(after)))
        else:
            own.append((i, jd_sentences.heading_text(lines[i]).rstrip(':').strip(), is_sub))
    # All names are matched together, as place_headings matches them, so a
    # name inside a longer one ('Responsibilities' in 'Duties &
    # Responsibilities') is counted the same way in both files.
    found = jd_headings.find_headings(lines, list(dict.fromkeys(t for _, t, _ in own)), start)
    marks = []
    for i, text, is_sub in own:
        n = next((k for k, (at, _, _) in enumerate(found[text], 1) if at == i), None)
        if n is not None:
            marks.append((text, is_sub, n, len(found[text])))
    return marks, adds


def place_headings(jd_text, saved_text):
    """Return (new jd text, placed, unplaced); unplaced lists '<heading> (<kind>)'."""
    marks, adds = saved_headings(saved_text)
    trailing = jd_text.endswith('\n')
    lines = jd_text.split('\n')[:-1] if trailing else jd_text.split('\n')
    start = jd_sentences._body_start(lines)
    unplaced, placed = [], 0

    # Added headings first: each goes before the one line that starts with
    # the words it stood before (up to eight), numbered as the file stands.
    to_add = []
    for text, is_sub, after in adds:
        key = after[:8]
        at = [i for i in range(start, len(lines)) if key and _words(lines[i])[:len(key)] == key]
        if len(at) == 1:
            to_add.append((text, at[0] + 1, jd_sentences.SUBHEADING_MARK if is_sub else jd_sentences.HEADING_MARK))
        else:
            unplaced.append(f'{text} (added {"subheading" if is_sub else "heading"})')
    if to_add:
        lines, problems = jd_headings.add_headings(lines, to_add, start)
        if problems:
            raise ValueError('; '.join(problems))
        placed += len(to_add)

    # Then the posting's own headings: the same occurrence, and only when the
    # count matches the saved copy's.
    names = list(dict.fromkeys(t for t, _, _, _ in marks))
    found = jd_headings.find_headings(lines, names, start)
    chosen, subs = {}, set()
    for text, is_sub, n, count in marks:
        matches = found[text]
        if len(matches) != count:
            unplaced.append(f'{text} ({"subheading" if is_sub else "heading"})')
            continue
        chosen.setdefault(text, []).append(matches[n - 1])
        if is_sub:
            subs.add(text)
    new_lines, changes = jd_headings.split_lines(lines, chosen, subs)
    placed += sum(len(v) for v in chosen.values())
    new_text = '\n'.join(new_lines) + ('\n' if trailing else '')
    if not jd_headings.same_words(jd_text, new_text):
        raise ValueError('placing the headings changed the text itself; nothing written')
    return new_text, placed, unplaced


# ---------------------------------------------------------------------------
# Command-line entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='Keep jd.md before a jd-clean rerun, and replay its deletions and headings.')
    parser.add_argument('command', choices=['save', 'deletions', 'headings'])
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    _, cfg = _config.load()
    folder = os.path.abspath(args.folder)
    try:
        if args.command == 'save':
            print(f'Saved the cleaned job description to {save(folder, cfg)}')
            return 0
        jd, raw, saved, _ = _paths(folder, cfg)
        for p in (jd, raw, saved):
            if not os.path.isfile(p):
                raise FileNotFoundError(f'{p} not found')
        if args.command == 'deletions':
            text, count = delete_saved(_util.read(raw), _util.read(jd), _util.read(saved))
            _util.write(jd, text)
            print(f'Deleted {count} line(s) the earlier cleaning left out.')
            return 0
        text, placed, unplaced = place_headings(_util.read(jd), _util.read(saved))
        _util.write(jd, text)
        print(f'Placed {placed} heading(s) from the earlier cleaning.')
        if unplaced:
            print('Could not place, so ask the user about each:')
            for item in unplaced:
                print(f'  {item}')
        return 0
    except (OSError, ValueError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
