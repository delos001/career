#!/usr/bin/env python3
"""
jd_normalize.py - put a job description into consistent markdown form

jd-clean runs this on jd.md after the user has deleted the text that is not
part of the posting (design_decisions.md jd-form-at-intake-2026-12). It fixes
layout and punctuation by fixed rules, never words, and lists what it changed
and what it could not decide, for the reviewer agent (ingest/jd_review.py).

Two runs, with jd-clean's heading step between them:

  before-headings   clean characters     (invisible or odd spaces, tabs, extra spaces)
                    rejoin wrapped lines
                    split lines holding several parts (a heading, sentence or item)
                    list repeated lines  (flagged only)
                    fix punctuation      (obvious fixes; unclear cases flagged)
                    flag missing full stops between two sentences on a line
                    flag heading-like lines on adjacent lines (one line broken in two?)
  after-headings    clean characters again (the user may have edited jd.md)
                    mark list items '- ' and give a list's lead-in its colon
                    one blank line between blocks
                    check the result     (exit 1 on any finding)

The order is decided in jd-form-at-intake-2026-12: characters are cleaned
before anything matches on them; rejoining comes before bullets and heading
marks, which would block it; blank lines are kept as clues until the
blank-line step.

Every step checks that the words of the JD are unchanged (list markers aside)
and refuses otherwise. jd.md's identity header (the lines up to '---') is left
as it is. Without --write nothing is saved and the full report is printed;
with it, jd.md is rewritten, the full report goes to the scratch report file
(config filenames.jd_normalize_report_file), and only a one-line count and
what the next step reads (lines not yet in form, likely headings) is printed.

What a fixed rule cannot settle is flagged, not decided: with --write,
before-headings also writes every flag (step, jd.md line, why, line text) to
the scratch flags file (config filenames.jd_flags_file). ingest/jd_review.py
turns the flags into items for the jd-form-reviewer agent, which proposes a fix,
dismisses the flag or asks the user (jd-form-review-2026-12).

Author    : Jason Delosh
Created   : 2026-12-04
Project   : career
Usage     : python scripts/ingest/jd_normalize.py before-headings --jd <app_folder>/jd.md [--write]
            python scripts/ingest/jd_normalize.py after-headings  --jd <app_folder>/jd.md [--write]
Depends   : scripts/_config.py, scripts/_util.py, scripts/jd_sentences.py
"""

import argparse
import difflib
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _config  # noqa: E402
import _util  # noqa: E402
import jd_sentences  # noqa: E402


# ---------------------------------------------------------------------------
# Shared patterns and helpers
# ---------------------------------------------------------------------------

# Characters with no visible width, and spaces other than the plain one.
_INVISIBLE_RE = re.compile('[​‌‍⁠﻿­]')
_ODD_SPACE_RE = re.compile('[\t  -   　]')

# A list marker at the start of a line: a bullet symbol, star, dash, or the
# letter o used as a bullet before a capital. Never '**' (bold).
_MARKER_RE = re.compile(r'^(?:[•●·▪■◦○►➢✓✔–—]|-(?!-)|\*(?!\*)|o(?=\s+[A-Z]))\s*(?=\S)')
# A numbered item ('1.' or '1)'), kept as it is.
_NUMBERED_RE = re.compile(r'^\d{1,2}[.)]\s+\S')
# A bullet symbol inside a line, after some text: a list flattened onto one line.
_MIDLINE_GLYPH_RE = re.compile(r'(?<=\S)\s*(?=[•●▪■◦►➢✓✔]\s*\S)')

# Small words a title-like line may hold in lower case.
_SMALL_WORDS = frozenset(('and', 'or', 'of', 'the', 'to', 'for', 'in', 'a', 'an', 'with', 'on', 'at', 'by'))
# Words that cannot end a finished sentence or item. A line ending in one most
# likely runs on into the next (rejoin), and a capital after one is not a new
# sentence (missing full stops). One list for both since 2026-12-04; merging
# the two lists changed no flag on the 26 saved JDs.
_JOINING_WORDS = frozenset('''a an the and or nor but with without in into of on onto to for as at by
from within via using including include includes like across such than per over under
between among through toward towards about around after before during their our your its
his her this that these those which any all each every both either neither more most less
other another new key strong deep proven excellent advanced'''.split())
# Step names, as the report and errors show them. The steps run in this order,
# so the report lists them in this order too.
CLEAN, REJOIN, SPLIT, REPEATS, PUNCTUATION = (
    'clean characters', 'rejoin wrapped lines', 'split lines', 'repeated lines', 'fix punctuation')
