# Sentence parser probe

The test harness and record for the sentence parser, which replaced the splitter, the label step and the stitch. It breaks each job description sentence into pieces at the level later steps need and labels each piece in the same pass. Started 2026-12-29 as a probe; built into jd-extract the same day as the `sentence-parser` agent (`design/design_decisions.md` `sentence-parser-2026-12`). The instruction is the agent file, `.claude/agents/sentence-parser.md`; where this file says `parser_instructions.md` it means that file's earlier home here. The old splitter and labeler are in `temp/retired_splitter_labeler/`.

## Files

| File | What it is |
|---|---|
| `show_with_sentences.py` | Writes each run as a reading file: every sentence, then its pieces |
| `attach_headings.py` | Adds each sentence's section heading to a run file |
| `find_repeats.py` | Counts sentences where one piece's words sit inside another piece |
| `.claude/agents/sentence-parser.md` | The parser instruction, now the agent (version 15 plus the agent's operating rules; copies of each version are `temp/sentence_parser/instructions_v*.md`; version 11 is `temp/sentence_parser/instructions_v11.md`): what the pieces are for, what a piece is, context, the labels, the output format |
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

Version 12 (2026-12-29) follows Claude's read of the first run of all seven clean-test postings (the reading files are in `temp/sentence_parser/read/`, built by `show_with_sentences.py`). Three changes to the instruction, one new script:
- Level words ("strong", "proven", "deep") go on the context line. Before, they landed in the piece or on the context line by chance.
- Examples stay context even when the sentence is mostly examples (BI S-005 had become 20 pieces).
- Work named as the way something is done ("through A, B and C") is a piece, and "the means" is no longer listed as context. The user decided this: "performance tracking, governance reviews, proactive issue escalation could be tasks" (Uniquity S-019). `review_brief.md` no longer lists means as acceptable context.
- `attach_headings.py` adds each sentence's heading under its ID, so "Preferred" stated only by a heading is not lost (Summit S-054 to S-058).

Found in the same read and left alone, because no rule fixes them safely: splitting every list can change the meaning (one team "of analytics professionals and business analysts" became two teams, Summit S-043; "Prepare risks", Uniquity S-026); a statement about something else became the candidate's task (WCT S-011); linking words the sentence does not contain ("Include priorities for AI in the roadmap", Summit S-020; BI S-002 borrowed verbs from the sentence before). The word check in `compare.py` flags 30% of pieces because it also counts reordering, so it cannot find the last kind as it stands. Not read: the second runs. Two runs give different pieces for about half of all sentences.

Clean test of version 12 (2026-12-29), one agent, on seven applications nothing had touched (Biogen APP-015, Fortrea APP-005, Jazz APP-028, Novartis APP-017, Takeda APP-006, Vertex APP-021, WCT APP-007; run names `h*_v12h_*`; 189 sentences above the appendix, 1,444 pieces over two runs each; all Opus): 0.4% of pieces wrong where both reviewers agree (6), 0.7% where either flags (10), 98.4% of sentences right in both runs. Against version 11's 0.2% and 1.5% on other postings; 6 against 4 agreed pieces is within noise, and the either-reviewer figure is under 1% for the first time on fresh postings. Jazz APP-028 shares 7 sentences with a posting the instruction was revised against and Novartis APP-017 shares 3 with an unseen-test posting; none of them holds an error.

The six agreed errors sit in three sentences:
- Biogen S-006, run 1: "analytics" belongs to "governance" only and was repeated on "standards" and "innovation" (the shared-word kind; one reviewer flagged the same in run 2).
- Novartis S-006, both runs: "Bring this vision to life" never says what the vision is. The pronoun rule covers "it" and "they", not "this <noun>".
- Takeda S-009, run 2: "for technologies and development programs" kept joined in two pieces (the two-list kind version 11 was written for).

The three changes took effect, counted over all runs: pieces that start with a level word, 103 of 2,101 in version 11 and 2 of 1,444 in version 12 (both "Advanced degree", which is right); context lines that start "through", "by" or "via", 115 and 9. `attach_headings.py` was run on the 14 runs (`temp/sentence_parser/with_headings/`): every sentence got its heading, including Novartis "Desirable Requirements"; sentences above the first heading get "(no heading)".

Claude's read of run 1 of all seven version 12 postings against the sentences (2026-12-29; reading files `temp/sentence_parser/read/h*_v12h_1.md`; run 2 not read). Not caught by the reviewers, because the brief allows each:
- Splitting every list multiplies: 12 of 189 sentences give 8 or more pieces and hold 150 of the 741 pieces. Biogen S-004 (three actions, three things, four areas) is 36 pieces; Vertex S-009 is 18.
- The same need written twice: once whole and again split (Vertex S-004 pieces 1 to 3), or a purpose inside a piece and again alone (Novartis S-015 pieces 1 to 3 against 4 and 5; Novartis S-021).
- A sentence about a combination split into its parts loses the point: "operate at the intersection of clinical operations, process transformation, analytics, and emerging technologies" became "Operate in analytics" and three more (Vertex S-003).
- The number of years is in the piece in some sentences and on the context line in others (Jazz S-033 against Takeda S-027 and S-028).
- Seen before and seen again: one team "of analytics and visualization professionals" became two teams (Jazz S-012, S-014); what a tool does became the person's task (Jazz S-011 pieces 3 to 7); small words not in the sentence ("Partner with IT on data collection and storage", WCT S-018; "alignment with ... strategies", Novartis S-008).
Labels read as sensible throughout; nothing the sentence asks for was found missing.

Version 13 (2026-12-29) answers two points of that read, both approved by the user. In the purpose paragraph: "Once a purpose has its own piece, it is not said again inside the piece it came from; if that piece cannot be understood without it, put it on that piece's context line." In the context list: "how much of it is asked (a number of years)". Rerun on the same seven postings (run names `h*_v13h_*`, one agent, all Opus, 1,538 pieces), so these postings are no longer unseen for these two points:

| Same seven postings | Both | Either | Sentences right in both runs | Sentences holding a repeat (`find_repeats.py`) | Years in the piece / on the context line |
|---|---|---|---|---|---|
| Version 12 | 0.4% (6) | 0.7% (10) | 98.4% | 8 of 378 | 23 / 9 |
| Version 13 | 0.1% (1) | 0.6% (9) | 99.5% | 3 of 378 | 0 / 30 |

The one agreed error is "coaching/performance management" kept as one piece (WCT S-022). The three repeats left are the kind the change does not cover: a purpose or second piece that repeats the action so it can be read alone (Novartis S-021, WCT S-027). Vertex S-004 and Novartis S-015 are fixed in both runs. Pieces per posting moved both ways between the versions (Biogen 178 to 221, Vertex 238 to 228); two runs of one version differ as much, so it is not laid to the change. Not added: a rule for "this vision" (Novartis S-006), because the sentence naming the vision was removed from the posting in cleaning and no parser wording can recover it. One reviewer flagged Novartis S-007, "brings together work across five areas" split into five pieces: the combination kind above, still open.

Version 14 (2026-12-29) answers the combination kind; the user chose to fix it. Added beside the choice exception: 'Things the sentence joins to each other ("bring together A, B and C", "the intersection of A and B") are one piece, because no one of them meets it. Every other list is split.' `review_brief.md` gained the matching line under `bundled`. The user suggested keying on "across" and excluding "and"/"or" lists; not used, because "across" in these postings nearly always names where work happens (Biogen S-001 must stay split) and the Novartis list is itself an "and" list. Same seven postings (run names `h*_v14h_*`, one agent, all Opus, 1,458 pieces): 0.1% agreed (1), 0.7% either (10), 99.5% of sentences right in both runs; repeats 4 of 378; years in a piece 0. Novartis S-007 and S-011 and Vertex S-003 are one piece in both runs. Every piece newly holding a comma list was read: no ordinary list was joined; "connect data, insight, and action" (Novartis S-025) and "data structures between ... systems, vendor devices, and CDR" (Takeda S-032) were joined, which the rule intends. The one agreed error is "this vision" (Novartis S-006), which no parser wording can fix.

Still unsteady, seen in every version: a sentence with three lists is parsed differently from run to run. Biogen S-004 gave 36 pieces (version 12 run 1), 9 pieces with the four areas on the context line (version 14 run 1) and 18 pieces with the areas given only to the last thing (version 14 run 2; one reviewer flagged the six pieces left without an area).

Trial for the three-list sentences (2026-12-29, since adopted as version 15): `temp/sentence_parser/instructions_v15b.md` is version 14 plus two changes in the context paragraph: "where it is done (the areas, functions or programs it covers)" added to what context is, and "Context is never split into pieces, even when it holds a list." Three parser runs each on Biogen, Jazz, Vertex and WCT (run names `h*_v15b_*`), no reviewers. Pieces per sentence over the three runs: Biogen S-001 3, 3, 3 (version 13 and 14 runs: 12, 12, 3, 12); S-004 9, 9, 9 (36, 36, 9, 18); S-010 5, 5, 5 (9, 9, 5, 5), each piece carrying the areas on its context line. Lists that are not areas still split in all three runs (Vertex S-009 18 pieces, Biogen S-008 12). Not checked by reviewers; WCT runs 2 and 3 kept more pairs joined ("caveats and uncertainties", S-026) than earlier runs, cause unknown. It narrows the user's version 11 decision (every combination its own piece): a trailing list of areas is no longer multiplied, so a gap in one area is not judged alone.

Version 15 (2026-12-29): the user adopted the trial wording; `parser_instructions.md` now carries it. Same seven postings (run names `h*_v15h_*`, one agent, all Opus, 1,349 pieces): 0.1% agreed (2), 0.3% either (4), 98.9% of sentences right in both runs; repeats 1 of 378; years in a piece 0. One sentence of 189 differs by four or more pieces between the two runs (WCT S-027); under versions 13 and 14 six did. The two agreed errors: "this vision" (Novartis S-006) and "understanding of enabling technologies" without what they enable (Vertex S-021, one run). Wider effect than areas, found by comparing piece counts with version 14: lists of who the work is done with also stay whole on the context line now ("ensuring collaboration" with four functions is one piece, Jazz S-012; feedback loops "with therapeutic areas, brands, and field stakeholders", Novartis S-014; "in support of global development programs as well as ... studies", Takeda S-008). Reviewers accept this by their brief (a list of people or scope on a context line is not bundled). Pieces fell from 1,458 to 1,349.

The user accepted collaborator and area lists staying whole on the context line (2026-12-29): what matters is where their experience matches or transfers; collaboration with another team still counts, so who and where need not be matched exactly or listed separately. Claude's caveat, for the gap step and not the parser: a named party or area that is itself the hard part (regulators, a senior leadership team, a regulated area) is then only context, so the gap step must be able to treat a context item as a gap when it does not transfer.

The user's decisions on Claude's read (2026-12-29): many pieces from one sentence is fine, to be handled later by a grouping script; one team written as two teams is not an issue, leave it.

Unused applications with a sentences file after this test: five (BeOne APP-009, APP-019, APP-027 and Thermo Fisher APP-013, APP-014), and each shares 7 to 15 sentences with a posting the instruction was revised against.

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
