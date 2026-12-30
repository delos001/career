# Sentence parser probe

A candidate to replace the splitter (`.claude/agents/sentence-pieces.md`), the label step (`.claude/agents/piece-labels.md`) and the stitch. It breaks each job description sentence into pieces at the level later steps need and labels each piece in the same pass. Started 2026-12-29. Not wired into jd-extract; the splitter and label agent are unchanged.

## Files

| File | What it is |
|---|---|
| `show_with_sentences.py` | Writes each run as a reading file: every sentence, then its pieces |
| `attach_headings.py` | Adds each sentence's section heading to a run file (not yet run) |
| `parser_instructions.md` | The parser instruction (version 12, untested; version 11 is `temp/sentence_parser/instructions_v11.md`): what the pieces are for, what a piece is, context, the labels, the output format |
| `review_brief.md` | What a reviewer checks: five kinds of error, and what is not an error |
| `fix_brief.md` | The rewrite step: flagged sentences are rewritten from the reviewers' findings, the rest copied |
| `review_fix_brief.md` | Review and rewrite by one agent in one pass (the two-agent version) |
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
- The instruction must not be bloated: "you don't need to bloat it with tons of rules and long ass sentences. tell it my goals and objectives on what the parts should look like."

Writing the instruction as prose was Claude's choice, not the user's direction. The user did not ask for prose, and the project rule that a splitting agent follows a decision tree was not set aside by the user. A decision-tree form of the same goals has not been tried.

## Results

Error rates, two reviewers per run. "Both" counts a piece only when both reviewers flagged it.

| Version | Pieces wrong, both | Pieces wrong, either | Sentences both runs got fully right (both) |
|---|---|---|---|
| Version 4, rules for lists, trailing phrases and purposes | 6.0% | 8.7% | 84% |
| Version 5, short | 3.1% | 4.8% | 91% |
| Version 6, goal-based | 2.5% | 5.5% | 94% |
| Version 7, goal-based, two sentences added | 2.7% | 4.1% | 93% |
| Version 7 after the review and rewrite | 0.7% | 1.2% | 98% |
| Version 8, goal restated as the three later steps, context defined, labels in plain words, no posting examples | 1.2% | 2.1% | 97% |
| Version 8 after the review and rewrite | 0.1% | 0.5% | 99.6% |
| Version 9, one agent: version 8 plus a self-check before writing and three general statements (see below) | 0.2% | 1.3% | 99.2% |
| Version 9 then one agent that reviews and rewrites (`review_fix_brief.md`), two agents in all | 0.2% | 0.4% | 99.2% |

| Version 9, one agent, on seven postings it was never revised against (run names `u*_v9u_*`, 261 sentences, 1,487 pieces) | 0.3% | 0.7% | 99.2% |

| Version 10, one agent, on seven real applications never used before (run names `f*_v10f_*`, 256 sentences, 1,883 pieces) | 1.4% | 1.5% | 95.7% |

Version 10 (2026-12-29) changed one line of the context section: context goes only under the piece the sentence attaches it to, and a phrase at the end of a list belongs to the last item unless the sentence plainly applies it to all. On a rerun of BeOne S-028 the phrase moved to the last item in one run of two. On the fresh applications (Acadia, Faro, Genmab, Gilead, LexisNexis, Medtronic, Otsuka under `personal/applications/`, read only) the target was missed. Version 9 was not run on them, so the rise cannot be split between the change and harder postings. 20 of the 26 agreed errors are `bundled`, and 17 of those 20 are one structure: a sentence with lists on two or more axes (two actions and six kinds of data, Acadia S-038), where the parser split one axis and left the other joined. Acadia and Otsuka hold 23 of the 26; Genmab, LexisNexis and Medtronic have none.

Version 11 (2026-12-29) adds one sentence to "Is one thing": split every list in the sentence, not only one ("A and B of C and D" is four pieces). The user chose this: every combination is its own piece. Checked on Acadia and Otsuka only, two runs each, pieces wrong where both reviewers agree and where either flags:

| On Acadia and Otsuka | Both | Either | Pieces |
|---|---|---|---|
| Version 9 (before the context line changed) | 2.7% (27) | 6.8% (68) | 1,005 |
| Version 10 (context line changed) | 2.4% (24) | 2.6% (26) | 996 |
| Version 11 (plus split every list) | 1.2% (14) | 1.9% (22) | 1,133 |

So the version 10 change did not cause the miss; these two postings are harder, and the change cut the flags only one reviewer raised by more than half. Version 11 left no agreed error on Acadia; all 14 are Otsuka: a list of five still kept whole in both runs (S-028), and a describing phrase spread across a list (S-055).