STOPS, BROKEN_HEADINGS = 'missing full stops', 'broken headings'
# The two steps whose flag names two lines, as '<line> / <next line>'.
TWO_LINE_STEPS = (REJOIN, BROKEN_HEADINGS)


def first_line(step, text):
    """The flagged line's own text: the first of the two for a two-line flag.

    Decided by step, not by ' / ' in the text: a one-line flag can hold ' / '
    itself ('Hybrid / Remote').
    """
    return text.split(' / ')[0] if step in TWO_LINE_STEPS else text
LISTS, BLANKS = 'mark list items', 'blank lines'

# Words a list's lead-in line can end on when its colon is missing.
_LEAD_IN_ENDS = ('including', 'include', 'includes', 'such as', 'following', 'as follows')


def _words(text):
    """Return the JD's words in order, ignoring list markers, spacing and punctuation."""
    out = []
    for line in _INVISIBLE_RE.sub('', text).split('\n'):
        line = _MARKER_RE.sub('', line.strip())
        out.extend(re.findall(r'[A-Za-z0-9]+', line))
    return out


def _is_heading(line):
    return jd_sentences.heading_mark(line.strip()) is not None


def _title_like(text, max_words=7):
    """True for a short phrase with most words capitalised and no sentence end, like a heading."""
    text = text.strip().rstrip(':').strip()
    if not text or re.search(r'[.!?;,]$', text):
        return False
    words = re.findall(r"[A-Za-z][A-Za-z'’&/-]*", text)
    if not words or len(words) > max_words:
        return False
    return all(w[0].isupper() or w.lower() in _SMALL_WORDS for w in words)


def _item_text(line):
    """A list item's text without its marker; the line itself when it has none."""
    return _MARKER_RE.sub('', line)


class Report:
    """Changes made and cases left for the user, collected step by step."""

    def __init__(self):
        self.changes = []   # (step, text)
        self.counts = Counter()   # (step, kind) -> n, for changes too small to list one by one
        self.flags = []     # (step, line text, why)
        self.headings = []  # (jd.md line, heading text, 'line', 'run-in' or 'glued'), before-headings only

    def change(self, step, text):
        self.changes.append((step, text))

    def count(self, step, kind, n=1):
        self.counts[(step, kind)] += n

    def flag(self, step, line, why):
        self.flags.append((step, line.strip(), why))


def _checked(step, before, after):
    """Return after; raise when a step changed the JD's words."""
    if _words('\n'.join(before)) != _words('\n'.join(after)):
        raise ValueError(f'the {step} step changed the words of the JD; nothing written')
    return after


# ---------------------------------------------------------------------------
# Clean characters
# Spaces only: invisible characters go, odd spaces and tabs become plain
# spaces, runs of spaces become one, lines are trimmed. Blank lines stay, since
# the rejoin step reads them as paragraph ends. A run of spaces not after end
# punctuation may mark something lost in copying ('languages   CQL').
# ---------------------------------------------------------------------------

def clean_characters(lines, report):
    out = []
    for line in lines:
        new = _INVISIBLE_RE.sub('', line)
        if new != line:
            report.count(CLEAN, 'invisible characters removed')
        spaced = _ODD_SPACE_RE.sub(' ', new)
        if spaced != new:
            report.count(CLEAN, 'tabs or odd spaces made plain')
        if re.search(r'[^\s.!?:] {2,}\S', spaced.strip()):
            report.flag(CLEAN, spaced, 'several spaces in a row: a word or punctuation mark may be missing here')
        tidy = re.sub(r' {2,}', ' ', spaced).strip()
        if tidy != spaced.strip():
            report.count(CLEAN, 'runs of spaces made one')
        if spaced != spaced.strip():
            report.count(CLEAN, 'lines trimmed')
        out.append(tidy)
    return _checked(CLEAN, lines, out)


