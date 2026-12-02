"""
score.py - score V0-V4 against the blind judgment.

Reads sample.tsv, judge_key.json, judgment.md, pick_r*_<APP>.md and candidates_<APP>.md.
Per variant:
  - on statements judged "fits O*NET": share whose top-1 (V4: pick) is judged correct;
    V4 answering "none" there counts as wrong;
  - on statements judged "does not fit": share where the variant gave no item (only V4 can);
V4 repeatability: share of the 60 where both runs picked the same item (or both none).

Writes score.md.

Usage:
    python score.py
"""
import csv
import json
import re
from pathlib import Path

from build_judge import APPS, candidates, picks

HERE = Path(__file__).resolve().parent


def judgment():
    out = {}
    for line in (HERE / "judgment.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|\s*(yes|no)\s*\|\s*([A-Z, ]*)\|", line, re.I)
        if m:
            out[int(m.group(1))] = (m.group(2).lower() == "yes",
                                    {x.strip() for x in m.group(3).split(",") if x.strip()})
    return out


def main():
    rows = {int(r["n"]): r for r in csv.DictReader(open(HERE / "sample.tsv", encoding="utf-8"),
                                                    delimiter="\t")}
    key = {int(k): v for k, v in json.loads((HERE / "judge_key.json").read_text(encoding="utf-8")).items()}
    j = judgment()
    cands, v4 = {}, {"r1": {}, "r2": {}}
    for app in APPS:
        cands.update(candidates(app))
        for run in v4:
            v4[run].update(picks(run, app))

    def correct_texts(n):
        return {key[n][l] for l in j[n][1] if l in key[n]}

    fits = [n for n in rows if j[n][0]]
    nofit = [n for n in rows if not j[n][0]]
    out = ["# Scores (60 sampled statements, blind judgment by an agent)", "",
           f"Judged to fit O*NET: {len(fits)}; judged not to fit (who/where/why/size): {len(nofit)}", "",
           "| Variant | Right item, fits O*NET | Said none, does not fit |", "|---|---|---|"]
    for v in ("V0", "V1", "V2", "V3"):
        ok = sum(rows[n][v] in correct_texts(n) for n in fits)
        out.append(f"| {v} | {ok} of {len(fits)} ({ok / len(fits):.0%}) | 0 of {len(nofit)} (always gives an item) |")
    for run in ("r1", "r2"):
        def pick_text(n):
            p = v4[run].get(n, 0)
            return cands[n][p - 1] if p else None
        ok = sum(pick_text(n) in correct_texts(n) for n in fits)
        none_ok = sum(pick_text(n) is None for n in nofit)
        out.append(f"| V4 {run} | {ok} of {len(fits)} ({ok / len(fits):.0%}) | "
                   f"{none_ok} of {len(nofit)} ({none_ok / max(len(nofit), 1):.0%}) |")
    same = sum(v4["r1"].get(n, 0) == v4["r2"].get(n, 0) for n in rows)
    any_ok = sum(bool(correct_texts(n)) for n in fits)
    out += ["", f"V4 repeatability: both runs gave the same answer on {same} of {len(rows)}.",
            f"Ceiling: a correct item was among the judged candidates for {any_ok} of {len(fits)} fitting statements."]
    (HERE / "score.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
