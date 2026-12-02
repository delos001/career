"""
variants.py - run the four O*NET matching variants on a fixed sample, and measure consistency.

Variants (each adds one change to the one before):
  V0  baseline: full index (content model, IWAs, DWAs, tasks, software examples), statement as written
  V1  broad index: content model leaf elements, IWAs and DWAs only (no tasks, no software examples)
  V2  V1 + scaffolding stripped from the statement (subject and "requires / is responsible for ...")
  V3  V2 + cross-encoder re-ranking of V2's top 20 (BAAI/bge-reranker-large)
  V4  (agents, outside this script) Claude picks one of V2's top 20, or none

Sample: 20 statements per application from split/claude_r1, fixed seed.

Writes:
  cmp/sample.tsv          the 60 statements, with V0-V3 top-1 and V2's top 20 candidate ids
  cmp/candidates_<APP>.md the V4 agent input (statement + numbered candidates)
  cmp/judge.md            blind judging file: per statement, the pooled V0-V3 top-1 and V2 top-5
                          candidates, shuffled, with no method label
  cmp/consistency.md      per variant V0-V3: share of facts present in both splitting runs that get
                          the same top-1 item

Usage (onet-probe env):
    python variants.py
"""
import csv
import json
import random
import re
import sys
from pathlib import Path

import numpy as np
import torch
from sentence_transformers import CrossEncoder, SentenceTransformer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_split import ALLOWED, STOP, stem, words  # noqa: E402
from onet_match import BRANCH, QUERY, build_items, read_split, tsv  # noqa: E402

APPS = ["APP-029", "APP-026", "APP-028"]
PER_APP = 20
SEED = 11
OUT = HERE / "cmp"
SUBJ = {"individual", "leader", "incumbent", "director", "role"}

# Scaffolding: the subject a split statement opens with, then a linking verb phrase
SCAFFOLD = re.compile(
    r"^(the role|the incumbent|this individual|the individual|this leader|the leader|"
    r"the director|this role)\s+"
    r"((is expected to|is responsible for|is accountable for|requires|possesses|has|is)\s+)?",
    re.I)


def strip(s):
    return SCAFFOLD.sub("", s).strip() or s


def broad_items():
    """Content model leaf elements plus IWAs and DWAs."""
    items, seen = [], set()
    for cat, text in build_items():
        if cat in ("Task", "Software"):
            continue
        if (cat, text.lower()) not in seen:
            seen.add((cat, text.lower()))
            items.append((cat, text))
    return items


def fact(s):
    return frozenset(stem(w) for w in words(s) if w not in STOP and w not in ALLOWED and w not in SUBJ)


def main():
    OUT.mkdir(exist_ok=True)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    emb_model = SentenceTransformer("BAAI/bge-large-en-v1.5", device=dev)
    rerank = CrossEncoder("BAAI/bge-reranker-large", device=dev)

    full = build_items()
    broad = broad_items()
    e_full = np.load(HERE / "onet" / "index.npy")
    e_broad = emb_model.encode([t for _, t in broad], batch_size=256, normalize_embeddings=True)

    def top(texts, emb, k):
        q = emb_model.encode([QUERY + t for t in texts], normalize_embeddings=True)
        sims = q @ emb.T
        idx = np.argsort(-sims, axis=1)[:, :k]
        return idx, sims

    # ---------------- sample ----------------
    random.seed(SEED)
    sample = []
    for app in APPS:
        rows = read_split("claude_r1", app)
        sample += [(app, u, s) for u, s in random.sample(rows, PER_APP)]
    texts = [s for _, _, s in sample]
    stripped = [strip(s) for s in texts]

    i0, s0 = top(texts, e_full, 1)
    i1, s1 = top(texts, e_broad, 1)
    i2, s2 = top(stripped, e_broad, 20)
    v3 = []
    for n, st in enumerate(stripped):
        cands = list(i2[n])
        scores = rerank.predict([(st, broad[j][1]) for j in cands])
        v3.append(cands[int(np.argmax(scores))])

    # V0 items live in the full index; give every candidate a global key "F<n>" / "B<n>"
    def label(src, j):
        cat, text = (full if src == "F" else broad)[j]
        return f"{cat}: {text}"

    with open(OUT / "sample.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["n", "app", "unit", "statement", "stripped", "V0", "V0_sim", "V1", "V1_sim",
                    "V2", "V2_sim", "V3", "V2_top20"])
        for n, (app, u, s) in enumerate(sample):
            w.writerow([n + 1, app, u, s, stripped[n],
                        label("F", i0[n][0]), f"{s0[n][i0[n][0]]:.3f}",
                        label("B", i1[n][0]), f"{s1[n][i1[n][0]]:.3f}",
                        label("B", i2[n][0]), f"{s2[n][i2[n][0]]:.3f}",
                        label("B", v3[n]), json.dumps([int(j) for j in i2[n]])])

    # ---------------- V4 agent input ----------------
    for app in APPS:
        lines = [f"# {app}", ""]
        for n, (a, u, s) in enumerate(sample):
            if a != app:
                continue
            lines += [f"## Statement {n + 1}", "", s, ""]
            lines += [f"{k + 1}. {label('B', j)}" for k, j in enumerate(i2[n])] + [""]
        (OUT / f"candidates_{app}.md").write_text("\n".join(lines), encoding="utf-8")

    # ---------------- blind judging file ----------------
    random.seed(SEED + 1)
    lines = ["# Blind judging", ""]
    for n, (app, u, s) in enumerate(sample):
        pool = {label("F", i0[n][0]), label("B", i1[n][0]), label("B", v3[n])}
        pool |= {label("B", j) for j in i2[n][:5]}
        pool = sorted(pool)
        random.shuffle(pool)
        lines += [f"## Statement {n + 1} ({app} {u})", "", s, ""] + [f"- {p}" for p in pool] + [""]
    (OUT / "judge.md").write_text("\n".join(lines), encoding="utf-8")

    # ---------------- consistency across splitting runs (all statements) ----------------
    out = ["# Consistency: same fact in both splitting runs, same top-1 O*NET item", "",
           "| Variant | Facts in both runs | Same top-1 item | Share |", "|---|---|---|---|"]
    pairs = []
    for app in APPS:
        a = {fact(s): s for _, s in read_split("claude_r1", app)}
        b = {fact(s): s for _, s in read_split("claude_r2", app)}
        pairs += [(a[k], b[k]) for k in a if k in b]
    ta, tb = [p[0] for p in pairs], [p[1] for p in pairs]
    for name, fa, fb, emb, rr in [
            ("V0", ta, tb, e_full, False), ("V1", ta, tb, e_broad, False),
            ("V2", [strip(t) for t in ta], [strip(t) for t in tb], e_broad, False),
            ("V3", [strip(t) for t in ta], [strip(t) for t in tb], e_broad, True)]:
        ia, _ = top(fa, emb, 20 if rr else 1)
        ib, _ = top(fb, emb, 20 if rr else 1)
        if rr:
            def pick(texts, idx):
                res = []
                for t, c in zip(texts, idx):
                    sc = rerank.predict([(t, broad[j][1]) for j in c])
                    res.append(c[int(np.argmax(sc))])
                return res
            ra, rb = pick(fa, ia), pick(fb, ib)
        else:
            ra, rb = [x[0] for x in ia], [x[0] for x in ib]
        same = sum(x == y for x, y in zip(ra, rb))
        out.append(f"| {name} | {len(pairs)} | {same} | {same / len(pairs):.0%} |")
    (OUT / "consistency.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))
    print(f"sample {len(sample)}; broad index {len(broad)} items")


if __name__ == "__main__":
    main()