# ---------------------------------------------------------------------------
# Rejoin wrapped lines
# Some postings arrive hard-wrapped: one sentence broken over several lines
# ('...with the potential to deliver' / 'transformative benefits'). A line is
# joined to the one above when the line above has no closing punctuation and
# the line opens in lower case. A continuation opening in upper case reads the
# same as a new item, so it stays its own line and is flagged when the line
# above ends in a comma or a joining word (measured 2026-12-03: 3 of 661 line
# pairs flagged, 1 a real break). A blank line, a marked heading or a line
# opening with a web address or email is never joined. Merged from
# ingest/jd_unwrap.py 2026-12-04.
# ---------------------------------------------------------------------------

# Regex: the end of a line that closes a sentence (end punctuation, then any
# closing quote or bracket).
_LINE_CLOSED_RE = re.compile(r'[.!?]["\')\]]*$')
# Regex: a line opening with a web address or email, which is lower case
# without continuing anything ('Remote' / 'www.uniquity.com', Uniquity APP-012).
_ADDRESS_START_RE = re.compile(r'(?:https?://|www\.|[\w.+-]+@[\w-]+\.)', re.IGNORECASE)


def _continues(prev, line):
    """True when 'line' continues the sentence 'prev' left open."""
    prev, line = prev.strip(), line.strip()
    return (bool(prev) and bool(line) and not _is_heading(prev) and not _is_heading(line)
            and line[0].islower() and not _ADDRESS_START_RE.match(line)
            and not _LINE_CLOSED_RE.search(prev))


def _may_be_broken(prev, line):
    """True when 'prev' ends in a comma or a joining word and 'line' opens in upper case.

    A lead-in word ('including') is left out: a line ending in it introduces
    a list, and mark_lists gives it the missing colon.
    """
    prev, line = prev.strip(), line.strip()
    if not prev or not line or not line[0].isupper() or _is_heading(prev) or _is_heading(line):
        return False
    last = re.findall(r'[A-Za-z]+', prev)
    return prev.endswith(',') or bool(last and last[-1].lower() in _JOINING_WORDS
                                      and last[-1].lower() not in _LEAD_IN_ENDS
                                      and not re.search(r'[.:;!?]$', prev))


def rejoin(lines, report):
    out = []
    for line in lines:
        if out and _continues(out[-1], line):
            out[-1] = f'{out[-1].rstrip()} {line.strip()}'
            report.count(REJOIN, 'wrapped lines rejoined')
        else:
            out.append(line)
    before = set(lines)
    for line in out:
        if line not in before:
            report.change(REJOIN, f'rejoined: {line}')
    for prev, nxt in zip(out, out[1:]):
        if _may_be_broken(prev, nxt):
            report.flag(REJOIN, f'{prev.strip()} / {nxt.strip()}',
                        'may be one sentence broken across two lines; join them if so')
    return _checked(REJOIN, lines, out)


# ---------------------------------------------------------------------------
# Split lines holding several parts
# a. end punctuation glued to the next word ('lifecycle.Compensation') gets a
#    space, so rules b and c see the sentence end;
# b. a heading-like phrase ending a line after a sentence ('...outcomes. Duties
#    & Responsibilities') goes onto its own line;
# c. a 'Label: text' starting after a sentence mid-line starts a new line;
# d. a bullet symbol after text on a line starts a new line.
# ---------------------------------------------------------------------------

_GLUED_RE = re.compile(r'(?<=[a-z0-9)\]][.!?])(?=[A-Z][a-z])')
_SENTENCE_GAP_RE = re.compile(r'(?<=[.!?])\s+(?=[A-Z])')
_LABEL_RE = re.compile(r"^([A-Z][^.:!?]{1,60}):\s+\S")


def _glued_ok(line, pos):
    """True when the glue at pos is a sentence end, not a web address, email or dotted abbreviation."""
    start = line.rfind(' ', 0, pos) + 1
    end = line.find(' ', pos)
    token = line[start:end if end != -1 else len(line)]
    return not ('/' in token or '@' in token or 'www' in token.lower() or token.count('.') > 1)


