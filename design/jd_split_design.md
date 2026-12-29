# Job description split: design and reasoning

Written 2026-12-16 so a new session can continue without the user explaining it again. Methods and tests: `design/linguistic_methods.md`. Where an item is not marked as the user's decision, it is a proposal and can change.

## Goal

Write a persuasive CV that gets the candidate an interview. The split serves that goal by giving every later step the same accurate, linked pieces of the job description.

If agents parse the job description differently each time, or miss a key piece, the CV suffers. That is why the split must be accurate, consistent and cheap.

## Words used here

- **Sentence:** one unit of `scratch/jd_sentences.md`.
- **Piece:** a word or phrase from the sentence that a later step can use by itself.
- **Link:** which other piece a piece belongs to, named by the question it answers.
- **Rough cut:** splitting a sentence into its separate main actions, before finding pieces.
- **Node:** one question with a fixed set of answers. **Terminal node:** an end point that gives a result instead of a question.
- **Branch:** what follows from one answer, through every node below it. A question with two answers has two branches.
- **Add a branch:** give an existing question another answer, so the tree gets wider. **Add a level:** put a new question under an existing answer, so that branch gets deeper. These are different fixes; say which one is meant.
- **Raw or original job description:** when the user says this, they mean the original text before any cleaning or splitting. They do not mean the file `jd_raw.txt`.

## What the user has decided

- **Linguistic methods drive the split, not prose.** Weeks of prose rules for scenarios never reached the needed accuracy, and token use grew with every patch. Do not go back to it. More than one method may be combined.
- **The agent must be able to reason through any sentence, including ones never tested.** Do not fit the tree to the 26 saved job descriptions.
- **A failed case is fixed by weighing the options in "When the split gets something wrong" below,** never by automatically rewording a question, and never by a rule, word list or example written for that one sentence. Examples normally live in test sets, not in the instructions.
- **Questions from the linguistic methods keep their own form.** Never turn them into yes/no, or replace them, for the sake of simpler answers.
- **When adding a level to a branch, consider a yes/no or two-answer question first, if it suits that step.** This is a suggestion, not a requirement: the best question for the decision wins, whatever its form. The user's reason: an LLM answers a simple yes/no more consistently than a question asking it to interpret or categorize. In any form, answers must not overlap; keep to fewer than 6 or 7.
  - Evidence is mixed. In version 1 nearly all differences between runs came from the questions with several answers (Q4, Q5, Q6, Q8), though those are also the harder decisions. Against it: one paper found trees with several specific answers generally beat yes/no trees (`design/linguistic_methods.md`, section 6, low confidence for this task).
  - Consistent is not the same as right: the yes/no list question (Q7) gave nearly the same answer in every run and caused the largest error.
- **The split is done once, here, and later steps use it.** Gap analysis's own split is removed once this works (GitHub issue named under Status).
- **Existing downstream steps are adjustable.** Never reject a split design because today's gap analysis, retrieval or cv-targeted handles it badly.
- **Meaning must survive the split.** Pieces stay linked, and examples such as tools are kept.
- **Pass line:** 1% wrong (`jd-split-meaning-rules-2026-12` in `design/design_decisions.md`).
- **Test agents run on Opus,** the model real runs use. Set it explicitly; agents otherwise inherit the session's model.

## Ideas the user raised, still open