Clean test of version 11, one agent, on seven applications nothing had touched (BI, Formation Bio, Medable, Summit, Takeda APP-016, Uniquity, WCT APP-022; run names `g*_v11g_*`; 282 sentences, 2,101 pieces): 0.2% of pieces wrong where both reviewers agree (4), 1.5% where either flags (31), 98.9% of sentences right in both runs. The four agreed errors are four different things, none a repeat of an earlier pattern. The either-reviewer figure is above 1%: 14 of its 31 are a pair or list one reviewer wanted split and the other did not.

Version 12 (2026-12-29) is written and NOT yet run or measured. It follows Claude's read of the first run of all seven clean-test postings (the reading files are in `temp/sentence_parser/read/`, built by `show_with_sentences.py`). Three changes to the instruction, one new script:
- Level words ("strong", "proven", "deep") go on the context line. Before, they landed in the piece or on the context line by chance.
- Examples stay context even when the sentence is mostly examples (BI S-005 had become 20 pieces).
- Work named as the way something is done ("through A, B and C") is a piece, and "the means" is no longer listed as context. The user decided this: "performance tracking, governance reviews, proactive issue escalation could be tasks" (Uniquity S-019). `review_brief.md` no longer lists means as acceptable context.
- `attach_headings.py` adds each sentence's heading under its ID, so "Preferred" stated only by a heading is not lost (Summit S-054 to S-058). Not run.

Found in the same read and left alone, because no rule fixes them safely: splitting every list can change the meaning (one team "of analytics professionals and business analysts" became two teams, Summit S-043; "Prepare risks", Uniquity S-026); a statement about something else became the candidate's task (WCT S-011); linking words the sentence does not contain ("Include priorities for AI in the roadmap", Summit S-020; BI S-002 borrowed verbs from the sentence before). The word check in `compare.py` flags 30% of pieces because it also counts reordering, so it cannot find the last kind as it stands. Not read: the second runs. Two runs give different pieces for about half of all sentences.

To test version 12: seven unused applications (not the 14 named in `compare.py`), two runs each, two reviewers per run, all Opus by the user's standing answer for this series; compare against the version 11 clean test (0.2% agreed, 1.5% either).

The unseen postings are the seven under `temp/label_tree_unseen_test/postings/`. All five agreed errors there are one kind: a shared word or a context phrase given to an item the sentence does not apply it to (BeOne S-028, "for audits/inspections" put under all three items when it belongs to the last). No joined-pair error and no wrong label was agreed on. These postings are now used: an instruction change made from their errors would need fresh postings to test it.

Version 9 (2026-12-29) was written against the 19 errors both reviewers marked in version 8, which came from seven sentences. Changes: a shared word is repeated only in the pieces the sentence applies it to; a purpose piece still names what it is about; a piece may take the words a pronoun stands for from the sentence before; a "Check before writing" section. `review_brief.md` gained one line so the borrowed pronoun words are not scored as an error. Because the changes were aimed at errors found in these seven postings, the version 9 figures are the most likely of all to fall on postings it has not seen.

Version 8 (2026-12-29) answers the user's review of version 7: an invented recruiter as the goal, context never defined, examples taken from the test postings, labels copied from O*NET. In version 8 a certification is Education only and Licensing is a license or registration an authority requires; that line is Claude's, not O*NET's.

How often two runs give different pieces for a sentence (not an error measure): version 1 25%, version 2 17%, version 3 15%, version 4 16%, version 5 29%, version 7 48%. The current splitter measured 28%. Versions 1 to 4 were compared on three or six runs, versions 5 and 7 on two.

The reviewers were tested: ten known errors were planted in a copy of one run and both reviewers found all ten.

## What is known and not known

- The rules in versions 2 to 4 made runs more alike and less accurate. Version 4's rule that a purpose is always its own piece produced pieces that cannot be read alone ("ensuring delivery"). The goal-based wording removed those.
- The instruction alone levels off near 2.5 to 3% of pieces wrong. What is left is one judgment: whether two joined things ("AI/ML techniques", "governance and quality rules") are one piece or two. Splitting can say more than the sentence does; not splitting can hide two asks. Reviewers flag both.
- Every figure but the unseen-postings row is measured on the same seven postings the instruction was revised against.
- Version 7: eleven of the twelve errors left after the rewrite are a joined pair kept as one piece. Version 8: one error left after the rewrite where both reviewers agree, eight where either flags it.
- Version 8 reviewers reported no wrong label in any run. They judge labels by the same label section the parser read, so this shows the parser follows the definitions, not that the definitions are the ones the user wants.
- Version 8 could not parse a sentence whose subject is "they" or "it" from the sentence before (AstraZeneca S-003); version 9 allows the pronoun's words to be taken from that sentence.
- Version 9: the second agent does not lower the agreed error rate (3 pieces with it, 3 without); it lowers the either-reviewer figure from 22 pieces to 6. What both versions still get wrong is a joined pair or list kept as one piece (Thermo Fisher S-042, S-043).
- Four agent runs per posting is more than the user wants for this step. Not tried: one reviewer in place of two; the parser checking its own output; the review and rewrite in one agent.