def _split_line(line):
    """Return the line as one or more lines, per rules a to d."""
    if _is_heading(line) or not line.strip():
        return [line]
    # a. glued sentence ends get their space, right to left so positions stay
    # valid; a heading-like rest of line then goes onto its own line by rule b.
    for m in reversed(list(_GLUED_RE.finditer(line))):
        if _glued_ok(line, m.start()):
            line = line[:m.start()] + ' ' + line[m.start():]
    out = []
    # d. bullet symbols after text start new lines
    for piece in (p.strip() for p in _MIDLINE_GLYPH_RE.split(line) if p.strip()):
        # A gap right after an abbreviation ('e.g.', 'Sr.', 'U.S.') is no sentence end.
        segs = []
        for seg in _SENTENCE_GAP_RE.split(piece):
            if segs and jd_sentences._is_abbreviation(segs[-1].split()[-1]):
                segs[-1] = f'{segs[-1]} {seg}'
            else:
                segs.append(seg)
        cur = segs[0]
        for k, seg in enumerate(segs[1:], start=1):
            label = _LABEL_RE.match(seg)
            if (label and _title_like(label.group(1))) or (k == len(segs) - 1 and _title_like(seg)):
                out.append(cur)       # c. a label, or b. a heading-like phrase ending the line
                cur = seg
            else:
                cur = f'{cur} {seg}'
        out.append(cur)
    return out


def split_parts(lines, report):
    out = []
    for line in lines:
        parts = _split_line(line)
        if len(parts) > 1 or parts[0] != line:
            report.change(SPLIT, f'split:{line[:90]}' + (' ...' if len(line) > 90 else '')
                          + ''.join(f'\n      -> {p[:90]}' for p in parts))
        out.extend(parts)
    return _checked(SPLIT, lines, out)


# ---------------------------------------------------------------------------
# List repeated lines
# Shown only: a repeat may be the posting's own (a list given twice) or a copy
# mistake, and only the user can tell.
# ---------------------------------------------------------------------------

def repeat_key(line):
    """A line as repeats are compared: its words only, lower case.

    Words, not characters, so a copy that differs only in a look-alike mark
    still matches (Gilead APP-011: 'COVID-19' and 'COVID‑19', a non-breaking
    hyphen, hid a repeated 449-character paragraph).
    """
    return ' '.join(_words(line)).lower()


def repeated_lines(lines, report):
    seen, first = Counter(), {}
    for line in lines:
        if line.strip() and not _is_heading(line) and repeat_key(line):
            key = repeat_key(line)
            seen[key] += 1
            first.setdefault(key, line.strip())
    # A run of repeated lines (a block pasted twice) is one flag, on its first line.
    reported, run = set(), []

    def flush():
        if run:
            n = seen[run[0][0]]
            more = f', with the {len(run) - 1} line(s) after it' if len(run) > 1 else ''
            report.flag(REPEATS, first[run[0][0]],
                        f'appears {n} times{more}; one copy is enough')
            run.clear()

    for line in lines:
        if not line.strip() or _is_heading(line) or not repeat_key(line):
            continue
        key = repeat_key(line)
        # A one-word line ('Self-Awareness') does not start a run, but one
        # repeated inside a run continues it, so a pasted list stays one flag.
        if seen[key] > 1 and key not in reported and (run or len(_item_text(line.strip()).split()) >= 2):
            reported.add(key)
            run.append((key, line))
        else:
            flush()
    flush()
    return lines


# ---------------------------------------------------------------------------
# Fix punctuation
# Fixed: a doubled mark (',,' '..' but not '...'), ',.' to '.', a space before
# , ; : . ? ! that ends a clause. Shown: brackets left open or closed alone. A
# semicolon inside brackets is left alone; jd_sentences.py never cuts at one.
# ---------------------------------------------------------------------------

_PUNCT_FIXES = (
    (re.compile(r',{2,}'), ','),
    (re.compile(r';{2,}'), ';'),
    (re.compile(r':{2,}'), ':'),
    (re.compile(r'(?<!\.)\.\.(?!\.)'), '.'),
    (re.compile(r',\.'), '.'),
    (re.compile(r'(?<=\S) +([,;:.?!])(?=\s|$)'), r'\1'),
)


def fix_punctuation(lines, report):
    out = []
    for line in lines:
        new = line
        if not _is_heading(line):
            for pattern, repl in _PUNCT_FIXES:
                new = pattern.sub(repl, new)
        if new != line:
            report.change(PUNCTUATION, f'punctuation:{line[:90]}\n      -> {new[:90]}')
        if new.count('(') != new.count(')'):
            report.flag(PUNCTUATION, new, 'a bracket is opened or closed without its partner')
        out.append(new)
    return _checked(PUNCTUATION, lines, out)


