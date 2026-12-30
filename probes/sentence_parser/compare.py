"""
compare.py - how much repeated sentence parser runs agree, and whether pieces keep to the sentence's words.

Test script for the sentence parser probe, not part of the pipeline.

Reads:  temp/sentence_parser/runs/<posting>_<variant>_<n>.md  (parser output, one file per run)
        the seven test postings' jd_sentences.md under temp/label_step_end_to_end/ (for the sentence text)
Writes: temp/sentence_parser/results_<variant>.md  (the figures)
        temp/sentence_parser/differences_<variant>.md  (every sentence the runs split differently, each version with its run count)

Usage:  python compare.py --variant ex [--max-runs 3]

What it measures, per variant:
  1. Pairwise disagreement: of all (sentence, pair of runs), the share where the two runs differ.
     Reported at three depths: pieces only; pieces and labels; pieces, labels and context.
  2. Unanimous sentences: the share of sentences where every run gives the same pieces.
  3. Majority: the share of sentences where more than half the runs give the same pieces.
  4. Word check: pieces whose words are not, in order, words of the sentence.
  5. Missing sentences: sentences above the appendix that a run did not parse.
"""

import argparse
import itertools
import re
from collections import Counter
from pathlib import Path

# The scripts are kept in probes/; the runs, reviews and results they read and write stay in temp/.
REPO = Path(__file__).resolve().parents[2]
WORK = REPO / "temp" / "sentence_parser"
RUNS = WORK / "runs"
POSTINGS_ROOT = REPO / "temp"

# Short name used in run file names -> posting folder under temp/.
# A posting with no run files for the variant asked for adds nothing to that variant's figures.
POSTINGS = {
    # The seven postings the instruction was revised against.
    "az906": "label_step_end_to_end/astrazeneca_APP-906_2026-12",
    "beone901": "label_step_end_to_end/beone_APP-901_2026-12",
    "fourdt907": "label_step_end_to_end/fourdt_APP-907_2026-12",
    "jazz902": "label_step_end_to_end/jazz_APP-902_2026-12",
    "jazz903": "label_step_end_to_end/jazz_APP-903_2026-12",
    "thermo904": "label_step_end_to_end/thermofisher_APP-904_2026-12",
    "vertex905": "label_step_end_to_end/vertex_APP-905_2026-12",
    # Seven postings the instruction was never revised against (run under variant names ending in "u").
    "uaz": "label_tree_unseen_test/postings/astrazeneca_process_management",
    "ubeone": "label_tree_unseen_test/postings/beone_statistical_monitoring",
    "uglobus": "label_tree_unseen_test/postings/globus_platform_engineering",
    "ugsk": "label_tree_unseen_test/postings/gsk_digital_analytics_capability",
    "uiqvia": "label_tree_unseen_test/postings/iqvia_innovation_strategic_solutions",
    "unovartis": "label_tree_unseen_test/postings/novartis_data_partnerships",
    "uut": "label_tree_unseen_test/postings/unitedtherapeutics_medical_affairs_analytics",
    # Seven real applications, read in place and never written to, first used for version 10 (variant "v10f").
    "facadia": "../personal/applications/acadia_APP-025_2026-10",
    "ffaro": "../personal/applications/faro_APP-020_2026-07",
    "fgenmab": "../personal/applications/genmab_APP-018_2026-07",
    "fgilead": "../personal/applications/gilead_APP-011_2026-06",
    "flexis": "../personal/applications/lexisnexis_APP-004_2026-05",
    "fmedtronic": "../personal/applications/medtronic_APP-024_2026-10",
    "fotsuka": "../personal/applications/otsuka_APP-026_2026-10",
    # Seven more real applications, read in place, first used for version 11 (variant "v11g").
    "gbi": "../personal/applications/bi_APP-029_2026-11",
    "gformation": "../personal/applications/formationbio_APP-010_2026-06",
    "gmedable": "../personal/applications/medable_APP-008_2026-06",
    "gsummit": "../personal/applications/summit_APP-023_2026-10",
    "gtakeda": "../personal/applications/takeda_APP-016_2026-07",
    "guniquity": "../personal/applications/uniquity_APP-012_2026-06",
    "gwct": "../personal/applications/wct_APP-022_2026-09",
    # Seven more real applications, read in place, first used for version 12 (variant "v12h").
    "hbiogen": "../personal/applications/biogen_APP-015_2026-07",
    "hfortrea": "../personal/applications/fortrea_APP-005_2026-05",
    "hjazz": "../personal/applications/jazz_APP-028_2026-11",
    "hnovartis": "../personal/applications/novartis_APP-017_2026-07",
    "htakeda": "../personal/applications/takeda_APP-006_2026-06",
    "hvertex": "../personal/applications/vertex_APP-021_2026-08",
    "hwct": "../personal/applications/wct_APP-007_2026-06",
}