- **Different trees for different sentence types.** In a random 130 of the 891 kept sentences: 56 start with the work, 48 are candidate phrases ("Experience with..."), 19 have the role as subject, 7 are other (one reader, not checked). Proposal: sort by grammatical form, since headings vary.
- **A rough cut first.** Only 9 of 102 sentences in the split depth test needed one.
- **Some sentences may not need splitting** if the split adds nothing later.
- **Pull out key duties, skills and impact, and tag them on the sentence.** Concern: repeating the sentence's words bloats what every later step reads.
- **Can the split's question column replace the old categories** (function, means, working style, qualification; `requirement-kinds-2026-11`)? Only partly (Claude, 2026-12-16, from version 8 output): a main verb is usually a duty, but "Bachelor's degree", "Deep proficiency" and "Strong communication skills" all come out as `main`, so telling them apart still needs a judgment.
- **Total cost of jd-extract (user's concern, 2026-12-16).** Median tokens per run from past transcripts: marking 53,000, split 82,000, gap-detector 639,000. The split does not make gap analysis cheaper, since most of what the detector holds is the files it reads. Proposals, not decided: one agent for both categories and ranking, not two; give the detector less of the profile to read.

## Target shape (proposal, user called the approach reasonable)

Sentence: "Oversee the technical strategy, design standards, and lifecycle management for enterprise visual analytics environments (e.g., Spotfire, R/Shiny, Tableau, Power BI)."

| # | Piece | Belongs to | Question it answers |
|---|---|---|---|
| 1 | Oversee | (main action) | |
| 2 | the technical strategy | 1 | oversee what? |
| 3 | design standards | 1 | oversee what? |
| 4 | lifecycle management | 1 | oversee what? |
| 5 | enterprise visual analytics environments | 2, 3, 4 | for what? |
| 6 | Spotfire, R/Shiny, Tableau, Power BI | 5 | such as? |

- **How it works:** ask a short question of a piece already found; the words that answer it are the next piece, already linked. Repeat until no question has an answer left in the sentence. This is the part the user agreed could make it consistent.
- **A phrase that could belong to several pieces:** try it with each one ("strategy for these environments", "standards for these environments"). Link it to every piece where it makes sense. This is one question for any sentence, not a scenario rule. Not yet agreed or tested.
- **Other readings can be valid.** The user read the same sentence with "oversee enterprise visual analytics environments" as the main piece and the rest as its parts. What matters is that every run picks the same reading and no meaning is lost.
- **Exact words:** start with the sentence's own words, because a script can check them. The user left this to be worked out in testing.

## How the later steps use it

| Step | Reads today | What it needs from the split |
|---|---|---|
| **Retrieval** (`retrieval-scorer`) | Requirement rows from `jd_needs.md`, plus the full `jd.md` for context. Scores every profile entry 0 to 1 against the rows. | Pieces that name the work, setting and tools, so it finds experience that matches or is equivalent under another name. |
| **Gap analysis** (`gap-detector`) | Requirement rows from `jd_needs.md`. Splits each into parts with a paragraph of prose, then proves each part from the profile. | The pieces themselves, so it stops splitting and only judges. |
| **CV writing** (`cv-targeted`, `cv-architect`) | `jd_needs.md`, `retrieval.md`, `gap_analysis.md`, profile, level and tier. It does not read `jd.md`; its hiring-manager reviewer does. | The job's own phrases to ground a bullet in, and pieces at different levels to choose from. |

- **Choosing by level (user):** for a senior director the bullet can use "oversee", "technical strategy", "enterprise environments". For an individual contributor it can use "design standards", "lifecycle management" and the tools, backed by work creating them. The job's level comes from role-classify. cv-targeted will need an instruction to choose this way.
- **Equivalents (user):** retrieval should find equivalent experience, not only the same words, so cv-targeted has it when drafting.
- **History:** every real application started from the original job description. In role-intake an agent pulled a requirement list from it, and gap analysis judged that list. No real run has used a job description split into sentences. Nothing writes `jd_needs.md` since 2026-12-01.

## Evidence so far

Split depth test, 3 applications, 14 gap-detector runs, 3 reviewers, Opus (`temp/jd_split_review/split_depth_test/results.md`):

- Feeding gap analysis whole sentences or fully split ones gave similar results: 21 errors (average of two runs) against 27. The requirement lists from the real applications gave 31, mostly by dropping content.
- **What it does not show:** that a split is not needed. Gap analysis split every version again itself, so a shared split that replaces its own was never tested.
- Gap analysis's own split varies: 95 and 103 parts from identical sentences.
- Full splitting by the old prose splitter invented pairings the sentence never made.
- Cost: one old splitter run billed about 68,000 tokens; a gap-detector run averaged about 640,000. The test billed 12.8 million. Measure one run before estimating a batch.
- Retrieval and CV writing have not been tested with any version.

## Status and next step

- **A replacement is under test (2026-12-29): the sentence parser,** `probes/sentence_parser/README.md`. One instruction splits and labels in the same pass, at the level later steps need, so no stitch is needed. With a review and rewrite after it, 0.7% of pieces are wrong where two reviewers agree (1.2% where either flags it), on the seven test postings it was revised against. Not wired in; the splitter and label agent below are unchanged. The user redefined the targets that day: accuracy is the goal, and precision means two runs both parse a sentence with no error, not that they give identical pieces.

- **Splitter finished, not wired in (2026-12-16).** Phase 4 of `.claude/skills/jd-extract/SKILL.md` still calls the removed `jd-splitter`, so jd-extract stops there. The plan to wire it in is under "Next", item 2. The v27 tree (`temp/jd_split_review/tree_test/v27/tree.md`) was rejected as prose; do not extend it.
- **Version 1 written and tested (2026-12-16):** `temp/jd_split_review/linguistic_split/v1/split.md`, 598 words, questions only, each naming its source. Three Opus runs on 30 unseen sentences: same pieces in 28, same pieces and links in 24, same question names too in 13. Results and causes: `v1/results.md` in that folder.
- **Main fault:** lists in front of a shared noun are cut apart ("statistical" as a piece of "scientific, statistical, clinical, and technology stakeholders"), in 8 of 30 sentences and the same way in every run. Agreement alone does not show accuracy; read the splits too.
- **Version 2 tested (2026-12-16)** (`v2/split.md`, 694 words; `v2/results.md`). Blind reviewer: 1 of 60 sentences with a major error, none in the 30 new ones. Agreement is the weaker side: same pieces and links in all three runs for 39 of 60. Its fixes:
  1. Lists cut apart from a shared noun: a new level under "yes, it is a list", asking of each item "Alone, does this item answer the question?" (QA-SRL; user approved 2026-12-16). Rejected: QA-Noun's "What kind of [last noun]?", which would join degree lists ("engineering, or a related field"). Accepted cost: "scientific, statistical, clinical, and technology stakeholders" stays one piece. Doubtful case to check: noun pairs such as "scalable data and analytics capabilities".
  2. `of what` against `where/when` for a phrase after a noun ("across regions"): merged, `of what` covers place and scope after a noun (Claude's choice; names only, no later step reads them yet). Undo if a later step needs places by name.
  3. A phrase that fits both the action and its object ("Realise enhanced CRA productivity through optimised automation"): link it to the action (user approved 2026-12-16). Version 1 said the object. Check that phrases the runs already agreed on ("across regions") stay consistent.
  4. Names only (Claude's choice): `into what` added for what something is turned into; one question per piece.
  5. An amount became the main piece ("Minimum of 5 years of Contract Research Organization (CRO) and Life Sciences experience"): new level Q1a, "Is that noun an amount of something else?", and QA-Noun's amount question as a new branch, `how much` (user approved 2026-12-16). Wanted result: "of ... (CRO) and Life Sciences experience" is main, "Minimum of 5 years" belongs to it. **If this fails or breaks something else, consider a separate tree for this type of sentence (user):** it states what the candidate must have, not what the role does.
- **Show the user the real sentence and each run's pieces** when an error needs their decision. Bring only errors that change the pieces or links; settle naming alone.
- **Version 3 tested (2026-12-16)** (`v3/split.md`, 802 words; `v3/results.md`). Not clearly better than version 2. Same pieces and links in all three runs for 40 of the shared 60, against 39. Blind reviewer on those sentences: no major errors in either version, minor errors in 14 against 5. On 30 new sentences: 4 with a major error, 3 of them list items that lost words from the first item ("external data strategy / execution"). Fix 1 kept its target list whole but joined six lists version 2 cut correctly; fixes 2 and 3 worked or mostly worked. Its fixes:
  1. The list question is now the swap test, "Put this item in place of the whole list. Does the sentence still hold?", with a new level under "no" asking whether a word from a later item is missing (user approved 2026-12-16). It replaces version 2's question, under which two of three runs cut "at the intersection of clinical operations, process transformation, analytics, and emerging technologies"; the user wants that list whole. Check that the shared-noun lists version 2 fixed still come out right.
  2. Joined verbs are equals: new level Q3a. A verb joined to an earlier one by a comma, "and" or "or", in the same form, gets that verb's link ("aims to uncover ..., rigorously validate ..., and spearhead ..."; user approved 2026-12-16). It also applies the shared-object test inside clauses, where version 2's runs disagreed.
  3. A phrase that fits a piece and the piece above it goes to the one above ("12 years of experience in strategy execution, ... or a similar role within a large-scale EPMO": the EPMO belongs to "experience"; user approved 2026-12-16). This widens version 2's choice of the action over its object. Must still hold: in "Oversee the technical strategy, design standards, and lifecycle management for enterprise visual analytics environments", the environments belong to the three items, because "oversee for environments" does not work.
  4. Name only (Claude's choice): the thing acted on is `what` even when it comes first ("may be considered").
  5. Left alone for now: lists where both readings are fair ("within biotech, pharmaceutical, or CRO environments"), 5 sentences. Trained annotators disagree on these too.
- **Versions 4 to 7 tested (2026-12-16)**, results, causes and limits in `v7/results.md`. The user asked for the finished split, not a step-by-step review, and capped the work at three rounds after version 4; all three are used.
- **Version 7 is at the pass line on sentences never used for tuning:** 158 sentences, 1,043 pieces; 0.8% wrong counting errors both blind reviewers found, 1.2% counting every error either found. All three runs gave the same pieces and links for 114 of 158 (72%); any two runs share 92% to 96% of pieces with the same links. Not built into jd-extract.
- **What versions 4 to 7 settled (Claude's choices, open to change):**
  - Four steps in order: main pieces, other verbs, objects, leftover phrases.
  - Words in braces repeat words from the same sentence that a piece needs: `{external data} execution`. A script checks they come from the sentence. This ends the choice between a broken item and a merged list, so "scientific, statistical, clinical, and technology stakeholders" is now cut, each with `{stakeholders}`.
  - Joined verbs are separate pieces linked to the object they share. This replaces the shared-object test (RST 2.5).
  - "Required" and "preferred" are `how firm`, linked to the thing asked for, when that thing is a noun.
  - `tidy.py` fixes where introducing words sit, after the agent's run and before any check.
- **Version 8 tested (2026-12-16)**; results in `v8/results.md`. One change from version 7: "including ... and ..." names parts and is listed, and no reviewer flagged one.
  - **Cost:** 63,000 to 106,000 billed tokens for 26 to 65 sentences; 82,000 for an average job description.
  - **Accuracy on 146 unused sentences (1,098 pieces):** 0.6% wrong counting errors both reviewers found, 1.2% counting every error either found. This leaves out example lists kept whole (decided in `jd-split-meaning-rules-2026-12`) and three errors made by `tidy.py`, since fixed; the corrected splits were not reviewed again.
  - **Watch:** Q4 took "guiding project teams to implement" as a role that implements (WCT 022 S-006). One sentence so far, so the tree is unchanged.
- **Version 8 on four postings no version had seen, with an audit of the tree (2026-12-16):** `v8/results_unseen_and_audit.md`. Wrong pieces 0.4% to 0.8% (both reviewers) and 1.1% to 1.5% (either). All three runs agree on 61% of 277 sentences; in 11% the main pieces differ. No wording from particular job descriptions was found in the tree; Q3 and Q4 have no linguistic source and cause 10 of the 24 real differences in main pieces.
- **What the user wants on agreement (2026-12-16):** differences on truly ambiguous sentences are acceptable; where a sentence could fairly go two ways, a rule should make every run choose the same way; differences on clear sentences are a fault to fix.
- **Version 9 written and tested for agreement (2026-12-16)** (`v9/split.md`, `v9/results.md`): all three runs agree on 69% of 124 sentences from four fresh postings, against version 8's 62% on four others. Accuracy not reviewed; not in the agent file. Two of its own changes cause new differences (joined adjectives after a verb; contractions). Decisions behind it:
  - **Q3 (user: "try it", 2026-12-16):** "Whose is it?" (QA-Noun). "Skills, with the ability to communicate": the ability is the candidate's, so it is its own requirement.
  - **Q4 (user, 2026-12-16):** "partner", "work with" and "collaborate" say who the work is done with, so the work verb is the main action ("Partner with CROs to align data transfers": align). A verb that is its own specific action stays main ("Negotiate with vendors to reduce costs": negotiate; "guiding project teams to implement new technology": guiding). If unclear, the first verb is main (Claude's choice, for consistency).
  - **Correction:** Q4 in versions 1 to 8 was recorded as the user's decision but was wider than it. The user decided it for "work closely with ... to evaluate solutions, support adoption" (2026-12-15) and had left "Serve as a strategic partner by translating ..." open. Version 9's Q4 does not cover "by".
  - **Main is a position, not importance (user, 2026-12-16):** when a sentence can be read two ways ("negotiate" or "reduce costs"), either may be main, because retrieval and cv-targeted choose the angle that fits the role and the experience available. Later steps must therefore treat every action as something to match, not only the main one.
- **Tuning is finished (user, 2026-12-16).** The live agent is version 10 plus "never a noun" in Q6, so "Ability to think critically, connect ..." keeps every verb linked to "Ability".
- **Final measure (2026-12-16), five unseen life-science postings, 164 sentences, three runs** (`final/results.md`): 0.3% of pieces wrong by both reviewers, 1.1% by either. All three runs give the same pieces and links for 76%, and the same words in each part (action, impact, means; provisional grouping) for 94%.
- **Kept with it:** `tidy.py`; contractions written out before the split (`build_input_v10.py`); `front.py`, which links words before joined actions to all of them ("This role is temporary and is based onsite"; Treebank 8.1). It never changed a sentence the runs agreed on.
- **Tried after version 10 and dropped, each against the current splitter on the same sentences:**

  | Tried | Result |
  |---|---|
  | "Is/are" branch | 49% to 64% agreement on 61 chosen sentences, then 66% to 59% on a broader 114 |
  | Where a phrase belongs: count how many pieces fit | No gain beyond chance |
  | Work, or only how firmly it is asked for | No gain beyond chance |
  | One-action sentences kept whole, with their items listed | 68% to 51% |
  | Scripts: bracketed and slash lists always one piece; later words given to every joined action | 3 of 315 sentences fixed; the last one broke correct links |
  | Majority of three runs | 72% to 74% at three times the cost |
  | Second agent settles where two runs differ (QANom) | 72% to 77% at 2.7 times the cost |
  | Short phrases kept with the words before them (RST 2.10) | 65% to 69% on saved runs, but 36% of those phrases joined to the wrong piece |
  | Pair test in Q8 (user): each candidate alone with the phrase | 73% to 72% overall; better on the sentences it targets |
  | Pair test written out in the tree | Stopped by Anthropic's safety system (reasoning extraction); no result. Do not retry by rewording |
  | Pair checker: script writes the pairs, an agent answers yes or no | 77% to 71%; its "yes" answers repeat only 83% of the time |

- **What that showed:** much of the disagreement is random. Rerun unchanged, the splitter disagreed on 11 of 51 sentences it had agreed on. Differences of a few points between versions, including 62%, 69% and 63% for versions 8 to 10, mean nothing. Compare versions on the same sentences and check the gap against chance.
- **Where it matters:** the runs still differ on which tag a phrase gets (means, or part of the action). The tags need a clear line between the two.
- **Reviewers must be told the intended choices,** including Q4 (FrameNet, Collaboration). They are in `review_brief.md`.
- **Next:**
  1. Done: tuning, above.
  2. **Done 2026-12-16: wired into jd-extract Phase 4** (`scripts/sentence_pieces_validate.py`; old check and review scripts deleted). **Renamed the same day (user):** `scripts/jd_sentences.py` is `scripts/jd_splitter.py`; the agent is `sentence-pieces`, writing the draft `sentence_pieces.md`; the script writes `sentence_pieces_validated.md`, which later steps read. Names below are as first built. Tested on a copy of ThermoFisher APP-013: 37 sentences, 301 pieces, passed the check on the first run, 39,000 agent tokens. The plan as built:
     - **Contractions (user, 2026-12-16):** `scripts/jd_splitter.py` writes them out ("You'll" becomes "You will") as it builds `jd_sentences.md`, using `expand` from `build_input_v10.py`. Not in jd-clean: jd-clean fixes errors, and a contraction is not one. `jd.md` keeps the posting's words.
     - **Split (agent):** `jd-piece-splitter`, one run, through `dispatch_prompt.py`.
     - **Finish (script):** check that no word was lost or added and every link is good (`check_v4.py`), tidy (`tidy.py`), link words before joined actions to all of them (`front.py`), write `jd_split.md`.
     - **On a failed check:** run the splitter once more; if it fails again, stop and name the sentences.
     - **Files:** new `scripts/jd_split.py`, built from `check_v4.py`, `tidy.py` and `front.py` in `temp/jd_split_review/linguistic_split/` (not in git); `SKILL.md` Phase 4; `scripts/jd_splitter.py`; `scripts/dispatch_prompt.py`, `config.yaml`, `COMPONENTS.md`; `tests/run_tests.py`, where a test of the new script replaces `test_jd_split_check_fails_a_lossy_split`.
     - **Delete, with the user's approval:** `scripts/jd_split_check.py` and `scripts/jd_split_review.py`, which read only the old format. `scripts/ingest/jd_rerun.py` and `config.yaml` name their files.
     - **Test in a new session,** since agent files load at session start. Cost: 55,000 to 77,000 billed input tokens for 32 to 66 sentences.
  3. **The pieces are not put back into whole lines or sentences (user, 2026-12-28, repeating an earlier decision).** That would undo the split. Anything below that says to rebuild lines is dropped; the plan file for it, `jd_split_rewrite_plan.md`, was deleted 2026-12-28 (in git history). **What later steps get is parts, not whole sentences (user, 2026-12-16):** the main action or function, the impact and the means, or whatever tags are set, each as its own part. Design the tags first, starting with the line between means and part of the action. The rewrite plan named next was written before this and must be changed to fit. Put the pieces back together by script, following the links (user, 2026-12-16): one line per main piece with its parts under it, so ranking, retrieval and gap analysis read whole lines, not about 300 loose pieces. The full plan was in the deleted file. Known limits: some lines will read awkwardly, and a wrong link becomes a wrong requirement.
     - Build nothing until split testing is finished (user, 2026-12-16).
     - Repeat shared words for each main action (user, 2026-12-16). Risk: too many lines if every shared piece is repeated.
     - Count the wrong lines before adding an agent to correct them against the full sentence (user's idea; still open).
     - If that agent is added, it writes corrections only, and a script applies them.
     - **Label only the main pieces (user, 2026-12-28).** The other pieces are context (how firmly a thing is asked for, how much, for whom) and stay attached by their links.
     - **Follow O*NET's groups and definitions as they are where they work consistently and accurately; customize as little as possible (user, 2026-12-28).** This includes where O*NET puts education and licenses, even if it seems odd. Expected addition of our own: impact or outcome, which no O*NET group or sub-group covers (checked in its Content Model Reference file, top three levels) and which higher-level roles may need more. **"No overlap" means the definitions are clear enough to place a piece in its category without ambiguity (user, 2026-12-28);** it is not about O*NET listing a topic in two places. Pairs to check in the test: Work Activities (4.A) against Tasks (5.A), and certifications under Education (2.D.4) against Licensing (3.D).
     - **"Ability to ..." followed by an action is work, not a separate kind (user, 2026-12-28).** "Ability" is fine as a label if the method defines it with no overlap. O*NET's Abilities are "natural talents and capabilities".
     - **Occupation-Specific Information is kept available (user, 2026-12-28),** for kept sentences that fit it.
     - **Only job against worker as labels:** possible, but the user expects it to help later steps less.
     - **O*NET first, then our own tree (user, 2026-12-28):** try O*NET matching on the new pieces; if the results are still poor, build a decision tree from O*NET's terms and definitions.
     - **Skills and knowledge are one label, called "Skills" (user, 2026-12-28; either name was fine).** Job descriptions blur the two: "Strong knowledge and hands-on experience in data science" (Vertex S-025).
     - **Action main pieces get one of two labels, Work Activities (4.A) or Tasks (5.A), decided by an agent from O*NET's two definitions alone (user, 2026-12-28).** If accuracy or consistency falls short, add branches under those two definitions. Tested on 115 action pieces from 6 applications, three Opus runs each way: definitions alone gave the same label in all runs for 110 (96%); looking the piece up in O*NET's list of work activities gave 98 (85%), found no entry for about a third, and cost 2.5 times as much. Known weakness: similar pieces can land apart ("establishes scalable processes" Work Activity, "development of processes" Task). O*NET has no rule of its own for sorting a phrase; tasks and work activities are the same work at different levels of detail (`temp/onet_probe/tasks_vs_work_activities_research.md`). Results: `temp/onet_probe/pair_test/results.md`.
     - **Working label list accepted (user, 2026-12-28): Tasks, Work Activities, Skills, Experience and Training, Work Styles, Education, None,** each decided from O*NET's definition word for word; Abilities, Licensing and Work Context stay available. Skills carries four O*NET definitions (Essential Skills, Transferable Skills, Knowledge, Software Skills). Three Opus runs on all 385 main pieces of 6 applications gave the same label for 366 (95%); 15 of the 19 differences are Tasks against Work Activities. Whether labels are right is not yet measured. Results: `temp/onet_probe/pair_test/labels_results.md`.
     - **Target: 1% or less wrong (user, 2026-12-28),** replacing the earlier 5%.
     - **Label tree version 5 meets the targets the user set (under 3% disagreement, under 1% error; 2026-12-28).** Tree: `temp/onet_probe/pair_test/tree/v5.md` (not in git; not yet an agent or wired into jd-extract). Three Opus runs per set, each set six applications: first set 4 of 385 pieces split (1.0%); second set 1 of 241 (0.4%); third set, never used for tuning, 7 of 318 (2.2%), with 0.3%, 0.3% and 0.9% of labels outside what two blind reviewers said the questions could lead to. Definitions alone gave 5% disagreement; tree versions 1 to 4 gave 5.2%, 6.0%, 6.2% and 1.8% on the first set, and version 4 gave 5.0% on the second.
       - What worked: each split traced to an instruction that could be read two ways, not to noise; closing the fork fixed it. Reviewers must not see the label (shown it, they passed 383 of 385). Looking a piece up in O*NET's list of 2,460 work activities was worse than questions.
       - Claude's choices inside the tree, open to change: (1) Tasks against Work Activities asks whether every term is everyday for an accountant, a school principal and a construction site manager, with the general vocabulary of running any organization counted as everyday; O*NET gives only "occupation-specific" and its rule that a work activity's noun should "not refer to something used in only one specific occupation". (2) Abilities is kept for the body and senses only; mental capacities go to Skills. (3) Skills against Work Styles is settled by whether the main piece reads naturally after "is skilled in". (4) "Ability" or "able" plus an action is judged as work (the user's decision); any other capability noun stays a requirement.
       - Limits: all runs are Opus reading one file per set; the error measure checks that a label follows from the questions, not that the questions draw the line where a person would; three sets cover 18 of the 26 applications.
     - **Two labels of our own added (user, 2026-12-28): Leeway and Why.** O*NET has no group for either. Both are for a main piece that is a sentence of its own, which no link ties to the requirement or work it concerns. Tree version 7: `temp/onet_probe/pair_test/tree/v7.md`.
       - **Leeway:** the unit says the employer will accept something in place of a stated requirement, or will relax one ("Exceptions might be made for candidates with relevant experience"). Named by the user; "Requirement Notes" was rejected because it reads as a requirement.
       - **Why:** no piece gives an action by the person in the role, and the unit says what the work is for (a result, an objective, the reason it is worth doing) or what the team the role sits in or leads does or aims to do. The user chose "Why" over "Outcomes" as broader, and included the team's work because a CV can show the candidate has done it. Later steps must be given this full definition; the name alone does not cover team work.
       - Results, three Opus runs: version 6 (team work not yet in Why) split 13 of 377 pieces (3.4%) on the fourth set, 3 of them one sentence about a team's aims; error against two blind reviewers 0.5%. Version 7 split 8 of 377 (2.1%) on the fourth set and 7 of 318 (2.2%) on the third. Version 7's error is not measured, and it has not been run on the first two sets. All 26 applications are now used, so no unseen set remains.
       - Left in None by design: background on the employer and where the role sits. Found there and belonging to earlier steps: job-title header lines (Fortrea S-001, Gilead S-001 and S-014, Biogen S-017, BeOne APP-009 S-001, Faro S-001, LexisNexis S-001).
     - **Current tree: version 11 (user, 2026-12-28), `design/label_tree_v11.md`.** Version 10 with two answers of Q4 changed:
       - **Answer 4 also takes a heading that says the lines describe the job (user's point):** "General Description" is vague but can only describe the job, and requirements usually have their own heading. This labels the BeOne list ("training materials", "RBQM statistical playbook").
       - **Answer 1 takes any piece with a verb of its own.** A fragment needs its heading to mean anything; a complete sentence has already said what it is. Without this, answer 4 turned "These examples are not a fixed scope" and "Functional owners and service owners retain accountability ..." (BI) into work. It also returns "The role does not own BU business priorities or decisions" (GSK) to None.
       - **Result on the same 40 pieces:** all 14 fragments that need their heading labeled, the other 26 None, same labels in all three runs, none rejected. Not an unseen test. Weak spot: "performance dashboards tracking ..." could be read as having a verb (both reviewers); all three runs got it right.
     - **Version 10 (user, 2026-12-28), replaced by version 11 the same day; its file was deleted 2026-12-28 (in git history).** Version 9 with one question added (Q4), asked only for pieces that would get None: does the section heading say what the piece is?
       - **Why:** on seven unseen postings (378 main pieces, three Opus runs, two blind reviewers) version 9 met both targets: 2 labels split (0.5%), 1 rejected by either reviewer (0.3%). But 14 of its 25 None labels were real job content, bare nouns whose meaning is in the heading ("RBQM" under "Required background"). Reviewers did not reject them, because the questions did lead to None. Seen in 2 of the 21 postings labeled with version 9.
       - **Q4 runs as a separate small step** that sees only the None pieces and their headings (Claude's choice), so a heading cannot change any other label. Showing headings with every piece was rejected: it could change labels that are right.
       - **Decisions the role makes count as work (user accepted, 2026-12-28);** O*NET has no group for authority.
       - **Result on 40 None pieces:** same label in all three runs for all 40, none rejected; the 9 a heading explains got a label, the 14 controls from saved applications stayed None. Not an unseen test: the question was written after seeing the pieces.
       - **Gaps, both closed by version 11:** a list under a heading that explains nothing ("training materials" under "General Description", BeOne) stays None; "The role does not own BU business priorities or decisions" (GSK) becomes Work Activities although it says what the role does not do. One sentence, so the wording was left.
       - **Limits of the unseen test:** labelers and reviewers are all Opus; the reviewers allowed two labels more often than on the fourth set; only one posting (Globus) is outside life sciences.
       - Everything is in `temp/label_tree_unseen_test/` (`results.md`, `cleaning_decisions.md`). Unseen postings are kept in `temp/unseen_jds/`; its `README.md` shows which are used. Seven are not, and are held for testing the finished labeling step from start to end.
     - **Version 9 (user, 2026-12-28), file deleted from `design/` 2026-12-28, in git history** (a copy is `temp/onet_probe/pair_test/tree/v9.md`, where the earlier versions and every test run remain, outside git). It replaces version 7; version 8 was tried and dropped.
       - **The user's rule for Tasks against Work Activities:** a Task is what this job needs done, with its own people, subject or tools ("Mentor junior data scientists"; "Evaluate platform capabilities"). A Work Activity is the bare general action done across many occupations ("Mentor team members"). The user's proposal for where the line could fall, not a reason to keep the two apart (corrected by the user 2026-12-29): "lead people" can be done in almost any role, "analyze health-related data" only where that data applies. The sentence parser probe (`probes/sentence_parser/`) combines the two under one Tasks label (user, 2026-12-29): nothing downstream reads the distinction.
       - Two changes from version 7 that carry the rule: names of the kinds of worker the role leads or works with count as terms of a field (version 8 had ignored them, the wrong way round); and when a run is unsure whether a term belongs to a field, the piece is a Task.
       - Results, three Opus runs per set: 7 of 377 pieces split (1.9%) on the fourth set, 8 of 318 (2.5%) on the third. Against two blind reviewers on the fourth set, the three runs had 0, 1 and 0 labels rejected by either reviewer (100%, 99.7%, 100%); version 7 had 4 to 6 rejected on the same count. Not measured: accuracy on the other sets; the first two sets on version 9.
       - What still splits: about 2 pieces in 100, most of them Tasks against Work Activities on terms such as "audit readiness", "regulatory inspections" and "features", where reviewers call both labels defensible; and the sentence "we look for scientific professionals who are highly motivated ..." (BeOne APP-009 and APP-027), which moves between Work Styles and None.
     - **Built 2026-12-28: the `piece-labels` agent and `scripts/piece_labels.py`, jd-extract Phase 5** (`piece-labels-2026-12` in `design/design_decisions.md`, which holds the decisions). Not yet run through the skill: agent files load at session start.
       - **Single pass measured** (`temp/label_single_pass_test/`, 378 unseen pieces, three Opus runs, version 11 with a heading on every piece): 2 pieces split between runs (0.5%); 5 labels differ from the two-run labels, 3 of them wrong, all Tasks on the employer's name ("Globus", "UT"). The same three come out wrong with no headings, so the heading is not the cause. The 0 rejected of the earlier unseen test did not repeat.
       - **Not measured:** the `Employer:` line; any blind review of these runs (the reviewers judged the earlier runs).
       - **Run from start to end through the skill on the seven unused postings (2026-12-28), both targets met.** 365 main pieces, each posting labeled the real way three times, two blind reviewers, Opus. 4 pieces split between runs (1.1%); labels rejected by either reviewer 0.8%, 0.5% and 0.3% per run, by both 0.5%, 0.3% and 0.3%. No Tasks on the employer's name; no piece labeled or reviewed as Why. One first-run check failure in 7 splits and 21 labeling runs (a split; the second run passed). Results: `temp/label_step_end_to_end/results.md`. No unseen posting remains.
       - **Q1 answer B now takes a verb of knowing, having or being (user: fix it, 2026-12-28); Q3 then judges the piece the verb points at.** In `.claude/agents/piece-labels.md` only; `label_tree_v11.md` is unchanged. Paired test on the same 365 pieces, three Opus runs each way by the same route (`temp/label_step_end_to_end/state_verb_test/combined/`): unchanged questions split 1 piece, changed questions 3. Four pieces moved to Skills in all three runs ("Understand drug development process ...", "Understands clinical trial operations ...", "Excels at collaboration ...", "Able to ... understand information and ideas ..."). One piece is newly unstable: "The right leader will think beyond traditional project delivery" (Work Activities twice, Work Styles once). Three other pieces moved on Q2, which was not changed. Not measured: blind review of the changed questions; the registered agent itself, which loads the file only in a new session; any unseen posting.
       - **Two causes behind every split or rejected label in the end-to-end test; the first is the one fixed above, the second is open:** a requirement written as a verb about the person ("Understand drug development process ...", "Excels at collaboration ...") is work under Q1, though it states knowledge or a quality, and the runs labeled it Skills against the questions (2 postings); Tasks against Work Activities on a term at the edge of a field ("data privacy", "commercialization"; 3 postings).
     - **Q2 Step 2 replaced (user, 2026-12-28).** The step pictured three stand-in occupations (an accountant, a school principal, a construction site manager) and listed shared vocabulary. The user rejected both: no lists of roles or specifics. The principle is the user's: general work is done regardless of industry or specialty ("lead people" is an example of it, not a rule).
       - The step now asks one thing of every term in the unit: does working with what it names take training in a particular industry, science, technology or profession.
       - Measured on the 365 end-to-end pieces, three Opus runs each, a general agent reading the questions (`temp/label_step_end_to_end/q2_test/`; `build_questions.py` holds every wording and why it was written): the old step split 3 pieces; the final one (`questions_h.md`) none.
       - Each fork was found from the pieces that split, then closed in the step (pieces split before and after, of 365):
         1. A thing found in every line of work that only some workers handle ("direct reports", "vendors", "SOPs"): managing people and running an organization take no such training. 11, then 8.
         2. A run left out a piece tagged `label` (a competency title, Thermo Fisher): the step covers every piece whatever its tag. 8, then 4.
         3. A word with an everyday meaning and a specialist one ("models", "protocols", "development processes"): take the meaning special to the posting's field. 4, then 3.
         4. A named practice of running an organization ("process maps", "document lifecycle management"): the methods and documents of managing are general too. 3, then 0.
       - Wordings that failed: the field test alone (8); "part of the work in nearly every occupation" (11); "found across every industry and profession" (24 of 82, since a specialty such as analytics is found in every industry).
       - Against the old step, about 14 pieces move from Work Activities to Tasks in all three runs ("data privacy regulations", "technical requirements", "system updates", "Legal").
       - Not measured: the final step through the real agent (agent files load at session start); any blind review of its labels; any posting outside these seven, on which it was tuned. "The right leader will think beyond traditional project delivery" came out Work Activities in all three of these runs; the user ruled it Work Styles (2026-12-28) and the real agent gave Work Styles three times before this change to Q2.
     - **Q2 Step 2 through the real agent, and Q1 answer B widened to verbs of thinking (2026-12-28).**
       - Real `piece-labels` agent, three Opus runs on the seven postings (`temp/label_step_end_to_end/real_agent_q2_rerun/`): 4 of 365 pieces split between runs, as before the change (different pieces). Against two fresh blind reviews written from the current questions (`blind_reviews/` there): 1 of 365 wrong by both reviewers in every run (0.3%), 2 to 3 by either; the runs before the change score 1 to 3 and 4 to 6. The one wrong piece: Thermo Fisher "Domain Strategy & Roadmapping continually reprioritizes the portfolio" as Tasks. The user accepted 0.3% for Tasks against Work Activities.
       - The blind review measures whether the agent follows the questions, not whether the questions are right: the reviewers reached two or more labels on 29 and 19 pieces, among them "coach domain talent" and "Line-manage domain talent" (Tasks in every run).
       - "The right leader will think beyond traditional project delivery" came out Work Styles once and Work Activities twice; both reviewers reached both. Cause: Q1 answer B took "a verb of knowing, having or being", and nothing said which a verb of thinking is. Now "knowing, thinking, having or being". Tested with a general agent, three Opus runs on the 365 pieces (`temp/label_step_end_to_end/q1_think_test/`): Work Styles in all three, and no other piece changed its Q1 answer. A second wording, which defined "carried out" as making, changing or delivering something or dealing with people, also moved "Treats the domain as a product" to Work Styles and was dropped.
       - Not measured: the widened answer through the real agent. In the six test runs, two (one per wording) labeled several Thermo Fisher pieces Work Activities where every other run said Tasks; the three control runs did not. The Q1 sentence does not touch Q2, so this reads as Q2 varying by run.
     - **Q2 Step 2 steadied (2026-12-28).** Through the real agent with "thinking" in Q1, two sets of three runs (`real_agent_q1_think/`, `real_agent_q1_think_b/`): S-013 Work Styles in all six and no other Q1 answer changed, but 10 and 8 pieces split between Tasks and Work Activities (4 before), the same Thermo Fisher three and Vertex two in both sets.
       - Cause: two sentences of Step 2. Nothing said the people managed and the plans set count as managing ("coach domain talent", "Domain Strategy & Roadmapping continually reprioritizes the portfolio"), and the special-meaning sentence read ordinary business words as field terms ("compliance", "commercialization").
       - Fix: the managing sentence names "the people managed, the plans and priorities set"; the special-meaning sentence applies only when the field "uses a word for a thing of its own", and a word that names the same thing in every line of work has none.
       - Tested with general agents called one posting at a time, as the real agent is (`temp/label_step_end_to_end/q2_order_test/per_posting/`, version `p`; six runs on Thermo Fisher and Vertex, three on the other five): 2 of 365 pieces split, the five watched pieces Work Activities in every run, S-013 Work Styles. One piece per run wrong by both reviewers, a new one: Jazz APP-903 "Ensuring compliance with regulatory requirements data privacy standards" is now Work Activities (was Tasks; the reviews predate the change).
       - Failed on the way: the sentences as a numbered list in either order (versions `m`, `t`); the special-meaning change alone (`q`, the Thermo Fisher three still split). All seven postings in one file does not reproduce the split; test one posting per agent.
       - Through the real agent (2026-12-28, three Opus runs, `real_agent_q2_steady/`): 3 of 365 pieces split, each in one run of three (BeOne "ability to apply them {industry trends} to process improvement", AstraZeneca "Ensure all product deliverables ...", Thermo Fisher "continually reprioritizes the portfolio"). "coach domain talent", "Line-manage domain talent" and Vertex S-006 "enable" and "optimize" are Work Activities in all three; S-013 Work Styles in all three, and no other Q1 answer changed. Wrong by both reviewers: 1, 2 and 1 per run, the expected Jazz APP-903 piece each time plus "continually reprioritizes" in run 2, which read "Domain" in the competency title as a field term (Tasks in all three runs before the change). Tuning stopped here (Claude's choice): one piece in one run, inside the 0.3% the user accepted.
     - Still open: whether linked `why` pieces get a label such as "outcome" or stay `why` with later steps told what it means; how doing against directing is marked.
  4. Settle ranking before trying retrieval: retrieval reads `jd_needs.md`, which nothing writes, and its script takes priority from the ranking.
  5. Try the output on retrieval, gap analysis and CV writing.
- **Tuning reopened (user, 2026-12-17):** two blind reviewers flagged 26 errors in five saved applications (1,623 pieces), 7 of them major.
- **Version 19 went live (2026-12-17), then 20:** `.claude/agents/sentence-pieces.md` and `scripts/sentence_pieces_validate.py`. Every change and its source: `build_v15.py` to `build_v19.py` in `temp/jd_split_review/linguistic_split/v15` to `v19`, and the question table in `design/linguistic_methods.md`. User's target: under 1% wrong, no major errors, holding on new applications.

  | Unseen postings | Version | Wrong, both reviewers | Wrong, either | Sentences with a major error |
  |---|---|---|---|---|
  | 10 | previous / 15 | 1.0% / 0.9% | 1.6% / 1.8% | 6 / 4 |
  | 5 | previous / 16, two runs | 2.4% / 1.0%, 0.6% | 3.1% / 1.4%, 0.8% | 3 / 3, 3 |
  | 10 | 17 | 1.7% | 2.4% | 9 of 256 |
  | 10 | previous / 18 | 1.4% / 0.7% | 2.5% / 1.2% | 5 / 5 of 262 |
  | 9 | **19** | **0.4%** | **1.3%** | **1 of 254** |

  - **By posting, version 19:** 0% to 1.2% (both), 0% to 3.4% (either).
  - **Version 20, live the same day, adds Q9a** for the one major error left: "Attend and help prepare material for medical conferences" left "Attend" with nothing to act on, because objects are found in Step 3 and "for ..." phrases placed in Step 4. Right in both runs on 10 sentences of this form (8 invented; only 2 exist in the postings on file), and 12 sentences that already worked still do. No new blind review.
  - **Alternatives (user approved, 2026-12-17).** The pieces used to drop "or", so "seven years of pharmaceutical, healthcare or consulting experience" read as seven requirements. The agent names the options and the script marks them: `[main, group A: any one]`, or `group A: option 1` when an option has several pieces. A script alone was tried first and failed on options with their own years.
  - **Version 21, same day: the papers checked against the tree before anything broke (user's idea).** 13 constructions in the Treebank, RST and DisSim lists had no question in the tree. Tested with 39 sentences, two Opus runs: `tests/splitter_constructions.md`. 10 of 13 already came out right.
    - **Added:** substitutions ("accepted in lieu of a degree"), in Q13. Retested on 5 real and 6 invented sentences and 8 that already worked.
    - **Left failing, too rare to add:** words left out of a second half ("The director sets the strategy and the manager the timelines", 1 match in 2,543 sentences) and "respectively" (none).
    - **Rerun that file after any change to the tree.** Pieces are judged by reading them; there is no answer key.
  - **Renamed:** `of what` is `which`, `who` is `who or what`; reviewers kept calling the old names false for settings and things. New: `connects`, `aside`.
  - **Checked by script, with one rerun on a failure:** every "or" between pieces has its options named, except under a `not` piece: "not advise or review" rules out both, so it offers no choice (Praxis S-006, 2026-12-17; version 21 failed it on two runs). The same holds when "not" is inside the verb: "is not a traditional BI ... or engineering role" (ThermoFisher APP-014 S-004, 2026-12-28; failed on two runs).
  - **Example lists stay whole** (decided earlier), but reviewers still count them as errors, so the rates above include them.
  - **Version 21 checked for side effects (2026-12-17)** on the nine version 19 postings (`temp/jd_split_review/linguistic_split/v21/holdout`). 99 of 254 sentences split differently; both splits reviewed blind: version 19 1.3% wrong (both reviewers), 2.5% (either), 1 major; version 21 1.1%, 1.9%, 1 major. Version 19's major (Beam S-021, "Attend") is gone, but that sentence was in version 20's tests. Version 21's major (Mirum S-007, "the design" without its strategy) came out right in 5 of 5 runs of each version on the sentence alone: chance, not a side effect.
  - **First runs failing the check:** 4 of 9 (version 19: 1 of 9); every rerun passed. Three were words in braces not in the sentence (an added "to", "Health" without its "’s", "early-stage" joined), under rules unchanged since version 19. **Decided 2026-12-28 (user): the check accepts all three,** because a rerun for a harmless difference costs tokens and time. An invented word is still refused.
  - **Version 21 run on all 26 saved applications (2026-12-28):** 24 passed the first run. Vertex APP-021 failed on an added "to" and passed its rerun; ThermoFisher APP-014 failed twice on a fault in the check, since fixed.
  - **Accuracy of version 21 on 8 of the 26 (2026-12-28),** the ones used least in recent tuning (APP-004, 006, 007, 012, 018, 022, 023, 028): 272 sentences, 1,933 pieces, two blind Opus reviewers. 3 pieces wrong by both (0.2%), 12 by either (0.6%), no major error. 8 of the 12 are lists kept in one piece, 4 are wrong question names. All 26 were used somewhere in tuning, so new postings may do worse. Results: `temp/jd_split_review/linguistic_split/v21/saved8/tally.txt`. The 1.1% and 1.9% above cover only the 99 sentences versions 19 and 21 split differently, not all 254.
  - **No agent checks the pieces' meaning for now (user, 2026-12-28).** It would cost a run on every application to catch about 3 to 5 wrong pieces, and two reviewers agreed on only a little over half of the errors, so it would also redo correct sentences. Look again once retrieval and gap analysis read these files: add it if a wrong piece changes a result.
- **After it works:** remove gap analysis's split, GitHub #107.

## When the split gets something wrong: options to weigh

**Changing the question's wording is one option, not the default (user, 2026-12-16).** It is easy to overdo, and repeated rewording ends in a tree that no longer reflects the linguistic methods. Version 1 did well because it followed them. "Source" below says who raised the option.

| Option | Fits when | Watch for | Source |
|---|---|---|---|
| **Leave it** | The difference changes nothing a later step does, or trained people also disagree on it | Calling a real error harmless | Claude |
| **Add a branch (wider)**: a new answer to an existing question | A case fits none of the question's answers | Answers that overlap; more than 6 or 7 answers | User |
| **Add a level (deeper)**: a new question under an existing answer | One answer covers two cases that need different handling | More steps, so more places to go wrong | User |
| **Use another linguistic method's question** | The method in use has no test for this, or a weak one | Two methods answering the same question differently | User |
| **Use a separate tree for a sentence type** | Errors cluster in one grammatical form | The first sort must be very easy; a wrong sort spoils everything after it | User |
| **Reword the question** | The test is right but its words are read two ways | Rewording again and again; fitting it to the failed sentence | Claude |
| **Merge or remove answers** | Two answers overlap and no later step needs them apart | Losing a distinction that is needed | Claude |
| **Reorder the questions** | The right question exists but is asked too late | New errors in sentences that were fine | Claude |
| **Let a script do it** | The decision can be made from the text alone, or an output can be checked | Word lists that only fit known sentences | Claude |
| **Run twice and settle only the differences** | Runs disagree, and no better test exists | Cost; does nothing for errors every run makes | Claude |
| **Fix the input** | The sentence itself is broken | Belongs in jd-clean, not in the tree | Claude |
| **Add a definition** | A grammar term is applied differently by different runs | Definitions growing into prose | User |
| **Add an example** | Nothing above works | Agents copy the example; examples otherwise stay in the test sets. Ask the user first | User |
| **Add a rule at the end of a branch** | Accuracy is already very good and a few odd cases remain | Never before that point; a list of rules is the method that failed | User |

There may be others. Add them here.

**Before choosing**
0. Search `design/linguistic_methods.md` and the papers behind it for how each error is handled, and bring the answer with the error, without being asked (user, 2026-12-17).
1. Name the question that failed and why: no question covers it, answers overlap, right question read wrongly, or wrong order.
2. Say how many sentences it affects. One sentence is not a reason to change the tree.
3. Compare at least two options from the table and say why one wins.

**Guarding the method**
- Version 1 is the baseline. Keep every version; compare each new one with version 1 and the one before.
- Make one change at a time, or keep changes separate enough to see which one helped.
- Drop a change that breaks sentences that were right, or does not help on sentences not seen before.
- Every question still names its source in `design/linguistic_methods.md`. One with no source needs the user's agreement and is marked as a project decision.
- **No word limit (user dropped it 2026-12-16):** it measured length, not drift into prose. Report each version's word count as a warning sign: if it keeps growing while accuracy does not, the tree is being patched; stop and say so.

## Asking the user

- The user decides goals, scope and trade-offs. Do not ask them to choose technical details they have no basis to judge; decide, say why, and test.
- Put one concrete sentence from a job description in any question, and say what the answer changes.
- An example the user gives is an illustration, not a specification.
