"""
review_tally.py - error rates of the sentence parser, from the reviewers' findings.

Test script for the sentence parser probe, not part of the pipeline.

Reads:  temp/sentence_parser/review/<posting>_<variant>_<run>_r1.md and _r2.md  (one line per error; format in review_brief.md)
        temp/sentence_parser/runs/<posting>_<variant>_<run>.md                   (to count pieces and sentences)
Writes: temp/sentence_parser/review_results_<variant>.md

Usage:  python review_tally.py --variant v5

What it reports:
  1. Accuracy: the share of pieces and of sentences a reviewer marked wrong, counted two ways:
     marked by both reviewers (the strict figure), and marked by either (the widest figure).
  2. Precision as the user defined it (2026-12-29): the share of sentences that both runs of the
     same posting parse with no error. Again by both reviewers and by either.
  3. Errors by kind, and the errors both reviewers marked, listed in full.
"""

import argparse
from collections import Counter
from pathlib import Path

from compare import POSTINGS, RUNS, WORK, read_run, read_sentences

REVIEW = WORK / "review"


def read_review(path):
    """List of (sentence id, piece number, kind, piece text, reason)."""
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = [p.strip() for p in line.split(" | ")]
        if len(parts) >= 5 and parts[0].startswith("S-"):
            out.append((parts[0], parts[1], parts[2].strip("`"), parts[3], " | ".join(parts[4:])))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True)
    args = ap.parse_args()

    n_pieces = n_sent_runs = 0
    piece_both = piece_either = sent_both = sent_either = 0
    kinds_both, kinds_either = Counter(), Counter()
    both_lines, missing = [], []
    n_sent = clean_both_runs_strict = clean_both_runs_wide = 0

    for posting in POSTINGS:
        sentences = read_sentences(posting)
        bad_strict, bad_wide = [], []  # per run: sets of sentence ids with an error
        for run_file in sorted(RUNS.glob(f"{posting}_{args.variant}_*.md")):
            run = read_run(run_file)
            r1p = REVIEW / f"{run_file.stem}_r1.md"
            r2p = REVIEW / f"{run_file.stem}_r2.md"
            if not (r1p.exists() and r2p.exists()):
                missing.append(run_file.stem)
                continue
            r1, r2 = read_review(r1p), read_review(r2p)
            n_pieces += sum(len(run.get(s, [])) for s in sentences)
            n_sent_runs += len(sentences)

            # An error is the same error when both reviewers name the same sentence and piece number.
            k1 = {(s, p): (k, t, why) for s, p, k, t, why in r1}
            k2 = {(s, p): (k, t, why) for s, p, k, t, why in r2}
            both, either = set(k1) & set(k2), set(k1) | set(k2)
            piece_both += len(both)
            piece_either += len(either)
            s_both = {s for s, _ in both}
            s_either = {s for s, _ in either}
            sent_both += len(s_both)
            sent_either += len(s_either)
            bad_strict.append(s_both)
            bad_wide.append(s_either)
            for key in either:
                kinds_either[(k1.get(key) or k2.get(key))[0]] += 1
            for key in sorted(both):
                kinds_both[k1[key][0]] += 1
                both_lines.append(
                    f"- {run_file.stem} {key[0]} piece {key[1]} [{k1[key][0]} / {k2[key][0]}]: "
                    f"{k1[key][1]}\n  - {k1[key][2]}\n  - {k2[key][2]}"
                )

        # 2. precision: a sentence counts when no run of the posting has an error in it
        if len(bad_strict) >= 2:
            for sid in sentences:
                n_sent += 1
                clean_both_runs_strict += not any(sid in b for b in bad_strict)
                clean_both_runs_wide += not any(sid in b for b in bad_wide)

    pct = lambda n, d: f"{100 * n / d:.1f}%" if d else "n/a"
    out = [
        f"# Sentence parser review: variant `{args.variant}`",
        "",
        f"Pieces reviewed: {n_pieces}. Sentences reviewed (each run counted): {n_sent_runs}.",
        "",
        "| Measure | Both reviewers | Either reviewer |",
        "|---|---|---|",
        f"| Pieces marked wrong | {pct(piece_both, n_pieces)} ({piece_both}) | {pct(piece_either, n_pieces)} ({piece_either}) |",
        f"| Sentences with an error | {pct(sent_both, n_sent_runs)} ({sent_both}) | {pct(sent_either, n_sent_runs)} ({sent_either}) |",
        f"| Sentences every run parsed with no error ({n_sent} sentences) | {pct(clean_both_runs_strict, n_sent)} | {pct(clean_both_runs_wide, n_sent)} |",
        "",
        "| Kind | Both reviewers | Either reviewer |",
        "|---|---|---|",
        *[f"| {k} | {kinds_both[k]} | {kinds_either[k]} |" for k, _ in kinds_either.most_common()],
        "",
        f"Runs with a review missing: {', '.join(missing) or 'none'}",
        "",
        "## Errors both reviewers marked",
        "",
        *both_lines,
    ]
    (WORK / f"review_results_{args.variant}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[:16 + len(kinds_either)]))


if __name__ == "__main__":
    main()