# ---------------------------------------------------------------------------
# Flag missing full stops
# Flagged only: a lower-case word, then a capitalised word, then a lower-case
# word ('engineering Deep understanding') may be two sentences with the full
# stop lost, which would merge two requirements into one unit. Most matches are
# names or capitalised nouns inside a sentence ('applies Git version control'),
# so the reviewer agent decides. A first word that is a joining word cannot end
# a sentence and is skipped, as is a label opening the line. Measured on the 26
# saved JDs 2026-12-04: 15 flags, none real (jd-form-review-2026-12).
# ---------------------------------------------------------------------------

_STOP_RE = re.compile(r"(?<![\w'’])([a-z][a-z\-]*)\s+([A-Z][a-z]+)\s+[a-z]")
_LABEL_START_RE = re.compile(r'^\s*(?:- )?[^:.]{1,60}(?::| - )\s')


def missing_stops(lines, report):
    for line in lines:
        if not line.strip() or _is_heading(line) or line.startswith('**'):
            continue
        body = _LABEL_START_RE.sub('', line, count=1)
        for m in _STOP_RE.finditer(body):
            if m.group(1) not in _JOINING_WORDS:
                report.flag(STOPS, line, f'may be two sentences with no full stop between '
                                         f'"{m.group(1)}" and "{m.group(2)}"')
    return lines


# ---------------------------------------------------------------------------
# Mark list items
# Every bullet style becomes '- '. Items are told from paragraphs by shape, not
# by blank lines, which postings use either way (Medable separates every item;
# Uniquity separates nothing): a line of two or more sentences is a paragraph;
# two or more one-sentence lines in a row under one heading, blank lines
# between them or not, are items; a lone one-sentence line stays a paragraph.
# A paragraph, a heading or a lead-in ends a run. A lead-in is a line ending
# in a colon; one ending in 'including' / 'such as' and the like before a run
# gets its missing colon.
# ---------------------------------------------------------------------------

def _is_paragraph(line):
    """True when the line holds two or more sentences.

    A sentence that opens with a digit is not counted: jd_sentences.py splits
    there so each requirement is its own unit, but for layout a list item such
    as 'Senior experience in applied AI. 4+ years of leadership experience'
    (LexisNexis APP-004) is still one item, and counting it as a paragraph
    pulled it out of its list.
    """
    parts = [s for s in jd_sentences._sentences(line) if s.strip()]
    return len([s for k, s in enumerate(parts) if k == 0 or not s.strip()[:1].isdigit()]) >= 2

def _is_lead_in(line):
    return line.rstrip().endswith(':')


def _needs_colon(line):
    low = line.rstrip().lower()
    return not re.search(r'[.:;!?,]$', low) and low.endswith(_LEAD_IN_ENDS)


def mark_lists(lines, report):
    out = list(lines)
    # Existing markers become '- '.
    for i, line in enumerate(out):
        if line.strip() and not _is_heading(line) and _MARKER_RE.match(line) and not line.startswith('- '):
            out[i] = '- ' + _item_text(line)
            report.count(LISTS, 'bullets made "- "')
    filled = [i for i, line in enumerate(out) if line.strip()]
    # A lead-in missing its colon, when the next line is text, not a heading.
    for k, i in enumerate(filled[:-1]):
        nxt = out[filled[k + 1]]
        if not _is_heading(out[i]) and _needs_colon(out[i]) and not _is_heading(nxt):
            report.change(LISTS, f'colon added to lead-in: {out[i][:90]}')
            out[i] = out[i].rstrip() + ':'
    # Runs of one-sentence lines, blank lines ignored.
    runs, cur = [], []
    for i in filled:
        line = out[i]
        if _is_heading(line) or _is_lead_in(line) or (_is_paragraph(_item_text(line)) and not _is_item(line)):
            if cur:
                runs.append(cur)
            cur = []
        else:
            cur.append(i)
    if cur:
        runs.append(cur)
    for run in runs:
        if len(run) < 2:
            continue
        for i in run:
            if not _is_item(out[i]):
                out[i] = '- ' + out[i]
                report.count(LISTS, 'lines made list items')
    return _checked(LISTS, lines, out)


# ---------------------------------------------------------------------------
# One blank line between blocks
# A block is a heading, a paragraph line, or a list (a lead-in with its items,
# or items alone). Markdown joins lines that touch into one paragraph, so every
# line that is not a list item stands alone between blank lines.
# ---------------------------------------------------------------------------

def _is_item(line):
    return line.startswith('- ') or bool(_NUMBERED_RE.match(line))


