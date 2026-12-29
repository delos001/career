# Sentence parser probe

A candidate to replace the splitter (`.claude/agents/sentence-pieces.md`), the label step (`.claude/agents/piece-labels.md`) and the stitch. It breaks each job description sentence into pieces at the level later steps need and labels each piece in the same pass. Started 2026-12-29. Not wired into jd-extract; the splitter and label agent are unchanged.

## Files

| File | What it is |
|---|---|
| `parser_instructions.md` | The parser instruction (version 7): the goal, what a good piece is, the labels, the output format |
| `review_brief.md` | What a reviewer checks: five kinds of error, and what is not an error |
| `fix_brief.md` | The rewrite step: flagged sentences are rewritten from the reviewers' findings, the rest copied |
| `compare.py` | How often two runs give the same pieces; checks that pieces keep to the sentence's words |
| `review_tally.py` | Error rates from the reviewers' findings |
| `vote_test.py` | Whether keeping the split most of three runs agree on makes the result repeatable |
| `sources.md` | Published work behind the instruction, and what it says against the design |

Runs, reviews and results are in `temp/sentence_parser/` (not in git): `runs/`, `review/`, `results_*.md`, `differences_*.md`, `review_results_*.md`. Earlier instruction versions are there too (`instructions.md`, `instructions_v2.md` to `instructions_v6.md`).

## The process measured

1. One agent parses the posting with `parser_instructions.md`.
2. Two agents each review the pieces with `review_brief.md`.
3. One agent rewrites the flagged sentences with `fix_brief.md`.

All agents were Opus, run through a general agent told to read the instruction file. Test set: the seven postings in `temp/label_step_end_to_end/` (247 sentences), two parser runs each.

## The user's decisions (2026-12-29)

- Accuracy is the goal. Precision means two runs both parse a sentence with no error, not that they give identical pieces.
- An error is a piece that says something the sentence does not, loses something the sentence asks for, cannot be understood or matched alone, bundles two things a candidate could meet separately, or has the wrong label.
- Tasks and Work Activities are one label, Tasks. Nothing downstream reads the distinction.
- Knowledge stays inside Skills. Abilities are a capacity of the body or senses only.
- A purpose or result is its own piece, labeled Tasks.
- Context goes on a line beneath the piece.
- The instruction states the goal and what a piece should look like. It is not a list of rules.

## Results

Error rates, two reviewers per run. "Both" counts a piece only when both reviewers flagged it.

| Version | Pieces wrong, both | Pieces wrong, either | Sentences both runs got fully right (both) |
|---|---|---|---|
| Version 4, rules for lists, trailing phrases and purposes | 6.0% | 8.7% | 84% |
| Version 5, short | 3.1% | 4.8% | 91% |
| Version 6, goal-based | 2.5% | 5.5% | 94% |
| Version 7, goal-based, two sentences added | 2.7% | 4.1% | 93% |
| Version 7 after the review and rewrite | 0.7% | 1.2% | 98% |

How often two runs give different pieces for a sentence (not an error measure): version 1 25%, version 2 17%, version 3 15%, version 4 16%, version 5 29%, version 7 48%. The current splitter measured 28%. Versions 1 to 4 were compared on three or six runs, versions 5 and 7 on two.

The reviewers were tested: ten known errors were planted in a copy of one run and both reviewers found all ten.

## What is known and not known

- The rules in versions 2 to 4 made runs more alike and less accurate. Version 4's rule that a purpose is always its own piece produced pieces that cannot be read alone ("ensuring delivery"). The goal-based wording removed those.
- The instruction alone levels off near 2.5 to 3% of pieces wrong. What is left is one judgment: whether two joined things ("AI/ML techniques", "governance and quality rules") are one piece or two. Splitting can say more than the sentence does; not splitting can hide two asks. Reviewers flag both.
- The 0.7% is measured on the same seven postings the instruction was revised against. It is not yet measured on postings it has not seen.
- Eleven of the twelve errors left after the rewrite are a joined pair kept as one piece.
- Four agent runs per posting is more than the user wants for this step. Not tried: one reviewer in place of two; the parser checking its own output; the review and rewrite in one agent.
