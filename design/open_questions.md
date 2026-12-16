# Career Repo Open Questions

Items blocking specific work that need answers now. When answered, move resolved decision to `design_decisions.md` and remove from this file. Protocol in memory `process_session_protocol.md`.

## Active

### Role extraction (raised 2026-11-24, testing)
**The split step is now designed in `design/jd_split_design.md` (2026-12-16), with its methods in `design/linguistic_methods.md`.** It replaces the one-fact-statement splitting described below; the O*NET matching questions are unchanged.

Two steps: split each kept JD line into requirements, then give each a category that retrieval, gap analysis and CV writing can use.

**Current direction (user, 2026-12-01).** Claude splits each kept line into one-fact statements; a search pulls O*NET candidates; Claude picks one or none; the "none" statements (who the work is for, where, why, how big) go to a small set of our own categories. O*NET is evaluated as one layer, not the whole answer. spaCy and the DenseX model are dropped (`design_decisions.md` `role-extract-splitter-2026-12`).

**Measured so far** (APP-029, 026, 028; reusable scripts in `probes/onet/`, outputs in `temp/onet_probe/`):
- Splitting: lists expanded, almost no words from outside the line; about 60-65% of facts packaged the same across two runs. Meaning checked by two reviewers to under 1% of statements wrong (`design_decisions.md` `jd-split-meaning-rules-2026-12`); not yet split on more than these 3 applications.
- Matching (60 sampled statements, judged blind by one agent, not yet spot-checked by the user): right O*NET item for about half of the statements O*NET should name; "none" right 15 of 15; the same answer in 56 of 60. Embedding-only matching: 20-29%.
- Of the 16 with no right candidate: 6 have no O*NET item (generative AI, fine-tuning, AI techniques, curating context, iterative delivery, CDISC ADaM), 2 only a specific task or software item, 8 a general item the search ranked 36 to 522, several only a loose fit.

**To evaluate:**
- O*NET's documentation: how the content model is built and updated, and any mechanism for new technologies.
- A supplementary list for concepts O*NET lacks (AI, clinical data standards).
- Better candidate search: a wider list (top 100 would catch 4 of the 8), or broad activity first, then detail.
- Whether general items are too broad to tell profile entries apart; then the layer applied to the profile documents, measured on retrieval.
- Our own categories for the "none" statements. O*NET has nothing for Result, Scope, Bar or Role shape, and covers Setting only partly (its Work Context is working conditions).
- The tags to build on: O*NET's, the planned slots, or a mix. Decide before anything is built on the split.

**Other paths, untested, kept in reserve:** yes/no questions instead of split rules; a trained classifier (SetFit needs only 8 to 16 labeled phrases per category); GLiNER zero-shot span extraction; a hand-labeled reference JD.

**Slot form, tested twice.** Definitions were in `rules/jd-processing.md` `## SLOTS` (file removed 2026-12-15; in git history).
- Principles (user): definitions in plain words a person can read cold; no examples or application rules inside a definition; JD phrasing is not a reason to change a definition; definitions are not tuned to an error number.
- Results on 10 JDs (APP-020 to 029; reviewer agents, unverified): 12% slot errors, then 9% after definition revisions; target 5%. Largest confusions: Function vs Means, Capability vs Function. The agreed stop point was a method change, not more wording.
- Evidence: `temp/slot_test/`.

### jd-conclusions-agent (raised 2026-11-20, undecided)
Whether one agent should be jd-extract's extraction step (the splitter, kinds and SPLIT rules it would have replaced were removed 2026-12-01): it reads the numbered sentences in `scratch/jd_sentences.md` and writes four conclusions, each quoting exact JD words with the sentence number: (1) ranked needs, required or preferred; (2) results the role exists to achieve; (3) level and scope; (4) the capability behind each need and what would count from another setting.
- Why: the user judges the current process failing. Each new JD needs another split rule, and CVs copied profile entries without rewriting them toward the job's needs or level. A part split on agreed purpose kept failing because whether to split depends on the needs, which are decided later.
- Agreed so far: keep the JD broken into pieces rather than sending the whole JD; the four conclusions are what downstream steps need; stability is measured on the conclusions, not on wording; the CV writer must see a work-first and a result-first option per need; use JD words only where the profile supports an equivalent.
- Proposed steps: conclusions agent; script checking each quote matches its sentence; stability test on several JDs; retrieval scores against capability statements; gap analysis weights by rank and judges transferability; CV writer pairs a need with its result and picks the order.
- Doubts: one large judgment per JD may vary most on long sentences (APP-029 S-001); retrieval, gap analysis and CV writer each need redesign; untested.
- Evidence: `temp/need_impact_survey.md` (180 result/need clauses across 26 JDs: 113 impact, 52 unsure, 11 need, 4 both; 170 of 180 attached to a work clause).