def space_blocks(lines, report):
    body = [l for l in lines if l.strip()]
    out = []
    for k, line in enumerate(body):
        prev = body[k - 1] if k else None
        joins_prev = prev is not None and _is_item(line) and (_is_item(prev) or _is_lead_in(prev)) \
            and not _is_heading(prev)
        if out and not joins_prev:
            out.append('')
        out.append(line)
    if out != lines:
        report.count(BLANKS, 'blank lines set')
    return _checked(BLANKS, lines, out)


# ---------------------------------------------------------------------------
# Check the result
# ---------------------------------------------------------------------------

def check(lines, need_heading=True):
    """Return [(line number in the body, why)] for anything not in the agreed form.

    need_heading is False when the user confirmed the posting has no headings.
    The bullet, blank-line and line-joining checks cannot fire on today's
    steps, which already rule those out; they stay as a self-test, so a later
    change to mark_lists or space_blocks that breaks the form is caught here.
    """
    found = []
    for n, line in enumerate(lines, start=1):
        if _INVISIBLE_RE.search(line) or _ODD_SPACE_RE.search(line):
            found.append((n, 'an invisible character, tab or odd space'))
        if line != line.strip() or '  ' in line:
            found.append((n, 'extra spaces'))
        if not _is_heading(line):
            if any(_glued_ok(line, m.start()) for m in _GLUED_RE.finditer(line)):
                found.append((n, 'end punctuation with no space after it'))
            if _MARKER_RE.match(line) and not line.startswith('- '):
                found.append((n, 'a bullet other than "- "'))
        prev = lines[n - 2] if n > 1 else ''
        if not line.strip() and not prev.strip() and n > 1:
            found.append((n, 'two blank lines in a row'))
        if line.strip() and prev.strip() and not (_is_item(line) and (_is_item(prev) or _is_lead_in(prev))):
            found.append((n, 'touches the line above, so markdown would join them'))
    if lines and (not lines[0].strip() or not lines[-1].strip()):
        found.append((1, 'blank line at the start or end'))
    if need_heading and not any(_is_heading(l) for l in lines):
        found.append((1, 'no heading is marked'))
    return found


# ---------------------------------------------------------------------------
# Likely headings
# Shown after before-headings, for the heading step: a short heading-like line,
# a short line ending in a colon, or the label opening a 'Label: text' line.
# Only a list to check; what is a heading stays the user's confirmation.
# ---------------------------------------------------------------------------

# Regex: where a sentence may start inside a line: the line start (after any
# list marker) or a space after end punctuation.
_SENTENCE_START_RE = re.compile(r'^(?:[-*•]\s+)?|(?<=[.!?])\s+')


def _glued_runs(text):
    """Return title-like runs of 2 or more words glued onto the sentence that follows them.

    A heading pasted into a line ('... needs. What You Will Do In this role,
    ...', Fortrea APP-005) or a label that lost its colon ('Technical
    Proficiency Proficient with Python', LexisNexis APP-004) reads as a run of
    capitalised words, then a capitalised word that opens a sentence, then a
    lower-case word. The run without that last capitalised word is returned.
    Added 2026-12-14: neither case was listed, so the heading step had to spot
    them unaided and missed both. Measured on the 26 saved JDs: 43 runs, 3 real;
    the rest (mostly a verb before a proper noun) the heading step removes.
    """
    found = []
    for m in _SENTENCE_START_RE.finditer(text):
        words = text[m.end():].split()
        if not words or not words[0][:1].isupper():
            continue
        run = 0
        while run < len(words) and run < 9 and _title_like(words[run]) and not re.search(r'[.,;:!?)]$', words[run]):
            run += 1
        # The sentence opens at the first capitalised word (third or later)
        # followed by a lower-case one; small words in the run ('with') count.
        for k in range(2, min(run, len(words) - 1)):
            if words[k][:1].isupper() and words[k + 1][:1].islower():
                found.append(' '.join(words[:k]))
                break
    return found


