"""
find_repeats.py - pieces of one sentence that say the same thing twice.

Test script for the sentence parser probe, not part of the pipeline. Written 2026-12-29 to measure
the version 13 change (a purpose with its own piece is not repeated inside the piece it came from).

Reads:  temp/sentence_parser/runs/<posting>_<variant>_<n>.md  (parser output)
Writes: nothing; prints the count and every repeat found.

Usage:  python find_repeats.py --variant v12h

A repeat is a pair of pieces in the same sentence where every word of the shorter piece appears,
in order, in the longer one, and the shorter piece has at least three words. This finds a purpose
kept inside a piece and also given its own piece. It also flags a few honest pairs (a short piece
whose words happen to sit inside a longer one), so read the list; compare counts between variants
rather than treating the count as an error rate.
"""

import argparse

from compare import POSTINGS, RUNS, is_subsequence, norm, read_run

MIN_WORDS = 3  # shorter pieces match too easily to mean anything

# ---------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True)
    args = ap.parse_args()

    n_sent = n_hit = 0
    lines = []
    for posting in POSTINGS:
        for run_file in sorted(RUNS.glob(f"{posting}_{args.variant}_*.md")):
            for sid, pieces in read_run(run_file).items():
                n_sent += 1
                texts = [p for label, p, _ in pieces if label != "None"]
                found = []
                for i, short in enumerate(texts):
                    if len(norm(short).split()) < MIN_WORDS:
                        continue
                    for j, long_ in enumerate(texts):
                        if i != j and norm(short) != norm(long_) and is_subsequence(short, long_):
                            found.append(f"    {short}\n      inside: {long_}")
                if found:
                    n_hit += 1
                    lines.append(f"{run_file.stem} {sid}")
                    lines.extend(found)

    print(f"variant {args.variant}: {n_hit} of {n_sent} sentences (each run counted) hold a repeat")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
