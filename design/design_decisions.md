# Career Repo Design Decisions

Closed decisions only. Deferrals: `deferrals.md`. Open questions: `open_questions.md`. Cross-references slug-based. Session protocol in memory `process_session_protocol.md`.

## Cross-Cutting

### Architecture & Conventions

#### pattern-a-framework-native
Use Claude Code's official extension points. Skills at `.claude/skills/[name]/SKILL.md`, agents at `.claude/agents/[name].md`, both with YAML frontmatter. Auto-discovered. No custom skill_registry, no control.md dispatcher. `.claude/` travels with the repo.

#### top-level-containers
`.claude/`, `rules/`, `templates/`, `scripts/`, `outputs/`, `personal/`. Plus `CLAUDE.md` at root. Skills and sub-agents live inside `.claude/`.

#### scripts-centralized
Top-level `scripts/`, subdivided internally (retrieval, resolvers, format conversion). Not co-located with consumers; many scripts called by multiple consumers.

#### file-and-folder-naming
Folders: lowercase kebab-case. No underscores.
Files: lowercase. Underscore between semantic fields; kebab within a field. Compound document-type tokens count as one field.
Examples: `pfizer-001_session-log.md`, `gap-analysis_pfizer-001.md`, `interview-followup_r1_pfizer-001.md`. Attention files and ADRs are exceptions.

#### attention-files
All-caps signals "read me first." Applied set: `README.md`, `SETUP.md`, `COMPONENTS.md`. Future attention-tier files inherit capitalization.

#### adr-naming
MADR convention: zero-padded three-digit prefix + kebab-case title. Sequential, never reused. Supersession is a new record. Example: `001-base-overlay-pattern.md`. Location: `docs/decisions/` at formalization.
Refs: `adr-formalization-timing` (deferral).

#### orientation-file-names
Drop numeric prefix. Files in `rules/orientations/`: `transformation-strategy.md`, `data-analytics.md`, `process-operations.md`, `platform-technology.md`. Retrieval scripts look up by descriptive name.

#### level-file-names
Drop deliverable prefix. `ic.md` and `leadership.md`. Folder path provides context.

#### terminology-phase-skill-workflow
Phase = step within a single skill. Skill = one standalone skill. Workflow = project-level flow across skills. Phase reserved for sub-skill granularity.

#### workflow-builds-to-persuasive-cv
Each skill in the workflow is designed to meet its own goal and to support the later skills in meeting theirs, all leading to a persuasive CV: one that uses the user's real experience to show they can do what the job description asks, so it wins an interview (user, 2026-11-19). Persuasion test for the CV itself: `design/cv_edit_principles.md`.

#### sector-neutral-instructions
Agents, skills and scripts carry no industry-specific examples or terms: they go stale, and the system serves any sector (tech to farm equipment). Domain content lives in `rules/` and reaches an agent through its prompt, for example the registry entries `dispatch_prompt.py` prints for the research agents (user, 2026-12-09, after a pharma/biotech example added to `industry-research` repeated a stale registry claim).

#### template-vs-format-spec
Templates are physical carrier files (e.g., Word) that get filled in. Format specs are structural/rendering rules applied to free-form content.

### Composition Model

#### five-orthogonal-axes
- **Orientation** (formerly Specialty / Archetype): deliverable structure. `rules/orientations/`. Values: transformation-strategy, data-analytics, process-operations, platform-technology.
- **Industry**: sector vocabulary, dialect, regulatory framing. `rules/industries/`.
- **Specialty** (formerly Skill): field of practice; capability vocabulary. `rules/specialties/`. Values: clinical-operations, data-engineering, ai-engineering, quality-compliance, people-leadership, data-science, operations-strategy (`specialty-axis-extension-data-science-operations-strategy-2026-05`).
- **Level**: IC vs leadership; voice and scope. `rules/levels/`.
- **Work-state**: the state of what the work delivers (a job: its deliverables, never its department; an entry: the work it describes). `rules/work-states/`. Values: greenfield, scaling, mature, turnaround, post-merger-integration, divestiture, pivot. Changed from "operating state of the work environment" (user, 2026-11-12): the classifier set greenfield aside because a department existed (APP-009, APP-023 and others) while inventory tags judged the deliverable, so job and entry tags compared different things.

Industry/Specialty replaces the old Domain axis. Axes are independent files; overrides only where axes genuinely interact. Partial matches score through each value's adjacency map.

#### dual-orientation-asymmetric-authority
A role may map to two orientations. Primary governs most surfaces; secondary gets bounded, explicitly scoped slots, never the same surface.
- Confirming a secondary (2026-11-11): an exclusion that names the headline deliverable and routes to the chosen primary bars that value as primary only, not as secondary; otherwise it would block every adjacent pair (APP-024).
- CV: the old quota (secondary in 2-3 achievements, summary primary-only) is superseded (user, 2026-11-12, CV rebuild decision 1b). The job's needs pick CV content whatever its orientation; the secondary orientation only shapes wording (`cv_edit_principles.md` principles 1 and 3). The planned `cv_dual_orientation_composition.md` is not needed.

#### inventory-entry-multi-value-orientation-2026-05
EX/PR entries may carry `Orientation: <primary> | <secondary>`, same asymmetric authority as above.
- Each value must be substantiated by its orientation file; use only when the work truly carries both shapes, not to hedge.
- Retrieval: each value triggers its own tag pull; single-tagging dual-shape work causes misses.
Refs: `dual-orientation-asymmetric-authority`, `cv-targeted-retrieval-architecture-2026-05`, `cv-targeted-hybrid-retrieval`.

#### level-axis-two-buckets
IC and leadership only; expansion via `level_builder`. Level files are deliverable-agnostic.

**Level is judged by where the work lands, not by verb strength (user, 2026-11-05).** Work spanning a major unit or several functions is organizational scope even when decisions sit above the role; "support", "advance", "contribute", "partner" imply no level. Recruiter and portal messages reach the axis-classifier, since they can carry level signals the JD lacks. Why: APP-027 was classified IC on its verbs though its scope was global R&D and the portal said director level; misleveling builds a CV likely to be screened out. Earlier (2026-10-16): silence on direct reports does not decide level; leadership wins when both tests are met; owning function-wide platforms or standards is organizational scope. Applied in `rules/levels/`, `axis-classifier.md`, role-intake Phase 6.
Refs: GitHub #51, `level-builder-design` (deferrals).