def likely_headings(lines):
    """Return [(line index, heading text, 'line', 'run-in' or 'glued')] in JD order."""
    out = []
    for i, line in enumerate(lines):
        text = line.strip()
        if not text or _is_heading(text):
            continue
        if not _MARKER_RE.match(text):
            short = len(text.split()) <= 6 and text[0].isupper() and not re.search(r'[.!?;,]$', text)
            if _title_like(text, max_words=8) or short or (text.endswith(':') and len(text.split()) <= 8):
                out.append((i, text.rstrip(':').strip(), 'line'))
                continue
            label = _LABEL_RE.match(text)
            if label and _title_like(label.group(1)):
                out.append((i, label.group(1).strip(), 'run-in'))
                continue
        out += [(i, run, 'glued') for run in _glued_runs(text)]
    return out


# ---------------------------------------------------------------------------
# Running
# ---------------------------------------------------------------------------

def broken_headings(lines, report):
    """Flag two heading-like lines on adjacent lines: a title or heading may be broken in two.

    Measured on the 26 saved JDs 2026-12-04: 64 pairs, one real (a job title on
    two lines); the rest are short list items, name lists and a board label above
    the first heading. The reviewer agent decides (jd-form-review-2026-12).
    Flags only; runs last, on the lines every other step has settled.
    """
    found = [(i, text) for i, text, kind in likely_headings(lines) if kind == 'line']
    for (a, ta), (b, tb) in zip(found, found[1:]):
        if b == a + 1:
            report.flag(BROKEN_HEADINGS, f'{ta} / {tb}',
                        'two short heading-like lines in a row; may be one line broken in two')
    return lines


BEFORE = (clean_characters, rejoin, split_parts, repeated_lines, fix_punctuation, missing_stops, broken_headings)
# Characters are cleaned again: the user may have typed into jd.md since
# before-headings, and the check below would otherwise report their spacing
# as a case the script missed.
AFTER = (clean_characters, mark_lists, space_blocks)


def run(text, stage, need_heading=True):
    """Return (new jd.md text, Report, check findings). Raises ValueError if a step changed words."""
    lines = text.split('\n')
    start = jd_sentences._body_start(lines)
    head, body = lines[:start], lines[start:]
    while body and not body[-1].strip():
        body.pop()
    while body and not body[0].strip():
        body.pop(0)
    report = Report()
    for step in (BEFORE if stage == 'before-headings' else AFTER):
        body = step(body, report)
    findings = check(body, need_heading) if stage == 'after-headings' else []
    head_text = '\n'.join(head)
    if head and head_text.strip():
        # The identity header ends '---'; one blank line, then the JD.
        head_text = head_text.rstrip('\n') + '\n\n'
    offset = len(head_text.split('\n')) if head_text else 1
    if stage == 'before-headings':
        report.headings = [(i + offset, name, kind) for i, name, kind in likely_headings(body)]
    return head_text + '\n'.join(body) + '\n', report, [(n + offset - 1, why) for n, why in findings]


def _squash(s):
    return re.sub(r'\s+', ' ', s).strip()


def locate(lines, step, text, near=None):
    """Return the 1-based jd.md line holding a flag's line, or None.

    The one way a flag is found in jd.md, here and in ingest/jd_review.py: the
    flagged line's own text (the first of the two for a two-line flag), spaces
    collapsed, inside a JD body line. 'near', the line the flag was recorded
    on, wins when it still holds the text, so a repeated line keeps its copy.
    """
    first = _squash(first_line(step, text))
    if not first:
        return None
    start = jd_sentences._body_start(lines)
    if near and start < near <= len(lines) and first in _squash(lines[near - 1]):
        return near
    return next((k for k, line in enumerate(lines[start:], start + 1) if first in _squash(line)), None)


def _place(text, step, snippet):
    """Return (1-based line in text holding a flag's line, the flag text as it now reads), or ('?', snippet).

    A flag records its line as it read when its step ran; a later step may
    have changed it (spaces made one, punctuation fixed). The line is found by
    locate(), else by its first 60 characters, else as the one body line that
    mostly matches it; the flag text is then brought up to date, so the review
    steps, which find it with locate(), find it too. Only the JD body is
    searched: the job title in the identity header would otherwise take a flag
    on a title line.
    """
    first = first_line(step, snippet)
    probe = _squash(first)[:60]
    lines = text.split('\n')
    start = jd_sentences._body_start(lines)
    body = list(enumerate(lines[start:], start=start + 1))
    n = locate(lines, step, snippet) or next((k for k, line in body if probe and probe in _squash(line)), None)
    if n is None:
        scored = sorted(((difflib.SequenceMatcher(None, _squash(first), _squash(line)).ratio(), k)
                         for k, line in body if line.strip()), reverse=True)
        if scored and scored[0][0] >= 0.6 and (len(scored) == 1 or scored[1][0] < scored[0][0]):
            n = scored[0][1]
    if n is None:
        return '?', snippet
    if _squash(first) not in _squash(lines[n - 1]):
        rest = snippet[len(first):]   # ' / <next line>' for a two-line flag, else ''
        snippet = lines[n - 1].strip() + rest
    return n, snippet


