"""
show_with_sentences.py - parser output laid out for a person to read: each sentence, then its pieces.

Test script for the sentence parser probe, not part of the pipeline.

Reads:  temp/sentence_parser/runs/<posting>_<variant>_<n>.md  (parser output)
        each posting's scratch/jd_sentences.md                (the sentences and their section headings)
Writes: temp/sentence_parser/read/<posting>_<variant>_<n>.md  (one file per run)

Usage:  python show_with_sentences.py --variant v11g

Each output file keeps the posting's section headings, and under each sentence ID shows the
original sentence as a quoted line followed by the pieces exactly as the parser labeled them.
A sentence the parser skipped is shown with "(no pieces)" so the gap is visible.
"""

import argparse
import re

from compare import POSTINGS, POSTINGS_ROOT, RUNS, WORK, read_run

OUT = WORK / "read"

# ---------------------------------------------------------------- reading


def read_layout(posting):
    """The posting's headings and sentences in order, above the appendix: ('heading', text) or ('sentence', id, text)."""
    path = POSTINGS_ROOT / POSTINGS[posting] / "scratch" / "jd_sentences.md"
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## Appendix"):
            break
        if line.startswith("#"):
            out.append(("heading", line.lstrip("#").strip()))
            continue
        m = re.match(r"- (S-\d+[a-z]?) \(L\d+\) (.*)", line)
        if m:
            out.append(("sentence", m.group(1), m.group(2)))
    return out


# ---------------------------------------------------------------- writing


def render(posting, run_file):
    """The readable text for one run."""
    run = read_run(run_file)
    lines = [f"# {POSTINGS[posting].split('/')[-1]}, {run_file.stem}", ""]
    for item in read_layout(posting):
        if item[0] == "heading":
            lines += [f"## {item[1]}", ""]
            continue
        _, sid, text = item
        lines += [f"**{sid}**", f"> {text}", ""]
        pieces = run.get(sid, [])
        if not pieces:
            lines.append("(no pieces)")
        for n, (label, piece, context) in enumerate(pieces, 1):
            lines.append(f"{n}. [{label}] {piece}")
            if context:
                lines.append(f"   - context: {context}")
        lines.append("")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True)
    args = ap.parse_args()

    OUT.mkdir(exist_ok=True)
    written = []
    for posting in POSTINGS:
        for run_file in sorted(RUNS.glob(f"{posting}_{args.variant}_*.md")):
            target = OUT / run_file.name
            target.write_text(render(posting, run_file), encoding="utf-8")
            written.append(target.name)
    print(f"wrote {len(written)} files to {OUT}")
    for name in written:
        print(" ", name)


if __name__ == "__main__":
    main()
