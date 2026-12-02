"""
diff_runs.py - for each unit, the statements only one Claude run has (compared by fact, as in
check_split.py). Writes diff_runs.md; prints the first N differing units of one application.

Usage:
    python diff_runs.py APP-029 6
"""
import sys
from pathlib import Path

from check_split import ALLOWED, STOP, read_input, read_split, stem, words

HERE = Path(__file__).resolve().parent
SUBJ = {"individual", "leader", "incumbent", "director", "role"}


def fact(s):
    return frozenset(stem(w) for w in words(s) if w not in STOP and w not in ALLOWED and w not in SUBJ)


app, n = sys.argv[1], int(sys.argv[2])
units = read_input(app)
a, b = read_split("claude_r1", app), read_split("claude_r2", app)
shown = 0
for uid, text in units.items():
    fa = {fact(s): s for s in a.get(uid, [])}
    fb = {fact(s): s for s in b.get(uid, [])}
    only_a = [fa[k] for k in fa if k not in fb]
    only_b = [fb[k] for k in fb if k not in fa]
    if only_a or only_b:
        print(f"## {uid}: {text}")
        print("  r1 only:", *only_a, sep="\n    ")
        print("  r2 only:", *only_b, sep="\n    ")
        shown += 1
        if shown >= n:
            break