def _next_step_sections(report, findings):
    """The parts of the report a later jd-clean step reads: lines not yet in form, likely headings."""
    out = []
    if findings:
        out.append('Not yet in form:')
        out += [f'  L{n}: {why}' for n, why in findings]
    if report.headings:
        out.append('Likely headings (line; run-in: a label opening a line; glued: capitalised words run into a sentence):')
        out += [f'  L{n}: {name}' + (f'  ({kind})' if kind != 'line' else '') for n, name, kind in report.headings]
    return out


def render(report, new_text, findings):
    """The full report, saved to the scratch report file."""
    out = []
    if report.counts:
        out.append('Small changes:')
        out += [f'  {s}: {kind}: {n}' for (s, kind), n in report.counts.items()]
    if report.changes:
        out.append('Changes:')
        out += [f'  {s}: {t}' for s, t in report.changes]
    if report.flags:
        out.append('Possible problems, for review:')
        out += [f'  L{_place(new_text, step, line)[0]}: {why}\n      {line[:120]}' for step, line, why in report.flags]
    out += _next_step_sections(report, findings)
    return '\n'.join(out) if out else 'Nothing to change.'


def brief(report, findings, stage, report_path):
    """What is printed with --write: a one-line count, then only what the next step reads.

    The changes and possible problems are not printed: no step reads the
    changes, and the problems reach the reviewer through ingest/jd_review.py
    items. Measured on the 26 saved JDs 2026-12-04: 61% of the full report.
    """
    changes = len(report.changes) + sum(report.counts.values())
    out = [f'{changes} change(s) and {len(report.flags)} possible problem(s); full report in {report_path}']
    out += _next_step_sections(report, findings)
    if stage == 'after-headings' and not findings:
        out.append('In form.')
    return '\n'.join(out)


def main():
    parser = argparse.ArgumentParser(description='Put a JD into consistent markdown form.')
    parser.add_argument('stage', choices=('before-headings', 'after-headings'))
    parser.add_argument('--jd', required=True, help='absolute path to jd.md')
    parser.add_argument('--write', action='store_true', help='save jd.md and the report; without it, only show')
    parser.add_argument('--no-headings', action='store_true',
                        help='after-headings only: the user confirmed the posting has no headings, so none is required')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    if not os.path.isfile(args.jd):
        print(f'Error: {args.jd} not found', file=sys.stderr)
        return 1
    try:
        new_text, report, findings = run(_util.read(args.jd), args.stage, not args.no_headings)
    except ValueError as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    text = render(report, new_text, findings)
    if args.write:
        _util.write(args.jd, new_text)
        fn = _config.load()[1]['filenames']
        report_path = os.path.join(os.path.dirname(args.jd), fn['scratch_subdir'], fn['jd_normalize_report_file'])
        _util.write(report_path, f'# jd_normalize {args.stage}\n\n```\n{text}\n```\n')
        if args.stage == 'before-headings':
            write_flags(args.jd, report, new_text)
        print(brief(report, findings, args.stage, report_path))
    else:
        # Nothing is saved, so the full report has nowhere else to be read.
        print(text)
    return 1 if findings else 0


def write_flags(jd_path, report, new_text):
    """Write every flag as 'step <tab> line <tab> why <tab> text' to the scratch flags file.

    The file is rewritten on each run, so it always holds the flags of the
    current jd.md; ingest/jd_review.py skips the ones already answered.
    """
    _, cfg = _config.load()
    path = os.path.join(os.path.dirname(jd_path), cfg['filenames']['scratch_subdir'],
                        cfg['filenames']['jd_flags_file'])
    rows = ['step\tline\twhy\ttext']
    for step, line, why in report.flags:
        n, now = _place(new_text, step, line)
        rows.append('\t'.join((step, str(n), why, now.replace('\t', ' '))))
    _util.write(path, '\n'.join(rows) + '\n')


if __name__ == '__main__':
    sys.exit(main())