# ---------------------------------------------------------------- reading


def read_sentences(posting):
    """Sentence id -> text, for sentences above the appendix."""
    path = POSTINGS_ROOT / POSTINGS[posting] / "scratch" / "jd_sentences.md"
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## Appendix"):
            break
        m = re.match(r"- (S-\d+[a-z]?) \(L\d+\) (.*)", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def read_run(path):
    """Sentence id -> list of (label, piece, context)."""
    out, sid = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"## (S-\d+[a-z]?)", line)
        if m:
            sid = m.group(1)
            out[sid] = []
            continue
        m = re.match(r"\s*\d+\. \[([^\]]+)\] (.*)", line)
        if m and sid:
            out[sid].append([m.group(1).strip(), m.group(2).strip(), ""])
            continue
        m = re.match(r"\s+context: (.*)", line)
        if m and sid and out[sid]:
            out[sid][-1][2] = m.group(1).strip()
    return out


# ---------------------------------------------------------------- normalising


def norm(text):
    """Lower case, punctuation at the edges of words dropped, single spaces."""
    words = [w.strip(".,;:()\"'") for w in text.lower().split()]
    return " ".join(w for w in words if w)


def key(pieces, depth):
    """A sentence's parse as a comparable value. depth: 1 pieces, 2 + labels, 3 + context."""
    if depth == 1:
        return tuple(sorted(norm(p) for _, p, _ in pieces))
    if depth == 4:  # piece and its context taken together, so where a phrase sits does not count
        return tuple(sorted(" ".join(sorted(norm(p + " " + c).split())) for _, p, c in pieces))
    if depth == 2:
        return tuple(sorted((norm(p), l) for l, p, _ in pieces))
    return tuple(sorted((norm(p), l, norm(c)) for l, p, c in pieces))


def is_subsequence(piece, sentence):
    """True when the piece's words appear in the sentence in the same order."""
    it = iter(norm(sentence).split())
    return all(w in it for w in norm(piece).split())


def loose_equal(a, b):
    """True when the two parses have the same pieces apart from describing words kept or dropped.

    Same number of pieces, and each piece of one pairs with a piece of the other whose words
    contain it in order (or the reverse). Pairing is greedy, longest pieces first.
    """
    if len(a) != len(b):
        return False
    left = sorted((norm(p) for _, p, _ in a), key=len, reverse=True)
    right = sorted((norm(p) for _, p, _ in b), key=len, reverse=True)
    for p in left:
        hit = next((q for q in right if is_subsequence(p, q) or is_subsequence(q, p)), None)
        if hit is None:
            return False
        right.remove(hit)
    return True


