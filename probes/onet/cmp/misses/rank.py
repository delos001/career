"""
rank.py - for each item found.md names, where it ranked in the original candidate search.

Reads found.md (agent output), sample.tsv and judge_key.json. For a `broad` item: its rank
among all 4,819 broad items for the statement's stripped wording (the V2 search that fed the
V4 picks), and whether the judge was shown it (then the finder and the judge disagree).

Writes rank.md.

Usage (onet-probe env):
    python rank.py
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
CMP = HERE.parent
ROOT = CMP.parent
sys.path.insert(0, str(ROOT))
from onet_match import QUERY  # noqa: E402
from variants import broad_items  # noqa: E402


def found():
    out = []
    for line in (HERE / "found.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and cells[0].isdigit():
            out.append(cells[:5])
    return out


def main():
    rows = {r["n"]: r for r in csv.DictReader(open(CMP / "sample.tsv", encoding="utf-8"),
                                               delimiter="\t")}
    key = json.loads((CMP / "judge_key.json").read_text(encoding="utf-8"))
    broad = broad_items()
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model = SentenceTransformer("BAAI/bge-large-en-v1.5", device=dev)
    emb = model.encode([t for _, t in broad], batch_size=256, normalize_embeddings=True)

    out = ["# Where the found items ranked", "",
           "| Statement | Verdict | Item | Rank in search | Judge saw it |", "|---|---|---|---|---|"]
    for n, verdict, item, text, why in found():
        rank, seen = "", ""
        m = re.match(r"^B(\d+)$", item)
        if verdict == "broad" and m:
            j = int(m.group(1)) - 1
            q = model.encode([QUERY + rows[n]["stripped"]], normalize_embeddings=True)[0]
            sims = emb @ q
            rank = str(int((sims > sims[j]).sum()) + 1)
            label = f"{broad[j][0]}: {broad[j][1]}"
            seen = "yes" if label in key[n].values() else "no"
        out.append(f"| {n} | {verdict} | {text} | {rank} | {seen} |")
    (HERE / "rank.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