**Leadership tiers (2026-11-05, GitHub #51).** Level stays two-valued so classification stays robust; a leadership classification also records `- Tier:` (delivery-lead, function-lead, multi-function-head, executive), defined in `rules/levels/leadership.md` `### Tiers`. The classifier assigns it from scope, research and comms (title a weak hint); `role_intake_qc.py` I6 checks it; cv-targeted passes it to the writer. Chosen over separate level values (more mis-leveling) and over tier sections alone (writer would not know which applies). The four tiers are a research synthesis with no public pharma standard; the multi-function-head boundary is weakest. Test: `test_leadership_classification_carries_a_valid_tier`.

#### axes-composition-precedence
Each axis owns a CV surface:
- **Orientation**: section structure and emphasis; how summary claims are worded, never which claims (the role statement in `jd_needs.md` sets those; user, 2026-11-12).
- **Level**: voice, verbs, scope framing.
- **Specialty**: capability vocabulary and terminology.
- **Industry**: sector vocabulary and dialect.
- **Work-state**: achievement framing.

Orientation governs structure; the others govern content within it. The more specific axis wins on its surface: specialty terminology over industry vocabulary for capabilities; industry dialect over specialty terms for sector acronyms. This is default precedence, applied by one writer (`cv-architect.md`) with stakeholders split by concern, not by axis (2026-11-05).
Refs: `five-orthogonal-axes`, `cv-targeted-content-rules-from-axes`, `cross-axis-composition-mechanism` (deferrals), `cv-content-agent-architecture-2026-05`, `cv-targeted-candidate-advocate-2026-05`.

#### role-evaluation-axis-matching-protocol
- **Framing axes** (orientation, work-state, level): apply the file's Identity and Selection rule to the JD's deliverable, scope or state.
- **Vocabulary axes** (industry, specialty): match by overlap with the file's vocabulary sections.

Adjacent values are separated by Adjacency rules and JD context.
Refs: `axes-composition-precedence`, `five-orthogonal-axes`, `role-evaluation-orientation-selection-from-axes` (deferral).

#### specialty-axis-tagging-by-work-nature
Specialty tags reflect the work performed, not the title: an entry tags every specialty meaningfully present. Other axes tag by role context, since they describe role-level attributes that do not vary within a role. Why: titles are unreliable (Data Scientist, ML Engineer, Data Engineer overlap). Trades precision for recall; retrieval ranking recovers precision. Refined by `specialty-axis-training-as-specialty-work-2026-05`.
Refs: `experience-inventory-domain-scoping`, `five-orthogonal-axes`.

#### specialty-axis-training-as-specialty-work-2026-05
Training others on a specialty's content is that specialty's work (knowledge-transfer mode) when the trainer also practices the specialty in the role. Pure L&D delivery without that practice tags `people-leadership` (change leadership) only. Why: symmetry with authoring SOPs, already specialty-tagged; the qualifier keeps pure L&D out. Applied 2026-05: EX-185, 199, 200, 201 regained `people-leadership`; EX-016, 030, 189 gained `quality-compliance`; EX-183 `data-engineering`; EX-184 `people-leadership`; EX-188 `data-science`.
Refs: `specialty-axis-tagging-by-work-nature`, `specialty-axis-extension-data-science-operations-strategy-2026-05`, `rules/specialties/people-leadership.md`.

#### specialty-knowledge-transfer-section-applied-2026-05
All 7 specialty files carry `## Knowledge-transfer mode` between `## Terminology` and `## Adjacency`, with one identical bullet: training, curriculum and adoption coaching on "this specialty's capabilities, methods, tools, or artifacts" while practicing it. Why: taggers had no rule-file text to substantiate the training rule against. Generic wording tracks future vocabulary refreshes; its own section keeps the mode distinct and leaves room for later additions. Specialty only: other axes have no trainable content. `axes-file-schema` amended to match.
Refs: `specialty-axis-training-as-specialty-work-2026-05`, `axes-file-schema`, `rule-staleness-threshold`.

#### rl-allocation-field-schema-2026-05
RL records carry a required `Allocation: <percentage>%`: share of one FTE at its current (steady-state) value, default 100%. Partial roles: RL-008 20%, RL-012 20%, RL-013 80%, RL-016 10%. Cross-employer overlaps need not sum to 100% (freelance is additive); stacked same-employer titles report each role's allocation just before transition. Required on Background Roles too. Why: density math on raw tenure made partial roles look sparse; QC uses `effective FTE-months = tenure-months × Allocation/100`.
Refs: `experience-inventory-section-7-flat-records`, `design/inventory_builder_quality_checks.md`.

#### axes-file-schema
Body sections per axis (frontmatter: value and `last_researched`; `**Used by:**` header per `document-metadata-header-discipline`):
- **Industries:** Vocabulary, Dialect, Emphasis, Adjacency.
- **Specialties:** Capability vocabulary, Terminology, Knowledge-transfer mode, Adjacency.
- **Orientations:** Identity, Summary lead, Section emphasis, Adjacency.
- **Levels:** Identity, Voice, Verb vocabulary, Scope signals, Adjacency.
- **Work-states:** Identity, Achievement framing, Adjacency.

`## Adjacency` covers every non-self registry value exactly once (QC E1), in one of two forms:
- a substantive bullet `- **<sibling>**: <translation rule>.` where a translation rule exists;
- otherwise a line under the mandatory terminal `### Low or no adjacency` (`- <sibling>`; `_(none)_` when empty).
Why: full bullets for every sibling bloat as an axis grows and mostly say nothing; omission is ambiguous between "considered" and "forgotten".

Industries' `## Dialect` carries a mandatory `### Acronyms` catalog (one comma-separated paragraph, optionally split inherited vs domain-specific); voice prose stays above it, and `axis_qc.py` H2 uses the sub-heading as the catalog boundary. Per-section authoring guidance belongs to the builder skills.
Refs: `axes-composition-precedence`, `foundation-execution-order`, `adjacency-graph-fully-connected-rule-revisit` (closed).

#### skill-stability-loose-coupling
Skills reference rules by category/slug; a resolver script finds the file. No hard-coded paths in skill bodies.

#### retrieval-method-pure-tag-based
**Superseded by `cv-targeted-retrieval-architecture-2026-05`.** Was: retrieval by axis tags alone. Prototype tests on two JDs showed tag filtering dropped translatable entries (IC entries matching a leadership JD), so semantic matching became primary and tags moved to framing. Resolved `retrieval-method-for-discrete-elements`.

#### cv-targeted-retrieval-architecture-2026-05
**Superseded by `retrieval-architecture-2026-05`.** Was: a two-pass hybrid inside cv_targeted. Semantic ranking on Description text, plus tag pulls driven by the JD's matched axes (tags show what descriptions undersell), merged; tags used for ranking weight and framing, not filtering. Why: pure semantic beat tag-filter-plus-semantic on both test JDs (Insmed, AstraZeneca).
Refs: `competency-registry-runtime-value` (resolved here), `cv-targeted-hybrid-retrieval` (deferral), `role-evaluation-axis-matching-protocol`, `axes-composition-precedence`, `cv-targeted-content-rules-from-axes` (deferral).

#### interview-notes-architecture-2026-06
One per-application `interview_notes.md` replaces the old InterviewScratch + InterviewCompletion pair; the structured Q/A reconstruction layer is dropped. Raw notes plus a per-round debrief feed the follow-up skill.
- **Standalone skill** `interview-notes`: scaffolds the next round's section, with or without a prep run; pre-fills from session_log.md and interview_prep.md for confirmation.
- **Template + renderer.** `templates/interview_notes.md` holds the file, round and interviewer blocks as labeled fenced blocks; `scripts/notes_assemble.py` (`init` / `add-round`) parses them at run time.
- **One round per run, append and amend.** Section identity is `## <N>. <stage> | <YYYY-MM-DD>`, matched on stage + date. Stage labels are free text over a standard vocabulary matching session-log stage names. The script refuses duplicate headings and init-overwrite.
- **Questions in three tiers:** stage-matched prep section; carryover (unchecked earlier questions, held prep questions); user-supplied. Copied in full (live surface during the call).
- **Cue-card (2026-07-10).** The round block's `### Cue-card` (opener, lead framing, top concerns) is composed by interview-notes from the prep Appendix Emphasis; interview-notes is the SOLE writer of `interview_notes.md`.
- **Payload** is a one-shot JSON in scratch/, deleted on success, kept on failure.
- **No QC** (hand-written content). Frontmatter `created` only; `last_updated` would go stale under hand edits.
- **Debrief fields:** Impression, Interest level, Rough patches to address in follow-up, Personal connection threads, Next steps communicated, Aware I am pursuing other roles.
- **Numbering (2026-07-07).** `notes_assemble.py` derives the ordinal (existing rounds + 1), never renumbers. An optional trailing status (`[CANCELLED <date>]`, `[NO-SHOW]`) shows in outline; `interview_lifecycle.py cancel` writes it. Matching ignores number and status.
- **Reschedule history (2026-07-07):** an optional hand-filled `Schedule changes:` line, and a `Duration:` line (planned vs actual), since a moved round is round-scoped and no skill runs at reschedule time.
- **Impressions-forecast fields (2026-07-09):** `Format dynamic: scripted | conversational | shifted (when):`, and Duration must name the over/underrun's cause. The gate line was reworded 2026-11-05 (GitHub #64) to `Warmed up: did I relax and open up with them? when / what did it:` because the user could not tell what it asked; kept because the impressions forecast scores against it. Forecast design: `personal/operator/2026-07/impressions_2026-07.md`.
Refs: `preparation-screen-architecture-2026-06`, deferral `followup-session-log-round-coverage`.

#### preparation-screen-architecture-2026-06
Interview prep is two skills writing ONE per-application `interview_prep.md`: `preparation-screen` (recruiter screens) creates it; `preparation-interview` extends it (structure now per `preparation-interview-architecture-2026-07`).
- **The template is the structure authority**; `scripts/prep_qc.py` parses it at check time.
- **research.md is the research ledger.** Later skills append dated, attributed sections; prep cites the ledger. All research runs through the `prep-research` subagent, findings returned before any write.
- **Per-claim source markers (2026-11-05, GitHub #65):** `[3]` resolves to that section's numbered Sources list (per section, so a new source renumbers one section). Chosen over inline names, which make the reader hunt for the URL. No coverage check, to avoid marker noise.
- **Purpose-fit gap pass:** research is judged against the prep task's needs (comp, process intel, JD reference decode, interviewer context), never its age.
- **Confirm-not-trust:** every value from profile defaults or upstream artifacts is confirmed with the user before use.
- **Eligibility moves upstream:** gap-analysis Phase 2 confirms modality, travel, availability and posted comp, recording non-flags as "Confirmed, no conflict"; prep reads them.
- **QC split:** `prep_qc.py` mechanical (shared template rules in `_prep_checks.py` so both prep QCs enforce them identically); `qc-preparation-screen` judgment. Capped 3-iteration fix loop; provisional ship logs to `design/build_issues.md`.
- **Session log:** stage-scoped `## Interview: <stage>` sections, created when the stage begins; the stage label matches the `interview_notes.md` round label exactly.
Refs: `preparation-interview-architecture-2026-07`, `why-i-left-specifics-for-interview-prep` (resolved), GitHub #21, `gap-analysis-architecture-2026-05`.

#### followup-architecture-2026-06
Standalone `followup` skill (2026-06-26): drafts a short message from the round's debrief in `interview_notes.md`, writes `followup_<stage>_<date>.md`, keeps the session log current.
- **Lean:** no QC script or judgment agent; `templates/followup.md` holds structure and drafting rules (length, one debrief-sourced beat, optional conviction line, the standard guards). Add QC only if the artifact grows structure.
- **Drafts only; the user sends.** `sent: pending` until confirmed. Never writes `interview_notes.md`.
- **Session-log self-heal:** adds `Follow-up:`, updates `Outcome:`, and creates the stage section if no prep run did (resolves `followup-session-log-round-coverage`).
- **No introduce.py entry;** opens with intake (resolves the followup slice of `introduction-roster-ambiguous-skills`).
Refs: `interview-notes-architecture-2026-06`, `preparation-screen-architecture-2026-06`.

#### preparation-interview-architecture-2026-07
`preparation-interview` (hiring-manager, peer/team, executive rounds; 2026-07-02); `preparation-screen` migrated to the same architecture.
- **One cumulative doc.** A shared MAIN BODY (Company & Industry, Positioning & Approach, The Role, Fit and Gaps, Anticipated Questions, Question Bank, Concerns to Resolve, Compensation / Logistics) is refined across interviews, never duplicated. A thin per-interview APPENDIX block (purpose, interviewers, emphasis pointing INTO the main body) feeds the cue-card interview-notes writes.
- **One template,** `templates/interview_prep.md`, parsed by both prep QC scripts; headings with `<...>` tokens are patterns.
- **Interview type = audience x format.** Audience (hiring-manager, peer-team, executive, recruiter) has a rule file in `rules/interview-types/`; format (single, panel, presentation, technical) is a modifier. Presentation is handled by a separate skill (GitHub #44). Recruiter rounds (2026-11-05, GitHub #62): `preparation-screen` when the recruiter round comes first; after any post-screen round, `preparation-interview`, which owns the Appendix path.
- **Prepping before booking (2026-11-05, GitHub #63):** `Status: unscheduled` allows a blank date; a scheduled round without one fails. The first date goes through `session_log.py interview`; `reschedule` refuses an unscheduled round.
- **Confirm vs assume:** screen- or JD-sourced claims are written UNCONFIRMED; each decision-critical inference in The Role gets a confirmation question in the Question Bank. Bank entries are interviewer-agnostic; per-interview priority lives in the Appendix.
- **Prepare for flex:** the stated purpose can be wrong; behavioral and situational coverage stays in.
- **QC split:** `prep_interview_qc.py` mechanical; `qc-preparation-interview` judgment. In both prep judgment agents, `profile_updates_pending.md` counts as a traceability source (carry its hedges), and the candidate's own current-activity statements are exempt unless they assert a professional fact.
- **Lifecycle op:** `interview_lifecycle.py` (`reschedule` / `cancel`); cancellations are recorded and tagged, never deleted. Interviewer changes stay with the skill and interview-notes.
- **Artifact conventions (QC-enforced):** no em dashes; headings verbatim from the template, with content and coaching in bodies; frontmatter first; scannable bullets and spoken-cue arcs; italic-paren citations.
- **Conventions (2026-07-07, from the APP-006 review):** one weight-bearing element per bullet; no bold connector tokens joining list items; no build narration; single home per fact, cross-referenced by label; Company & Industry self-sufficient, not a pointer. Headings come from an allowed set (template headings plus Appendix blocks, per-question `###`, per-STAR `####` "Story X - <title>"); no coaching or citations in headings. The decision-rights map stays a flagged hypothesis; the walk-out crux lives in Concerns. Appendix blocks hold Purpose, Interviewer, Emphasis only. Question Bank in topical clusters, new questions as sub-labels (Q1b); priority items are marked "(P)" in the notes projection, which follows `appendix-priority-list-is-asking-order-2026-08`. Enforced by `prep_interview_qc.py` P6-P8, X3, W1/W2 (WARN severity) and `qc-preparation-interview` J13-J15.
- **Scheduling metadata has one home: the session log (2026-07-08).** Date, time, duration, medium, interviewers, schedule history and status live ONLY in the session-log `## Interview: <stage>` section, one fact per line; the field set is defined once in `templates/session_log.md` `## Interview section` and read by both prep QCs via `_util.interview_section_fields`. Why: the old one-line prose date field could not be updated safely, the lifecycle op's bold annotation failed the Appendix schema, and a date in the prep doc goes stale when the round moves. The prep doc carries none of it (Appendix headings `## <Audience> - <Interviewer(s)>`); the notes round keeps `Schedule changes:`, a `[CANCELLED]` tag and its frozen heading date. The lifecycle op touches session log and notes only; a recorded Outcome is never overwritten. Reschedule is optional (followup reconciles the date from the notes); `close-application` Phase 2b surfaces unresolved rounds. QC: X4 rejects dates or status in Appendix headings; `Interview date:` must be bare YYYY-MM-DD. Sections hold current state; `Schedule history:` is one rewritten line. A cross-file date-equality check was rejected: after a reschedule the notes date must differ.
Refs: `preparation-screen-architecture-2026-06`, `interview-notes-architecture-2026-06`, GitHub #44, `interview-prep-skill-build-notes` (resolved).

#### retrieval-architecture-2026-05
Retrieval is its own skill, run after role-intake, serving gap analysis, CV, interview prep and career brief. It writes `retrieval.md` in the application folder: scored references, never embedded content; consumers fetch entries via `scripts/profile_slice.py`.

**Inputs:** the critical requirements (in `jd_needs.md` since `requirements-in-jd-needs-2026-11`), the axis classification (session log), `jd.md`.

**Three passes, unioned:**
1. **Inventory semantic pass (LLM judgment, chunked).** Chunks by size (`split --inv-chunk-bytes`, default 22000, ID and payload only), each scored against the requirements; payload `EX-NNN: <Description + Impact>` (PR items per `pr-objective-elements-schema-2026-10`). Score 0-1 plus a one-line reason. Chunking avoids attention loss on long lists; the merge checks ID coverage.
2. **Inventory tag pull (deterministic).** Every entry matching any JD axis value exactly or by adjacency (one axis is enough), for broad recall.
3. **Theme semantic pass.** Each Signature Theme scored on `Core message` + `Proof point` + `Use when:`.

**Narratives, two signals:** included if `Linked Inventory:` names a manifest entry, and independently scored in byte-budgeted chunks (one call per chunk; per-narrative scorers were a token-cost regression, replaced 2026-07-14). Both signals reported.

**The manifest exposes raw signals; consumers derive tiers.** Per entry: semantic score; axis exact-match count (0-5); adjacency-weighted score (exact 1.0, adjacent 0.5 unless the axis file overrides); match evidence. Gap analysis and CV ask different questions, so one baked-in tier would force the same cuts on both.

**Scope:** inventory reference sections (education, certifications, training, technical experience, industry exposure) are not scored; `scripts/gap_context.py` copies them, and every manifest-listed entry and narrative whole, into the gap-detector's context and evidence files (2026-10-14, 2026-10-27). No score cutoff (`gap-detector-read-reduction`); a manifest ID with no profile entry stops the build, forcing a retrieval re-run. Positioning: Signature Themes only; other sections are loaded whole when needed.

**LLM judgment, not RAG:** the corpus is far below the scale where embeddings and a vector store pay off; judgment handles cross-domain phrasing better and has no stale-index risk. Scores may shift across model upgrades; retrieval is re-runnable.

Resolves deferrals `cv-targeted-hybrid-retrieval` and `axis-adjacency-weights-redefinition` (per-file Adjacency text stays authoritative).
Refs: `cv-targeted-retrieval-architecture-2026-05` (superseded), `role-intake-critical-requirements-extraction-2026-05`, `experience-inventory-domain-scoping`, `career-narratives-schema`, `axes-composition-precedence`.

#### retrieval-axis-multi-secondary-2026-07
The JD-side `secondary` in `retrieval_apply.py` accepts a string, list or null, and scoring unions primary and all secondaries. Why: the classifier can commit several secondaries (APP-018 Specialty had two), and the single slot silently dropped one. Backward compatible; contained to `retrieval_apply.py`, the only reader of the jd_axes JSON. Entry-side tags were already multi-value.
Refs: `retrieval-architecture-2026-05`, `axes-composition-precedence`.

#### retrieval-cross-chunk-calibration-2026-11
Each chunk has its own scorer, so scores drift between chunks (APP-027: near-identical entries differed 0.15-0.40, enough to move an entry from rank ~95 to the top 15). Every chunk of a multi-chunk corpus also scores shared anchors; `retrieval_score_merge.py` maps each chunk onto the anchors' consensus by a Theil-Sen fit and records before/after disagreement and leave-one-out stability in the manifest's Calibration line (QC R9).
- **Anchors come from a scored seed chunk** (an even sample of the corpus), taken at evenly spaced scores and added unlabeled to every other chunk. Pre-scoring proxies were rejected: axis tags spanned too little, word overlap bunches low on atypical roles, embeddings add a dependency or send the profile out.
- **10 inventory anchors, 3 narrative:** smaller subsets moved scores more on APP-027.
- APP-027: disagreement 0.043 before, 0.027 after; proven on synthetic drift in `tests/run_tests.py`. `max_post_residual` 0.08 and `min_anchor_span` 0.2 are provisional, from one run.
Refs: `retrieval-architecture-2026-05`, `design/retrieval_calibration_plan.md`.

#### de-emphasize-step-removed-2026-10
Gap analysis no longer builds a de-emphasize list (script, agent, config and artifact section removed). Why: the CV writer already ranks by retrieval score, the list was mostly ignored (5 of 18 CVs cited listed entries), and its input outgrew the agent's read limit (#60). Its one unique use, holding back an entry that sends a bad signal (a job-search tool signals job hunting), moved to the CV: `cv-architect` holds such entries back and logs them in `drafting_plan.md`; `hiring-manager` checks drafts for them, since the harm is in the employer's reading. The advocate may still argue one is undersold. Old artifacts keep their sections.
Refs: `de-emphasize-prefilter-2026-07`, `de-emphasize-cited-evidence-filter-2026-06` (both superseded), `gap-analysis-architecture-2026-05`, `cv-targeted-candidate-advocate-2026-05`.

#### de-emphasize-prefilter-2026-07
**Superseded by `de-emphasize-step-removed-2026-10`.** Was: a script applied the two lookup conditions (not cited as evidence, axis distance) and the agent judged only dilution.
Refs: `gap-analysis-architecture-2026-05`, `de-emphasize-cited-evidence-filter-2026-06`, `qc-mechanical-script-retrofit-2026-07`.

#### qc-mechanical-script-retrofit-2026-07
The three 2026-05 pipeline QC agents ran every check by LLM, re-reading full inputs each iteration. Retrofit 2026-07-14 to script plus judgment agent:
- `retrieval_qc.py` replaces qc-retrieval (all its checks were mechanical; agent retired).
- `gap_qc.py` owns gap-analysis mechanical checks; `qc-gap-analysis` judges Notes substance from the artifact only.
- `role_intake_qc.py` owns role-intake mechanical checks; `qc-role-intake` keeps judgment. Axis-line parsers accept plain and bold labels.
Refs: `qc-h2-mechanical-script-check-2026-05`, `retrieval-architecture-2026-05`, `gap-analysis-architecture-2026-05`, `role-intake-architecture`.

#### arc-composition-for-high-impact-roles
Atomic entries serve retrieval; roles needing enterprise-scope proof need arcs. Narratives (ST-NNN with Linked Inventory) are the composition unit there: the arc anchors the achievement, atomic EX entries are evidence beneath it. CV: when the JD's deliverable is enterprise or cross-functional program scope, check narratives for arcs before composing bullets. Gap analysis: judge coverage at arc level first. Why: atomic bullets read as a list of improvements, not a transformation, and undersell scope.
Refs: `cv-targeted-retrieval-architecture-2026-05`, `career-narratives-schema`, `role-evaluation-and-cv-targeted-separate`.

#### level-on-entries-effective-level
Level lives only on EX/PR entries (effective level), capturing work above title level. RL Level was removed once every entry carried its own; it was never read in retrieval. Reintroduce only if a builder needs role-level defaulting.

#### cv-section-structure-professional-vs-earlier-roles
Two experience sections: **Professional Experience** (roles within ~10 years, plus older roles that close an otherwise open critical-requirement gap) and **Earlier Professional Roles** (`Company | Title | Dates` lines). The operational rules live only in `rules/cv/cv-structure.md` **Earlier Professional Roles**, to avoid drift.
- **Relevance source:** whether an older role closes a gap, or a recent role is related versus included for timeline continuity, comes from the retrieval and gap-analysis signal for the application, not a fresh CV judgment.
- **Traceability:** every claim traces to an EX entry or RL record; elevated framing only where the entry supports it. Claims that cannot be defended in interview are liabilities.
Refs: `rules/cv/cv-structure.md`, `arc-composition-for-high-impact-roles`, `cv-targeted-retrieval-architecture-2026-05`, `cv-content-structure-decisions-2026-05`.

#### cv-independent-project-placement-2026-06
Independent project work goes in **Selected Projects** (after Professional Experience), never as a role in Professional Experience, however recent. A role record with only PR content is project work. Inclusion stays relevance-gated; this governs placement. A short experience gap is preferred to elevating project work above the role history. Trigger: APP-013 led with RL-021. Enforced: `cv-structure.md` **Work-output sections**; `cv_qc.py` C6 fails a PR entry cited inside Professional Experience.
Refs: `cv-section-structure-professional-vs-earlier-roles`, `rules/cv/cv-structure.md`, `cv-content-qc-scope-2026-05`.

#### cv-qc-role-title-presence-2026-06
Every Professional Experience company block carries its role title(s) (`cv-structure.md` hard rule). `cv_qc.py` C7 fails a block whose bullets come before any bold title line; Selected Projects entries are exempt. Trigger: APP-013, three roles compressed to scope lines without titles.
Refs: `rules/cv/cv-structure.md`, `cv-content-qc-scope-2026-05`, `cv-independent-project-placement-2026-06`.

### Profile Documents (Schemas)

#### knowledge-document-roster
Four documents: `user-info`, `inventory`, `narratives`, `positioning`. `Questions_Library` eliminated.

#### knowledge-to-profile-rename-2026-05
`personal/knowledge/` became `personal/profile/`, and the documents became `inventory.md`, `narratives.md`, `positioning.md`, `user-info.md` ("profile documents"); builders and scaffolding renamed to match (`profile_update`, `profile-builder`, `support/profile_repo_scaffolding/`). Why: "Experience_Inventory" no longer fit a ten-section file, the Title_Case names broke `file-and-folder-naming`, and "knowledge" described nothing. `user-info` is kebab-cased as one compound field. Decision slugs containing "knowledge" stay as immutable identifiers.
Refs: `inventory-section-8-rl-grouping-2026-05`, `file-and-folder-naming`, `adr-naming`, `knowledge-document-roster`.

#### user-info-rename-and-schema
`Contact_Info.md` became `user-info.md`, the source of truth for the name (removed from `personal/config.yaml`). No Usage Notes (`data-only-discipline`); `**Used by:**` header; scaffold placeholders like `[Your Name]`. Holds durable personal data; per-application items live in application files.

Sections (revised 2026-05-04):
- **Identity:** Name (required), Preferred Name, Pronouns, Name Pronunciation.
- **Location:** City, State / Region, Country, Time Zone (scheduling and send timing).
- **Contact:** Email and Phone as labeled multi-value lists (Primary, Work, Mobile).
- **Online Presence:** `Profiles:` (LinkedIn, GitHub, ORCID...) and `Websites:` lists; the CV picks LinkedIn and GitHub by label.
- **Languages:** `Language — proficiency` bullets.
- **Work Authorization:** Status, Sponsorship Required (Y/N).
- **Geographic Preferences:** Modality Preference, Willing to Relocate. Travel excluded: case by case.
- **Exclusions:** industries or company types not considered (hard filter).
- Excluded: Availability and Compensation, which change too often; they live in application files. Sensitive fields are acceptable since `personal/` is gitignored.

**Parsing: structure for natural human typing; the parser absorbs the variation.** `## Section`; single value `**Field:** value`; multi-value `**Field:**` plus `- ...` bullets. Email/Phone `- Label: value` (separators `:`, ` - `, ` — ` all accepted); Profiles and Websites are bare URLs, platform detected from the domain (a label is tolerated); Languages and Exclusions are free text. Empty markers `none`, `(none)`, `*(none)*`, `n/a` or blank all mean null. `[bracketed]` text is unfilled and warns at use. The tolerant-parser principle applies to every profile document.

#### career-narratives-schema
Narratives serve interview prep first; CV and gap analysis use them for framing depth via inventory links. Not a primary CV retrieval anchor.
- IDs: `ST-NNN` stories, `DC-NNN` decisions.
- Fields: ID, Role (`RL-NNN`, multi-value; replaced the free-text Era, 2026-05-12), Framework, Linked Inventory (required, multi-value). Added / Last Used dropped (`provenance-stamps-dropped-2026-07`).
- Dropped: Purpose (no content scope or consumer); Tags (mixed several axes; drift risk). No per-entry axis fields: a narrative inherits its linked entries' axes at use.
- `Linked Inventory:` is the retrieval anchor. Linkage is one-way, narrative to inventory: the inventory is far larger, so back-references would mean many edits and mostly empty fields.
- Framework: stories `story_personal`; decisions `decision_personal` (relabeled from `decision_adr` by `narratives-framework-files-restored-2026-07`).
- Migration: "Who Pushed Back" became "Resistance" (includes non-person resistance: time, skill, technology); "What I'd Own Differently" dropped; empty subsections say `Not applicable`. APPENDIX and Tag Taxonomy removed; framework definitions live in `rules/narratives/`.
- A validator checking Linked Inventory IDs against the inventory is deferred to the builder.
Refs: `maintained-by-metadata-field` (deferral), `competency-field-and-registry-removed-2026-05`, `cv-targeted-retrieval-architecture-2026-05`.

#### positioning-schema
- Cut: Competencies and Role-Targeted Accomplishments (CV and gap analysis read the inventory).
- Kept: Positioning Statement + Focus Bullets, Core Philosophy, Signature Themes (after Core Philosophy; IDs `TH-NNN`, `Linked Stories:` field), What Makes Me Unique, Industry Trajectory, Elevator Statement, LinkedIn About Me, Why I Chose to Leave BioMarin. "Last Revised" stays as plain text.
- Moved: Customization Instructions to `career-brief`; Recruiter Pitch Template to `templates/recruiter_pitch_template.md`. APPENDIX removed.
- **Amended 2026-06-11 (user):** Why I Left keeps "The layer beneath (when probed for specifics)" and its Avoid guard in positioning.md, reversing their move to interview prep. Prep is the `preparation-screen` / `preparation-interview` family.

#### experience-inventory-domain-scoping
Every EX/PR entry carries `Industry:` and `Specialty:` (multi-value, pipe-delimited), validated against the registries; no document-level domain. Specialty required; Industry optional (`industry-axis-is-a-matching-vocabulary-2026-08`). Reference sections are untagged.

#### experience-inventory-entry-types
`EX-NNN` (employment), `PR-NNN` (independent and volunteer). New categories add a prefix as needed. Both reference their role via `Role: RL-NNN` (`pr-role-reference-2026-07`); PR's shape per `pr-objective-elements-schema-2026-10`.

#### experience-inventory-section-6-rename
"Therapeutic Area and Domain Exposure" became "Industry Exposure Profile", with `### Sub-section` headings instead of bold lines. The named sub-sections are this user's content, not schema (`industry-exposure-categories-user-defined-2026-07`).

#### industry-exposure-categories-user-defined-2026-07
The schema defines only the Industry Exposure Profile heading and its mechanism (`### <Category>` then flat item lines); each user's categories fit their industry. Why (2026-07-16, generalizing for other users): nothing consumes the sub-section names. The builder derives the categories from the user's artifacts and industry pack.
Refs: `experience-inventory-section-6-rename`, `experience-inventory-tagging-granularity`, GitHub #27, `feedback_design_for_generalization`.

#### experience-inventory-section-1-structured-fields
Education entries: Degree, Discipline, Institution, Start Date, End Date (YYYY); no honors or GPA. Untagged reference content; fields give the renderer reliable handles (comma parsing broke on disciplines with commas).
Refs: `experience-inventory-tagging-granularity`.

#### experience-inventory-section-2-structured-fields
Certifications: Certification, Issuer, Date Earned, Expiration Date (optional), Status (Active | Inactive); YYYY dates. Untagged; blank fields allowed, built for other users' expiring certs.
Refs: `experience-inventory-tagging-granularity`, `feedback_design_for_generalization`.

#### experience-inventory-section-3-structured-fields
Affiliations: Affiliation, Role (Member through Board, Officer, Committee Chair), Start Date, End Date, Status; YYYY dates. Untagged.
Refs: `experience-inventory-tagging-granularity`, `feedback_design_for_generalization`.

#### experience-inventory-section-4-restructure
Professional Training: Completed and In Progress sub-sections (the split is the status). Fields: Training, Provider, Format (optional: Online | In-Person | Hybrid), Start Date, End Date (YYYY-MM). Untagged.
Refs: `experience-inventory-tagging-granularity`, `feedback_design_for_generalization`.

#### experience-inventory-section-5-restructure
Technical Experience has three sub-sections: Programming, Data & Analytics (with its own categories); Office & Collaboration; Clinical Application Systems.
- **Tools only:** named tools, products, libraries and platforms. Methods, capabilities and scope descriptors belong in entries.
- **Flat list,** one tool per comma-separated token; sub-products listed separately (Git, GitHub); acronym expansions allowed (both forms appear in JDs); no versions. Generic categories (ePRO platforms) only where no named platform exists.
Refs: `feedback_design_for_generalization`.

#### experience-inventory-section-7-flat-records
Role records are flat and self-contained, with company as a field and stable ID `RL-NNN`. Entries reference them by `Role: RL-NNN` (`inventory-role-rl-reference-applied-2026-05`); RL Title and Company are canonical, so a rebrand is one edit. `Type:` is `Direct | Contract | Freelance | Military | Independent`; Independent (2026-05-12) is self-directed work with no employer (`Company: Independent`, the Title tells them apart), unlike Freelance, which is paid client work.

#### experience-inventory-section-ordering
**Superseded by `inventory-section-denumbering-and-reorder-2026-07`.**

#### experience-inventory-tagging-granularity
Reference sections are addressable by sub-section heading; no per-item tags.

#### inventory-section-8-rl-grouping-2026-05
"All Tasks Performed" became "Experience Entries", grouped by one `### RL-NNN` sub-heading per role (ID only, for rebrand resilience), in role-history order (within-role order per `ex-topic-groups-2026-10`). Why: the old topical sub-headings had no assignment or naming rule and mapped to no axis; tags carry classification, and retrieval reads fields, not position. ID matching uses anchored line patterns (`^ID:`, `^Role:`, `^### `, `^Linked Inventory:`), never bare substrings. The Background Roles block was removed (its roles already had records); `Experience Entries: None` on those RL records exempts them from completeness QC. Closes `inventory-section-8-subsection-reassignment`.
Refs: `inventory-role-rl-reference-applied-2026-05`, `inventory-entry-multi-value-orientation-2026-05`, `cv-targeted-retrieval-architecture-2026-05`, `competency-field-and-registry-removed-2026-05`, `experience-inventory-section-7-flat-records`, `design/inventory_builder_quality_checks.md`, `design/narratives_builder_quality_checks.md`.

#### inventory-external-visibility-sections-2026-07
Adds external visibility (publications, speaking, recognition, service):
- **Publications (`PB-NNN`) and Presentations (`PS-NNN`)** as separate sections, split written vs delivered, since their fields differ and prefixes keep IDs self-describing. A `Type:` field carries finer kinds; the CV may merge them. Both are axis-tagged and scored like EX/PR, because JDs in this industry ask for visibility.
- **Awards & Honors (`AW-NNN`):** reference content, not scored, since the recognized work is already an entry; optional `Recognizes: EX-NNN` lets the CV pull it with that entry.
- **Professional Affiliations also carries active service** (committees, advisory boards, peer review), distinguished by its `Role` field rather than sub-headings, since a committee chair is both member and servant.
- **Empty sections are scaffolded** with `Entries: None`, so gap analysis can confirm a demanded item is absent without asking.
- Scripts: PB/PS join the retrieval scan and `profile_slice.py`; AW joins ID fetch only.
- Rejected as sections: patents, grants, teaching, languages (academic-CV furniture here, or better as EX entries).
- Placement per `inventory-section-denumbering-and-reorder-2026-07`.
Refs: `experience-inventory-entry-types`, `experience-inventory-section-3-structured-fields`, `inventory-section-8-rl-grouping-2026-05`, `education-citable-ids-2026-06`, `retrieval-architecture-2026-05`.

#### inventory-pb-ps-aw-entry-schemas-2026-07
Minimum lines per entry: optional fields are omitted when empty, and every field names its consumer.
- **PB:** ID, Title, Type (`peer-reviewed article | published abstract | white paper | industry article`), Venue, Authors, Published (YYYY-MM), Industry, Specialty, Description. Optional: Link, `Role: RL-NNN`, Orientation, Impact, `Status: In Press`.
- **PS:** ID, Title, Type (`conference talk | keynote | panel | poster | webinar | podcast | media interview`), Event, Location (or `Virtual`), Delivered (YYYY-MM), Industry, Specialty, Description. Optional: Presenters (co-presented only), Link, Role, Orientation, Impact.
- **AW:** ID, Award, Issuer, Date (YYYY). Optional: `Recognizes: EX-NNN`, Description. No axis tags.
- PB/PS: Industry and Specialty required, Orientation optional, Level and Work-state omitted (a talk has no honest seniority or operating state). Payload: Description plus Impact.
- Eligibility, enforced when adding: PB accepted or later; PS delivered. No Status field.
- `Last Used` was unread everywhere; dropped repo-wide (`provenance-stamps-dropped-2026-07`).
Refs: `inventory-external-visibility-sections-2026-07`, `experience-inventory-section-2-structured-fields`, `retrieval-architecture-2026-05`, `last-used-stamping`.

#### inventory-section-denumbering-and-reorder-2026-07
- **No section numbers:** the heading text is the identifier. Numbers went stale on every insert and invited number anchors in code. The ToC conveys order.
- **Three clusters:** Work (Employment & Role History, Experience Entries, Independent & Volunteer Projects, Industry Exposure Profile, Technical Experience); Credentials (Education, Professional Training, Professional Certifications); Professional standing (Professional Affiliations, Publications, Presentations, Awards & Honors). Every new section gets an obvious place.
- `retrieval_payload.py`'s one number anchor was re-anchored on heading text (a miss would silently drop company data). Live prose refers to sections by name; old decision entries keep their numbers.

Supersedes `experience-inventory-section-ordering`.
Refs: `inventory-external-visibility-sections-2026-07`, `experience-inventory-tagging-granularity`.

#### education-coursework-field-2026-07
Academic Coursework Detail is retired; its content moves to an optional multi-line `Coursework:` field on the owning Education entry (indented `Category: items` lines). Why: nothing read the standalone section, though its content once closed a gap (APP-001); on ED entries the gap-detector and the CV's Education block already read it.
Refs: `inventory-section-denumbering-and-reorder-2026-07`, `education-citable-ids-2026-06`, `inventory-pb-ps-aw-entry-schemas-2026-07`.

#### industry-axis-is-a-matching-vocabulary-2026-08
`Industry` is optional on EX/PR and omitted when the work's industry is not in the registry.
- **The registry is target-side:** it lists industries the candidate applies into. Self-directed work, or work for an industry the candidate does not target, can never honestly match, so the field is left out.
- **Alternatives rejected:** an invented value (`independent`, then on all 13 PR entries) breaks axis validation; blanket adjacency for it would corrupt what adjacency means; widening the registry turns a matching vocabulary into a work history; multi-valuing claims industries where the work was not done.
- **No scoring change:** an unmatched axis scores 0 but does not exclude the entry (inclusion is a union of the semantic pass and any axis match), so such work still surfaces and correctly ranks below directly relevant work.
- The real industry may go in `Context:`. Applied 2026-08-24 (13 lines removed); a missing field parses like an unmatched one. Same reasoning as omitting Level and Work-state on PB/PS.
Refs: `inventory-entry-structure-applied`, `industry-value-granularity`, `retrieval-architecture-2026-05`, `inventory-pb-ps-aw-entry-schemas-2026-07`, `templates/inventory.md`.

#### narratives-placeholder-convention-2026-07
A missing narrative gets a placeholder block: H2 title ending `(placeholder)`, no `ID:` and no `Linked Inventory:` (the parser skips ID-less blocks, so it stays out of retrieval). Fields: `Placeholder:`, `Gap:` (the demand, with application evidence), `Sought:` (material to capture), `Source:`. To fill: assign an ID, write the framework sections, add links, update the ToC. Placeholders are deposit targets for gap analysis and prep, and exempt from builder QC. First: "Executive Persuasion Story" (demanded in 8 of 14 applications, 2026-07-13).
Refs: `career-narratives-schema`.

#### narratives-placement
`rules/narratives/` holds five files: `decision_adr`, `decision_personal`, `story_atola`, `story_star`, `story_personal`. Implemented by `narratives-framework-files-restored-2026-07`.

#### narratives-framework-files-restored-2026-07
The five framework files were recovered from the prior repo and reconciled to `career-narratives-schema` (metadata block, migration ops, `Not applicable` convention, no em dashes). They had never been moved when the APPENDIX was removed, leaving every `Framework:` value dangling. The 5 DC entries were relabeled `decision_adr` to `decision_personal`: their bodies follow the personal format, and ADR keeps its standard meaning. No script reads Framework, so the relabel was metadata only.
Refs: `career-narratives-schema`, `narratives-placement`, `design/narratives_builder_quality_checks.md`.

#### tag-taxonomy
`rules/tags.yaml` holds only global vocabularies (Role Level, Purpose). Specialty capability vocabulary lives in each specialty file; orientations in `rules/orientations/`; registries in `rules/industries/registry.md` and `rules/specialties/registry.md`. The competency registry was removed (`competency-field-and-registry-removed-2026-05`).

#### initial-industry-pack-content-design
`rules/industries/pharma.md` was researched against practitioner sources (FDA, ICH, ACRP, hiring keyword surveys) and is the worked example; later packs are built by `industry_builder`.
Refs: `design/axis_research_notes.md`, `foundation-execution-order`, `five-orthogonal-axes`.

#### initial-specialty-pack-content-design
Five specialty packs (clinical-operations, data-engineering, ai-engineering, quality-compliance, people-leadership) researched against practitioner sources; two added by `specialty-axis-extension-data-science-operations-strategy-2026-05`. Refresh via `specialty_builder`.
Refs: `design/axis_research_notes.md`, `foundation-execution-order`, `five-orthogonal-axes`, `tag-taxonomy`.

#### specialty-axis-extension-data-science-operations-strategy-2026-05
Specialty axis extended from 5 to 7:
- `data-science`: statistical programming, quantitative methods, applied analysis, analytic applications, research-mode modeling.
- `operations-strategy`: operating-model design, capability strategy and roadmaps, process architecture, technology and vendor strategy, transformation design.
Why: that work had defaulted to `clinical-operations` or `people-leadership`, diluting both. Both terms checked against practitioner usage (2026-05). Adjacency made bidirectional across all 7; `people-leadership` org design narrowed to "from the people-management lens"; `ai-engineering` qualified as production services. A `## Boundary rules` section was tried and dropped: it duplicated Adjacency and would not scale. Resolves `people-leadership-scope-or-new-strategy-specialty`; closes `regulated-industry-cross-specialty-adjacency`.
Refs: `axes-file-schema`, `initial-specialty-pack-content-design`, `specialty-axis-tagging-by-work-nature`, `experience-inventory-domain-scoping`, `five-orthogonal-axes`.

#### outcome-folded-into-impact
The `Outcome:` field was removed; its value type (Capability Building, Risk Reduction, Quality Improvement, Efficiency Gain, Cost Savings, Scalability/Growth Enablement) became a prefix: `Impact: <value-type>: <prose>` or bare `Impact: <value-type>`. Why: only 64% coverage and no consumer; the prefix stays grep-extractable. Supersedes `field-rename-outcome-purpose`. For PR, superseded by `pr-objective-elements-schema-2026-10`.
Refs: `inventory-entry-structure-applied`, `inventory-field-drift-cleanup` (deferral), `cv-targeted-content-rules-from-axes` (deferral).

#### competency-field-and-registry
**Superseded (finally by `competency-field-and-registry-removed-2026-05`).** Was: `Capability:` renamed `Competency:` with a controlled registry, to avoid colliding with specialty Capability vocabulary.
Refs: `tag-taxonomy`, `inventory-entry-structure-applied`, `competency-registry-bottom-up-redesign-2026-05`.

#### competency-registry-bottom-up-redesign-2026-05
**Superseded.** Was: a 31-term registry extracted bottom-up from the inventory. It over-fit the user's own work, which led to `competency-registry-activity-level-redesign-2026-05`.
Refs: `competency-field-and-registry`.

#### competency-retagging-applied-2026-05
**Superseded by `competency-field-and-registry-removed-2026-05`.** All 197 entries were retagged against the 36-term registry; retrieval tests then showed semantic-only matching wins. The work confirmed the competency field overlapped Specialty.
Refs: `competency-registry-activity-level-redesign-2026-05`, `competency-registry-runtime-value` (resolved), `inventory-section-8-subsection-reassignment` (deferral).

#### inventory-role-rl-reference-applied-2026-05
EX `Title:` and `Company:` collapsed into `Role: RL-NNN`; the RL record is canonical, so a rebrand is one edit instead of 192. Reconciliation adopted the operational titles: RL-017 `Sr. Data Scientist, Data Management Sciences`; RL-012 `Central Statistical Monitoring Deployment Lead`. The compound Amgen title split 7 entries to RL-011 and 3 to RL-013 (EX-088, 089, 091). PR followed later (`pr-role-reference-2026-07`).
Refs: `experience-inventory-section-7-flat-records`, `inventory-entry-structure-applied`.

#### competency-field-and-registry-removed-2026-05
The `Competency:` field and `rules/competencies/` were removed. Why: once tags became composition data rather than a retrieval filter, the five axes covered framing and ranking, and three registry attempts (16, 31, 36 terms) either over-fit the inventory or duplicated Specialty. Supersedes `competency-field-and-registry`, `competency-registry-bottom-up-redesign-2026-05`, `competency-registry-activity-level-redesign-2026-05`, `competency-retagging-applied-2026-05`.
Refs: `cv-targeted-retrieval-architecture-2026-05`, `inventory-entry-structure-applied`, `tag-taxonomy`, `competency-registry-runtime-value` (resolved).

#### competency-registry-activity-level-redesign-2026-05
**Superseded by `competency-field-and-registry-removed-2026-05`.** Was: a 36-term top-down activity taxonomy, industry- and specialty-agnostic, tested by whether "looking for someone with __ experience" reads as a real ask in any industry.
Refs: `competency-registry-bottom-up-redesign-2026-05`, `competency-field-and-registry`, `tag-taxonomy`, `inventory-entry-structure-applied`, `competency-retagging-step-5` (deferral), `inventory-section-8-subsection-reassignment` (deferral), `cv-targeted-content-rules-from-axes` (deferral).

#### knowledge-document-scaffolding
`support/` holds scaffolding the user copies into their private personal repo; the career repo never holds personal data. Scaffolded: `user-info.md`, `README.md`, `SETUP.md`, `.gitignore`. Inventory, narratives and positioning are built by skills.
Refs: GitHub #37.

#### questions-library-eliminated
The question library drifted to per-application questions; eliminated. Questions live in the application folder.
Refs: `questions-library-deletion` (deferral).

#### knowledge-doc-update-mechanism-hand-edit
Profile documents are hand-edited; builders become refresh tools only if refresh demand recurs. Mechanical sub-tasks may use one-off scripts, deleted after apply. Resolves `knowledge-doc-update-mechanism`.

#### inventory-entry-structure-applied
EX entries, in order: ID, Role, Industry, Specialty, Orientation, Level, Work-state, Description, Impact, Context. Description is the action, Impact the result (sparse; optional value-type prefix per `outcome-folded-into-impact`), Context the situation (sparse). The RL record holds title and company. PR shape per `pr-objective-elements-schema-2026-10`; PR's `Company:` is only a fallback for a project with no role record (`pr-role-reference-2026-07`). Competency, Added and Last Used are gone.
Refs: `experience-inventory-domain-scoping`, `experience-inventory-entry-types`, `impact-field-semantics-2026-05`, `inventory-role-rl-reference-applied-2026-05`, `inventory-field-drift-cleanup` (deferral).

#### pr-role-reference-2026-07
PR entries reference their role via `Role: RL-NNN` like EX (all 13 to RL-021), and RL-021's section back-pointer is deleted. Why: the original premise, that projects have no role record, became false when `Type: Independent` created RL-021; the back-pointer was a patch that made per-RL completeness need a special case. Now `Entries: None` means only intentional absence, and completeness is one uniform scan. `Company:` stays as a fallback for a project with no role record (never both), for other users. Verified behavior-neutral: every PR still resolves to `Independent`; the CV path is untouched.
Refs: `inventory-entry-structure-applied`, `inventory-role-rl-reference-applied-2026-05`, `experience-inventory-entry-types`, `inventory-section-8-rl-grouping-2026-05`, `inventory-external-visibility-sections-2026-07`, `feedback_design_for_generalization`.

#### impact-field-semantics-2026-05
Refines `outcome-folded-into-impact` for EX (PR per `pr-objective-elements-schema-2026-10`).
- **Prefix** may list several value types (`Impact: Capability Building, Risk Reduction: <prose>`).
- **Bare tag is the fallback** when there is no outcome beyond the Description; the Impact line is never dropped.
- **Impact prose is outcome only.** Move findings to Description or Context, patterns and attribution caveats to Context; drop purpose framing (the tag carries it), mechanism narratives (in Description) and restated purpose clauses.
- **Context:** cut granular counts, colorful restatement, implementation tactics and design defenses; keep prior state that makes the outcome legible, the constraint envelope, and load-bearing scope decisions.
- Realized outcomes wrongly placed in Description move to Impact.
Refs: `inventory-entry-structure-applied`, `design/inventory_builder_quality_checks.md`.

#### industry-value-granularity
Industry values: pharma, biotech, cro, med-device, eclinical, generics, diagnostics. Rule files for pharma, biotech, cro, med-device (researched 2026-04); eclinical registry-only (pharma adjacency covers it); generics and diagnostics deferred. Why distinct: GICS/NAICS separate pharma and biotech, and the submission pathway (NDA vs BLA) is CV signal; CROs are service-side with distinct hiring emphasis; med-device has its own regulatory framework.
Refs: `industry-files-full-enumeration`, `initial-industry-pack-content-design`.

#### industry-files-full-enumeration
Each industry file lists its full vocabulary; no "inherits from" shorthand, which broke overlap matching (a matcher reading one file misses inherited terms). Redundancy across files is the accepted cost; propagation tracked in GitHub #43.
Refs: `axes-file-schema`, `role-evaluation-axis-matching-protocol`, `industry-value-granularity`.

#### pr-objective-elements-schema-2026-10
Decided 2026-10-16; in force 2026-10-21 (plan: `design/pr_schema_plan.md`). PR entries no longer share the EX shape. Why: one project was spread across up to 8 EX-shaped entries repeating name, role and axes, with drifting free text and Impact lines that mostly restated descriptions (1 of 17 had an observed result).

**One block per objective:**
```
ID: PR-NNN
Project: {name}
Role: RL-NNN            (or Company: {employer}; never both)
Start Date / End Date: {YYYY-MM}
Industry: {value}       {optional}
Specialty / Orientation / Level / Work-state: {values}   (separate lines)
Objective: {one sentence}
Elements:
  - PR-NNN.01: {what it is}
    Outcome: {observed result}   {optional}
```
- A second objective gets a second block with the same `Project:`; such blocks agree on Role/Company, Orientation, Level, Work-state and dates (P14). New objective vs new element: could it stand on a CV alone?
- `Elements:` is one multi-line field. Element IDs `PR-NNN.NN` are stable, max+1, never reused; removed ones retire to `inventory-ret.md`, which `profile_slice.py` falls back to so a sent CV's citations still resolve.

**Writing rules:**
- Objective: one sentence of goal or problem; no methods, tools or status. Exploratory projects say so.
- Element: the technique and the problem it solves, in the field's standard terms (for retrieval and ATS); no benefit claims; one line unless too complex. Unbuilt work opens with Designed, Proposed or Planned.
- Outcome: observed results only, never padded.
- No Description, Impact, Context or value-type labels on PR (nothing read the labels).

**Retrieval** scores the Objective (`PR-NNN`) and each element (`PR-NNN.NN`) with the block's axes; element payload is project name, element text and Outcome. No top-N cut, so EX entries are not displaced.

**CV:** a project appears as its objective, framed for the role, with relevant elements folded in, never one bullet per element. A line citing an element also cites its objective; `cv_qc.py` enforces it. Every ID check accepts `.NN`, so a fabricated element fails.

**Parsing:** a shared core plus one module per entry type, so a PR change cannot break EX.

**Migration:** each project keeps its lowest PR ID; others retire to `inventory-ret.md` noting the absorbing block; narrative links repoint. Old artifacts keep old IDs.

**Project dates (user, 2026-11-13):** the project's own months, not its role's, since the CV orders projects newest first and shows each range.

Supersedes, for PR only: the Description/Impact/Context rules of `inventory-entry-structure-applied`, `impact-field-semantics-2026-05` and `outcome-folded-into-impact`; the "same field schema" clause of `experience-inventory-entry-types`; the PR half of the payload in `retrieval-architecture-2026-05`.
Refs: `pr-role-reference-2026-07`, `cv-independent-project-placement-2026-06`, `feedback_design_for_generalization`, `feedback_in_progress_projects_positive_framing`.

### Skills System

#### skill-registry-and-control-dissolved
No custom `skill_registry` or `control.md`: framework discovery and the slash-command picker; per-skill metadata in SKILL.md frontmatter.

#### role-evaluation-and-cv-targeted-separate
Kept distinct; shared inputs come from retrieval scripts. The gap analysis is the handoff artifact and a stopping point. "Application" is a data concept (folder), not a skill.

#### knowledge-update-collapse
One update skill with a mode parameter replaces `profile_update_adhoc` and `profile_update_inline`; a script fetches the relevant slice.

#### builders-axis-parity
One builder per axis, each wired to its research sub-agent.

#### builder-mode-parameter
`create` drafts a new rule file; `refresh` re-researches and redrafts an existing one through QC with auto-fix (`builder-refresh-qc-with-auto-fix-2026-05`). The user never picks the mode (`builder-state-derives-mode-2026-05`).
Refs: `builder-refresh-mechanics` (deferral).

#### research-sub-agents-roster
Research sub-agents in `.claude/agents/`, one per caller (role-intake's research agents, prep research, one per axis builder per `builder-research-agent-naming`).
Refs: `research-output-location-and-format` (deferral).

#### qc-organization
QC executors are sub-agents in `.claude/agents/`, called by skills, run in isolated context. Names `qc-<scope>-<aspect>`, all kebab (2026-05-14), same on spec and executor.

#### skill-authoring-template-library
Location: `engops/cheatsheets/skill-templates/`; first template `human-gated-workflow.md`.

#### workflow-communication-conventions
- **Introduction:** multi-activity skills run `scripts/display/introduce.py <skill>` (text in `introductions.yaml`, ends with "Ready?"); single-activity skills declare themselves in one sentence. Heuristic: if the name conveys the arc, brief.
- **Mid-flight narration:** before a tool call longer than a few seconds, say what and why in a clause; acknowledge on return.
- **Phase lead lines:** a one-line announce per phase, verbatim in SKILL.md. Since 2026-11-16 in role-intake and role-research, the phase title is a verb and object and the announce is "The next step is to" plus the title, because with one activity per phase the old lead line only restated the heading. Other skills keep lead lines until reviewed.
Refs: `introduce-py-implementation`, `introduction-roster-ambiguous-skills` (deferrals).

#### skill-description-no-next-skill-2026-12
A skill's frontmatter description says what the skill does, never which skill runs next; the next skill is named at hand-off, at the end of the run. A precondition ("Run after X") may stay. Decided by the user 2026-12-08: the next step clutters the description.
Refs: `workflow-communication-conventions`.

#### builder-research-agent-naming
Builder research agents are `<axis>-builder-research`, separate from role-intake's lighter `industry-research`, `company-research`, `role-research`; the name says who calls it.
Refs: `builders-axis-parity`, `research-sub-agents-roster`.

#### builder-adjacency-back-edge-handling
Creating a value file also drafts back-edge bullets into each sibling's Adjacency from the same research; they pass through the Phase 5 QC loop and `axis_apply.py create` writes them. No user approval gate (2026-11-05), as in refresh.
Refs: `builders-axis-parity`, `builder-refresh-qc-with-auto-fix-2026-05`.

#### builder-refresh-diff-presentation
**Superseded by `builder-refresh-qc-with-auto-fix-2026-05`.** Was: refresh changes approved one at a time by the user.
Refs: `builder-mode-parameter`, `builder-refresh-mechanics` (deferral).

#### builder-research-value-agnostic
Builder research agents work for any value in their axis with no value-specific hardcoding, so registry additions need no agent rework.
Refs: `builder-research-agent-naming`.

#### builder-sequencing-industry-first
`industry-builder` was built first and proven on `generics.md` and `diagnostics.md`, then replicated to the other four.
Refs: `builders-axis-parity`.

#### builder-refresh-qc-with-auto-fix-2026-05
Refresh runs mechanical checks with in-place fixes on a temp draft, then the QC subagent's judgment checks, up to 3 iterations; it ships clean or provisional with findings logged to `design/build_issues.md`. No per-change approval. `apply-refresh` overwrites the value file from the post-QC draft, so auto-fixes always reach disk; the reconciler's change list only feeds QC's I3 no-op check. Supersedes `builder-refresh-diff-presentation`.
Refs: `builder-mode-parameter`, `builders-axis-parity`.

#### builder-em-dash-judgment-not-regex-2026-05
Em-dash removal in axis files belongs to the QC subagent, not a regex: removing one usually means rewriting the sentence, and a naive pattern would corrupt `---` fences. Rule: judgment-grade text edits belong in the QC subagent.
Refs: `builders-axis-parity`.

#### builder-case-sensitivity-scope-2026-05
Scripts do not enforce display capitalization of axis values (CRO, IVD); A4 checks only the `- CV Framing Rules` title suffix. Rule: case-sensitive checks only where case carries meaning; acronyms cannot be derived from kebab keys.
Refs: `builders-axis-parity`.

#### builder-e1-all-non-self-2026-05
E1 requires one Adjacency bullet per non-self registry value in every state (file-backed, file-deferred, registry-only); back-edges are still drafted only into files that exist. Phase 1 passes every sibling as `{value, state, path}` so research covers them all.
Refs: `builders-axis-parity`, `builder-adjacency-back-edge-handling`.

#### builder-phase-3-registry-entry-output-2026-05
In create mode the drafter writes the value file and its one-line registry entry (`- **<value>** - <scope>. File: <value>.md.`); E1, G1 and G2 failures route back to the drafter. A deferred value's existing description is reused if it still fits.
Refs: `builders-axis-parity`, `builder-refresh-qc-with-auto-fix-2026-05`.

#### builder-required-inputs-fail-loud-2026-05
A missing mode-required input is an invocation error, not a skipped check (refresh needs `--changes`; create needs `--sibling-edits` and `--registry-entry`). A silent skip looked identical to a pass.
Refs: `builders-axis-parity`, `builder-refresh-qc-with-auto-fix-2026-05`.

#### builder-apply-step-structural-invariants-2026-05
`axis_apply.py create` re-runs structural checks after the QC loop, even on a provisional ship; a registry `File:` pointer naming the wrong file (G1) refuses the apply. Provisional is for content flaws a human can triage, not structural corruption every consumer would follow.
Refs: `builders-axis-parity`, `builder-refresh-qc-with-auto-fix-2026-05`, `builder-phase-3-registry-entry-output-2026-05`.

#### builder-script-owns-registry-parsing-2026-05
`axis_registry.py list <axis>` emits every registry entry as `{value, state, value_file_path}`; skills consume that instead of parsing the registry. Rule: where a script owns a format, callers use its parsed output, so there is one parser to keep current.
Refs: `builders-axis-parity`.

#### builder-plain-english-narration-2026-05
Every builder's user-facing status is plain English: no check IDs or implementation terms; only what the user needs to wait, decide or act. Technical detail goes to `design/build_issues.md`, deferrals and the skill files. Trigger: a Phase 5 summary in check IDs the user could not read (2026-05-18).
Refs: `builders-axis-parity`, `artifact-skill-qc-internal`.

#### builder-state-derives-mode-2026-05
Builders never ask for a mode: the registry state decides it (not in registry or file-deferred: create; file-backed: refresh; registry-only: refuse), and the user gets a yes/no ("No file exists yet for `<value>`. Want me to create one now?"). A mode token in the invocation is ignored. Rule: when state determines the only valid option, do not offer a choice.
Refs: `builders-axis-parity`, `builder-mode-parameter`, `builder-script-owns-registry-parsing-2026-05`.

#### builder-reconciler-adjacency-slice-2026-05
The create-mode reconciler gets each sibling's `## Adjacency` text (via `axis_registry.py slice`), not the file: the existing translation bullets are the right voice reference, and slicing bounds its context as axes grow. QC's D1 still reads whole sibling files; that is cheap at current sizes, and the fix if it ever is not is to mechanize D1's overlap detection (GitHub #43), not to slice. Rule: a subagent working on one section of each sibling gets the slice.
Refs: `builders-axis-parity`, `axes-file-schema`, `adjacency-graph-fully-connected-rule-revisit` (deferral).

#### builder-script-accepts-wrapped-or-bare-2026-05
Scripts reading subagent JSON accept both the wrapped (`{"mode": ..., "sibling_edits": [...]}`) and bare list shapes (`unwrap_list`). Trigger: a wrapped output crashed the script with a traceback (2026-05-18). Rule: subagent-fed inputs tolerate both shapes. The systemic fix is `builder-contract-drift-guardrails-applied-2026-05`.
Refs: `builders-axis-parity`, `builder-contract-drift-guardrails` (deferral, since applied).

#### qc-h2-mechanical-script-check-2026-05
H2 (Dialect acronyms vs body usage) moved from the subagent to the script: the subagent caught different subsets each pass, while extraction is deterministic. Regex `\b[A-Za-z]{2,6}\b` with at least 2 capitals, plural normalization (`CRFs`/`CRF`), and exclusions for Roman numerals, `CV`, and world acronyms (DNA, EU, USA...). Rule: deterministic extraction belongs in the script. Resolves `qc-h2-acronym-reconciliation-should-be-mechanical`.

**Amended 2026-11-05 (GitHub #10).** The catalog names acronyms the hiring panel reads unexpanded (`axes-file-schema`), not whatever the prose uses; the two-way comparison raised 122 findings and asked to remove valid entries. H2 now never fails and returns uncatalogued body acronyms as suggestions; subagent check H3 judges which the panel reads unexpanded. Extraction in the script, judgment in the subagent. Test: `test_acronym_list_is_not_an_index_of_the_text`.
Refs: `builders-axis-parity`, `builder-plain-english-narration-2026-05`, `builder-em-dash-judgment-not-regex-2026-05`.

#### axis-builder-script-split-applied-2026-05
`axis_builder.py` was split by concern: `axis_registry.py` (`lookup`, `list`, `slice`), `axis_qc.py` (mechanical QC with auto-fix), `axis_apply.py` (`create`, `refresh`, with rollback); helpers `_util.py` (general I/O and dates) and `axis_utils.py` (axis internals). No back-compat shim. `_io.py` was renamed `_util.py` because it shadowed CPython's `_io`. All axis builders use this structure. Resolves `axis-builder-script-split`.
Refs: `builders-axis-parity`, `scripts-separate-by-concern` (memory), `builder-contract-drift-guardrails` (deferral).

#### builder-contract-drift-guardrails-applied-2026-05
Every subagent-to-script JSON input is validated at the boundary against declared shapes (`SIBLING_EDIT_SHAPE`, `CHANGE_SHAPE`, `ISSUE_SHAPE` via `validate_list_of_dicts` in `axis_utils.py`): list shape, required and unexpected keys, string types, `type` enums. Failures raise `ContractError` (exit 2, `ContractError:` prefix); the skill tells the user in plain words and logs the detail to `design/build_issues.md` under `(contract failure)`. Chosen over documentation (drifts when discipline lapses) and try/recover (hides the error); shared validation protects every builder. `unwrap_list` raises the same error. Resolves `builder-contract-drift-guardrails`.
Refs: `axis-builder-script-split-applied-2026-05`, `builders-axis-parity`, `feedback_artifact_qc_internal.md` (memory).

#### f1-source-authority-tiering-2026-05
F1 (source authority) is tiered by claim type. Regulatory, standards, quantitative and temporal claims need authoritative sources. Hiring-pattern and industry-sentiment claims may use verified industry intelligence (recognized recruiters, trade publications with editorial accountability) where no authoritative data exists at that granularity. Marketing pages, unsourced blogs, sponsored content and unattributed AI summaries always fail. Why: no body publishes IVD hiring-panel data, so one strict standard forced every Emphasis section to ship provisional (diagnostics, 2026-05-18). Resolves `f1-source-authority-tiering-revisit`.
Refs: `builders-axis-parity`, `qc-h2-mechanical-script-check-2026-05`.

#### builder-qc-file-single-routing-source-2026-05
QC-failure routing lives only in each `rules/quality_control/qc-<axis>-builder.md`: every check's `Fix on fail` names the phase to re-enter, the auto-fix, or a halt; Phase 5 follows it. Why: the routing table duplicated in the skills had drifted, and two builders lacked routing entirely (2026-05-20 audit).
Refs: `builders-axis-parity`, `builder-refresh-qc-with-auto-fix-2026-05`, `axis-builder-script-split-applied-2026-05`.

### Lineage & Traceability

Application lineage only; profile document history is in git.

#### application-id-format
**Superseded** by the global `APP-NNN` counter (`app_id.py`). Was: `<company-slug>-NNN` per company.

#### company-slug-registry
`personal/company-slugs.yaml` maps `slug: {name: <full company name>}` so the same company keeps one slug across applications (built 2026-06-23). It lives in `personal/` because a committed list would reveal where the user applied. `scripts/company_slug.py`: `lookup --company` (prints the slug; a miss means ask the user), `record --company --slug` (warns on collisions), `backfill` (seeds from application folders, idempotent). role-intake Phase 3 looks up before asking and records after. Lookup is exact (case-insensitive), so name drift ("BeOne" vs "BeOne Medicines") causes a re-ask; accepted, as aliases were cut.
Refs: `application-id-script-implementation` (deferral), `organizations-folder`.

#### session-log-location-and-creation
Created at the start of evaluation whatever the apply decision. Location per `session-log-in-application-folder-2026-06-08`.

#### session-log-frontmatter-schema
YAML frontmatter: `application_id` (required), `company` (snapshot at creation, for rebrand accuracy), `role` (free text), `created` (YYYY-MM-DD), `state` (`evaluating | applied | interviewing | do-not-pursue`). Cut: role_slug, last_updated, outcome, stamps.
Refs: `session-log-body-schema`, `session-log-parser-tests` (deferrals).

#### per-application-folder
One folder per application under `personal/applications/`, named `<slug>_APP-NNN_<yyyy-mm>`.

#### do-not-pursue-folder
**Superseded 2026-06-09.** Never built. A declined application records `Outcome: not-pursued` in the session log's `## Closed` section, as `close-application` does; the application folder is the record.

#### lineage-file-naming-convention
Per `file-and-folder-naming`.

#### last-used-stamping
**Superseded by `provenance-stamps-dropped-2026-07`.** Was: skills stamp `Last Used:` on cited entries. Never wired.

#### provenance-stamps-dropped-2026-07
`Added:` and `Last Used:` are dropped from every inventory and narrative entry, with the narratives `**Stamps:**` line. Nothing read either one. Both are derivable at higher fidelity: usage from each application's manifest and CV citations; first appearance from the personal repo's git history (`git log -S "ID: EX-214"`). Why derive rather than stamp: stamping must fire on every run and silently rots when it does not; a derived report cannot drift. Cost accepted: corpus-level questions need a script, which the user will build when wanted.
Refs: `last-used-stamping`, `career-narratives-schema`, `inventory-entry-structure-applied`, `inventory-pb-ps-aw-entry-schemas-2026-07`, `document-metadata-header-discipline`.

#### state-detection
Ordered checks over file existence and session-log entries.
Refs: `state-detection-logic-and-location` (deferral).

#### tracker-integration-out-of-scope
The external Google Drive tracker is out of scope.
Refs: GitHub #46.

### Documentation Discipline

#### dispatch-prompts-are-script-printed-2026-11
Subagent prompts carrying source documents are printed by a script and sent exactly as printed (`dispatch_prompt.py`; `retrieval_payload.py`, `gap_context.py`, `profile_update_qc.py` for their steps), because hand-composed prompts drifted silently (GitHub #71). Sources go by file path, so the role-intake research agents gained `Read`. The axis builders share `axis_dispatch.py`. Not converted: `prep-research`, which takes per-run values.

#### backlog-tracking-2026-07
GitHub issues hold bugs and decided-but-unbuilt work. This file holds closed decisions. `deferrals.md` holds only items whose need is undecided. `open_questions.md` holds questions blocking work now.

#### component-documentation-discipline
Every skill, sub-agent and standalone script has a `COMPONENTS.md` entry (inputs, outputs, triggers), written with the component and updated in the same change. A **Drafted** tier sits between Built and Planned (skeleton SKILL.md, no design yet). Parametric families (the axis builders) share one entry.

#### document-metadata-header-discipline
Every doc read by skills, agents or scripts (profile documents, rule files, templates) carries plain `**Field:** value` lines below the title, not YAML (invisible in preview): **Used by** (required when consumed), **Generated by** (script-generated docs only). Named component references belong here, not in prose.
Refs: GitHub #39, `maintained-by-metadata-field` (deferral).

#### data-only-discipline
Profile documents and rule files hold data, the metadata header and a one-line purpose only. No usage notes, conditional logic, layout rules or meta-instructions; procedure lives in skills, format specs and scripts.

#### working-files-deleted-after-apply
Working files in `temp/` (proposals, drafts, apply scripts) are deleted once their operation is applied; the closed decision here is the record and must be self-sufficient. Why: proposals drift from what was applied, and apply scripts go stale when later decisions change the data they act on (the Competency scripts), so kept copies contradict the record.
Refs: `data-only-discipline`, `component-documentation-discipline`, `competency-field-and-registry-removed-2026-05`.

#### memory-vs-project-files-discipline
- **Memory:** behavioral feedback that applies across projects.
- **`design/design_decisions.md`:** every project-specific closed decision, including principles applied in this project.
- **Topical `design/` files:** only when a decision area outgrows an entry here.

If the rule applies only in the career repo, it goes in `design/`.

#### skills-resolve-paths-via-script-2026-11
Skill, agent, template and rule files name no `personal/` path. They find an application folder with `python scripts/paths.py app <APP-NNN>` and the profile folder with `paths.py profile`, and otherwise say "the application folder". Chosen over config-lookup instructions in each skill (GitHub #22): a script shortens the skills and makes the search deterministic. `test_skills_look_up_paths_instead_of_spelling_them` fails on any new path. The gain is one source of truth, not cost.

#### markdown-no-hard-wrap-2026-11
Markdown prose is never hard-wrapped: one paragraph or bullet per line (GitHub #5). Wrapping forces reflows, spreads one-word changes over several diff lines, and breaks multi-line matches. Fenced blocks, frontmatter, comments, headings, tables and field lines are untouched. `scripts/md_unwrap.py check` / `apply` over the `config.yaml` `markdown_no_wrap` globs; `test_markdown_has_no_hard_wraps` fails on a new wrap.

### Rule Refresh & Staleness

#### rule-refresh-user-triggered
Axis rule files refresh through their builder, user-triggered, no automation.

#### rule-staleness-metadata
`last_researched: YYYY-MM` in frontmatter, stamped by builders on every successful run.

#### rule-staleness-detection-at-use
Consuming skills check the stamp on load with `scripts/staleness.py --file ...` (wired 2026-11-05, GitHub #47; first in cv-targeted Phase 1). Past the threshold the user chooses: proceed, or refresh first (the skill runs the builder, reloads, continues). `cv-best-practices.md` has no builder and carries its own refresh procedure. `staleness.py --all` lists every stale file.

#### rule-staleness-grouped-prompt
Several stale rules at skill start get one grouped prompt.

#### rule-staleness-threshold
9 months, repo-wide: `config.yaml` `staleness_months`, read by `staleness.py`, pinned by a test.
Refs: `staleness-threshold-revisit`, `staleness-per-axis-overrides` (deferrals).

#### organizations-folder
**Abandoned (2026-06-23).** No `organizations/` folder: the slug registry is private and lives at the `personal/` root (`company-slug-registry`); `org_maturity.md` was dropped (Work-state covers it). `org_industry.md`, if ever built, would map a company type to what prep research should target (an asset-holding pharma: therapeutic areas and pipeline; a CRO: service model, client focus, platforms) and would live in `rules/`. Draft: `design/registry_company_type.md`. Undecided whether a static checklist beats the research agent deriving it from company context.

### Templates & Format Specs

#### format-spec-cv-boundary
The format spec is rendering config only (fonts, margins, spacing, bullet characters, file naming): deliverable-specific and axis-agnostic, now `rules/cv/cv-format.yaml`. Rendering code lives in a script; the name in the output filename comes from `user-info.md`.

#### interview-template-artifacts
**Superseded by `interview-notes-architecture-2026-06`.** Was: blank `interview_completion` and `interview_scratch` skeletons copied per round.

#### workflow-sequence-diagram-deleted
The old registry's ASCII diagram does not carry over.

#### template-optional-heading-tag-2026-08
A template heading tagged `{optional}` is allowed vocabulary but not required. P7 allows it, so a heading cannot be replaced with an invented name; P2 does not require it, so an empty section is dropped rather than left as a bare heading. The tag never reaches the artifact (`_prep_checks.py`, shared by both prep QCs). Rejected: requiring the sub-headings (forces empty sections) and widening P7 by depth (loses control of names).

#### subheadings-and-bold-labels-are-different-tools-2026-08
A `###` sub-heading is navigation; a bold label breaks up content within one. A section needing more shape gets bold labels, not new sub-headings. Replaces "do not promote any other sub-topic to a heading", which made a run flatten the user's hand-added sub-headings back into labels.

#### new-subheading-is-a-template-change-2026-08
A new sub-heading is a template change, never artifact-local. It must be decision-relevant for the round, fit no existing sub-heading even as a bold label, and carry no company, product or person name (otherwise it is a bold label under the closest heading). If all three hold, it goes to the user with the material that forced it; approved, it enters the template as `{optional}`. Why: local headings are invisible and free, so they proliferate.
Refs: `template-optional-heading-tag-2026-08`.

#### the-role-precedes-positioning-2026-08
`## The Role` comes before `## Positioning & Approach`: the role read is the input to positioning, and `### Confirmed scope` is the doc's highest-confidence content. APP-006, the one artifact in the old order, is closed and left as is.

#### appendix-priority-list-is-asking-order-2026-08
The Appendix `Prioritize from Question Bank` list is written in asking order, and `interview-notes` projects it verbatim: priority items lead the checklist in that order, the rest follow in Question Bank order. It is the only record of a round's asking order. Enforced 2026-11-05 (GitHub #67): `notes_assemble.py add-round` refuses a checklist whose order or (P) marks disagree with the list; skipped, reworded and added questions pass.

#### p7-checks-heading-placement-not-just-name-2026-08
P7 checks each heading as a `(depth, text)` pair under its template section and rejects duplicates. Why: the optional vocabulary grew from 14 to 30 headings of short generic labels (Scale, Stakeholders) that fit several sections, so name-only matching lost control of placement. The three dynamic families keep their exemption.

#### technical-briefing-section-2026-08
`## Technical Briefing {optional}` sits between `## Company & Industry` and `## The Role`: the speakable domain layer for a technical round (working vocabulary, the defensible position, accuracy traps and hedges). `research.md` keeps depth and sources. Forced by the APP-020 technical panel, whose research had no home. Inside: one bold label per topic, never sub-headings, since topics vary by role. Questions stay in the Question Bank; each topic ends with a pointer (`Ask Q10.`). Domain terms are defined inline in parentheses at first use; square brackets stay reserved for coaching.
Refs: `templates/interview_prep.md`, `.claude/skills/preparation-interview/SKILL.md`, memory `feedback_jargon_pervasive_in_written_outputs`.

### Stack & Infrastructure

#### stack-orchestration
Claude Code native. LangGraph was approved only as a bounded experiment for the CV loop: one state model, and it stops at the CV loop if friction persists.

#### stack-retrieval
Structured lookup by Python script for structured documents. Semantic retrieval is LLM judgment, not RAG (`retrieval-architecture-2026-05`).

#### stack-execution
Skills are markdown; deterministic logic is Python scripts; judgment is in the skill or a sub-agent. Scripts are built with the skill that uses them. Never use an LLM where a script can check deterministically.

#### configuration-file
- **Repo config** (`config.yaml`, version-controlled): folder paths, filename patterns, the APP-NNN scheme; identical for every clone. Scripts resolve the repo root from `__file__`. Section-heading strings stay inline in scripts. New keys get semantic names, never numbered suffixes.
- **Personal config** (`personal/config.yaml`): only truly user-specific values, created when a script needs one. The name lives in `user-info.md`.
Amended 2026-05-14: with relative paths nothing in the repo config is clone-specific, so it belongs in the career repo.

#### temp-cleanup-script-2026-06
**Superseded by `run-scratch-per-application-2026-06`.** The shared `temp/` with fixed names collided across applications.

#### run-scratch-per-application-2026-06
Every pipeline skill and its sub-agents write run-scratch to `<app_folder>/scratch/`, never the shared `temp/`. Why: on APP-008, APP-007's leftover fixed-name files blocked writes and leaked stale data into the new run; per-application folders cannot collide.
- Cleanup: `python scripts/scratch_cleanup.py --app-folder <abs path> [--apply]`, dry-run by default; refuses any folder that is not a direct child of `applications/`.
- Scratch is kept for the life of the application (resumed skills reuse it) and wiped only at a terminal point: the gap-analysis "not pursuing" path or `close-application`.
- Every skill that writes scratch carries the same operating-rule paragraph defining `<scratch>`.
- Axis builders write to `rules/scratch/` (gitignored) and wipe it at the end of each build (`scratch_cleanup.py --builder --apply`).
- `temp/` remains for development material only.
Refs: `temp-cleanup-script-2026-06`, `configuration-file`, `retrieval-architecture-2026-05`, `cv-render-build-2026-06`.

#### de-emphasize-cited-evidence-filter-2026-06
**Superseded by `de-emphasize-step-removed-2026-10`.** Was: a script dropped any de-emphasize entry the CV cited as evidence, since a set-membership rule needs no LLM.
Refs: `stack-execution`, `feedback_follow_skill_spec_exactly` (memory).

#### education-citable-ids-2026-06
Credential sections carry IDs: Education `ED-NNN`, Certifications `CERT-NNN`, Training `TR-NNN`, Affiliations `AFF-NNN`. The gap-detector matches degree, certification, license and training requirements against these, never a work entry, and returns `gap` if the credential is absent. Why: with nothing to cite, the detector substituted a work entry as proxy (APP-006, 007, 008), a false trace that passed only because the conclusion happened to be right. Retrieval and the CV are unaffected (the CV renders Education structurally).
Refs: `stack-execution`, `retrieval-architecture-2026-05`.

#### config-path-normalization-2026-06
`_config.load()` runs `os.path.normpath` on every `paths` value, so forward-slash config paths do not produce mixed separators on Windows (one tripped role-intake QC). A no-op on POSIX; fixed once at the chokepoint.
Refs: `configuration-file`, `feedback_no_hardcoded_repo_values` (memory).

### Operational Discipline

#### approach-foundation-first
Build order: lineage and traceability, profile documents, session log and application ID, each workflow skill in sequence, then the rest. Per-skill detail at build time, not in advance (`feedback_build_incrementally.md`).

#### foundation-execution-order
Hand-edit axis rule files first, finalize the profile documents, and build axis builders only if refresh demand recurs. Builders are refresh tools, not gates. Why: deferring real work for a hypothetical future skill killed the prior build.
Refs: `initial-industry-pack-content-design`, `initial-specialty-pack-content-design`, `cross-axis-reconciliation` (deferral), `approach-foundation-first`, `builders-axis-parity`.

#### decision-filter
Order: value, friction, scalability, then learning as tiebreaker. Scope creep goes to the enhancements list, not inline.

#### global-rules-minimized
`rules/global-rules.md` is one file with six rules: never fabricate; failure handling; never proceed on partial content; stay inside the phase; approval gates open with two lines; stage new candidate facts.
- **Plain English lives in the project `CLAUDE.md` (2026-11-16):** it binds only what the user reads, which only the main session produces, and `CLAUDE.md` loads everywhere (four skills never read the rules file). Step-level translation instructions stay in skills.
- **Operative text only:** every skill loads the file every run, so rationale and examples belong here, never there.
Refs: `stay-inside-the-phase`, `approval-gates-two-lines`, `candidate-facts-are-staged`.

#### candidate-facts-are-staged
A candidate fact the profile documents lack is staged with `scripts/staging_append.py` and nothing else; `profile-update` is the only writer of inventory, narratives and positioning. A staged entry is edited in place when better information arrives, not duplicated. Global, because such facts surface anywhere, even with no skill running. Why: a direct write has no provenance (EX-232, 2026-08-25, understated the candidate and could not be checked).
Refs: `global-rules-minimized`.

#### stay-inside-the-phase
In `rules/global-rules.md` (2026-08-31): a phase produces its declared output and nothing else; no commentary, forward assessment or later-phase work. The standing instruction to flag gaps and risks governs building the workflow, not skill runs. Carve-outs: halting on a real failure, and observations about the phase's own subject (role-intake may say a JD contradicts itself, not how the candidate would score).
- **Why:** the always-on "flag gaps and risks" directive produced a fabricated claim at the end of a role-intake run (a degree gap, contradicted by the profile).
- **Why here, not a dev/prod branch:** branching was rejected as overhead; the boundary is already whether a skill is running, and every skill reads this file first.
- **Limit:** it is a prose rule; it lowers the odds, it cannot gate chat.

#### pacing-consolidation
General response pacing lives in the user-level CLAUDE.md. Skill approval gating lives in `rules/global-rules.md` (2026-09-01), since no skill reads a template or memory.
Refs: `approval-gates-two-lines`.

#### approval-gates-two-lines
Every skill approval or decision point opens with two lines: what breaks, in plain words; then what the model would do about it. No file names, IDs or code above the fold; detail on request. If missed, the user replies "plain" and it is redone (2026-08-26; in `rules/global-rules.md` 2026-09-01). Why: rework comes from approvals given without understanding; a gate the user cannot parse is not a gate.
Refs: `pacing-consolidation`.

#### qc-checks-tolerating-two-formats
A QC check that accepts both the right format and a drifted one has stopped checking. Three QC scripts did, so an axis-format drift went unseen for weeks into five session logs (2026-08-25). Fix the producing seam and make the check reject the drift.

#### rules-must-trace-to-an-executor
A rule written where nothing performs the action is not a fix. Before recording a rule, name the file that executes it (skill phase, rules file a skill reads, script, QC check); otherwise it is a note. So deliverable-shaping guidance goes in `rules/` and skills, never memory.
Corollary (2026-09-01): no application-specific facts in always-loaded memory; a memory loses its preconditions. Per-application state lives in the application folder, and derived candidate facts are computed from the inventory at run time, which keeps the workflow usable by another candidate.

---

## Foundation Stage

Empty. Stage-specific items populate as builder skills surface them at build time.

## Application Workflow Stage

### role-intake

The pipeline's front end: role-intake, role-research, jd-extract, role-classify (split 2026-11; entries below). Supersedes the old `role_evaluation` design; gap analysis is a later skill.

#### role-intake-architecture
A plain Claude Code skill whose phases each have an explicit input/output contract, so an orchestrator could wrap them later. Deterministic work in scripts (`jd_extract.py`, `app_id.py`, `introduce.py`, `assemble.py`); research and QC in subagents, keeping the main session light. Resolves `application-id-script-implementation`, `introduce-py-implementation`.

#### role-intake-research-scope
Research agents run in isolated context and return a fixed `Summary / Key facts / Sources` block, scoped to what the pipeline's own decisions need, not dossiers; the caller writes the file. Resolves `research-output-location-and-format`.

#### company-mission-values-at-role-intake-2026-06
Company mission, values and named leadership principles are captured by `company-research` into `research.md` `## Company` and reused by every later skill (CV tone, prep, career brief): the one item kept beyond classification needs, because it is stable and heavily reused. Prep adds "how to speak to them" hooks; `prep-research`'s `company-values` target tops up older applications. Amends `role-intake-research-scope`.

#### role-intake-axis-classification
The `axis-classifier` subagent classifies the five axes in isolated context, registry-first: read the registry, pick candidates from the one-line identities, read only those value files, confirm each pick against Identity and selection criteria. Every axis has a registry (`rules/<axis>/registry.md`). Gaps per `role-intake-phase-6-gap-recommendation-2026-05`. Now in role-classify (`role-classify-split-2026-11`).

#### role-intake-artifacts
- Session log and `research.md` live in the application folder (`<SLUG>_APP-NNN_YYYY-MM`). `research.md` is current state: re-running research overwrites, never accumulates.
- APP-NNN is a global counter derived from existing folders.
- Schemas live only in `templates/session_log.md` and `templates/research_file.md`.
- Scripts render the templates and write section-scoped, so re-runs never clobber sections owned by other skills. Each skill owns its sections; later skills append their own.

Resolves `session-log-body-schema`.

#### role-intake-control-flow
Runs under `rules/global-rules.md`: halt and ask on failure or ambiguity, never fabricate, never proceed on partial content. Resume per `role-intake-resume-ladder-2026-05`; route-backs per `role-intake-phase-routing-standalone-2026-05`. Resolves `state-detection-logic-and-location`.
Refs: `role-intake-user-approval-gate-2026-05`.

#### role-intake-resume-ladder-2026-05
On re-invocation the user picks new or resume and gives the APP-NNN; the skill probes the folder, first match wins: folder missing (halt, likely a wrong ID); `jd.md` missing (Phase 1, keeping the ID); session log missing; otherwise hand off. SKILL.md is authoritative. A resume never claims a new APP-NNN; slug and month come from the folder name. One-line announce, no confirm.
Refs: `role-intake-jd-persistence-2026-05`.

**Folder and session log split (2026-11-16).** Phase 3 creates the folder on purpose: `assemble.py folder` claims the APP-NNN and creates the folder in one call (so the ID never lives only in the conversation), resolving the slug from the registry (a new company stops for a slug before any ID is claimed) and the month from today. `ingest` and `init` take `--folder` and read ID and month from its name. Phase 1 writes the JD to a file once (`jd_extract.py --out`, or a paste written unchanged) in `temp/intake/`, and `ingest` takes that file, so a long JD is never retyped or echoed; `ingest` deletes such inputs only inside `temp/`. The folder cannot come earlier: its name needs the slug. *Replaced 2026-12-07 by `role-intake-folder-first-2026-12`: the folder now comes first and is renamed once the slug is known.*

**Title or company corrected after Phase 3 (2026-11-16).** Re-running Phase 3 would claim a second APP-NNN. `assemble.py relabel` rewrites the labels in place (session log, research H1, `jd.md` header), renames the folder on a slug change, and the run continues at research. It refuses a folder holding later skills' files. `relabel --slug` alone changes a company's slug, refused while another folder carries the old slug. A wrong name already in the slug registry stays.

#### role-intake-folder-first-2026-12
role-intake's first step creates the application folder (`app_folder.py start`: claims the APP-NNN, folder `new_APP-NNN_YYYY-MM`) and its session log (`init`, every field it cannot know yet pending). Each fact enters the log as soon as it is known, and only after the file it describes is saved: the JD source (`set`) once `jd_raw.txt` is written, title and company (`relabel`, which also renames the folder for the slug) once confirmed, the messages' sources or `none` (`set`) once each is in scratch, the file fields (`ingest`) once `jd.md` and `comms.md` are written. The resume check reads only the log: the first pending field names the step. `temp/intake/` is gone (user, 2026-12-07).
- Why: the slug was the only reason the folder came late (it names the folder), and `relabel` already renamed folders. Waiting meant every input passed through `temp/intake/`, a run stopped before the folder existed had no APP-NNN to resume by, and facts confirmed early (source, title, company) lived only in the conversation until the log was written, so a resume had to ask for them again.
- **The APP-NNN is claimed at the start** (user, over claiming it at the rename): resume finds an application by its number. Cost: an intake abandoned before the company is confirmed keeps its number and a `new_` folder; numbers already have gaps.
- **Facts, not a status field** (user): each pending marker is cleared by the step that knows the fact, after its file, so the log and the files cannot disagree; a separate "reached step N" line could.
- `none` is a value for messages, so "asked, there are none" differs from "not asked". The hand-off check fails a `new_` folder or any pending role-intake field. No company may record the pending slug (`company_slug.py`). The one-call `app_folder.py --company` stays for scripts and tests.
- Risk: the rename fails on Windows if a file in the folder is open; it comes right after confirmation, before the user would open anything, and fails loudly.

#### role-intake-metadata-confirmation-gate-2026-05
Phase 2 infers title and company, asks for what it cannot infer, and gets explicit confirmation of every value before anything is written: extraction can be silently wrong (multi-title JDs, parent vs subsidiary). Level and industry are not confirmed here (2026-06-23): a JD's stated industry is often generic (APP-013 said "clinical research"; research found a CRO), and level is a registry judgment; the axis-classifier decides both after research, and they are written as the axis values.

#### role-intake-jd-persistence-2026-05
`jd.md` (and `comms.md` if supplied) are saved with the initial session log, whose metadata records `JD file:`, `JD source:` (URL, original path, or "pasted"), `Comms file:`, `Comms source:`.
- **Source is never the folder copy (2026-11-17):** recording `jd.md` as its own source had become the norm (25 of 29), lost the "pasted" fact and went stale on relabel; `init` refuses it.
- **Identity header (2026-06-23; always written since 2026-11-17):** `**Role:** / **Company:**` then `---` above the verbatim JD, since some JDs name neither; `relabel` keeps it in sync.
- **`jd_raw.txt` (2026-11-26):** `ingest` saves its input unchanged before building `jd.md`, which is later edited (rejoined lines, header, heading marks, deletions). Without it a bad edit meant re-fetching a posting that has often expired. Downstream reads only `jd.md`; older applications have none.

#### role-intake-user-approval-gate-2026-05
After QC passes, the user sees the metadata and file paths and approves or raises issues. The skill judges each issue: one that could change conclusions is re-run from its owning phase; one with no downstream impact (a typo) is edited directly, then re-QC'd. Loop until approved. QC checks structure; the user checks content.

#### role-intake-phase-routing-standalone-2026-05
One route-back table in SKILL.md serves both QC failures and approval rejections: each finding type maps to its owning phase; re-run forward, re-QC, re-present.

#### role-intake-phase-6-gap-recommendation-2026-05
**Hard gate (2026-06-23).** An axis is resolved only with a confirmed registry value whose rule file exists; all five must be resolved before moving on, because the CV writer applies those files and cannot frame from a deferred one. A gap halts and routes to the axis builder; the skill is re-invoked afterward. The old "record the gap and proceed" option is withdrawn.
- **Indecision is not a gap** (APP-013: the classifier recorded a fake gap rather than choose between two confirming work-states). A gap has two causes only: no value confirms, or the confirmed value's file is deferred. Two confirming candidates become primary and secondary; a thin JD gets the best-supported call with its uncertainty in the rationale. "Never fabricate" means never invent a value, not refuse to choose.
Refs: `role-intake-axis-classification`, `builder-sequencing-industry-first`.

#### role-intake-critical-requirements-extraction-2026-05
Requirements describe the job, so they are extracted once, next to the other JD-understanding artifacts, and every downstream skill reads the same list. Now in jd-extract and `jd_needs.md` (`requirements-in-jd-needs-2026-11`).
- Each row: the requirement in the JD's own words, its Demand (`ranked-needs-downstream-2026-11`; formerly Type), and a `L<n>` JD line reference.
- The whole JD is read, not just labeled requirement sections.
- **Modifier guard (2026-11-05, GitHub #83):** APP-027 dropped "familiarity with", turning a closable requirement into a false gap. Text keeps the JD's words and order (cuts only), and QC fails a row missing a listed modifier (`config.yaml` `requirement_qualifiers`) from the JD clause holding its quote; the clause, not the quote, because the extractor picks the quote. A year count must survive on at least one row split from the clause. Stemming and word order were rejected: the goal is keeping the bar. Add a word to the list when a run drops it. Retired 2026-12-01 with `role_extract_qc.py` and `requirement_qualifiers` (`role-extract-splitter-2026-12`).
- **Off-spec values:** a valid token with decoration is stripped with a warning; a value with no valid token, or two, fails loudly, since guessing would corrupt scoring.
Refs: `retrieval-architecture-2026-05`, `role-intake-architecture`, `role-intake-research-scope`, `role-intake-artifacts`.

#### role-intake-ranked-needs-2026-11
Requirements are grouped into needs and ranked by the JD's own signals (GitHub #89). Why: APP-028's "primary focus of this role" paragraph became rows 33 and 34 of 35 and every later step read it last; nothing recorded importance. Now in jd-extract. The ranker agent was removed 2026-12-01 (`role-extract-splitter-2026-12`); nothing ranks needs until the extraction redesign.
- A separate ranker agent: extraction copies words; ranking is judgment over the final numbered rows.
- Every row lands in exactly one need, so grouping cannot drop a requirement; re-extraction resets the ranking.
- Grouping follows how the JD groups items; a need the JD never names is `derived`. Each need carries one verbatim quote. The JD sets the count.
- The user confirms the ranking as its own decision, because it steers every later skill.
- Basis was removed (user, 2026-11-12): nothing read it and it flipped between runs.
Refs: `role-intake-critical-requirements-extraction-2026-05`, GitHub #88.

#### role-classify-split-2026-11
Axis classification moved out of role-intake into role-classify. Why: role-intake had grown to 193 lines and long skills follow their own rules less reliably; classification reads only files, so it runs in a fresh session and can be redone without redoing research.
- role-classify: classify with the gap gate, write the result, QC (`role_classify_qc.py`, `qc-role-classify`), user review (findings one at a time, then approval). `role_classify_assemble.py` writes the output and prints the approval block.
- Retrieval halts if the classification is pending.
- Axis rationales are reviewer context only, at most 30 words (`axis_rationale_max_words`, C4): the deciding criterion and its JD line. The approval block prints values only (Medtronic's rationales had run 39 to 133 words).
Refs: `role-intake-ranked-needs-2026-11`, GitHub #89.

#### role-research-split-2026-11
Superseded 2026-12-10 by `research-by-subject-2026-12`: the role-research skill is retired. The research agent rules, evidence quotes, hand-fix limit, QC logging and approval meaning below carry over; the layout, names and scripts do not.

Research moved out of role-intake into role-research (user, 2026-11-16).
- role-intake does one activity per phase: read the JD, confirm title and company, create the folder, save the JD, start the session log, hand off. Its hand-off check is mechanical (`role_intake_qc.py` S1-S5); no judgment agent, since every file comes from scripts fed confirmed values.
- role-research dispatches three agents (company, title, industry) that write their own blocks to scratch files named by `dispatch_prompt.py`; `role_research_assemble.py` builds `research.md`; QC is `role_research_qc.py` plus `qc-role-research`; then approval. The orchestrator never copies research text. The title agent was renamed `title-research` so the skill could own the name.
- **Citations (2026-11-17):** facts cite `[c1]`, `[t1]`, `[i1]` (section initial) and `[JD]`; every source sits once in one `## Sources` list at the end, in citation order. Why: inline URLs took 42 of about 115 lines in a file eight agents read whole. The prefix keeps markers unique if a fact is copied. `role_research_assemble.py layout` renumbers after any hand edit (the skill runs it after each passage edit); loosening the order check was rejected.
- **Order and names (2026-11-17):** Industry, Company, Title, widest first. `## Role` became `## Title`: it holds what the title means in the market, `Job` collides with `jd_needs.md`, and `Role` with the candidate's RL records. Older files keep `## Role`; `role_research_qc.research_heading` resolves either.
- **Axis Gaps live only in the session log (2026-11-17):** since the hard gate, the research-file copy could only read None.
- **Two agents, trends to interview prep (user, 2026-12-09, GitHub #103):** `company-research` now writes the Industry block as well as Company; `industry-research` is retired. The Industry block holds only where the company sits and facts that tell the industry values apart, since classification is its main reader. Industry trends moved to `prep-research`'s `industry-trends` target, run by preparation-interview with the job's ranked needs. Why: of 179 trend facts across 26 applications, 18 reached a later document, 16 of them interview prep, and none a CV, gap analysis or drafting plan. The research.md layout keeps three sections, so its five readers are unchanged. Tying trends to the axis values was rejected: classification runs after research, and no use was shown.
- **Pay left to prep (user, 2026-12-09, GitHub #103):** `title-research` no longer collects pay; `prep-research`'s `comp-calibration` owns it. Why: of 61 pay facts across 26 applications one reached a later document, and 3 of the 4 applications that reached interview prep ran their own pay research there. Reverses the earlier plan to keep pay in title research and have preparation-screen reuse it.
- **Evidence quotes (2026-12-09, GitHub #103):** each research agent saves the page's exact words per Key fact; `research_evidence.py` confirms them word for word on the downloaded page and QC opens a page only where a quote is not confirmed. The research prompts carry the registry entries the research feeds, printed from the registries.
- **Prep research (2026-11-17):** `## Interview prep` sits before `## Sources`; `research_ledger.py add` files each `prep-research` result as a dated `### <target>` entry with `[pN]` sources at the end.
- **qc-role-research (APP-029):** checks every Summary sentence and Key fact in one pass (later rounds had found issues present from the start); routes to a passage edit unless a whole section is wrong; opens the sources behind Summary claims (WebFetch), listing ones that will not open as unverified, not findings; a third check catches contradictions between the agents. A duplicate-fact check was rejected (often half a mixed sentence, so a judgment rewrite each run); overlap is cut at the source instead.
- **One owner per kind of fact:** company research owns the company and its organization (including sibling postings read for new vs backfilled); title research uses siblings only for title, level and pay; industry research names the sub-sector without the company's figures. No agent restates the JD.
- **Research agent rules:** cite only pages the agent opened and read, and only what the page says, and QC confirms every part of a fact (2026-12-09; APP-003 prefixed a sourced fact with unsourced background, "no formal definition", which two QC rounds passed; the earlier "listable by URL" test let APP-003 cite a search-result summary, since every result has a URL); a claim seen only in a search result or on a page that would not open is left out, never put under another source's marker; each Summary sentence is checked against its Key fact for cause, scope and certainty (all three APP-029 round-1 findings were Summaries overreaching their facts).
- **Audit fixes (2026-12-09, `temp/role_research_audit/`):** the resume check is a script (`role_research_assemble.py status`), so drafts newer than `research.md` are written in first, approved research is not rechecked (the user chooses keep or redo), and a partial Phase 1 reruns only the missing agents. Printing a research agent's prompt deletes its old draft, so a stopped agent cannot leave a stale draft to be rebuilt over approved edits. A fact the user supplies at approval is cited `[user]`, which QC does not check against a page (global rules count the user's words as a source). Each QC round logs its findings per check (`qc-log`, session log `## Research QC`); review after five applications and cut a check that caught nothing. After three QC rounds, leftovers are logged to `design/build_issues.md` and the research is provisional. role-classify and retrieval now require approved research, as jd-extract did.
- **Hand fixes only cut or qualify (2026-12-09, APP-003):** a passage edit may delete a claim, delete its unsupported part, or add the qualifier QC names; new wording reruns the section's agent with the findings. Why: the orchestrator has not read the source, and APP-003's round-2 finding came from its own rewrite.
- **One-section rerun (2026-12-09, APP-003):** a section QC routes to Phase 1 reruns only its agent, and `research` is given only that file; replacing all three sections from the first drafts had wiped approved hand edits in the others.
- **Resume:** if all three blocks are in scratch and `research.md` is not, resume at assembly rather than re-running the agents (about 155k tokens). A clean re-run must delete the scratch blocks too.
- **Research completed means approved (2026-11-19):** the session log's date is pending until approval (`complete`); jd-extract stops while it is pending. `research.md` no longer copies the date.
Refs: `role-intake-architecture`, `role-classify-split-2026-11`.

#### research-by-subject-2026-12
Research is no longer a skill (user, 2026-12-10, GitHub #105). Why: research happens at different stages for different purposes (classification, interview prep), so one run up front could not serve them; and run after jd-extract, it starts from the job in a standard form instead of each agent's own reading of the job description.
- **Order:** role-intake, jd-clean, jd-extract, role-classify. role-classify runs its research (Phases 1 to 3: draft, check, add, then the user approves) before classifying; jd-extract no longer waits for research, since nothing in it uses research.
- **Agents by subject, rules by skill:** `company-research`, `industry-research`, `position-research`, run in parallel without overlap. What each skill needs lives in `rules/research/<subject>.md`, one section per skill headed with its name (topics as `###`); `shared.md` holds the rules for every run. `research_rules.py` gives an agent only its section, and a heading naming no real skill fails. A new need is a new section, not a new agent. Rejected: one agent per research need (agent sprawl); a section per need rather than per skill (less traceable). `industry-research` is separate again although #103 merged it into company research for cost: the user chose subject agents that do not overlap.
- **Position, not Role or Title:** the third subject is the job opening as a whole (title meaning, seniority, pay, hiring process, interviewers). Role means the candidate's own roles (RL records); Title is narrower than what it holds. Its marker letter is `j`, since `p` marks the prep sources of files from 2026-11-17 to 2026-12-10.
- **One research file by subject:** each run writes a draft in scratch; after its checks (`research_draft_qc.py`, `research_evidence.py`, `qc-research`), `research_file.py add` adds it to `research.md` under Industry, Company or Position as an entry headed with the skill (and topic, and label for a repeated topic), dated, naming its agent. A rerun replaces its own entry. Each subject numbers sources across its entries. Later steps read only `research.md`.
- **Rules tightened by the 2026-12-11 test (Veeva APP-002, Asahi Kasei APP-003):** saved quotes hold every detail a fact states (5 of 11 first-round QC findings were details read but not quoted); an inferred fact cites the sources it rests on; a "no source found" line that a later run answers is the older fact; Replaces covers the agent's own subject only, matching `add`. `qc-research` opens a page for a detail its confirmed quotes lack, and never suggests cutting a detail another rule requires (round 1 had cut a date that round 2 then required); padding routes to a passage edit, not a rerun.
- **Summary claims name their facts (2026-12-11):** 12 QC findings in the test sat only in a Summary sentence (dropped hedges, inferences no fact made, claims wider than their facts), often caught only in a later round. Each claim now ends with `(facts N)`; `research_draft_qc.py` D5 fails a claim naming no fact or dropping a qualifier its facts carry (list on `shared.md`'s Qualifiers line), and a missing qualifier is a hand fix, not a rerun; `add` turns the numbers into the facts' markers, so `research.md` and its readers are unchanged. Rejected: dropping the Summary (gap analysis reads only Summaries; Key facts are 3 to 4 times longer) and a separate summary agent (an extra call per draft). Searches capped at 6 searches and 10 pages read per run, from the test's counts; a page that will not open does not count (expired postings used up a whole budget on the first try). Replaced 2026-12-11 by limits per subject, the highest counts among the runs that passed QC (company 7 searches / 8 pages, industry 6 / 11, position 6 / 13), plus a running count the agent keeps after each batch: a hard budget with a visible count cut cost 31% at equal accuracy in one measured study (BATS, arxiv 2511.17006; survey in GitHub #103). A fixed turn order was not adopted: no source compares it with advisory batching.
- **Draft source order is not checked (2026-12-11):** `add` renumbers every source by first citation, so a draft's own numbering never reaches `research.md`. On the first Veeva test run, the order check failed two of three drafts (the Summary restates facts in its own order; agents number pages as they read them) and would have sent each back for a full rerun. The order of `research.md` itself is still kept by the script.
- **Agents read the research file first** and research only what it lacks. A rerun reads it without its own entry (2026-12-11): `add` replaces that entry, so an agent that skipped the facts already in it would have its draft drop them. `dispatch_prompt.py` passes a scratch copy without the entry to the research agent and to `qc-research`.
- **Conflicting facts:** the date that counts is the source's date for the fact, not the research date. Both dated: the newer replaces the older, which the agent lists under Replaces and the script marks `(replaced <date> by <entry>)` and keeps. Either undated: both kept with a "sources conflict" note. Same rule within one run.
- **Prep research:** `prep-research` and its ledger are retired; its targets became topics (company-values, company-phrase; industry-trends; pay, interview-process, interviewer; `other` under each subject). Prep research now gets the same draft checks and `qc-research` as classification research.
- **The job posting's "About us" lines are not passed to company research,** for now (user).
- **Older files:** read through `research_file.subject_summaries`, never written; `convert` rewrites the 2026-11-17 layout. 25 of 26 live files predate it, so prep research on those cannot be added until converted by hand (open).
- **Consequences:** a title or company found wrong during research can no longer be relabelled, since jd-extract's files exist by then. The heading script's guard against shifting `jd.md` line numbers now trips on jd-extract's sentence file as well as `research.md`.
Refs: `role-research-split-2026-11`, GitHub #103, #105.

#### role-extract-split-2026-11
Extracting and ranking requirements moved out of role-classify into jd-extract (user, 2026-11-16): turning the JD into a usable form and classifying the job are different work. Ranking moved too, since the classifier reads the job section the ranker writes and two skills writing `jd_needs.md` would collide. jd-extract ends with the user confirming `jd_needs.md` section by section; role-classify stops if it has no ranked needs. Agents stay subagents for a clean read of the JD with nothing to anchor on, and to keep their tokens out of the main session. The `role-` prefix stays: bare names would collide with prep and research components.
- Since 2026-12-01 jd-extract ends after the split (Phase 4, `jd-split-form-2026-12`); nothing writes `jd_needs.md` until the extraction redesign (`role-extract-splitter-2026-12`).
Refs: `role-classify-split-2026-11`, `requirements-in-jd-needs-2026-11`, `role-intake-critical-requirements-extraction-2026-05`.

#### jd-splitter-one-job-2026-11
**Superseded by `role-extract-splitter-2026-12` (2026-12-01): the splitter, its assembler and its QC were removed.** Still in force: Demand by script (`jd_demand.py`), Bar by script (`jd_bar.py`). The keyed rules file `rules/jd-processing.md` and `jd_rules_slice.py` were removed 2026-12-15 (user): only the unit definition was still read, and it now lives in `jd_splitter.py`. Was: one objective per agent: the extraction agent only splits each unit of `jd_sentences.md` into parts, renamed `jd-splitter` (user, 2026-11-18), so a change to one kind of rule cannot disturb another.
- **Demand by script** (`jd_demand.py`): four rules matched the agent on 530 of 533 parts. Word lists in `config.yaml`; revisit only if a miss needs judgment.
- **Prose rules for JD steps** lived in `rules/jd-processing.md`, one `## <KEY>: <name>` section per step, read as slices via `jd_rules_slice.py` (both removed 2026-12-15).
- **Splitter inputs:** the units' words only (company and role served a retired category). It stays a subagent: a blank-start read gave the measured stability (1 of 105 units split differently).
- **A tail part stays with its head:** a part opening with "including" or "while" cannot be read alone; assemble attaches it to the part before, and the ranker never puts it in a different need.
- **Bar by script** (`jd_bar.py`): `exposure` (indirect or partial evidence can meet it) or `working` (direct evidence), blank with no bar word; word lists `bar_*_words`. A third "expert" level was dropped as subjective. Not yet read downstream.
- **Files:** `jd_sentences.md` and the splitter's `jd_split.md` are tables; `scratch/jd_assemble.md` is an outline, one `### <Unit ID>` block per unit with its parts. The separate kind-labeling step was removed (2026-11-23); the ranker and qc-role-extract still read the KINDS rules. Output keeps the name `jd_needs.md`.
Refs: `role-extract-split-2026-11`, `requirement-kinds-2026-11`.

#### requirement-kinds-2026-11
**Superseded by `role-extract-splitter-2026-12` (2026-12-01): the KINDS rules section and the code that read it were removed.** Was: rows are judged by kind before grouping, so grouping follows what a row is, not shared words. Definitions and tests live in `rules/jd-processing.md` KINDS (built from 741 rows across 23 applications); wording lists illustrate and never limit.
- Kinds: Function (each a need); Means and Working style (under the function they serve); Setting (own need); Qualification (one group, unranked); and, not ranked, Role shape, Administrative detail, Boilerplate or attitude, Employment condition.
- **Employment condition is not a Qualification** (user, 2026-11-11): a Qualification is held by the candidate. Travel, location and authorization are checked once, in gap analysis Phase 2; as Qualifications they were checked twice, counted as core, and claimed CV slots nothing could fill.
- Not ranked rows never reach retrieval or gap analysis; `requirement_kinds.py` removes them in code.
- Describing words (seniority, amounts, person labels) go with what they describe.
- **Means vs Function by meaning, not wording** (user, 2026-11-12): a verb for work the role does is Function, and a tool named for that work stays with it; Means asks only to have a tool, method, skill or knowledge, and "experience with" stays Means. It moves no ranking; it stops inconsistent labels.
- Only the ranker judges boilerplate: an extractor filter had dropped a real Working-style row (APP-025).
Refs: `role-classify-split-2026-11`, GitHub #89.

#### requirements-in-jd-needs-2026-11
Requirements live once, in `jd_needs.md`; `research.md` holds only research. Two copies needed a matching check.
- Re-extracting replaces the file, so no ranking built on old rows survives. A row the ranker places nowhere stays under `## Requirements` and QC fails it, so nothing vanishes. (The ranker, its writer and its QC were removed 2026-12-01, `role-extract-splitter-2026-12`.)
- `requirement_kinds.requirements_table()` (now `jd_extraction_tables.py`) is the one reader for retrieval and gap analysis (the same table shape, without Not ranked rows); CV agents read `jd_needs.md` directly.
- Every JD reference is `L<n>`, written by script from the quote, so agents never write locations. A quote is kept only when the text was cut from it (an equal quote doubled every read). Cross-section "also" pointers were dropped: untraceable, and repetition is a ranking signal.
- A modifier on a split clause must survive on at least one row; whether it carries to each part is judged by QC. A list of thought-ending phrases was rejected: endless equivalents.
Refs: `requirement-kinds-2026-11`, `role-intake-critical-requirements-extraction-2026-05`, GitHub #89.

#### ranked-needs-downstream-2026-11
Retrieval and gap analysis had run on Type, which records where a row came from, so the job's top need was scored as weak and got no CV slot (Jazz N-01). Decided 2026-11-11; plan in `design/jd_needs_downstream_plan.md`. The Splitting, Ranker and Ranking points describe agents and scripts removed 2026-12-01 (`role-extract-splitter-2026-12`); the downstream points still hold for existing `jd_needs.md` files.
- **Demand replaces Type:** `required`, or `preferred` only when the JD marks the row optional. Importance comes from the need's rank.
- **Splitting:** "or" alternatives are one row, met by any one; examples ("e.g.") are never judged parts. An "and" list splits only into separate skills, standards, systems or credentials; activities under one duty stay one row. Why: a row is what downstream treats as must-meet. An unmet required core row moves go/no-go and is guaranteed a CV entry; a missing standard should count, while covering some activities of a duty is normal and reads as partial. The detector still judges each activity.
- **Ranker:** finds the role statement by what it says, never position, and lists its key items in a few JD words with lines: every role and verb given the role (means included), role-wide purposes, what the role uses as one item; items over several objects split by area. How-clauses, partners, scope and examples are not items, and an item no row carries makes no need. (User, 2026-11-11/12: the target list for Summit APP-023 defined this; short items replaced copied paragraphs.) What a deliverable supports stays in its item; what it achieves is an outcome.
- **Lead-or-do:** `leads | does | both[, mainly ...]; what:`, naming what is led in the JD's terms. Leading work is not managing people, and the answer never lifts a need (user, 2026-11-12).
- **Leadership needs split by activity, not label** (APP-025): leading the role's own team is one need whatever the label; overseeing vendors or staff the role does not lead is its own need, naming who; training and mentoring are their own need unless tied to the role's team.
- **Outcomes line:** outcomes go on their own `- Outcomes:` line with JD lines, never as needs; the CV writer treats each as a theme met by evidence from any function.
- **Ranking:** the ranker judges `role-statement` only; the script writes `repetition N` (distinct JD sections) and `space N` (words in the distinct clauses), and sorts by role-statement, repetition, space, then the ranker's order. (Medtronic: the ranker miscounted sections and double-counted a split clause.)
- **Role research is outside calibration only:** title meaning, siblings, pay bands; the classifier weighs it against the role statement.
- **Downstream reads `jd_needs.md`** for priority, thesis, scope, lead-or-do and what to lead with: hiring-manager, career-strategist, cv-architect, `cv-structure.md`, gap analysis, gap-detector context, both prep skills.
- **Retrieval:** the scorer judges evidence strength only, never sees Demand, and names matched rows; `retrieval_apply.py` maps them to needs.
- **Gap analysis:** per-row verdicts in need order with coverage per need. A verb below leading ("support", "contribute to") sets a contributor bar: taking part is direct evidence; weight unchanged. A **core** row is a required row in a role-statement need, or a Qualification; only unmet core rows count toward the label and must be named in a condition (G14).
- **CV selection (interim):** each required core row keeps one cited entry before any row gets a second; then by rank. Revisited by `design/cv_persuasion_plan.md`.
Refs: `requirements-in-jd-needs-2026-11`, `requirement-kinds-2026-11`, GitHub #89, #88.

#### jd-headings-marked-2026-11
The user confirms which `jd.md` lines are headings once, in role-intake, and `jd_headings.py --write` marks them `## ` (section) or `### ` (subheading); `jd_splitter.py` treats only marked lines as headings (user, 2026-11-24).
- Why: guessing headings from line shape silently dropped short requirement lines ("PMP certification preferred"), and nesting every colon-ended heading under the one above misfiled whole sections. The confirmation already existed but was discarded.
- Marks live in `jd.md`, not a list file that could disagree with it.
- Text with no heading of its own (pay, EEO, company intro) can get an added `## [added] <heading>` on user acceptance: the one change that adds words, tagged so the word check skips it; new applications only, since it shifts the line numbers later steps cite.
- Hard-wrapped JDs: `assemble.py ingest` rejoins a line continued in lower case (`ingest/jd_unwrap.py`), before any line number is cited, so every reader sees whole sentences. Superseded 2026-12-04 (`jd-form-at-intake-2026-12`): `ingest` now copies the JD unchanged, and `ingest/jd_normalize.py before-headings` rejoins after the user's deletions.
- Headings are confirmed on `jd.md` after ingest. (Until 2026-12-04 also before the session log; the session log now starts right after the folder is made, before ingest, so a stopped run keeps its sources on disk and resume reads the step from the scratch files. Role-intake audit item 14. Since an early session log no longer means `jd.md` is ready, the log carries `JD Cleaned Date`; see `jd-clean-split-2026-12`.) `jd.md` is no longer word for word; `jd_headings.py` checks the words are unchanged with marks removed. A `jd.md` from before 2026-11-24 reads as headingless until re-marked.

#### jd-form-at-intake-2026-12
role-intake owns the JD's form: every malformation is fixed when `jd_raw.txt` becomes `jd.md`, and shown to the user there, so `jd.md` reaches every later step as an accurate, consistently formed markdown file (user, 2026-12-03).
- Form only: no extraction, categorization or meaning assigned at intake; every judgment about what a line means stays in jd-extract and later.
- Words are never changed at intake (a wording fix is meaning work). Punctuation is changed only when the fix is obvious, removes an ambiguity, and leaves the meaning unchanged.
- The user removes non-posting material first: `jd_raw.txt` is saved unchanged and copied to `jd.md`, and the user gets the `jd.md` link and a short instruction, deleting what is not needed for the role, then says when done. Their judgment of what belongs is faster and surer than a script's or an LLM's. `jd_raw.txt` is never edited; it stays the backup when a posting has expired.
- The instruction names visible kinds of text to remove, not "what the employer did not write": the user cannot reliably tell who wrote what. It guards against over-removal; conditions such as travel and location should stay, though losing one is low-impact (not in every JD, the user can be asked for them later, and they do not shape the CV).
- Guard: after the user's edit, a script lists every line removed from `jd_raw.txt`; where a removed line looks needed, the user is asked whether it can be put back.
- Why: poorly written and formatted JDs pushed malformation handling into the judgment steps, which were then tuned by guess and test (splitter rules, marker rules). Judgment steps should judge, not repair input. The user can only check against the posting at intake, and some nine skills and agents read `jd.md` directly, so a fix applied later (e.g. in `jd_splitter.py`) would leave them reading the broken text.
- Trigger case: Uniquity APP-012 `jd.md` L23/L24, one sentence on two lines with the second opening in upper case, which `jd_unwrap.py` does not rejoin; the splitter would have received a half-sentence.
- **Step order (user, 2026-12-04).** 1 save `jd_raw.txt`, copy to `jd.md`; 2 user deletes non-posting lines; 3 script lists removed lines, user restores; 4 clean characters (invisible or look-alike characters, tabs, extra spaces in a line; blank lines kept); 5 rejoin wrapped lines; 6 split lines holding several parts (heading, sentence or item; no space after end punctuation); 7 flag repeated lines; 8 punctuation (stray or doubled marks, semicolons that separate nothing): obvious fixes applied, unclear ones shown; 9 confirm, separate and mark headings (a `Label: text` line is split into a subheading only when the text is more than one sentence, user 2026-12-04: the jd-splitter keeps a one-sentence line's label as its `Label:`, but a label over several sentences would attach to the first only; narrowed by the user 2026-12-04: not when the line above or below also opens with a label, since splitting a run of labeled items makes some subheadings and leaves others inline, as in Otsuka APP-026); 10 mark list items `- ` and add a lead-in's missing colon; 11 one blank line between blocks; 12 check the result. Why this order: removed lines are listed before any fix, or fixes would read as removals; characters are cleaned before anything matches on them; rejoining precedes bullets and heading marks, which would block it or turn a continuation into an item; splits, repeats and punctuation are judged on whole lines; headings precede bullets so no heading gets one; blank lines are clues until rejoining is done.
- **The 26 saved JDs (user, 2026-12-04):** all are reformatted by running the new steps from their `jd_raw.txt`, never from `jd.md`, so every step is tested as a new application meets it. The saved `jd.md` files are not evidence of the right form or of the user's preference: they were made on the old assumption that a raw JD was good enough for an LLM to read. Kinds the 26 rarely show (most lost their wrapping and page text at the old intake) are tested on copies of real `jd_raw.txt` files with the problem put in by hand.
- **Semicolons inside brackets (user, 2026-12-04):** `jd_splitter.py` cuts a unit at a semicolon only outside brackets, so 'Paid Time Off (Flexible Vacation Policy; Paid Sick ...)' (Faro APP-020, the one case in 26) stays one unit; the `before-headings` flag for it and the reviewer's warning are gone. Superseded 2026-12-14: no semicolon cuts a unit (`jd-split-meaning-rules-2026-12`, known-leftover bullet).
- **Glued headings are listed (user, 2026-12-14):** the likely-headings list (`jd_normalize.py` `likely_headings`) now also lists, as `glued`, a run of capitalised words that runs into a sentence inside a line. Trigger: three cases reached the live `jd.md` files (Fortrea APP-005 "Job Description Fortrea is ...", "... needs. What You Will Do In this role"; LexisNexis APP-004 "Technical Proficiency Proficient with", a label that lost its colon), found by the decision-tree split test, which had to work around them. Two causes: the list only showed whole short lines and labels opening a line, so Phase 6 had to spot a glued heading unaided; and both postings' headings were carried over in the 2026-12-04 rebuild, never re-judged (`temp/jd_intake_all/p9_compare.txt`, "no runner output"). The check is a list entry, not a reviewer flag: measured on the 26 live JDs it lists 47 runs, 3 real; Phase 6 already removes non-headings from the list, so a false entry costs a line, not an agent call. A label missing its colon is asked about in Phase 6 and fixed in `jd.md`. A rerun that reuses the earlier headings judges the glued entries too, since reuse otherwise skips the list and would carry a missed glued heading forward. The three lines were fixed by hand in the live `jd.md` files. Not taken on: wording errors the employer wrote (Medable APP-008 S-015 no connector, Takeda APP-006 S-015 "within"), which cleaning cannot fix without rewording, and job-title lines, which a title match cannot remove reliably (2026-12-04).
- **Prose marked as items, accepted (user, 2026-12-04):** `after-headings` makes two or more one-sentence lines in a row list items, so one-sentence paragraphs become items (9 cases in 6 of 26 postings, e.g. BeOne APP-027 General Description). Accepted: `jd_splitter.py` strips the mark, so units are unchanged; length does not separate them (107 of 800 real items exceed 25 words); a reviewer judgment per run costs more than the cosmetic gain.
- **Job-site labels (user, 2026-12-04):** `ingest` leaves LinkedIn's "About the job" (config `job_site_labels`, first 3 lines of text) out of `jd.md`; Phase 7 still lists it. It is the page's label, not the employer's: in 16 of 26 postings, and Phase 6 left it in 6, where Phase 9 then asked whether to leave it off the headings, leaving it behind as a sentence. A posting's own title line ("Job Description", Vertex) stays a Phase 9 question. Also dropped: a line that is only a web address (user, 2026-12-04; Uniquity APP-012 `www.uniquity.com`, which the rejoin step had glued onto `Remote`); an address inside a sentence stays, and the rejoin step (in `jd_normalize.py`, merged from `jd_unwrap.py` 2026-12-04) never joins a line opening with an address or email.
- **The form leads (user, 2026-12-04):** a downstream script that breaks on the new form is updated to read it; the form is not bent to keep an old parser working.
- A missing end mark at a line's end is not a problem of its own: it harms nothing once wrapping is fixed, but makes a complete item look wrapped to the rejoin step (`PMP certification preferred` above a lower-case line).
- Kinds were inventoried on 26 `jd_raw.txt` files written 2026-12-04 from each `jd.md` (heading marks and identity header removed; Uniquity, BI and Faro from their first commits, which were closer to the posting). Most are single-file: hard wrapping only Uniquity, run-together parts only BI; 24 of 26 have no bullet markers at all. Counts and examples: `temp/jd_intake_form/inventory_out.txt`.
- Broken-line check measured 2026-12-03 on all 26 `jd.md` (661 line pairs; labels one reader, 2 real breaks, so rates are thin): a line ending in a comma or joining word flagged 3 (1 real break, 1 list lead-in missing its colon, 1 stray comma); a spaCy "next line's root is not a verb" signal flagged 323 (about half of all pairs, since requirement bullets are noun phrases) and was rejected.
- **A missing full stop between two sentences on one line is not checked (user, 2026-12-04).** Measured on the 26 reformatted copies (`temp/jd_intake_form/form_run/`): "lower-case word, capitalised word, lower-case word" flagged 75, and 15 once a joining word before the capital is excluded; all 15 were names or capitalised nouns mid-sentence (one reader), and no real case exists in the 26. It catches a planted case, which would merge two requirements into one unit. Build it only when a real posting shows one. Flags: `temp/jd_intake_verify/stops_flags.txt`. Superseded the same day by `jd-form-review-2026-12`: the check is built, flagged broadly and judged by the reviewer agent.

#### jd-form-review-2026-12
What a fixed rule cannot settle at intake is flagged by script and judged by an agent: `jd_normalize.py before-headings` flags broadly, the `jd-form-reviewer` agent gives each flag fix (an exact line-break or punctuation edit), dismiss or ask, and the user sees only the proposed fixes and the questions (user, 2026-12-04).
- Why: a missing full stop between sentences and a title broken onto two lines cannot be told from a normal line by rule (15 and 64 flags on the 26 saved JDs, 0 and 1 real), so showing every flag to the user costs far more than it catches; judgment on a small slice settles them.
- Measured before building (`temp/jd_intake_verify/review/`): 103 flags from the 26 JDs plus two planted cases, each shown to the agent with one line either side; two independent agents fixed all 3 real problems with the right edit, dismissed all 79 false alarms (labels one reader), made no wrong fix, and agreed on 101 of 103. Of the 17 flags the user saw before, the agent settles only 2; repeats need the posting, so they stay asks (replaced 2026-12-04 by repeats judged by section, below).
- **The user approves each proposed fix** against the original line (approve, reject, or their own change): the evidence for fixes is 3 cases, 2 planted. Dismissals are never shown, since a dismissal leaves the line as posted. Asks go to the user with the changes they could choose as option edits, which `jd_review.py apply` makes together with the approved fixes (2026-12-04, role-intake audit item 15; before, the user edited `jd.md` by hand and the phase reran).
- **No trigger to drop the approval step.** Each fix and the user's answer go to `personal/jd-review-log.md`. A threshold of 20 approved fixes, written here 2026-12-04, had no basis and was never agreed by the user; removed 2026-12-08 along with the question it raised.
- Edits move line breaks and punctuation only; `jd_review.py apply` refuses any change to the JD's words, except deleting a line, or a block of lines (`delete L<a>-L<b>`), that appears elsewhere (an accidental copy). The block delete was added 2026-12-04 because a repeated block is one flag, which a one-line delete could only half fix; the item shows every copy so the agent can name the one to delete (user chose this over sending every repeated block to the user). Answered flags are recorded per application, so a re-run of Phase 8 does not review them again.
- **A repeat is judged by section, not by whether the posting shows it twice (user, 2026-12-04).** A second copy adds nothing to later steps whether or not the posting has it, so "is it in the posting" decides nothing. Copies under the same heading: the agent proposes deleting the later ones. Copies under different headings: an ask, because the section a line sits in carries meaning (Required vs Preferred) and a wrong delete moves it silently; the question names each copy's line and section, says later steps read the line as part of the section that keeps it, and recommends one. Headings are not marked at Phase 8, so `jd_review.py items` labels each copy with the nearest likely heading above it (`Under:`), a guess the agent may overrule. Found on the rerun of the 26 (Gilead APP-011: the mission paragraph before the first heading and again under "Job Description", asked as "is it in the posting").
- Found while building: a flag's line number was searched for from the top of `jd.md`, so a title flag matched the identity header's `**Role:**` line; the search now starts below the header, and an edit may not touch it.

#### jd-clean-question-form-2026-12
Every jd-clean question to the user has one form: what is wrong and where, the text cut to the words around the change (5 either side; a whole line to 14 words), one question with its answers in brackets, one per message (user, 2026-12-14). `scripts/ingest/jd_ask.py` builds it; `jd_review.py show`, `jd_leftover.py show`, `jd_removed.py --ask` and `jd_rerun.py deletions` print the blocks, and the skill shows them word for word. Questions the skill writes itself carry fixed wording in `SKILL.md`.
- Why: questions showed whole lines, item ids and long explanations, which slowed the user and confused them. A script holds the form fixed; left to the model, it drifted into long text.
- Item ids stay out of the blocks: an answer key above them maps each to its id for `apply`.
- `jd-form-reviewer` reasons and questions: at most 20 words, no quoting the line (the block shows it), `line 12` not `L12`.
- Test: `tests/run_tests.py` `test_jd_clean_questions_are_short_and_in_one_form`.
- **role-intake too (user, 2026-12-14),** fitted to its questions: most ask for information, not a yes or no, so the first line says what is needed, indented lines give the ways to provide it or the values to check, and the answers in brackets name the forms a reply can take. Wording is fixed in `.claude/skills/role-intake/SKILL.md`; no script prints these, since each is asked once and holds no JD text. The slug is shown as "Short name" with the folder name it makes.

#### jd-leftover-review-2026-12
After the user's own deletions are checked (role-intake Phase 7), the `jd-leftover-reviewer` agent lists the lines the job site added that the user left in; the user answers delete or keep for each, and `jd_leftover.py delete` removes only listed lines (user, 2026-12-04).
- Why: the user may not do the deletions they are asked to, and anything left in is read later as part of the job. A check costs one agent per application; a missed line costs nothing more than a question.
- **What goes:** a line the job site added, not the employer. Where that cannot be told, the line goes if keeping it could not change how a CV is written or an interview prepared (user's test). Facts about the job (pay, location, schedule, job type, work setting) and section headings always stay, even when the site shows them in its own header: without that rule the agent flagged "Job Description" headings, an office address and a work schedule.
- Measured on 11 unedited ads (LinkedIn, Indeed, Ladders, a job board, a company careers page; `temp/leftover_raw/`), against a list of 77 lines to delete written by Claude before either check ran: a pattern check (emails, phone numbers, button words, consent and copyright lines) caught 10 with 4 false alarms and was not built; the agent caught 56, then 75 with 21 wrong after the user's test was added, then 73 with 5 harmless extras (a second copy of the company name, an application tip) after the job-facts rule. The 4 it leaves are job-board category tags. The list and the agent are both Claude, so the rates may flatter it.
- **The company's own team and leaders stay (user, 2026-12-04);** only recruiter or agency contacts go. Interview prep uses team shape and reporting line (`rules/interview-types/hiring-manager.md`, `peer-team.md`); found on Uniquity APP-012, whose team list names the CMO and VP Clinical Operations. `templates/jd_edit_instruction.md` changed to match.
- Kept in Phase 7 rather than a new phase, which would have renumbered every later phase across 9 files.

#### jd-clean-split-2026-12
role-intake's cleaning steps (deletions, their check, the layout review, headings, final layout) became the jd-clean skill; role-intake ends once `jd.md` is saved (user, 2026-12-04, re-audit item 6).
- Why: cleaning is rerun on applications whose intake is long finished, each time a cleaning script changes while jd-extract is built; until now that ran through one-off scripts in `temp/`, outside any skill. A split also gives cleaning its own resume check.
- **A rerun starts from `jd_raw.txt`, never from the current `jd.md`** (user): updating an update makes it hard to tell what the current steps produce from what an earlier pass put right. The scripts and agents run fresh every time.
- **Reuse or redo, asked separately for deletions and for headings** (user): `jd_rerun.py` saves the cleaned `jd.md` first and replays from it. Deletions are matched by words, because the layout steps joined and re-punctuated lines; a heading is placed only when it is unambiguous, and the rest go to the user. Measured on the 26 saved JDs: deletions replayed exactly (Gilead identical; Uniquity differed only by layout-review joins, which a rerun proposes again); headings placed in every case but the site label "About the job", which ingest now leaves out.
- **The session log's `JD Cleaned Date` gates role-research** (re-audit item 1): the log exists from role-intake Phase 5 (Phase 1 since 2026-12-07), so its presence no longer means `jd.md` is ready. `ingest` resets the date to pending on every rebuild, and `jd_headings.py` may add headings after research exists while it is pending. A log older than 2026-12-04 lacks the line and passes; writing the date adds it.
- Cost: one more command per new application, and the user's open question ("anything else, or approve moving on") at the end of each skill.
- **Audit fixes (2026-12-07, two independent reviewers of `b24a1e2`):** a rerun is under way while `scratch/jd_before_rerun.md` exists; `cleaned` removes it, so a stopped rerun resumes at the reuse question instead of passing for a first run. `save` moves jd-extract's scratch files into `scratch/before_rerun/` (moved, not deleted, so old outputs can still be compared), because jd-extract resumed at its apply step and then stopped on units the rebuilt `jd.md` no longer gives; jd-extract also refuses to start while the date is pending. `role_intake_qc.py` allows a missing `JD Cleaned Date` line, since `init --replace` cannot add it once research exists. jd-clean's leftover check and its hand-off became phases of their own (now Phases 4 and 9), so the resume check and a correction route to a phase start. Reused deletions go through the same deleted-line check as the user's own (user, 2026-12-07), and a line the user had only shortened, which a rerun brings back in full, is listed for them to shorten again (0 such reports on the 26 saved JDs). A rerun can be cancelled (user, 2026-12-07): `jd_rerun.py restore` puts back the saved copy, jd-extract's files and the earlier cleaned date, which `save` records in a scratch state file.
- **Fixes from the first full run with reruns (2026-12-07, Veeva APP-002 on the test data):** a line put back takes its `jd_raw.txt` blank lines with it, replacing any a deletion left behind, because the user deletes a section's blank lines with its text and the layout steps read a blank line as a break (a line put back without one could be joined onto the line above); the replayed deletions likewise leave one blank line, not two. `jd_removed.py --done` records the deleted-line check as answered (`scratch/jd_removed_done.txt`), because nothing on disk showed it, so a stopped run asked every question again and a rerun's replay deleted the lines the user had put back. On reuse, Phase 6 always runs step 3 (text under an unrelated heading): a line put back this time but left out last time had landed under "Compensation" with no question asked.

#### jd-marking-pass-2026-11
Before any split, jd-extract marks each unit of `jd_sentences.md` keep, condition (employment condition), organizational or boilerplate; marked units move to an appendix of that file, so later steps see only units that feed retrieval, gap analysis and CV writing (user, 2026-11-26). Nothing is deleted. Why: boilerplate and conditions came out as activities.
- One `jd-marker` agent per JD; the decision procedure lives only in the agent file (now a tree, `jd-marker-decision-tree-2026-11`).
- Definitions say what a category is, not lists of exclusions. Boilerplate is about the company as a whole, not the role's own team (APP-013). Application and contact details, and names of people in the posting, are boilerplate; job title lines stay kept. Company employment practices for current employees are boilerplate, but not an equivalency statement (APP-014), which gap analysis needs. "Other duties as assigned" is boilerplate: it describes no work.
- **Reason column, no shortcuts:** every non-keep answer states the deciding question and the sentence words it relied on, and `jd_marks.py apply` refuses one without. Why: asked to walk its steps, the agent twice reversed answers it had reached on one shared word or despite its own doubt (APP-016, APP-018).
- `jd_marks.py prefill` writes every Unit ID with a blank answer, so none can be dropped or mistyped; `apply` refuses blanks, unknown answers and changed IDs, then rewrites `jd_sentences.md` from `jd.md`.
- Appendix, not inline tags: the body stays clean and nothing parses tags. Separate groups, since conditions still reach gap analysis's eligibility check and organizational lists remain available to CV writing.
- **Organizational** (user, 2026-11-26): a competency list the JD says applies to all employees (BeOne's global competencies). Not boilerplate (they are asked of the candidate) and not worth splitting (not role-specific). Only when a heading or lead-in names the list company-wide, not a plain "Competencies" (APP-026); the lead-in goes with the list. Bullet runs are never joined into one unit, which would merge real requirement lists.
- `jd_sentences.md` became an outline (`- <Unit ID> (L<line>) <text>` under headings).

#### jd-marker-decision-tree-2026-11
The jd-marker's prose steps are replaced by a yes/no decision tree (N1-N7, N3a, N4b, N5b) in `.claude/agents/jd-marker.md`; the agent writes the deciding question and quoted words as the Reason, checked by `jd_marks.py apply`. Final as v9 (user, 2026-11-30).
- Why: the prose steps drifted run to run (v7 averaged 9 training and 11 unseen errors per run); a tree fixes the order of questions.
- Test: answer keys for the 26 applications and for 10 unseen JDs (`temp/jd_marker_test/eval/`). Target 99% on each, over three runs (about 3 errors per run are noise). v9: training 3, 8 and 5 wrong of 1,194; unseen 2, 2, 2 of 521. The unseen errors shaped v9, so that rate overstates new JDs.
- Rules carried into the tree: pay and benefits text, including pay philosophy and lines referring back to pay, is condition; a LinkedIn tag is read by its meaning (#LI-Remote is a location condition); right to work is condition; label lines stay keep; a line that only points elsewhere is boilerplate; there is no "unsure": an unsure walk ends at keep.
- Company culture and recruiting lines, including "we look for people who..." (BeOne, Faro, Gilead), are boilerplate unless a heading or earlier line names a company-wide list (user, 2026-11-30). APP-022 S-001 is boilerplate.
- Context (heading, lines before and after) is read for N4b, N5b, fragments, or any question the sentence's own words cannot answer; a Reason decided by context says `context:`.
- Organizational stays narrow: widening it to every company quality or value, so the CV writer finds them in one place, was tried (v10a) and tripled the errors. The CV writer's need to find company values stays open (GitHub #98).
- Accepted residual errors: N3a catches vague but named duties (APP-018 S-038, UT-08 S-019); the BeOne "we look for" line is mostly kept.
- The tree does not use company research, so the agent no longer receives it (2026-11-30).
- Physical demands are condition (user, 2026-12-14): N4 and N7 now say a physical demand of the job (standing, sitting, lifting, staying in one place) is a term even when worded as an ability. Why: the 2026-12-14 run on the 26 cleaned JDs marked Thermo Fisher APP-013 S-048 and APP-014 S-039 ("Able to work upright and stationary for typical working hours") keep, against the reviewed condition; "Able to" read as a qualification under N4's "rather than ... a qualification they have". The only physical-demand sentence in the 26 JDs; the user expects it to be common in others.
Refs: `jd-marking-pass-2026-11`.

#### role-extract-splitter-2026-12
Neither the spaCy parser nor the DenseX propositionizer splits JD lines into requirements (user, 2026-12-01). Claude splitting each kept line into one-fact statements is the method under test; O*NET is under evaluation as one categorization layer (`open_questions.md`).
- spaCy (`en_core_web_trf`): 248 parser mistakes counted across the kept units of 10 applications, in 40% of units; the largest cause, lists and words shared across list items, has no safe repair before or after the parse, and the parser cannot be tuned. Inventory: `temp/spacy_probe/kinds/merged.md`.
- DenseX propositionizer (`chentong00/propositionizer-wiki-flan-t5-large`), 3 applications: did not expand lists and invented statements from headings.
- Claude splitting (`probes/onet/split_prompt.md`), 3 applications, 2 runs: lists expanded, almost no words from outside the line, about 60-65% of facts packaged the same across runs (differences are granularity).
- Method rule from this work (user, 2026-12-01): no fix or rule for any step until every error is listed, merged by cause and counted.
- Removal of the installs waits on the path choice: GitHub #100.
- **Old pipeline removed (2026-12-01):** `jd-splitter`, `jd-needs-ranker`, `qc-role-extract`, `role_extract_assemble.py`, `role_extract_qc.py`, and the SPLIT, KINDS and RANK rule sections. Kept: `jd_demand.py` and `jd_bar.py` for the new split's statements; `jd_extraction_tables.py` as the reader of existing `jd_needs.md` files. The unit definition moved to a SENTENCES section, and the slot definitions to SLOTS.
Refs: `jd-marking-pass-2026-11`.

#### jd-split-form-2026-12
jd-extract Phase 4: a new `jd-splitter` agent (the name of the removed one, reused) splits each kept unit into one-fact statements in `<scratch>/jd_split.md`, from the probe prompt `probes/onet/split_prompt.md`; `jd_split_check.py` checks it (user, 2026-12-01).
- **The check fails the run**, not only reports: a skipped unit, an added word or a dropped word. One rerun gets the problems in `<scratch>/jd_split_problems.md` and fixes only the units named; a second failure stops the skill, as Phase 3 does. Why: report-only would let a real loss reach later steps unseen.
- **Labels are kept, on their own line.** The probe prompt dropped a unit's lead-in label, but labels can carry requirements the sentence does not (APP-026 S-012 "AI and ML Models": "ML" is only in the label). A word check cannot tell whether a label adds meaning, and a duplicate costs less than a lost requirement. The user's alternative, the label as a prefix on every statement, was rejected: two facts per statement, and the label's words pull the O*NET search.
- **O*NET labels statements; it does not replace them** (user, 2026-12-01). The probe found the right O*NET item for only about half the statements O*NET should name, too inaccurate to stand in for JD wording in a CV. So later skills read the statements, and their size matters.
- **A shared beginning is written once, as a `Head:` line** (user's proposal). Only a beginning: a shared middle or end written once rebuilds the original sentence. Shared endings stay repeated.
- **Short numbers:** statements are `- 01`, `- 02` under `## S-NNN`; the full ID (S-001-03) is the unit ID plus the number, built by a script, and written in full only where a statement is cited apart from its block. A letter suffix was ruled out: S-046a already names a semicolon part.
- **No added "The role":** a line with no subject stays without one. It existed only to make full sentences, and fragments match O*NET's own verb-phrase items better.
- **Size, APP-029:** kept lines 13,100 characters; full-sentence split 37,512; heads 25,242; short numbers 21,194. Linking words ("is", "the", "includes") stay: the user judged the saving not worth the risk to downstream understanding. No size target.
- **A slash pair stays one statement** (user, 2026-12-02), whatever the slash means: one concept ("AI/ML"), alternatives ("SAS/R") or both; keeping it whole never loses meaning, splitting it creates false requirements, and the rule needs no judgment. If O*NET matching suffers, its search step replaces the slash in the query text only, by script.
- **Words a unit may not lose:** not, may, must, should, can. Dropping one changes meaning ("must not share" to "shares", "may include" to "includes"). "will" may be dropped: in a JD "will develop" and "develops" state the same duty (APP-026).
- **Stemmer:** the suffix is cut before a final "e", so oversee/oversees match; bases of two or three letters are cut, so go/goes and use/using match (APP-026).
- **File name** `jd_split.md`, matching the step and `jd_split_check.py` (user, over `jd_statements.md`).
- **Meaning: checked, see `jd-split-meaning-rules-2026-12`.** All words can be present with the relations between them wrong. `jd_split_review.py` writes `<scratch>/jd_split_review.md`, each unit with its block beneath.
Refs: `role-extract-splitter-2026-12`, `open_questions.md` "Role extraction".

#### jd-split-meaning-rules-2026-12
The splitter's meaning rules, set over a two-reviewer loop on APP-028, APP-029 and APP-026 (user, 2026-12-02). Rules live in `.claude/agents/jd-splitter.md`, grouped as Lists, Examples and parts, Phrases attached to a statement, Purposes, Requirement wording.
- **Review method:** two agents review each split independently with one prompt; findings are grouped by cause and split into both-agreed and one-only; Claude checks them before the user sees them. The prompt lists the intended behavior so reviewers do not flag it. Prompt: `temp/jd_split_review/meaning_review_prompt.md`.
- **Keep a list whole whenever splitting could create a requirement the job did not state:** a choice ("or", "and/or", "any of", "one of"); a slash pair, whatever it means (if O*NET matching suffers, its search step replaces the slash in the query text only); describing words before one noun; words naming one thing; a thing that must be both at once; the span of one thing after "across" and similar words; an example list. Keeping whole never loses meaning; splitting made false gaps. The describing-words rule reversed the earlier "leave dynamic, intuitive split" on reviewer evidence that splitting lets either quality alone satisfy the requirement.
- **Expand an "and" list,** repeating what the items share; an "including" list joined by "and" names parts and is expanded.
- **A phrase stays inside the statement it limits** (limits, reasons, conditions, "particularly", how, a "with" that narrows the item, a "to" phrase after "using", "applying" or "leveraging"). Only who or where the role's work as a whole happens is its own statement.
- **A "with" phrase that adds a requirement a candidate could meet or miss on its own is its own statement**, after a list or a single item (changed 2026-12-02 from "'with' on a single item stays inside": that rule merged a degree and an experience requirement on Formation Bio S-023/S-025, and contradicted the review prompt).
- **A purpose is never a fact:** it keeps "to"/"so that"; its subject is what achieves it, or the verb's "-ing" form with its object; a "that" clause after a list is a purpose for each item. `jd_split_check.py` allows "to" for this.
- **Rule review, 2026-12-02** (one reviewer read the splitter rules cold for wrong, too-specific or conflicting rules; 13 findings): tests now go by meaning, not surface words (span lists, labels vs colon lead-ins, a "with" that adds a requirement); a purpose's subject is the noun after a "that" clause and the action's "-ing" form after a "to" phrase; a trailing example list stays only on the items it illustrates; comma-only lists expand like "and" lists; an added linking word never changes how strongly the line wants something. Left open: whether describing words before one noun ("CRO and vendor oversight") should expand; batch 2 reviewers flag them without exemption, counted apart from the error rate. Not changed: "including ... and" lists stay parts (decided); head grouping (no effect on statement text).
- **Not every "that"/"to" is a purpose** (added 2026-12-02): a limiting "that" clause, a "to" after "using/applying/leveraging", and the line's main verb stay as written (Thermo Fisher S-030, Formation Bio S-019, WCT S-011).
- **Heads:** the longest shared beginning; a subgroup sharing a longer one gets its own head. Head form kept over full sentences: a blind read of 30 units scored 1 minor miss against 0, at 24-33% less size.
- **Stop point:** rule changes stopped at about 5 problems per round in about 670 statements (under 1%): 4, 8, 5 over the last three rounds, landing in different places each run. Most are words whose reach the job line leaves ambiguous (a leading "real-time", a trailing "without direct authority"); a rule that picks one reading gets flagged on the other. More rules moved problems rather than removing them.
- **A list a verb brings together stays whole** (user, 2026-12-14): "integrates", "combines" and the like; a purpose drawn from it keeps the whole list as subject; a second verb sharing the list ("leads and integrates") is still expanded. Why: batch 1 rerun 2 split Thermo Fisher S-011 and S-018 per item (21 of its 23 clear errors); S-018 had kept its purpose subject whole in rerun 1 and was split by the 2026-12-03 purpose-subject rule. Results: `temp/jd_split_review/batch1_rerun2_results.md`.
- **Known leftover: a unit cut at a semicolon can lose its referent** (user, 2026-12-14): Faro S-024b "examples include ..." does not say what of; the referent is in S-024a. Left: the parts share the sentence number, so later steps can rejoin them, and a fix would change Phase 1 units in every application. **Reversed the same day (user, 2026-12-14):** `jd_splitter.py` no longer cuts at semicolons; a unit is one sentence. Why: the decision-tree split test (`temp/jd_split_review/tree_test/`) finds several main points in one sentence by itself, so the cut did no work the splitter needs, and the orphaned parts (Faro S-024b, BeOne S-018b "consulting and industry experience are equally valued") were input defects the splitter had to work around. Cost: 21 sentences in 13 live applications merge their a/b parts; sentence numbers do not change, so other units' marker answers stay valid. Also 2026-12-14: a sentence end now accepts a digit after it ("...applied AI. 4+ years of leadership experience", LexisNexis APP-004; the only change across the 26 live JDs).
- **Pass line: at most 1% of statements wrong** (user, 2026-12-14), judged on the batch 1 rerun with batch 2 as holdout. The last batch 1 rerun had 16 of 858 wrong (1.9%). A statement is not counted wrong when its job line supports both readings of a shared word's reach (user, 2026-12-14): a split cannot be more precise than its source; each such case is judged one at a time.
- **The registered agent caches its prompt for the session:** edits to `jd-splitter.md` did not reach the registered splitter mid-session (APP-028 S-010 unchanged across two rule changes); a general agent reading the file applied them. Test a rule change in a new session, or by having a general agent read the file.
- **Not yet known:** whether the split serves retrieval, gap analysis and CV writing.
Refs: `jd-split-form-2026-12`, `open_questions.md` "Role extraction".

#### sentence-parser-2026-12
jd-extract Phase 4: one agent, `sentence-parser`, breaks each kept sentence into pieces and labels each piece in the same pass; `sentence_parse.py` checks its form and adds each sentence's heading (user, 2026-12-29). It replaced the splitter (`jd-split-form-2026-12`), the labeler (`piece-labels-2026-12`) and the planned stitch; their agents, scripts, tests and the label tree are in `temp/retired_splitter_labeler/`. Every version and its figures: `probes/sentence_parser/README.md`.
- **Why:** the splitter gave different pieces for 28% of sentences between runs and its accuracy was never measured; the parser's instruction states what the pieces are for and what a piece is, and measured 0.1% of pieces wrong where two reviewers agree and 0.3% where either flags (version 15, seven postings, two runs each).
- **The user's targets:** accuracy under 1% of pieces wrong; two runs need not give the same pieces, only no error in either.
- **A piece is one thing the employer needs,** in the sentence's words, read alone. Every combination of two lists is its own piece. Three exceptions, each the user's: a choice is one piece; things the sentence joins to each other are one piece; a list of where the work is done or who it is done with stays whole on the context line, because such experience transfers and need not match exactly.
- **Labels:** Tasks and Work Activities are one label, Tasks; knowledge stays inside Skills; a purpose or result is its own piece, labeled Tasks. Leeway and Why are gone as labels.
- **Prose, not a decision tree** (user, 2026-12-29: "prose works and its not bloated"). A worked example per label is held back for use only if the labels drift and no wording fix is plain.
- **The script checks form only:** every kept sentence parsed, labels from the agent's own list, lines well formed. It does not check words, because a piece may reorder and repeat the sentence's words to read alone.
- **No reviewer runs in the skill.** Reviewers were the measuring tool, not part of the process.
- **Known and left:** one mixed team can read as two teams (user: not an issue); a named party or area that does not transfer is only context, so the gap step must be able to treat a context item as a gap; "this vision" with its sentence deleted in cleaning cannot be resolved.
- **Not yet known:** how it does on a posting none of versions 13 to 15 were tested on; whether the pieces serve retrieval, gap analysis and CV writing.

#### piece-labels-2026-12
**Replaced 2026-12-29 by `sentence-parser-2026-12`.** jd-extract Phase 5: the `piece-labels` agent gives every main piece of `sentence_pieces_validated.md` one label, by the four questions of `design/label_tree_v11.md`; `piece_labels.py` builds what it reads and checks what it writes (user, 2026-12-28). How the questions were reached and measured: `design/jd_split_design.md`.
- **One pass, headings on every piece** (user). The tests before it ran Q4 as a second run on the None pieces alone, for fear a heading would change a label Q1 to Q3 had right. Measured on the 378 unseen pieces, three Opus runs: the single pass split 2 pieces between runs, as the two runs did, and no label was made wrong by a heading.
- **The agent is told the employer's name** (user), one `Employer:` line from the session log's Company. Why: Q2 leaves the employer's name out, but the agent was never told who the employer is, and labeled "to ensure the growth and success of Globus" and two "for broader UT organization" pieces Tasks on the name, with and without headings. Accepted: a short form the posting uses ("UT") may still be missed. Not measured before building.
- **Known miss** (user): "collaborate with other functional leaders to ensure the growth and success of Globus" is a purpose, not work, and is labeled as work. The splitter makes the verb after "collaborate" the main action, and Why is closed to a unit with an action. 1 of 70 such sentences in 33 postings; a new question on every action piece to catch it was judged not worth the risk.
- **Shown as tested:** one block per main piece with the pieces linked to it, blocks in a fixed shuffled order. Posting order would put the main pieces of one sentence side by side, which was never measured.
- **Output:** `sentence_pieces_labeled.md`, the validated pieces with `, label: <name>` in each main piece's tag; the validated file is not changed. The agent's answers stay in `piece_labels.tsv`, so a wrong label can be traced to the question that gave it.
- **On a failed check** the agent runs once more; on a second failure the labels that pass are saved, marked provisional and logged in `design/build_issues.md`, and the user is not asked. In six runs of 378 pieces no line failed the check.
- **Names** (user): the agent is named for what it writes, as `sentence-pieces` is.
Refs: `jd-split-meaning-rules-2026-12`, `artifact-skill-qc-internal`.

### gap-analysis

#### gap-analysis-work-state-coverage-2026-11
`gap_analysis.md` carries `## Work-State Coverage` (after Partial-Match Cases): for each work-state the role is classified with, the entries tagged with it exactly, or "no entry matches exactly" plus the adjacent work-states that do and a flag that the interview will probe it. `gap_assemble.py` computes it through retrieval's own parser and adjacency, so counts match retrieval. Work-state only, the axis with a shown silent case (GitHub #53: three pivot roles never surfaced it). Analyses before 2026-11-05 lack it.

#### gap-analysis-architecture-2026-05
Runs after retrieval; the user's pursue / don't-pursue stopping point and the handoff to CV, prep and career brief. Reads `jd_needs.md`, `research.md`, `retrieval.md`, the session log's axes and the user-info eligibility sections; writes `gap_analysis.md`, a session-log pointer section, and staging entries in `personal/profile/profile_updates_pending.md`.

**Unit:** one record per requirement, status `covered`, `closed` (the user's new information resolved it; queued for staging), `language-shift`, `partial-match` (real transferable experience, real gap beneath; the CV cites it without overclaiming), `interview-deferred`, or `unresolved`.

**Phases:** intro; load; eligibility check (flags let the user override or stop, no automatic short-circuit); detection by `gap-detector` (arc first, per `arc-composition-for-high-impact-roles`); interactive closure loop (new information staged); gap themes and recommendation; assemble (`gap_assemble.py`, `staging_append.py`, `session_log.py`); QC; decision and handoff (yes: offer profile-update now or later; no: record `not-pursued` under `## Closed` and wipe scratch).

**Coverage picture, not a fit score (2026-11-05, GitHub #59).** The percentage was optimistic (`language-shift` earned full credit; APP-020 read 89.2% or 62.2% depending on one constant), and whether a translation lands depends on the reader, which no constant fixes. The artifact leads with a script-computed count table by type and status, then gap themes. A demoted score and a graded language shift were rejected.

**Gap themes:** every language-shift, partial, deferred and unresolved requirement sits in exactly one theme of one kind: `reader-dependent`, `reader-independent`, `structural`, `strong-ground`. It separates what to prepare regardless from what the company's reading decides.

**Recommendation:** `Proceed`, `Proceed with caution` or `Do not pursue`, a short rationale, and at least one `Depends on` condition specific enough to settle at a screen. Every unmet core requirement is named in a condition (G14; APP-028 had passed naming one of two). Eligibility lines end in one of `confirmed`, `open` (ask at the screen), `override`, `stop` (G15). Scripts prove presence; the judgment agent judges quality.

**Outputs:** `gap_analysis.md` is current state (re-runs overwrite); optional sections render `_(none)_`. The session-log section is a pointer and headline only. Staging entries (`PU-NNN`) are concise structured context, not paste-ready content; profile-update adapts them to each document's conventions.

**QC:** `gap_qc.py` mechanical; `qc-gap-analysis` judges Notes substance from the artifact only; capped at 3 with route-back; provisional ship otherwise. Closure checks anchor on the list of staged IDs, since eligibility attestations stage nothing.

**Interfaces:** the detector returns a compact shape for `covered` (ID, verdict, evidence IDs) and full detail only for the rest. The assembler reads requirement text itself; the skill passes only per-run decisions. Phase 4 asks for cross-CV framing guidance, written to `## CV Notes` and read by the cv-architect as a standing constraint. Staging runs before assembly so each `Closure ref: PU-NNN` resolves.
Refs: `role-evaluation-and-cv-targeted-separate`, `arc-composition-for-high-impact-roles`, `retrieval-architecture-2026-05`, `role-intake-critical-requirements-extraction-2026-05`, `gap-analysis-schema` (deferral, resolved), `respect-profile-doc-conventions`.

#### gap-analysis-cluster-derivation
**Not used** (the skill renders requirements in need order). If adopted for presentation: clusters are the distinct competency areas a hiring panel would assess separately; the JD sets the count, not a target range (the old "3-5 clusters" forced bundling). More than about 10 suggests over-splitting; fewer than 3, a shallow read.
Refs: `role-evaluation-and-cv-targeted-separate`, `arc-composition-for-high-impact-roles`, `gap-analysis-architecture-2026-05`.

#### gap-verdicts-from-checked-claims-2026-11
The gap-detector answers each part of a requirement with proof and sets no verdict; `gap_verdicts.py` checks each quote and absence claim, then derives the verdict (GitHub #72). Silence is its own answer, never a gap. `partial` is normal, since JDs list more than any one candidate holds: it names what is shown and open, and the recommendation weighs whether the open part matters, not how many there are. On APP-023 the old format repeated a wrong "eTMF only" claim and read silence as a gap; the new one did neither. Cut-offs are provisional, from one run. Double runs were not adopted (two old-format runs differed on 2 of 45).

#### gap-evidence-profile-order-2026-11
The detector's evidence files lay entries out in profile order: under their `## ` section, `### RL-NNN` role and `--- <label>` topic-group lines (restated at the top of a file that starts mid-group), then narratives. Why: gap analysis needs one experience seen whole, and score order scattered the atomic entries of one topic group (APP-027 called CR-023 a gap while its pieces sat unread as a set). Not grouped by requirement: that breadth is the CV's need (#81). Detector verdicts already vary between runs (#72), so one before/after run cannot attribute every change to the layout.
Refs: `ex-topic-groups-2026-10`, `gap-analysis-architecture-2026-05`, issues #72, #81.

### cv-content

The skill is **cv-targeted** (`cv-targeted-name-and-structure-2026-05`); slugs keep the `cv-content` prefix. It writes `cv_content.md` (text only); `cv-render` makes the .docx.

#### cv-content-structure-decisions-2026-05
Set 2026-05 from a literature review reconciled with the legacy archetypes.
- **Home:** CV structure and writing rules live in rule files (`rules/cv/cv-structure.md`, `cv-writing.md` per `cv-structure-and-writing-split-2026-11`), read like the axis files; not in SKILL.md (bloat, not reusable) and not in the format spec, which stays rendering only.
- **Two bands:** evidence band (Professional Summary, Core Competencies, Professional Experience, then relevance-gated work-output sections: Selected Projects, Publications, Research) and a credentials tail (Education, Certifications & Training, Technical Proficiencies last). Work output sits in the evidence band because on an industry CV it reads as work product, not credentials.
- **Selected Projects** are relevance-gated, not included just because entries exist; pure leadership roles omit them unless a project evidences a requirement.
- **Length:** senior IC 2 pages (3 for deep histories); leadership 2-3, hard ceiling 3; 4+ a flagged exception only. Length follows relevance-prioritized content within the ceiling: never pad, never drop high-relevance content to hit a lower count.
- **Summary:** a guideline, default 3-4 sentences, with a line cap.
- **Line economy:** lines, not sentence counts, are the binding constraint, since long units break count proxies.
- Experience density per `cv-section-structure-professional-vs-earlier-roles`.
Refs: `cv-format-spec-from-axes`, `cv-targeted-content-rules-from-axes`, `format-spec-cv-boundary`, `role-evaluation-and-cv-targeted-separate`, `retrieval-architecture-2026-05`, `dont-anchor-on-stale-specs`.

#### cv-content-agent-architecture-2026-05
Single writer, file-anchored, subagent-based, to protect the main context across revision rounds (a near-full context produced unusable CVs before).
- **Writer** (`cv-architect`): the only one who edits text; applies axes and structure rules to the inventory, manifest, gap analysis and requirements; owns adjacency translation; applies all fixes. Fresh per round, anchored by files on disk.
- **Advisors** (`career-strategist` craft; `hiring-manager` employer fit; `candidate-advocate` per `cv-targeted-candidate-advocate-2026-05`): return findings, never rewrites.
- **QC:** traceability and structure (`cv-content-qc-scope-2026-05`).
- **Orchestrator:** the skill, holding only paths, compact findings and loop state.
- **Traceability:** every unit carries the ID of the entry it comes from, attached at write time; the writer self-checks and QC checks independently.
- **On disk:** the cited draft and a drafting plan (framing, page budget, entries held back for a bad signal, arbitration log), so a fresh writer keeps global coherence. The orchestrator's footprint stays flat across rounds.
- Rejected: the writer as the main loop; the citation anchor works the same for a fresh subagent, and a main loop accumulating drafts and findings recreates the full-window failure.
Refs: `cv-content-structure-decisions-2026-05`, `cv-section-structure-professional-vs-earlier-roles`, `gap-analysis-architecture-2026-05`, `retrieval-architecture-2026-05`.

#### cv-content-collaboration-mechanism-2026-05
- **Loop:** the writer drafts; advisors review in parallel, tagging findings material or nit; the writer revises; repeat until no material findings or 3 rounds; QC last, capped at 3, then provisional ship. Advisors never talk to each other.
- **Persistent advisors (2026-07-15):** spawned once and continued on later rounds, re-reading only the revised draft. Fresh spawns re-read about 576KB per round (APP-015), and later rounds' input proved derivable from the draft alone. A cross-session resume re-spawns.
- **Arbitration** by the writer. Most conflicts are layers: the hiring manager owns what is included, the strategist how it is written. For real conflicts: hard constraints first (traceability, page ceiling, structure invariants); then the layer split; then relevance-first, no-pad for coverage vs length; then employer coverage outranks craft preference. Non-trivial calls are logged in the drafting plan; no mid-loop escalation to the user.
Refs: `cv-content-agent-architecture-2026-05`, `cv-content-structure-decisions-2026-05`, `gap-analysis-architecture-2026-05`, `artifact-skill-qc-internal` (memory).

#### cv-content-qc-scope-2026-05
QC is the correctness gate, not a third opinion on quality.
- **Script:** citation on every unit; format rules (no em dashes, acronym expansion where determinable, line limits); structure (order, bands, gated and required sections); internal consistency (dates, duplicates).
- **Agent (narrow):** whether each cited entry supports its claim, with no overstatement; reads only the cited slices.
- Failures go to the writer, capped at 3, then provisional ship. Out of scope: craft, coverage, true page count.
Refs: `cv-content-collaboration-mechanism-2026-05`, `cv-content-agent-architecture-2026-05`, `qc-h2-mechanical-script-check-2026-05`, `artifact-skill-qc-internal`.

#### cv-content-output-and-length-2026-05
`cv_content.md` is the only handoff to rendering: content by section and entry, each unit carrying a render-invisible `<!-- src: EX-123 -->` marker, so one file is both the clean handoff and the audit trail. The drafting plan stays internal. Length is measured in Word (`cv-length-measured-in-word-2026-11`); styling and pagination belong to the render stage. Success: fully traceable, within the page ceiling, tailored per axes and structure rules, QC-passed or provisional with surfaced findings.
Refs: `cv-content-structure-decisions-2026-05`, `cv-content-agent-architecture-2026-05`, `cv-content-collaboration-mechanism-2026-05`, `cv-content-qc-scope-2026-05`, `cv-content-within-entry-layout` (deferral), `format-spec-cv-boundary`.

#### cv-targeted-name-and-structure-2026-05
Name: **cv-targeted**; siblings cv-general and cv-render. Resolved while writing `rules/cv/cv-structure.md`:
- **Within-entry layout** (resolves `cv-content-within-entry-layout`): flat by default; thematic subheadings only on recent, accomplishment-heavy senior roles; IC always flat.
- **Arcs in a flat layout:** one higher-level bullet, only via a backing narrative; ad-hoc reassembly of atomic entries is disallowed (fabrication risk).
- **Hard rules:** one sentence per bullet; no em dashes; no AI-tell phrasing (listed inline; an external rewrite pass would break single-writer traceability).
- **Affiliations:** a relevance-gated credentials-tail member.
Refs: `cv-content-structure-decisions-2026-05`, `arc-composition-for-high-impact-roles`, `cv-content-agent-architecture-2026-05`, `cv-targeted-content-rules-from-axes`, `cv-format-spec-from-axes`, `cv-targeted-reviewer-autonomy-reconciliation` (deferral).

#### cv-section-order-single-source-2026-11
Section order and required sections live once, in the fenced block under `## Section order` in `rules/cv/cv-structure.md`; `cv_qc.py` S1/S2 parse it. Chosen over `config.yaml` because the writer already reads the rule file. Why (GitHub #21): the script's own copy had drifted. Test: `test_cv_section_order_comes_from_the_rule_file`.

#### cv-structure-and-writing-split-2026-11
`rules/cv/cv-structure.md` holds sections, order, when each appears, layouts and length. `rules/cv/cv-writing.md` holds how content is chosen and written (claims and citation, selection, summary and competency content, bullet and writing rules). Voice and vocabulary stay in the axis files, research in `cv-best-practices.md`; agent files hold role, inputs, steps and return format without restating rules. Why (user, 2026-11-13): failures could not be traced to one owner, and agents' restated rules drifted. Keyed sections let each step pull only what it needs.

#### cv-tenure-as-years-not-adopted-2026-11
Role headers keep date ranges; no tenure-as-years option (GitHub #20). The evidence is one UK study that tested replacing date ranges, which can read as evasive and break ATS date parsing; adding a length beside dates was never tested. Revisit only for a real employment gap.

#### cv-length-measured-in-word-2026-11
Real length is measured in Word (`scripts/cv_measure.py`: a throwaway .docx from the render builder, pages and lines past the ceiling read via Word automation), and the CV is trimmed only on that measurement. The `cv_qc.py` L1 estimate is advisory and never cuts. Trim order: the bullets where the fewest characters save a whole line (`trim_candidates`), then compress by elevation, then drop. Word unavailable means unmeasured, no cut. Why (GitHub #17): L1 passed CVs 4 to 9 lines over and once cut a vetted bullet for an estimated overage; only Word knows the wrap. The writer keeps no estimate of its own (GitHub #61); citation comments cost no length. Needs pywin32 in the career env. Test: `test_cv_length_is_measured_not_estimated`.

#### cv-summary-no-figures-2026-11
**Current rule (user, 2026-11-13, CV rebuild):** the summary carries at most 2 figures besides a span, each directly showing a job requirement or a level-file scale signal ("30-person global study team"); a span of years appears only when a requirement asks for years, matching its field and threshold, since a long span signals age. The problem was irrelevant figures, not figures. Earlier (GitHub #12) the summary carried none but the career span, after the user removed result figures by hand (APP-008); that departed from the practitioner advice in `cv-best-practices.md`. `cv_qc.py` S4 enforces the rule.

#### cv-multi-role-never-stacked-2026-11
Every role at a multi-role employer gets its own title, dates, bullets and qualifiers; titles are never stacked over a shared bullet list (GitHub #11). Why: stacking hides which accomplishment belongs to which role, and the user can stack by hand easily while unstacking is not. `cv_qc.py` C5 matches each bullet's cited entry (its Role) to the RL title it sits under and fails an unknown title; on first run it caught EX-147 under the wrong role (APP-026). It checks the current inventory, so an old CV can flag after an entry moves. A hand-stacked CV still renders and checks. Test: `test_cv_bullets_sit_under_their_own_role`.

#### cv-targeted-candidate-advocate-2026-05
The system had a seat for the employer but none for the applicant: nothing fought undersell. A dedicated `candidate-advocate` advisor surfaces and leads with the strongest relevant assets, catches strengths buried or dropped, and pushes differentiators beyond the literal JD. Chosen over widening career-strategist, which would blur how it is written with fighting for the candidate.
- **Fences:** hiring-manager = what the employer needs and credibility; career-strategist = how it is written; candidate-advocate = which strengths surface and how prominently.
- **Arbitration:** advocate and hiring-manager are counterweights balanced case by case; an advocate push the hiring-manager flags as overstated yields to the credible version, since inflated advocacy hurts the candidate.
- **Hiring-manager credibility check:** judges from the skeptical employer's seat whether a claim reads as inflated, distinct from QC's source check.
Refs: `cv-targeted-name-and-structure-2026-05`, `cv-content-agent-architecture-2026-05`, `cv-content-collaboration-mechanism-2026-05`, `cv-targeted-reviewer-autonomy-reconciliation`.

#### cv-render-build-2026-06
`cv-render` converts `cv_content.md` to .docx via `scripts/cv_to_docx.py` (`--cv-file`, `--out`). The user's real CVs govern formatting; deliberate deviations noted (user, 2026-06-02).
- Bullets are a native Word list (Symbol U+F0B7, 10pt glyph, left 360 / hanging 360), forced in every bulleted section; the summary is prose; company, role and project lines are headers.
- Margins 0.75 inch (wider lines, more room); centered "Page X of Y" footer.
- Within-role subheadings: italic, not bold (2026-06-08: bold blurred with title lines; indenting would cost line width).
- Earlier Professional Roles render as plain 11pt lines.
- Input grammar is the `cv_qc.py` / `cv-architect` contract; all HTML comments are stripped so citations never reach the page.
- **Overwrite guard (2026-11-05, GitHub #69):** refuses to replace a .docx whose bytes differ from its last render or that it has no record of (bytes, so formatting edits count).
Refs: `rules/cv/cv-structure.md`, `scripts/cv_qc.py`, `.claude/agents/cv-architect.md`, `cv-format-spec-from-axes`.

#### cv-clarity-rule-2026-11
Each sentence must read clearly on one read and show why the work mattered; this outranks coverage and keywords (`cv-structure.md` hard rule). Why: APP-028 shipped "Delivered dashboards that study teams used to decide in meetings" with QC passing and all advisors satisfied; no rule required clarity. The career-strategist owns it and cannot return satisfied while a sentence fails; the hiring-manager may raise comprehension; both re-read QC fixes. A script cannot judge it.

#### cv-targeted-render-refinements-2026-06
From the first full run (APP-006), user-confirmed:
- The advisor loop exits as soon as all three are satisfied.
- On a length finding the skill gives the writer the measured count and longest lines; the writer never self-measures.
- The writer flags any QC fix that reverses an advisor's contribution (`qc_regressions`), shown at handoff.
- Selection under scarcity: weighted coverage before duplication (required rows first), then relevance, with a protected differentiator (2026-06-09: a flat floor had pushed APP-009 over the 3-page ceiling).
- Employer attribution: `retrieval.md` has an Employer column from each entry's role record; `cv_qc.py` C5 catches misattribution (`cv-multi-role-never-stacked-2026-11`).
- Format: two centered header lines, profile links as bare domains; company name bold; role line `Title (dates) | Style | Type | Allocation`, each qualifier shown only when non-default; within-role subheadings are short theme labels; filename `[LastName]_CV_[Company]_[AbbreviatedRole]_[YYYY-MM].docx`.
- `cv_qc.py` F2 lists matched AI-tell terms (allowlisting clinical "pivotal study"); S3 counts competencies by pipe only.
Parked: uppercase section headers (GitHub #19).
Refs: `rules/cv/cv-structure.md`, `scripts/cv_qc.py`, `scripts/cv_to_docx.py`, `.claude/skills/cv-targeted/SKILL.md`, `.claude/agents/cv-architect.md`, `cv-render-build-2026-06`.

#### cv-render-refinements-2026-06-08
From the APP-008 render (user, 2026-06-08):
- Company-name bolding is idempotent: an already-bold name no longer double-wraps into literal `**`.
- **Length ceiling reconfirmed: 3 pages for leadership.** Executive norm is 2; over 3 is penalized. Rejected: an appendix to exempt sections (readers and ATS count all pages; content past page 3 risks truncation) and a 4-page senior tier (no evidence). The long regulatory CV in clinical research is a separate qualification dossier (ICH GCP delegation), not a hiring CV.
Refs: `scripts/cv_to_docx.py`, `rules/cv/cv-structure.md`, `cv-render-build-2026-06`, `cv-targeted-render-refinements-2026-06`, GitHub #17, #12, memory `feedback_cv_length_handling`.

#### session-log-in-application-folder-2026-06-08
The session log lives in its application folder as `session_log.md` (config `filenames.session_log_file`), so one folder holds every artifact for a job; `personal/sessions/` is gone. `session_log.py append-section` takes `--folder`. Supersedes the location clauses of `session-log-location-and-creation` and `session-log-frontmatter-schema`.
Refs: `config.yaml`, `scripts/session_log.py`, `templates/session_log.md`.

## Career Workflow Stage

career-brief, cv_general and the positioning skill are designed at build time.

#### staging-queue-with-migrated-record-2026-08-26
**Superseded by `staging-without-tracking-2026-10`.** Was: PU-numbered staging entries plus a permanent `## Migrated` record of where each went, needed then because the next number came from the file's highest and gap analyses cited `Closure ref: PU-NNN`. Removing numbers and closure refs removed both needs.

#### close-reports-recorded-writes-2026-08-26
**Superseded by `staging-without-tracking-2026-10`.** Was: each write recorded on its PU entry, so closing could prove a write happened (a target that already existed proved nothing). Also retired the coined noun "capture" for a staged block.

#### staging-without-tracking-2026-10
The staging file is a queue and nothing else (#70): no PU numbers, no migrated record, no write bookkeeping. An item is found by its label, which `staging_append.py` keeps unique; `profile_update.py remove` deletes it.
- **Removal waits for review:** an item is removed only after its entry passes review (removing first broke every review fix, 2026-10-05).
- **The profile is the source:** nothing a user needs read the history of how a fact arrived; CV claims cite inventory IDs.
- **A fact not yet in the inventory is cited `GAP CR-NNN`:** `cv_qc.py` C9 requires that requirement to be `closed` or `partial-match` in the gap analysis, and `qc-cv-targeted` judges the claim against its Notes. `gap_qc.py` G7 checks each staged item names a requirement its gap analysis carries.
- **Required fields:** Work role, Did, Others did, Outcome, Limits, from the template schema, refused when missing (the 2026-08-25 run needed every attribution corrected).
Refs: `templates/profile_updates_pending.md`, `rules/profile/staging-writing.md`, `scripts/staging_append.py`, `scripts/profile_update.py`, `scripts/gap_qc.py`, `scripts/cv_qc.py`, `profile-writing-rules-2026-10`.

#### profile-writing-rules-2026-10
Profile writing rules live in `rules/profile/`, one file per job: `routing.md` (where a staged fact goes), `staging-writing.md` (how it is captured), `inventory-writing.md` (how each entry type is written). Skills and agents read them only via `scripts/rules_slice.py` (shared rules plus the one entry type); the template keeps the schema; no copies elsewhere. Scripts settle what they can: required fields (`staging_append.py`), related entries (`profile_slice.py related`), mechanical wording (`profile_update_qc.py` P15, sharing `_wording.py` with `cv_qc.py`); the model decides routing and wording. The reviewer gets a context file from `profile_update_qc.py context`. Narrative and positioning rules wait until after the next application (1 of about 43 staged facts ever targeted a narrative).
Refs: `design/profile_rules_plan.md`, `staging-without-tracking-2026-10`.

#### ex-hands-on-tools-2026-10
EX entries carry an optional `Hands-on Tools:` after Description: software and languages the candidate used hands-on, pipe-separated. A tool that was the object of the work stays in Description; a directed team's tools go in Context.
- Not Description: naming every tool made it long and CVs too granular; Description uses an umbrella term and the CV writer picks granularity.
- Not Context: retrieval does not score Context, and scoring it would match before-state text.
- Hands-on only, so a leadership entry never reads as hands-on skill.
- `retrieval_payload.py` adds it to the payload; `profile_update_qc.py` P2 reads it from the template roster.
Refs: `templates/inventory.md`, `rules/profile/inventory-writing.md`, `scripts/retrieval_payload.py`, `scripts/profile_slice.py`.

#### ex-topic-groups-2026-10
Within each `### RL-NNN` role, EX entries sit in user-defined topic groups, each opened by `--- <label>`; this replaces the within-role axis sort of `inventory-section-8-rl-grouping-2026-05`.
- Why: the user organized the inventory by body of work (105 groups by 2026-10-26); the axis sort put unrelated work side by side. Markers, not ID'd parent entries, which would need IDs, retrieval items and a migration.
- Rules: every entry in a group, no empty groups, labels unique within a role; order is the user's. `profile_update.py insert` takes `--group` or `--new-group`; `profile_update_qc.py` P4 checks membership, marker shape, empty and repeated labels. Label wording (`verb phrase: qualifier`) is a writing rule.
- A marker ends an entry block; before, a group's last entry carried the next label into slices and edits.
- `profile_slice.py related` prints a role's entries under their labels.
Refs: `inventory-section-8-rl-grouping-2026-05`, `templates/inventory.md`, `rules/profile/inventory-writing.md`, `rules/profile/routing.md`, `scripts/inventory_model/ex.py`.

#### test-corpus-and-invariant-checks-2026-08-26
`tests/fixture/` is a complete invented candidate (profile plus one application); `tests/run_tests.py` drives the real entry points against a throwaway copy and asserts invariants. `CAREER_FIXTURE` makes `_config.load()` rebase every path under the `personal` root onto the fixture, by prefix, so new personal paths are covered without code changes; a missing folder raises rather than falling back to the real profile. Why: testing otherwise put the real profile at risk and left unseen shapes (empty profile, first staged entry, drained queue) untested. The corpus is chosen for shapes; `tests/README.md` maps them.
- Each check corresponds to a defect that actually shipped; its docstring names it.
- A check is finished only once seen to fail: reintroduce the bug, watch it go red, restore.
- Two checks test the checkers, breaking the fixture nine ways and requiring a complaint each time, since a check that tolerates two shapes is invisible from the passing side (the role-intake axis drift went four months undetected).
Refs: `tests/README.md`, `tests/run_tests.py`, `scripts/_config.py` (`FIXTURE_ENV`), `.gitignore` (`tests/.run/`).

#### positioning-content-is-hand-driven-2026-08-26
No skill writes `positioning.md` on its own: the profile-update skill writes `inventory.md` and enrichments of `narratives.md`, nothing more. Positioning is abstract framing (how the candidate is presented, what to lead with, what to leave unsaid), not a fact a run hands off; something that belongs there is staged and waits for the user. Clarified 2026-11-05 (user): this forbids autonomous generation, not a skill the user drives section by section, writing only what the user approves (GitHub #29, rules in #79). Profile-update's target check requires every ID to exist in `inventory.md` or `narratives.md`; positioning is neither read nor written by it or its QC. Creating a new narrative waits on a narratives builder.
Refs: `.claude/skills/profile-update/SKILL.md`, `scripts/profile_update.py`, `scripts/profile_update_qc.py`, `.claude/agents/qc-profile-update.md`, `positioning-schema`, `knowledge-doc-update-mechanism`.
