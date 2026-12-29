#!/usr/bin/env python3
"""
jd_rerun.py - keep a cleaned jd.md before a jd-clean rerun rebuilds it, and
replay the user's earlier deletions and headings from it

A jd-clean rerun rebuilds jd.md from jd_raw.txt, so every rerun shows what the
current scripts and agents do from the same start. What the user decided last
time (which lines were not the posting, which lines are headings) can be
reused instead of done again, at the user's choice, one choice each.

  save       Copy jd.md to the scratch saved copy, before ingest rebuilds it,
             and move jd-extract's scratch files for the old jd.md into
             scratch/before_rerun/, so jd-extract starts over instead of
             resuming on units the rebuilt jd.md no longer gives. A guard
             refuses it while a rerun is under way (the saved copy exists and
             the session log's JD cleaned date is pending), so a half-cleaned
             jd.md is never saved over the cleaned one; the skill resumes a
             stopped rerun without calling save. Records the earlier JD
             cleaned date and the moved files in the scratch state file.
  restore    Cancel a rerun: put the saved copy back as jd.md, move
             jd-extract's files back, and set the JD cleaned date as it was.
  deletions  Delete from the rebuilt jd.md each jd_raw.txt line the saved copy
             left out. Run right after ingest, before any layout fix. Prints
             each line the saved copy kept with part of it cut, now back in
             full, as a question block ready to show the user
             (ingest/jd_ask.py), so they can shorten it again; the deleted lines are
             then checked as after the user's own deletions.
  headings   Mark in jd.md the headings and subheadings the saved copy
             marked, and add the ones the user added. Run after the
             before-headings layout pass, in place of the heading questions.
             Prints each one it could not place, for the user to decide, or
             that the saved copy marked none (the posting has no headings).

How the saved copy is read:
  - A deletion is a jd_raw.txt line whose words are mostly missing from the
    saved copy. Words, not lines, are compared, because the layout fixes
    joined, split and re-punctuated lines without changing words. A line with
    no words (a lone bullet) is never a deletion. Repeated text the review
    step deleted counts as a deletion too.
  - A heading is placed only when it appears the same number of times in jd.md
    as in the saved copy, using the same occurrence, and the saved copy gave
    the same text one level everywhere; an added heading only when the line it
    stood before is found exactly once. Anything else is listed.

Author    : Jason Delosh
Created   : 2026-12-04
Project   : career
Usage     : python scripts/ingest/jd_rerun.py save --folder <app_folder>
            python scripts/ingest/jd_rerun.py deletions --folder <app_folder>
            python scripts/ingest/jd_rerun.py headings --folder <app_folder>
            python scripts/ingest/jd_rerun.py restore --folder <app_folder>
Depends   : scripts/_config.py, scripts/_util.py, scripts/jd_splitter.py,
            scripts/ingest/jd_removed.py, scripts/ingest/jd_headings.py,
            scripts/ingest/jd_ask.py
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
import jd_splitter  # noqa: E402
import jd_ask  # noqa: E402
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

# Config filenames keys of jd-extract's scratch files, each built from one
# jd.md. jd-extract resumes at its apply step when the marks file exists, so
# after a rebuild these must not be found where it looks. They are moved to
# the before-rerun folder, not deleted, so restore can bring them back.
_EXTRACT_FILES = ('jd_sentences_file', 'jd_marks_file', 'sentence_pieces_file', 'sentence_pieces_validated_file',
                  'piece_units_file', 'piece_labels_file', 'sentence_pieces_labeled_file')

# Regex: the session log's JD cleaned date line and its value.
_CLEANED_RE = re.compile(r'(?m)^- JD Cleaned Date: *(.*?)\s*$')

# State file value for a log with no JD cleaned date line (older than
# 2026-12-04); restore then takes the line out again.
_NO_LINE = 'missing'


def _scratch_paths(folder, cfg):
    """Return (scratch folder, before-rerun folder, state file)."""
    fn = cfg['filenames']
    scratch = os.path.join(folder, fn['scratch_subdir'])
    return scratch, os.path.join(scratch, fn['jd_before_rerun_dir']), os.path.join(scratch, fn['jd_rerun_state_file'])


def save(folder, cfg):
    """Copy jd.md to the saved copy, record the cleaned date, move jd-extract's old files aside.

    Returns (saved path, moved names). Raises while a rerun is under way.
    """
    jd, _, saved, log = _paths(folder, cfg)
    if not os.path.isfile(jd):
        raise FileNotFoundError(f'{jd} not found')
    if os.path.isfile(saved) and jd_headings._rebuilding(folder, cfg):
        raise ValueError(f'a rerun is already under way (its saved copy is {saved}); resume it instead')
    scratch, aside, state = _scratch_paths(folder, cfg)
    os.makedirs(scratch, exist_ok=True)
    shutil.copyfile(jd, saved)
    m = _CLEANED_RE.search(_util.read(log)) if os.path.isfile(log) else None
    # A run stopped after save but before the rebuild still has its cleaned
    # date, so it calls save again. Its files are already aside: keep their
    # names, or restore would leave them there.
    moved = []
    if os.path.isfile(state):
        moved = [line.split(': ', 1)[1] for line in _util.read(state).splitlines() if line.startswith('moved: ')]
    for key in _EXTRACT_FILES:
        name = cfg['filenames'][key]
        old = os.path.join(scratch, name)
        if os.path.isfile(old):
            os.makedirs(aside, exist_ok=True)
            os.replace(old, os.path.join(aside, name))
            if name not in moved:
                moved.append(name)
    # One line for the date, then one per moved file: what restore undoes.
    _util.write(state, '\n'.join([f'date: {m.group(1) if m else _NO_LINE}'] + [f'moved: {n}' for n in moved]) + '\n')
    return saved, moved


# ---------------------------------------------------------------------------
# restore
# Undoes a rerun the user cancels: the saved copy goes back over jd.md,
# jd-extract's files move back, and the session log's JD cleaned date reads
# as it did before the rerun.
# ---------------------------------------------------------------------------

def restore(folder, cfg):
    """Put back jd.md, jd-extract's files and the cleaned date from before the rerun; return the jd.md path."""
    jd, _, saved, log = _paths(folder, cfg)
    scratch, aside, state = _scratch_paths(folder, cfg)
    if not (os.path.isfile(saved) and os.path.isfile(state) and jd_headings._rebuilding(folder, cfg)):
        raise ValueError('no rerun is under way, so there is nothing to put back')
    rows = [line.split(': ', 1) for line in _util.read(state).splitlines() if ': ' in line]
    date = next(v for k, v in rows if k == 'date')
    for name in (v for k, v in rows if k == 'moved'):
        os.replace(os.path.join(aside, name), os.path.join(scratch, name))
    shutil.copyfile(saved, jd)
    text = _util.read(log)
    if date == _NO_LINE:
        text = re.sub(r'(?m)^- JD Cleaned Date:.*\n?', '', text, count=1)
    else:
        # Lambda replacement: the value is inserted literally.
        text = _CLEANED_RE.sub(lambda _m: f'- JD Cleaned Date: {date}', text, count=1)
    _util.write(log, text)
    os.remove(saved)
    os.remove(state)
    return jd