# ---------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True)
    ap.add_argument("--max-runs", type=int, default=99)
    args = ap.parse_args()

    pair_total = 0
    pair_diff = {1: 0, 2: 0, 3: 0, 4: 0}
    count_diff = loose_diff = 0  # pairs with a different number of pieces; pairs that differ beyond describing words
    n_sent = unanimous = majority = 0
    n_pieces = bad_words = missing = 0
    bad_examples, diff_lines, per_posting = [], [], []

    for posting in POSTINGS:
        sentences = read_sentences(posting)
        files = sorted(RUNS.glob(f"{posting}_{args.variant}_[0-9]*.md"))[: args.max_runs]
        runs = [read_run(f) for f in files]
        if len(runs) < 2:
            continue
        p_total = p_diff = 0
        for sid, text in sentences.items():
            parses = [r.get(sid) for r in runs]
            missing += sum(1 for p in parses if p is None)
            parses = [p for p in parses if p is not None]
            if len(parses) < 2:
                continue
            n_sent += 1

            # 4. word check
            for pieces in parses:
                for label, piece, _ in pieces:
                    n_pieces += 1
                    if label != "None" and not is_subsequence(piece, text):
                        bad_words += 1
                        if len(bad_examples) < 40:
                            bad_examples.append(f"{posting} {sid}: {piece}")

            # 1. pairwise
            for a, b in itertools.combinations(parses, 2):
                pair_total += 1
                p_total += 1
                count_diff += len(a) != len(b)
                loose_diff += not loose_equal(a, b)
                for d in (1, 2, 3, 4):
                    if key(a, d) != key(b, d):
                        pair_diff[d] += 1
                        if d == 1:
                            p_diff += 1

            # 2 and 3. unanimous and majority, on pieces only
            counts = Counter(key(p, 1) for p in parses)
            top = counts.most_common(1)[0][1]
            if top == len(parses):
                unanimous += 1
            if top > len(parses) / 2:
                majority += 1
            if len(counts) > 1:
                diff_lines.append(f"## {posting} {sid}\n> {text}\n")
                for k, c in counts.most_common():
                    diff_lines.append(f"{c} of {len(parses)} runs:")
                    diff_lines.extend(f"  - {p}" for p in k)
                diff_lines.append("")
        per_posting.append(f"| {posting} | {len(runs)} | {len(sentences)} | {100 * p_diff / p_total:.1f}% |")

    pct = lambda n, d: f"{100 * n / d:.1f}%" if d else "n/a"
    out = [
        f"# Sentence parser agreement: variant `{args.variant}`",
        "",
        f"Sentences: {n_sent}. Sentence-pairs of runs compared: {pair_total}. Pieces written: {n_pieces}.",
        "",
        "| Measure | Figure |",
        "|---|---|",
        f"| Two runs differ, pieces only | {pct(pair_diff[1], pair_total)} |",
        f"| Two runs give a different number of pieces | {pct(count_diff, pair_total)} |",
        f"| Two runs differ by more than describing words kept or dropped | {pct(loose_diff, pair_total)} |",
        f"| Two runs differ, pieces and labels | {pct(pair_diff[2], pair_total)} |",
        f"| Two runs differ, pieces, labels and context | {pct(pair_diff[3], pair_total)} |",
        f"| Two runs differ, each piece taken together with its context | {pct(pair_diff[4], pair_total)} |",
        f"| Sentences where every run gives the same pieces | {pct(unanimous, n_sent)} |",
        f"| Sentences where more than half the runs give the same pieces | {pct(majority, n_sent)} |",
        f"| Pieces with a word not in the sentence, or out of order | {pct(bad_words, n_pieces)} ({bad_words}) |",
        f"| Sentences a run skipped | {missing} |",
        "",
        "| Posting | Runs | Sentences | Two runs differ, pieces only |",
        "|---|---|---|---|",
        *per_posting,
        "",
        "## Pieces that fail the word check (first 40)",
        "",
        *[f"- {b}" for b in bad_examples],
    ]
    (WORK / f"results_{args.variant}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    (WORK / f"differences_{args.variant}.md").write_text("\n".join(diff_lines) + "\n", encoding="utf-8")
    print("\n".join(out[:25]))


if __name__ == "__main__":
    main()
