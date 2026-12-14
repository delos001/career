#!/usr/bin/env python3
"""
jd_ask.py - write a jd-clean question to the user in one fixed, short form

Every question jd-clean puts to the user has the same shape, so it is short
and the same each time, whoever builds it:

  [1 of 3] Line 24: stray comma at the end of the line.
    now:  ...aligns with CDM roadmap,
    then: ...aligns with CDM roadmap
  Make this change? (yes / no / your own edit)

One line says what is wrong and where; the text is shown only around the
change; one question ends it, with its answers in brackets. The scripts that
ask questions (ingest/jd_review.py, jd_leftover.py, jd_removed.py,
jd_rerun.py) build them here and print them ready to show; the skill shows
each block word for word, one per message (jd-clean-question-form-2026-12).

Author    : Jason Delosh
Created   : 2026-12-14
Project   : career
Usage     : imported by the scripts named above; no command line
Depends   : nothing
"""

# Words shown either side of a change, and the most words shown of a whole line.
CONTEXT = 5
LINE_WORDS = 14


# ---------------------------------------------------------------------------
# Trimming
# ---------------------------------------------------------------------------

def clip(text, words=LINE_WORDS):
    """The first 'words' words of a line, with '...' when it goes on."""
    ws = text.split()
    return ' '.join(ws[:words]) + ('...' if len(ws) > words else '')


def excerpt(before, after):
    """Return (now, then): the two texts cut to the words that differ, with
    CONTEXT words either side and '...' where text is left out.

    Words are compared whole, so punctuation stuck to a word ('roadmap,')
    counts as a change to that word.
    """
    b, a = before.split(), after.split()
    head = 0
    while head < min(len(b), len(a)) and b[head] == a[head]:
        head += 1
    tail = 0
    while tail < min(len(b), len(a)) - head and b[-1 - tail] == a[-1 - tail]:
        tail += 1
    start = max(0, head - CONTEXT)

    def cut(ws):
        stop = min(len(ws), len(ws) - tail + CONTEXT)
        shown = ' '.join(ws[start:stop])
        return ('...' if start else '') + shown + ('...' if stop < len(ws) else '')

    return cut(b), cut(a)


# ---------------------------------------------------------------------------
# The question block
# ---------------------------------------------------------------------------

def block(k, n, what, rows, question):
    """One question, ready to show.

    k, n     : its place in the list ('[1 of 3]'); n of 1 drops the counter.
    what     : one sentence saying what is wrong and where.
    rows     : [(label, text)] shown indented, labels aligned ('now', 'then').
    question : the question with its answers in brackets.
    """
    first = (f'[{k} of {n}] ' if n > 1 else '') + what
    width = max((len(label) for label, _ in rows), default=0) + 1
    body = [f'  {(label + ":").ljust(width)} {text}' for label, text in rows]
    return '\n'.join([first, *body, question])


def line_ref(numbers):
    """'Line 24' or 'Lines 24-25' for the jd.md lines a question is about."""
    numbers = sorted(set(numbers))
    if len(numbers) == 1:
        return f'Line {numbers[0]}'
    return f'Lines {numbers[0]}-{numbers[-1]}'
