"""
attach_headings.py - add each sentence's section heading to the parser output.

Test script for the sentence parser probe, not part of the pipeline. Written 2026-12-29, not yet run.

Why: the parser may not take words from a heading, so a need that is "preferred" only because it sits
under a "Preferred" heading comes out looking required. The heading is known from the sentences file,
so a script can carry it; the parser does not have to.

Reads:  temp/sentence_parser/runs/<posting>_<variant>_<n>.md  (parser output)
        each posting's scratch/jd_sentences.md                (which heading each sentence sits under)
Writes: temp/sentence_parser/with_headings/<posting>_<variant>_<n>.md

Usage:  python attach_headings.py --variant v11g

Output is the run file unchanged except for one added line, `heading: <text>`, directly under each
`## <ID>` line. Where headings are nested, the nearest heading above the sentence is used.
"""

import argparse
import re

from compare import POSTINGS, POSTINGS_ROOT, RUNS, WORK

OUT = WORK / "with_headings"

# ---------------------------------------------------------------- reading


def headings_by_sentence(posting):
    """Sentence id -> the nearest heading above it, for sentences above the appendix."""
    path = POSTINGS_ROOT / POSTINGS[posting] / "scratch" / "jd_sentences.md"
    out, current = {}, ""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## Appendix"):
            break
        if line.startswith("#"):
            current = line.lstrip("#").strip()
            continue
        m = re.match(r"- (S-\d+[a-z]?) \(L\d+\) ", line)
        if m:
            out[m.group(1)] = current
    return out


# ---------------------------------------------------------------- writing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True)
    args = ap.parse_args()

    OUT.mkdir(exist_ok=True)
    for posting in POSTINGS:
        headings = headings_by_sentence(posting)
        for run_file in sorted(RUNS.glob(f"{posting}_{args.variant}_*.md")):
            lines = []
            for line in run_file.read_text(encoding="utf-8").splitlines():
                lines.append(line)
                m = re.match(r"## (S-\d+[a-z]?)", line)
                if m:
                    lines.append(f"heading: {headings.get(m.group(1), '')}")
            (OUT / run_file.name).write_text("\n".join(lines) + "\n", encoding="utf-8")
            print("wrote", run_file.name)


if __name__ == "__main__":
    main()