# ---------------------------------------------------------------------------
# deletions
# The words of jd_raw.txt are aligned with the words of the saved copy's body
# (added headings left out). A jd_raw.txt line with fewer than half its words
# matched was deleted. The rebuilt jd.md still holds jd_raw.txt's lines as
# they are, so jd_removed's line alignment finds each one to delete.
# ---------------------------------------------------------------------------

def saved_deletions(raw_text, saved_text):
    """Return (deleted, cut): 1-based jd_raw.txt line numbers the saved copy
    left out, and those it kept with some of their words cut (the user
    shortened the line; a rerun brings it back in full)."""
    lines = saved_text.split('\n')
    start = jd_splitter._body_start(lines)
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
    deleted = [n for n in sorted(total) if matched.get(n, 0) * 2 < total[n]]
    cut = [n for n in sorted(total) if n not in deleted and matched.get(n, 0) < total[n]]
    return deleted, cut


def delete_saved(raw_text, jd_text, saved_text):
    """Return (new jd text, deleted lines, cut lines).

    deleted: [(jd_raw.txt line number, text)] removed from jd.md.
    cut:     [(new jd.md line number, text)] the earlier cleaning shortened,
             now back in full, for the user to shorten again or leave.
    """
    deleted, cut = (set(x) for x in saved_deletions(raw_text, saved_text))
    raw, place, _ = jd_removed._align(raw_text, jd_text)
    # Lines ingest already left out (a site label, a web address) have no
    # place in jd.md and need no deletion.
    drop = {place[k][1]: raw[k] for k in range(len(raw)) if raw[k][0] in deleted and place[k][0] == 'kept'}
    lines = jd_text.split('\n')
    # The '' after a final newline is not a blank line; it stays at the end.
    last = len(lines) - 1 if len(lines) > 1 and lines[-1] == '' else len(lines)
    # A deleted line's blank lines would otherwise be left on both sides of
    # it, two in a row (Veeva APP-002, 2026-12-07): a blank line that follows
    # another across a deletion is dropped, and so are blank lines a deletion
    # leaves at the end of the file.
    keep = []
    for i in range(last):
        if i in drop:
            continue
        if not lines[i].strip() and keep and not lines[keep[-1]].strip() \
                and any(j in drop for j in range(keep[-1] + 1, i)):
            continue
        keep.append(i)
    if any(j > max((i for i in keep if lines[i].strip()), default=-1) for j in drop):
        while keep and not lines[keep[-1]].strip():
            keep.pop()
    keep += range(last, len(lines))
    new_number = {i: n for n, i in enumerate(keep, start=1)}
    shortened = sorted((new_number[place[k][1]], raw[k][1]) for k in range(len(raw))
                       if raw[k][0] in cut and place[k][0] == 'kept')
    return '\n'.join(lines[i] for i in keep), [drop[i] for i in sorted(drop)], shortened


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
    start = jd_splitter._body_start(lines)
    own, adds = [], []
    for i in range(start, len(lines)):
        mark = jd_splitter.heading_mark(lines[i])
        if not mark:
            continue
        is_sub = mark == jd_splitter.SUBHEADING_MARK
        if jd_headings._is_added(lines[i]):
            text = jd_splitter.heading_text(lines[i])[len(jd_splitter.ADDED_TAG):].strip()
            after = next((l for l in lines[i + 1:] if l.strip() and not jd_splitter.heading_mark(l)), '')
            adds.append((text, is_sub, _words(after)))
        else:
            own.append((i, jd_splitter.heading_text(lines[i]).rstrip(':').strip(), is_sub))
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
    start = jd_splitter._body_start(lines)
    unplaced, placed = [], 0

    # Added headings first: each goes before the one line that starts with
    # the words it stood before (up to eight), numbered as the file stands.
    to_add = []
    for text, is_sub, after in adds:
        key = after[:8]
        at = [i for i in range(start, len(lines)) if key and _words(lines[i])[:len(key)] == key]
        if len(at) == 1:
            to_add.append((text, at[0] + 1, jd_splitter.SUBHEADING_MARK if is_sub else jd_splitter.HEADING_MARK))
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
    # split_lines sets the level by text, so a text the saved copy marked at
    # both levels cannot be replayed occurrence by occurrence.
    mixed = {t for t, s, _, _ in marks if s} & {t for t, s, _, _ in marks if not s}
    chosen, subs = {}, set()
    for text, is_sub, n, count in marks:
        matches = found[text]
        if len(matches) != count or text in mixed:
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
    parser.add_argument('command', choices=['save', 'deletions', 'headings', 'restore'])
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    _, cfg = _config.load()
    folder = os.path.abspath(args.folder)
    try:
        if args.command == 'save':
            saved, moved = save(folder, cfg)
            print(f'Saved the cleaned job description to {saved}')
            if moved:
                print(f'Moved jd-extract\'s files for the old job description to '
                      f'{_scratch_paths(folder, cfg)[1]}: {", ".join(moved)}')
            return 0
        if args.command == 'restore':
            print(f'Put back the cleaned job description from before the rerun: {restore(folder, cfg)}')
            return 0
        jd, raw, saved, _ = _paths(folder, cfg)
        for p in (jd, raw, saved):
            if not os.path.isfile(p):
                raise FileNotFoundError(f'{p} not found')
        if args.command == 'deletions':
            text, deleted, shortened = delete_saved(_util.read(raw), _util.read(jd), _util.read(saved))
            _util.write(jd, text)
            print(f'Deleted {len(deleted)} line(s) the earlier cleaning left out.')
            if shortened:
                print('Back in full, though the earlier cleaning cut part of each; ask the user about each:')
                for k, (number, line) in enumerate(shortened, 1):
                    print()
                    print(jd_ask.block(k, len(shortened),
                                       f'{jd_ask.line_ref([number])}: you shortened this line last time.',
                                       [('line', f'"{jd_ask.clip(line)}"')],
                                       'Shorten it again? (yes, I will edit it / no, leave it)'))
            return 0
        marks, adds = saved_headings(_util.read(saved))
        if not marks and not adds:
            # The earlier cleaning confirmed the posting has no headings; the
            # layout step must then be told so, or it reports none marked.
            print('The earlier cleaning marked no headings: the posting has none.')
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
