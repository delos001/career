"""
build_judge.py - the blind judging file for the 60 sampled statements.

Pool per statement: V0, V1, V2, V3 top-1, V2's top 5, and both V4 runs' picks. Shuffled with a
fixed seed and lettered; no method label. The letter -> candidate key is kept in judge_key.json
for score.py.

Writes cmp/judge.md and cmp/judge_key.json.

Usage (any env):
    python build_judge.py
"""
import csv
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
APPS = ["APP-029", "APP-026", "APP-028"]


def candidates(app):
    """{statement n: [candidate text, ...]} from the V4 agent input file."""
    out, n = {}, None
    for line in (HERE / f"candidates_{app}.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^## Statement (\d+)$", line)
        if m:
            n = int(m.group(1))
            out[n] = []
            continue
        m = re.match(r"^(\d+)\. (.*)$", line)
        if m and n:
            out[n].append(m.group(2))
    return out


def picks(run, app):
    out = {}
    path = HERE / f"pick_{run}_{app}.md"
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|\s*(\d+)\s*\|", line)
        if m:
            out[int(m.group(1))] = int(m.group(2))
    return out


def main():
    rows = list(csv.DictReader(open(HERE / "sample.tsv", encoding="utf-8"), delimiter="\t"))
    cands = {}
    for app in APPS:
        cands.update(candidates(app))
    v4 = {run: {} for run in ("r1", "r2")}
    for run in v4:
        for app in APPS:
            v4[run].update(picks(run, app))

    random.seed(5)
    lines = ["# Blind judging", "",
             "For each statement: is it something O*NET should name at all (an activity, knowledge, "
             "skill, ability, work style, tool or education), or only who/where/why/how much? Then which "
             "listed items correctly name it.", ""]
    key = {}
    for r in rows:
        n = int(r["n"])
        pool = {r["V0"], r["V1"], r["V2"], r["V3"]} | set(cands[n][:5])
        for run in v4:
            p = v4[run].get(n, 0)
            if p:
                pool.add(cands[n][p - 1])
        pool = sorted(pool)
        random.shuffle(pool)
        letters = [chr(65 + i) for i in range(len(pool))]
        key[n] = dict(zip(letters, pool))
        lines += [f"## Statement {n}", "", r["statement"], ""]
        lines += [f"- {l}. {c}" for l, c in zip(letters, pool)] + [""]
    (HERE / "judge.md").write_text("\n".join(lines), encoding="utf-8")
    (HERE / "judge_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(len(rows), "statements;", sum(len(v) for v in key.values()), "candidates")


if __name__ == "__main__":
    main()
