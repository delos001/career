"""
misses.py - inputs for the check of the statements with no correct O*NET candidate.

A miss: judged to fit O*NET, but no judged candidate was correct. For those, the check asks
whether a fitting O*NET item exists anywhere (the candidate search missed it) or not at all.

Writes (cmp/misses/):
  misses.md      the missed statements, numbered as in sample.tsv
  broad_list.md  every item of the broad index (content model elements, IWAs, DWAs), numbered,
                 grouped by category; the agent reads all of it
  specific.md    per miss, the 30 nearest task statements and software examples (too many to
                 read in full: 18k+ tasks)

Usage (onet-probe env):
    python misses.py
"""
import csv
import json
import re
import sys
from pathlib import Path

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from onet_match import QUERY, build_items  # noqa: E402
from variants import broad_items  # noqa: E402
from score import judgment  # noqa: E402

OUT = HERE / "misses"
K_SPECIFIC = 30


def miss_rows():
    rows = list(csv.DictReader(open(HERE / "sample.tsv", encoding="utf-8"), delimiter="\t"))
    j = judgment()
    return [r for r in rows if j[int(r["n"])][0] and not j[int(r["n"])][1]]


def main():
    OUT.mkdir(exist_ok=True)
    misses = miss_rows()
    print(len(misses), "misses")

    # ---------------- the statements ----------------
    lines = ["# Statements to check", ""]
    for r in misses:
        lines += [f"## Statement {r['n']}", "", r["statement"], ""]
    (OUT / "misses.md").write_text("\n".join(lines), encoding="utf-8")

    # ---------------- the full broad list ----------------
    broad = broad_items()
    lines = ["# Every broad O*NET item", ""]
    cat = None
    for i, (c, t) in enumerate(broad, 1):
        if c != cat:
            lines += ["", f"## {c}", ""]
            cat = c
        lines.append(f"B{i}. {t}")
    (OUT / "broad_list.md").write_text("\n".join(lines), encoding="utf-8")

    # ---------------- nearest tasks and software ----------------
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model = SentenceTransformer("BAAI/bge-large-en-v1.5", device=dev)
    full = build_items()
    e_full = np.load(ROOT / "onet" / "index.npy")
    spec = [i for i, (c, _) in enumerate(full) if c in ("Task", "Software")]
    e_spec = e_full[spec]
    q = model.encode([QUERY + r["statement"] for r in misses], normalize_embeddings=True)
    sims = q @ e_spec.T
    lines = ["# Nearest task statements and software examples per statement", ""]
    for r, s in zip(misses, sims):
        lines += [f"## Statement {r['n']}", "", r["statement"], ""]
        for k, j in enumerate(np.argsort(-s)[:K_SPECIFIC], 1):
            c, t = full[spec[j]]
            lines.append(f"S{r['n']}.{k}. {c}: {t}")
        lines.append("")
    (OUT / "specific.md").write_text("\n".join(lines), encoding="utf-8")
    print("broad", len(broad), "items")


if __name__ == "__main__":
    main()
