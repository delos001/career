"""
vote_test.py - does keeping the split most of three runs agree on make the result repeatable?

Test script for the sentence parser probe, not part of the pipeline.

Takes the six runs of one variant per posting, votes runs 1 to 3 and runs 4 to 6 separately
(the pieces most of the three runs give for a sentence), and compares the two voted results.

Usage:  python vote_test.py --variant ex
Prints: sentences where the two voted results match, differ, or where either trio has no majority.
"""

import argparse
from collections import Counter

from compare import POSTINGS, RUNS, key, read_run, read_sentences


def vote(parses):
    """The parse most of the runs give, or None when no parse has more than half."""
    counts = Counter(key(p, 1) for p in parses if p is not None)
    if not counts:
        return None
    top, n = counts.most_common(1)[0]
    return top if n > len(parses) / 2 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True)
    args = ap.parse_args()

    same = differ = no_majority = total = 0
    for posting in POSTINGS:
        runs = [read_run(f) for f in sorted(RUNS.glob(f"{posting}_{args.variant}_*.md"))]
        if len(runs) < 6:
            continue
        for sid in read_sentences(posting):
            total += 1
            a = vote([r.get(sid) for r in runs[:3]])
            b = vote([r.get(sid) for r in runs[3:6]])
            if a is None or b is None:
                no_majority += 1
            elif a == b:
                same += 1
            else:
                differ += 1

    pct = lambda n: f"{100 * n / total:.1f}%"
    print(f"variant {args.variant}: {total} sentences")
    print(f"two voted results match:   {pct(same)}")
    print(f"two voted results differ:  {pct(differ)}")
    print(f"no majority in a trio:     {pct(no_majority)}")


if __name__ == "__main__":
    main()
