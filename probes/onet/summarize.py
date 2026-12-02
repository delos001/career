"""
summarize.py - shape of the O*NET matches for one run: top-1 category counts and similarity
spread, plus a fixed-seed sample of statements with their top match for reading.

Usage:
    python summarize.py claude_r1 [sample size]
"""
import csv
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
run = sys.argv[1]
k = int(sys.argv[2]) if len(sys.argv) > 2 else 0
rows = []
for f in sorted((HERE / "match" / run).glob("*.tsv")):
    with open(f, encoding="utf-8") as fh:
        rows += [dict(r, app=f.stem) for r in csv.DictReader(fh, delimiter="\t")]

sims = [float(r["sim1"]) for r in rows]
q = statistics.quantiles(sims, n=4)
print(f"{run}: {len(rows)} statements; top-1 similarity quartiles {q[0]:.2f} / {q[1]:.2f} / {q[2]:.2f}")
for cat, n in Counter(r["cat1"] for r in rows).most_common():
    print(f"  {cat}: {n}")
if k:
    random.seed(7)
    for r in random.sample(rows, k):
        print(f"- [{r['app']} {r['unit']}] {r['statement']}\n    -> {r['cat1']} ({r['sim1']}): {r['item1'][:110]}")
