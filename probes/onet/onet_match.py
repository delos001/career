"""
onet_match.py - match every split statement to its nearest O*NET items.

Index (O*NET 30.3, onet/db_30_3_text/):
  - Content Model Reference leaf elements, "Name. Description", category from the element
    branch: Ability (1.A), Work Style (1.D), Basic Skill (2.A), Cross-Functional Skill (2.B),
    Knowledge (2.C), Education (2.D), Software Category (2.E), Experience (3.x),
    Work Activity (4.A), Work Context (4.C);
  - Intermediate and Detailed Work Activities (GWAs to IWAs, GWAs to IWAs to DWAs);
  - Task Statements (unique task text), category Task;
  - Software Skills workplace examples, "Example (software category)", category Software.
Embeddings: BAAI/bge-large-en-v1.5, normalized; cosine similarity. The index embedding is
cached in onet/index.npy.

Writes match/<run>/<APP>.tsv: unit, statement, then category / item / similarity for the
top 3 matches.

Usage (onet-probe env):
    python onet_match.py
"""
import csv
import re
from pathlib import Path

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

HERE = Path(__file__).resolve().parent
DB = HERE / "onet" / "db_30_3_text"
MODEL = "BAAI/bge-large-en-v1.5"
QUERY = "Represent this sentence for searching relevant passages: "
APPS = ["APP-029", "APP-026", "APP-028"]
RUNS = ["claude_r1", "claude_r2", "densex"]
BRANCH = {"1.A": "Ability", "1.D": "Work Style", "2.A": "Basic Skill",
          "2.B": "Cross-Functional Skill", "2.C": "Knowledge", "2.D": "Education",
          "2.E": "Software Category", "3.A": "Experience", "3.D": "Experience",
          "4.A": "Work Activity", "4.C": "Work Context"}


# --------------------------------------------------------------------------
# Index
# --------------------------------------------------------------------------

def tsv(name):
    with open(DB / f"{name}.txt", encoding="utf-8", errors="replace") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def build_items():
    """[(category, text)] with duplicates removed."""
    items, seen = [], set()

    def add(cat, text):
        key = (cat, text.strip().lower())
        if text.strip() and key not in seen:
            seen.add(key)
            items.append((cat, text.strip()))

    cmr = tsv("Content Model Reference")
    ids = [r["Element ID"] for r in cmr]
    for r in cmr:
        eid = r["Element ID"]
        branch = ".".join(eid.split(".")[:2])
        is_leaf = not any(o.startswith(eid + ".") for o in ids)
        if branch in BRANCH and is_leaf and len(eid.split(".")) >= 3:
            add(BRANCH[branch], f"{r['Element Name']}. {r['Description']}")
    for r in tsv("GWAs to IWAs"):
        add("Work Activity", r.get("IWA Element Name", ""))
    for r in tsv("GWAs to IWAs to DWAs"):
        add("Work Activity", r["DWA Element Name"])
    for r in tsv("Task Statements"):
        add("Task", r["Task"])
    for r in tsv("Software Skills"):
        add("Software", f"{r['Workplace Example']} ({r['Element Name']})")
    return items


# --------------------------------------------------------------------------
# Statements
# --------------------------------------------------------------------------

def read_split(run, app):
    path = HERE / "split" / run / f"{app}.md"
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(S-[^|\s]+)\s*\|\s*(.*?)\s*\|\s*$", line)
        if m:
            rows.append((m.group(1), m.group(2)))
    return rows


def main():
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model = SentenceTransformer(MODEL, device=dev)
    items = build_items()
    cache = HERE / "onet" / "index.npy"
    if cache.exists() and np.load(cache).shape[0] == len(items):
        emb = np.load(cache)
    else:
        emb = model.encode([t for _, t in items], batch_size=256, normalize_embeddings=True,
                           show_progress_bar=False)
        np.save(cache, emb)
    print(f"index {len(items)} items on {dev}")

    for run in RUNS:
        for app in APPS:
            rows = read_split(run, app)
            if not rows:
                continue
            q = model.encode([QUERY + s for _, s in rows], normalize_embeddings=True)
            sims = q @ emb.T
            top = np.argsort(-sims, axis=1)[:, :3]
            outdir = HERE / "match" / run
            outdir.mkdir(parents=True, exist_ok=True)
            with open(outdir / f"{app}.tsv", "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f, delimiter="\t")
                w.writerow(["unit", "statement"] + [f"{k}{i}" for i in (1, 2, 3)
                                                    for k in ("cat", "item", "sim")])
                for (uid, st), t, s in zip(rows, top, sims):
                    w.writerow([uid, st] + [v for j in t for v in
                                            (items[j][0], items[j][1], f"{s[j]:.3f}")])
            print(run, app, len(rows), "statements")


if __name__ == "__main__":
    main()
