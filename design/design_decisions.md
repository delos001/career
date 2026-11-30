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

#### template-vs-format-spec
Templates are physical carrier files (e.g., Word) that get filled in. Format specs are structural/rendering rules applied to free-form content.

### Composition Model

#### five-orthogonal-axes
- **Orientation** (renamed from prior Specialty / Archetype): governs deliverable structure. `rules/orientations/`. Values: transformation-strategy, data-analytics, process-operations, platform-technology.
- **Industry**: sector. Vocabulary, dialect, regulatory framing. `rules/industries/`. Values: pharma authored; others as built.
- **Specialty** (renamed from prior Skill): professional field of practice. Capability vocabulary and field-specific framing. `rules/specialties/`. Values: clinical-operations, data-engineering, ai-engineering, quality-compliance, people-leadership, data-science, operations-strategy. Extended 2026-05 per `specialty-axis-extension-data-science-operations-strategy-2026-05`.
- **Level**: IC vs leadership. Voice and scope framing. `rules/levels/`.
- **Work-state**: the state of what the work delivers (a job: the role's deliverables, never its department; an entry: the work it describes). `rules/work-states/`. Changed from "operating state of the work environment" (user, 2026-11-12): the classifier set greenfield aside because a department existed (Formation Bio, Acadia, Gilead, BeOne APP-009, Summit APP-023) while greenfield's Identity and the inventory tags (42 greenfield entries inside existing organizations) judged the deliverable, so job and entry tags compared different units in retrieval. Values: greenfield, scaling, mature, turnaround, post-merger-integration, divestiture, pivot.

Industry/Specialty split replaces prior Domain axis. Axes are independent files. Overrides only where axes genuinely interact, narrow rules not mini-archetypes. Each axis is a discrete categorical dimension; partial-match scoring runs through the adjacency map in each value's frontmatter.

#### dual-orientation-asymmetric-authority
A role may map to two orientations. Primary governs most surfaces; secondary gets bounded explicitly-scoped slots. They do not compete over the same surface.
- Confirming a secondary (2026-11-11): an exclusion naming the headline deliverable and routing to the chosen primary bars that value as primary only, never as secondary; read literally it would block every adjacent dual orientation. Other exclusions bind both. Raised by qc-role-classify on Medtronic APP-024 (data-analytics + platform-technology).
- CV: **Superseded (user, 2026-11-12, CV rebuild decision 1b).** Was: secondary in 2-3 achievements and 1-2 Core Competencies items, summary primary-only. The job's needs pick CV content whatever orientation it belongs to, and the role statement sets the summary (`cv_edit_principles.md` principles 1 and 3); the secondary orientation only shapes how its content is worded. No rules file ever applied the quota.
- Other deliverables: per-deliverable composition rule as needed. **Superseded (same decision):** the transfer of the CV dual-orientation rule to `rules/orientations/cv_dual_orientation_composition.md`; that file was never created and is no longer needed.

#### inventory-entry-multi-value-orientation-2026-05
Orientation on EX/PR inventory entries supports multi-value primary/secondary via pipe-delimited convention (`Orientation: <primary> | <secondary>`), extending `dual-orientation-asymmetric-authority` from CV-level to inventory-level.
- First-position = primary; second = secondary. Same asymmetric-authority semantics propagate to downstream CV composition.
- Each tag independently substantiates per `rules/orientations/<value>.md` vocabulary; un-substantiated values get dropped rather than force-fit.
- Use only when work substantively carries both shapes; not a hedge against tag ambiguity.
- Retrieval: each tag is an independent supplemental tag-pull trigger per `cv-targeted-retrieval-architecture-2026-05`. Single-tagging dual-shape work creates retrieval false negatives, blast radius amplified for thin work histories or thin topic coverage.
Refs: `dual-orientation-asymmetric-authority`, `cv-targeted-retrieval-architecture-2026-05`, `cv-targeted-hybrid-retrieval`.

#### level-axis-two-buckets
IC and leadership only today. Expansion via `level_builder`. Level files are deliverable-agnostic; deliverable-specific concerns belong in the deliverable's format spec.

**Level is judged by where the work lands, not by verb strength (2026-11-05, user decision).** Organizational scope includes work spanning a major organizational unit or several functions, even when decisions sit above the role; "support", "advance", "contribute" and "partner" appear in IC and VP roles alike and imply no level on their own. Recruiter and portal messages (comms) now reach the axis-classifier, since they can carry level signals the JD lacks. Why: APP-027 (BeOne, AD R&D Strategy; JD scope "across its global Research & Development organization", partnering with Research, Development, Finance and BD) was classified IC on its "support" verbs and "might mentor", and the portal said it could be considered at director level, which the classifier never saw. The user: being misleveled means building a CV that is likely screened out. Earlier fixes in the same direction (2026-10-16): a JD's silence on direct reports does not decide level; leadership takes precedence when both tests are met; owning function-wide platforms or standards is organizational scope. Applied in `rules/levels/registry.md`, `leadership.md`, `ic.md`, `axis-classifier.md`, role-intake Phase 6.
Refs: GitHub #51, `level-builder-design` (deferrals).

**Leadership tiers (2026-11-05, GitHub #51, options b+c).** Level stays two-valued (ic / leadership) so classification stays robust; a leadership classification also records `- Tier: <tier>` (delivery-lead, function-lead, multi-function-head, executive), defined once in `rules/levels/leadership.md` `### Tiers` with per-tier scope, voice, verbs and avoid-list. The axis-classifier assigns it from scope, research calibration and comms, title as a weak hint; `role_intake_qc.py` I6 checks it against the Tiers block; cv-targeted passes it to cv-architect and career-strategist. Chosen over separate level values (more classification choices, more mis-leveling risk) and over tier sections alone (the writer would not know which applies). The four-tier cut is a research synthesis (Carta, practitioner sources, Radford's VP executive band); no public pharma leveling standard exists, and the multi-function-head boundary is the weakest-evidenced. Test: `test_leadership_classification_carries_a_valid_tier`.

#### axes-composition-precedence
Each axis owns a primary surface for cv_targeted composition:
- **Orientation** → Section structure, Section emphasis, Summary framing: how the summary's claims are worded, never which claims it makes. The role statement in `jd_needs.md` sets what each summary sentence covers (user, 2026-11-12, CV rebuild decision 1a).
- **Level** → Voice, verb selection, scope framing within bullets.
- **Specialty** → Capability vocabulary, field-specific terminology, capability surfacing in Professional Experience.
- **Industry** → Sector vocabulary, dialect (acronym recognition, non-preferred terms), sector-emphasis signal.
- **Work-state** → Achievement framing (signal verbs, before/after framing, off-spec patterns) within bullets.

Default conflict resolution: orientation governs structure; other axes govern content within that structure. The more-specific axis wins within its surface — specialty terminology supersedes industry vocabulary in capability descriptions; industry dialect supersedes specialty terminology for sector-recognized acronyms.

Surface ownership is the default precedence, not absolute authority. Mechanism resolved at cv-targeted build (2026-11-05 audit of `cross-axis-composition-mechanism`): a single writer applies all five axis files, with stakeholders split by concern rather than by axis (`cv-content-agent-architecture-2026-05`, `cv-targeted-candidate-advocate-2026-05`); no per-axis sub-agents. The default precedence above is applied by `cv-architect.md` (Rules).

Refs: `five-orthogonal-axes`, `cv-targeted-content-rules-from-axes`, `cross-axis-composition-mechanism` (deferrals).

#### role-evaluation-axis-matching-protocol
role_evaluation matches a JD to each axis by axis-specific mechanism:
- **Framing axes** (orientations, work-states, levels): match via Identity + Selection rule. Read the JD, apply the rule, pick the value.
- **Vocabulary axes** (industries, specialties): match via vocabulary/terminology overlap against the file's existing data sections — Vocabulary + Dialect + Emphasis for industries; Capability vocabulary + Terminology for specialties.

The asymmetry reflects the matching task. Framing decisions require interpreting the JD's primary deliverable, scope, or organizational state (rule-driven). Vocabulary matches resolve via signal overlap (count-driven). Disambiguation between adjacent values within an axis falls to Adjacency rules + JD context.

Refs: `axes-composition-precedence`, `five-orthogonal-axes`, `role-evaluation-orientation-selection-from-axes` (deferral).

#### specialty-axis-tagging-by-work-nature
Specialty tags on inventory and narrative entries reflect the nature of the work performed, not the role's title or formal classification. An entry tags every specialty whose work was meaningfully present, regardless of whether the role was titled with that specialty.

Other axes (industry, orientation, level, work-state) tag by role context — the role's industry, primary deliverable, scope of authority, and the state of what the work delivers respectively. Specialty is the exception because field-of-practice work can genuinely span within a single role; the other axes describe role-level attributes that do not span within a single role.

Rationale: titles in the wild are unreliable signals (Data Scientist, ML Engineer, Data Engineer overlap; titles drift by company and era). Work-nature tagging trades precision for recall at the inventory level. Precision is recovered at retrieval time when cv_targeted and role_evaluation rank entries by JD relevance.

Refined by `specialty-axis-training-as-specialty-work-2026-05` (training delivery on a specialty's content counts as specialty work in knowledge-transfer mode, with concurrent-doing qualifier).

Refs: `experience-inventory-domain-scoping`, `five-orthogonal-axes`, `specialty-axis-training-as-specialty-work-2026-05`.

#### specialty-axis-training-as-specialty-work-2026-05
Refines `specialty-axis-tagging-by-work-nature`. Training delivery on a specialty's content is specialty work performed in knowledge-transfer mode, tagged with the trained specialty, when the trainer also performs specialty-doing work in the role. Pure learning-and-development delivery (where the role is content rebroadcast without concurrent practice of the specialty) tags `people-leadership` for change leadership but not the trained specialty.

Rationale: symmetry with content authoring (already specialty-tagged via the work-nature rule when authoring SOPs, controlled documents, etc.). Training delivery exercises the same specialty knowledge as the doing, just in a knowledge-transfer mode. The "concurrent specialty doing" qualifier protects the rule from over-extending into pure L&D situations where the trainer is not a practitioner of the specialty being trained. The pure-L&D edge case is not present in the user's current inventory but the qualifier keeps the rule durable.

Driven by inventory retag against the extended 7-specialty axis (2026-05): four entries (EX-185, EX-199, EX-200, EX-201) sat at the boundary because they were Infosario Business Champion role training/adoption work; removing `people-leadership` left only `clinical-operations`, which understated the change-leadership delivery axis. Independently, the user surfaced that training delivery on specialty content materially exercises the specialty. Both observations resolved by this rule plus reinstating `people-leadership` on those entries via the change-leadership capability already codified in `rules/specialties/people-leadership.md`.

Knock-on retags applied 2026-05 under this rule:
- EX-016, EX-030 (training on GCP / regulatory): ADD `quality-compliance`.
- EX-183 (GitHub adoption training): ADD `data-engineering`.
- EX-184 (CSM adoption change management): ADD `people-leadership` (change leadership).
- EX-188 (Excel Pivot table training): ADD `data-science`.
- EX-189 (ELVIS regulatory compliance training): ADD `quality-compliance`.

Refs: `specialty-axis-tagging-by-work-nature`, `specialty-axis-extension-data-science-operations-strategy-2026-05`, `rules/specialties/people-leadership.md`.

#### specialty-knowledge-transfer-section-applied-2026-05
Added `## Knowledge-transfer mode` section to all 7 specialty files (ai-engineering, data-engineering, data-science, quality-compliance, operations-strategy, clinical-operations, people-leadership), placed between `## Terminology` and `## Adjacency`. Section content identical across all 7 files:

> - Training delivery, curriculum design, and adoption coaching on this specialty's capabilities, methods, tools, or artifacts, when concurrently practicing the specialty in the role.

`axes-file-schema` amended in parallel: specialty body sections list updated to "Capability vocabulary, Terminology, Knowledge-transfer mode, Adjacency."

Driven by audit gap: `specialty-axis-training-as-specialty-work-2026-05` codified the substantiation rule but specialty rule files lacked corresponding file-level vocabulary. Taggers had no rule-file evidence to substantiate against when tagging training entries; future inventory builder runs would have no rule signal to apply the rule programmatically.

Wording chosen generically: references "this specialty's capabilities, methods, tools, or artifacts" rather than enumerating specific items. Auto-tracks future Capability vocabulary and Terminology refreshes; specific enumerations would drift out of sync over the 9-month staleness cycle (`rule-staleness-threshold`).

Placement chosen as separate section over appended bullet inside Capability vocabulary: (1) honors the conceptual mode distinction codified in the original rule (knowledge-transfer mode vs doing-work mode), (2) discoverability via dedicated heading rather than trailing bullet in a long list, (3) forward-compatibility: section absorbs future knowledge-transfer-mode additions (e.g., documentation authoring on specialty content) without restructuring.

Schema variation rationale: rule applies only to specialty axis. Industries are sector context (no trainable knowledge corpus), Levels and Work-states are framing (no trainable content), Orientations are operational posture (not knowledge bodies). Adding parallel sections to other axis files would be empty-section bloat. Per-axis schema variation is principled when an axis-specific rule requires it.

Refs: `specialty-axis-training-as-specialty-work-2026-05`, `axes-file-schema` (amended in this decision), `rule-staleness-threshold`, `specialty-axis-tagging-by-work-nature`.

#### rl-allocation-field-schema-2026-05
Section 7 RL records carry a required `Allocation: <percentage>%` field capturing fraction of one FTE on the role at its most current (steady-state) value. Defaults to `100%` for full-time roles. Partial roles carry user-provided values: RL-008 (20%, Infosario Business Champion concurrent within Quintiles primary), RL-012 (20%, CSM Deployment Lead concurrent within Amgen primary), RL-013 (80%, Global CTM concurrent), RL-016 (10%, RBM Software Consultant freelance side-engagement). Cross-employer overlapping roles are not constrained to sum to 100% (freelance time is additive on top of primary). Stacked same-employer roles (concurrent layered titles at the same company, e.g., RL-018/019/020 at BioMarin) report each role's allocation just before transition or end, not the historical split during overlap. Required on Background Roles for schema consistency.

Rationale: prior per-RL density math used raw tenure-months as denominator, producing false-sparse signals on partial-allocation roles. Allocation field makes the density rule operable across real-world tenure variations (concurrent partial-time assignments, freelance overlaps, stacked-title transitions). Enables `effective FTE-months = tenure-months × Allocation/100` formula in QC §5.

Applied to all 20 RL records; partial-allocation roles validated via subsequent density check.

Refs: `experience-inventory-section-7-flat-records`, `design/inventory_builder_quality_checks.md`.

#### axes-file-schema
Each axis carries a distinct file schema reflecting its purpose per `axes-composition-precedence`:

- **Industries** (`rules/industries/<value>.md`): frontmatter (industry, last_researched) + body sections: Vocabulary, Dialect, Emphasis, Adjacency.
- **Specialties** (`rules/specialties/<value>.md`): frontmatter (specialty, last_researched) + body sections: Capability vocabulary, Terminology, Knowledge-transfer mode, Adjacency.
- **Orientations** (`rules/orientations/<value>.md`): frontmatter (orientation, last_researched) + body sections: Identity, Summary lead, Section emphasis, Adjacency.
- **Levels** (`rules/levels/<value>.md`): frontmatter (level, last_researched) + body sections: Identity, Voice, Verb vocabulary, Scope signals, Adjacency.
- **Work-states** (`rules/work-states/<value>.md`): frontmatter (work-state, last_researched) + body sections: Identity, Achievement framing, Adjacency.

All axis files carry a `**Used by:**` metadata header below the title per `document-metadata-header-discipline`.

The `## Adjacency` section in every axis enumerates the relationship between this value and every non-self entry in the same axis's registry. Two forms are permitted within the section, used in combination:

- **Substantive bullets** for siblings that carry a translation rule. Format: `- **<sibling>**: <translation rule>.` These are the bullets cv_targeted reads to translate work across adjacent values.
- **Mandatory terminal sub-section `### Low or no adjacency`** for siblings that have no translation logic worth stating (the candidate either holds both tags or does not, and the axis files have nothing more to say). Format: plain bulleted list of value names, one per line: `- <sibling>`. No bolding, no translation prose. The sub-section is always present in every value file, even when no siblings qualify; when empty, the body is the single placeholder line `_(none)_`. Mandatory presence signals "considered and none" rather than "forgotten or absent" and makes future low-adjacency additions pure-append rather than create-the-section-first.

Every non-self registry entry must appear in exactly one of the two forms. Missing from both is the QC failure case (E1).

Rationale: fully enumerating every sibling as a substantive bullet bloats Adjacency sections as an axis grows, and most sibling pairs in a typical axis carry no real translation logic (the bullets restate "co-tags only when both held" in different prose). Pure omission of weak siblings creates ambiguity between "considered weak" and "forgotten." The two-form rule preserves the audit trail (every sibling appears somewhere) without paying full-bullet cost for non-translating pairs.

**Industries' `## Dialect`** carries a mandatory `### Acronyms` sub-section containing the catalog of acronyms recognized without expansion in the industry's hiring contexts. Catalog format: one comma-separated paragraph, optionally split into two when distinguishing inherited versus domain-specific acronyms. Voice prose (style, cadence, posture) stays in Dialect's main body, above the sub-section. The H2 acronym-reconciliation QC check (scripts/axis_qc.py) uses the sub-heading as the catalog boundary; text above the sub-section is treated as body usage rather than as catalog content. Industries are the only axis whose schema currently includes Dialect; other axes have no acronym catalog and no parallel sub-section.

Per-section content authoring guidance (what each section should contain, depth expectations, framing rules) is per-axis-builder design territory and deferred to those skills.

Refs: `axes-composition-precedence`, `document-metadata-header-discipline`, `foundation-execution-order`, `adjacency-graph-fully-connected-rule-revisit` (deferral closed by this amendment).

#### skill-stability-loose-coupling
Skills reference rules by category/slug. Resolver script looks up the current file. Skill body does not hard-code paths.

#### retrieval-method-pure-tag-based
Every retrievable inventory entry tagged on every applicable axis (Industry, Specialty, Orientation, Level, Work-state). Pure tag-based as default retrieval mechanism; semantic retrieval can layer on later if cv_targeted needs it. Tagging is reversible; deferring foundation completion is not. Resolves the open question `retrieval-method-for-discrete-elements`.
**Superseded by `cv-targeted-retrieval-architecture-2026-05`.** Prototype testing on two real JDs (one off-corpus-center, one on-corpus-center) showed pure tag-based filtering reduced recall by excluding legitimately translatable entries — particularly IC-level entries with description text matching the JD when the target role was leadership. Semantic retrieval over Description text became the primary path; tags retained for composition-time framing and supplemental tag-pull driven by role_evaluation matched axis values.

#### cv-targeted-retrieval-architecture-2026-05
cv_targeted retrieval is a two-pass hybrid:
1. **Primary pass (semantic on Description):** Pre-extracted Description-only payload (one line per EX-NNN/PR-NNN with ID + Description text) ranked by semantic relevance to the JD. Returns a list of candidate IDs. Cheap on context (description-only is roughly one quarter the size of full entry blocks).
2. **Supplemental pass (tag-pull):** role_evaluation produces matched axis values for the JD. Those matched values drive targeted tag-pulls of inventory entries whose tags signal what their descriptions undersell (an entry whose description reads "designed accountability frameworks" doesn't say "this is governance work"; tags do). Specialty and Orientation are the natural supplemental triggers because they capture the kind-of-work; Level and Work-state are framing axes (used at composition, not retrieval). Industry weights ranking but rarely needs a hard supplemental pull.
3. **Merge and dedup** the two candidate sets. Full entry detail is loaded only for the merged candidate set.

Tags become composition-time data, not retrieval filter:
- **Inclusion:** semantic on Description text, supplemented by JD-driven tag-pulls. Tag filter is dropped.
- **Ranking:** semantic relevance score plus optional Industry/Specialty match weight.
- **Framing:** Level / Orientation / Work-state on each entry drive voice-translation rules at bullet composition time per the axis files.

Rationale: prototype testing showed (b) pure-semantic outperformed (a) tag-filter-plus-semantic on inclusion in both off-corpus-center (Insmed commercial data acquisition) and on-corpus-center (AstraZeneca process management) JDs. JDs vary too much for a fixed tag filter to handle edge cases. Semantic retrieval addresses the variability; tag supplements address the descriptions-undersell problem.

Supplemental tag selection is dynamic, not static — driven by role_evaluation's axis-matching output rather than a fixed "always pull Specialty + Orientation" rule. The matched axes for the role tell us which tags should trigger supplemental pulls for that role.

**Superseded by `retrieval-architecture-2026-05`.** Prior design framed retrieval as part of cv_targeted; new design separates retrieval into its own skill serving multiple downstream consumers, uses critical requirements (not raw JD) as the LLM-judgment matching target, adds adjacency-aware axis scoring, adds an independent narrative semantic pass, and locks LLM-judgment (not RAG) as the semantic mechanism.

Refs: `competency-registry-runtime-value` (resolved here), `cv-targeted-hybrid-retrieval` (deferral, reshaped), `role-evaluation-axis-matching-protocol`, `axes-composition-precedence`, `cv-targeted-content-rules-from-axes` (deferral).

#### interview-notes-architecture-2026-06
One per-application note-capture file (`interview_notes.md`) replaces the prior repo's InterviewScratch + InterviewCompletion pair; the structured Q/A reconstruction layer (the old interview_capture writeback) is dropped. Raw hand-written notes plus a per-round debrief carry the follow-up skill's input load. Core decisions:
- **Standalone skill** (`interview-notes`), one distinct action: scaffold the next round's section. Runs with or without a prep run; duplicate prompting is avoided by confirm-not-trust pre-fill from session_log.md / interview_prep.md.
- **Template + renderer.** `templates/interview_notes.md` defines all three structural blocks (file shell, round block, interviewer block) as labeled fenced blocks; `scripts/notes_assemble.py` (`init` / `add-round`) parses them at run time, hardcoding nothing. Extends the gap_assemble precedent, which still rendered per-record blocks from Python literals.
- **Append-and-amend, one round per run.** No pre-baked empty rounds. Section identity is the heading `## <N>. <stage> | <YYYY-MM-DD>`, matched on stage + date (the ordinal is cosmetic); stage labels are free text over a standard vocabulary (Recruiter Screen, Hiring Manager, Panel, Peer / Team, Executive, Final / Offer Discussion), matching session-log stage names where counterparts exist. Same stage + date: the skill amends the section directly; the script refuses duplicate headings and refuses init-overwrite.
- **Questions in three tiers:** stage-matched prep section; carryover (unchecked checkbox questions from earlier rounds, prep questions held for later rounds); user-supplied. Copied as full text into the round section (live surface during the call; deliberate duplication).
- **Cue-card region (2026-07-10).** The round block carries a `### Cue-card` region (opener, lead framing, top concerns) rendered from a `cue_card` payload field, empty renders `_(none)_`. interview-notes composes it from `interview_prep.md` (the round's Appendix Emphasis pointers pulled to full text from the main body) and is the SOLE writer of `interview_notes.md`; preparation-interview does not write that file, it only makes the Appendix Emphasis name the cues. Replaces the earlier under-specified "preparation-interview projects a cue-card" instruction, which had no notes-template region and collided with the questions interview-notes already writes.
- **Self-cleaning payload.** add-round input is a one-shot JSON in the app's scratch/; deleted on success, left on failure for diagnosis.
- **No QC layer** (artifact content is hand-written). Frontmatter carries `created` only; `last_updated` rejected because hand edits would keep it stale (mtime and round headings carry dates).
- Debrief fields carried from the old Completion file, all six kept pending usage evidence: Impression, Interest level, Rough patches to address in follow-up, Personal connection threads, Next steps communicated, Aware I am pursuing other roles.
- **Numbered headings + status suffix (2026-07-07).** Round headings carry an append-order ordinal (`## <N>. ...`) so rounds are distinct anchors in editor outline view. The number is derived by `notes_assemble.py` (count of existing round headings + 1), never a payload field, and never renumbered (a cancelled round keeps its number). A heading may carry a trailing bracketed status (`[CANCELLED <date>]`, `[NO-SHOW]`, ...) so a dead or unusual round is visible in outline; `interview_lifecycle.py cancel` writes `[CANCELLED <date>]` automatically, alongside the existing bold in-body annotation. Duplicate-detection and lifecycle matching key off stage + date, ignoring the number and status.
- **Reschedule history (2026-07-07).** A rescheduled round is captured by an optional hand-filled `Schedule changes:` logistics line in the notes round block, not by a structured session-log edit. Rationale: a round moving is round-scoped detail that belongs in the round's own record; there is no reliable trigger (the user does not run a skill at reschedule time); hand-filling the notes avoids risky structured session-log edits. Propagating that line into the session-log ledger via the follow-up skill was considered and declined, to keep follow-up lean. A `Duration:` line (planned vs actual length / overrun) follows the same optional-hand-filled pattern.
- **Impressions-forecast scoring fields (2026-07-09).** Two debrief lines added: `Gate: opened? when / what opened it:` (the operator assessment's gate-latency instrument) and `Format dynamic: scripted | conversational | shifted (when):` (scores the format variable the impressions forecast turns on, and tests the early-questions lever). The Duration field note now requires the over/underrun's cause (their engagement extending it vs the candidate's question backlog cramming the end); a raw overrun is ambiguous and scores nothing on its own. Consumers unaffected: `notes_assemble.py` renders the round block from the template at run time; the follow-up skill reads the debrief generically. Forecast + scoring design: `personal/operator/2026-07/impressions_2026-07.md`. Session-log coverage for unprepped rounds is deferred to the follow-up skill. **Reworded 2026-11-05 (GitHub #64):** the `Gate` line is now `Warmed up: did I relax and open up with them? when / what did it:`, same meaning. It produced no data across five APP-020 rounds because the user could not tell what it asked. Kept rather than cut because the impressions forecast and registered prediction 5 score against it; it measures the candidate's own trust gate, not the interviewer's posture.
Refs: `preparation-screen-architecture-2026-06` (session-log stage convention), deferral `followup-session-log-round-coverage`.

#### preparation-screen-architecture-2026-06
Interview preparation splits into two discrete skills writing into ONE shared per-application artifact (`interview_prep.md`): `preparation-screen` (recruiter/phone screens; built 2026-06-11) creates it, and the future `preparation-interview` (hiring-manager rounds; owns all format variation) appends and deepens. Core decisions:
- **Structure authority is the template.** `templates/interview_prep.md`'s literal headings are the required set (comments are guidance); `scripts/prep_qc.py` parses the template at check time, hardcoding nothing (gap_assemble.py precedent; contrast GitHub #21).
- **research.md is the application's research ledger.** Downstream skills append dated, attributed sections; prep artifacts cite the ledger rather than embed research. All research (planned gaps and ad-hoc) runs through the `prep-research` subagent, foreground, findings returned before any write.
- **Per-claim source markers (2026-11-05, GitHub #65).** Prep ledger facts end in a marker such as `[3]`, resolving to that section's numbered Sources list. Numbered per section so adding a source renumbers one section, not a whole file. Chosen by the user over inline short names, which read cleanly but make the reader search for the URL. No QC check for marker coverage, because that would push toward marker noise.
- **Purpose-fit gap pass.** Existing research is evaluated against the prep task's information needs, never artifact age; standard checklist: comp calibration, process intel, JD reference decode, interviewer context.
- **Confirm-not-trust.** Every value pulled from profile defaults or upstream artifacts is shown to the user for currency confirmation before entering the artifact; profile docs hold dated defaults, not standing truth.
- **Eligibility constraints move upstream.** gap-analysis Phase 2 confirms modality/travel/availability/posted-comp constraints (user-info.md dated defaults) and records confirmed non-flags in gap_analysis.md's Eligibility Flags (`decision: confirmed` renders "Confirmed, no conflict"); preparation-screen reads instead of re-asking.
- **QC split.** `scripts/prep_qc.py` owns mechanical checks (P1-P8, X1-X4, R1, S1-S2), scoped to prep-owned sections of shared files; the universal `interview_prep.md` template rules (P6-P8, X1-X4) live in the shared `scripts/_prep_checks.py` module so screen and post-screen QC enforce the template identically; `qc-preparation-screen` owns judgment checks (J1-J8). Bounded 3-iteration internal fix loop; provisional ship logs to `design/build_issues.md`.
- **Session log convention.** Stage-scoped sections (`## Interview: Recruiter Screen`, future `## Interview: Hiring Manager`), created when the stage begins, holding prep date, artifact pointer, interview events, outcome. The stage label matches the `interview_notes.md` round label exactly (every stage, including the recruiter screen); the session log carries no terse alias. Conventions live in their operational homes: section skeleton and body rules in `templates/interview_prep.md`; procedure and interaction contract in `.claude/skills/preparation-screen/SKILL.md`. Supersedes the `interview_prep` stub skill. (Migrated to the shared cumulative architecture 2026-07-02; see `preparation-interview-architecture-2026-07`.)
Refs: `preparation-interview-architecture-2026-07` (successor; the interview_prep_skill_notes.md inputs are consumed, file removed 2026-07-02), `why-i-left-specifics-for-interview-prep` (resolved), GitHub #21, `gap-analysis-architecture-2026-05` (Phase 2 amended 2026-06-11).

#### followup-architecture-2026-06
The post-interview follow-up is a standalone skill (`followup`), built 2026-06-26 from a spec (`design/followup_skill_notes.md`, removed once realized) and two ad-hoc specimens (APP-008 2026-06-12; APP-006 2026-06-26). It drafts a short follow-up message from the round's debrief in `interview_notes.md`, writes a `followup_<stage>_<date>.md` artifact, and keeps the session log current. Core decisions:
- **Lean by design.** No QC script and no judgment subagent; the artifact is a short letter and does not warrant prep-family QC machinery. `templates/followup.md` is the structure and drafting authority; the SKILL holds procedure and the interaction contract. Add QC only if the artifact grows structure (user steer 2026-06-26: keep it light, tweak across follow-ups).
- **Drafts only; user sends.** `sent: pending` in the artifact frontmatter until the user confirms the send, then the send date. The skill never writes into `interview_notes.md` (the user's hand-written note surface).
- **Session-log self-heal.** The skill keeps the round's stage section current: adds a `Follow-up:` line and updates `Outcome:` if the user reports the result; if no prep run created the stage section, it creates one from the notes logistics in the shared `## Interview: <stage>` field shape. Resolves deferral `followup-session-log-round-coverage`.
- **No introduce.py entry.** Opens conversationally with intake, like the prep family (resolves the followup slice of `introduction-roster-ambiguous-skills`). Drafting rules (length; the single debrief-sourced beat, optionally a clarifying question; an optional conviction line; traceability; and the standard no-model-memory / no-overstatement / no-AI-tell / no-em-dash guards) live solely in `templates/followup.md`; the SKILL points to them and does not restate them.
Refs: `interview-notes-architecture-2026-06`, `preparation-screen-architecture-2026-06` (shared session-log stage convention). (Spec `design/followup_skill_notes.md` removed 2026-06-26 once realized.)

#### preparation-interview-architecture-2026-07
The `preparation-interview` skill (post-screen rounds: hiring-manager, peer/team, executive) was built 2026-07-02, and `preparation-screen` was migrated onto the same architecture. Both skills write ONE cumulative per-application `interview_prep.md`. Core decisions:
- **Cumulative one-doc architecture.** MAIN BODY (Company & Industry, Positioning & Approach, The Role, Fit and Gaps, Anticipated Questions, Question Bank, Concerns to Resolve, Compensation / Logistics) is shared and refined across interviews, never duplicated per interview. A thin per-interview APPENDIX block (purpose + interviewer(s) + emphasis pointing INTO the main body, never copies) is added per round; each block's Emphasis feeds the live cue-card that the interview-notes skill composes into `interview_notes.md` (interview-notes is the sole writer of that file). Supersedes the screen-era Orientation/Questions/Compensation/Logistics structure in `preparation-screen-architecture-2026-06`.
- **One canonical template.** `templates/interview_prep.md` (repo-root) holds the new architecture, parsed by both `prep_qc.py` and `prep_interview_qc.py`; headings carrying `<...>` placeholder tokens are patterns, not required literals (both QC scripts filter them). The skill-local template was removed; the temporary `paths.skills` config entry was reverted.
- **Interview type = audience x format.** Audience (hiring-manager | peer-team | executive | recruiter) drives emphasis via a per-audience rule file in `rules/interview-types/`; format (single | panel | presentation | technical) is a modifier. One skill + rule files, not a skill per type. Presentation is a flag only, handled by a separate skill (deferral GitHub #44); executive/peer are rule files, not skills. Recruiter rounds (2026-11-05, GitHub #62): `preparation-screen` creates the doc when a recruiter round comes first and re-runs it before that same screen; a recruiter round after any post-screen round goes to `preparation-interview`, since it owns the Appendix path. Both read `rules/interview-types/recruiter.md`. Giving `preparation-screen` its own extend path was rejected as duplicating the cumulative-doc logic.
- **Prepping before booking (2026-11-05, GitHub #63).** `Status: unscheduled` is the legal way to record a round with no date yet. A blank `Interview date:` passes QC only with that status, or on a round cancelled before it was ever booked, so a scheduled round missing its date still fails. The first date is written through `session_log.py interview`; `interview_lifecycle.py reschedule` refuses an unscheduled round, because a first booking is not a move.
- **Confirm-vs-assume + inference-triggers-a-question.** Screen/JD-sourced claims about role/team/interviewer are written UNCONFIRMED; any decision-critical inference in The Role (decision-rights map, stakeholder web) generates a matching confirmation question in the shared Question Bank (governor: decision-critical only). Question Bank entries are reusable/interviewer-agnostic; per-interview prioritization lives in the Appendix.
- **Prepare-for-flex.** Intake pins the interview's purpose but never narrows the whole prep to it (the stated purpose can be wrong or change); cheap question-type insurance (behavioral/situational) stays in even when the purpose reads narrow.
- **QC split (mirrors preparation-screen).** `scripts/prep_interview_qc.py` owns mechanical checks (P1-P5, X1 Appendix-present, X2 Q-label cross-ref integrity, R1, S1-S2 for post-screen `## Interview: <audience>` sections); `qc-preparation-interview` owns judgment (J1-J12). Two hardenings applied to BOTH prep judgment agents: (a) `profile_updates_pending.md` is a valid J1 traceability source (a claim supported only by a staging entry is not a finding; carry its hedges); (b) self-sourced transient current-activity statements (the "what have you been doing lately" gap answer) are exempt from J1 unless they assert a corroboration-requiring professional fact.
- **Lifecycle op.** `scripts/interview_lifecycle.py` (`reschedule` / `cancel`) syncs the three homes of an interview (session_log section, prep Appendix block, notes section); cancellations are recorded with the date and blocks tagged CANCELLED, not deleted. Interviewer-structural changes (single->panel, add/remove) stay with the skill + interview-notes AMEND.
- **Artifact conventions (QC-enforced), added to the template and both prep SKILLs to prevent avoidable QC loops:** no em dashes; headings verbatim from the template with content and coaching in bodies, never in a heading; frontmatter is the first line (strip all template comments); scannable bullets / spoken-cue arcs; citations in italic-parens.
- **Convention + QC hardening (2026-07-07), from a review of the APP-006 artifact.** Formatting: one weight-bearing element per bullet (discrete-element series expand; reference lists stay inline); no bold connector tokens (**plus**/**and**) welding list items; no build/process narration in the body (short section-purpose orientation only as a bracketed cue); no redundant restatement (single-home, cross-refs link by label); Company & Industry is a self-sufficient distilled summary (high-level + role bridges, brief research.md pointer), not a doc-bounce. Heading model: headings are short labels from an allowed set (fixed template headings + three dynamic families: Appendix blocks, per-Anticipated-Question ###, per-STAR-story ####); sub-topics (decision rights, gap clusters) are bullets; no coaching/citations in a heading; STAR heading = "Story X - <short title>", competency mapping in the first bullet. The Role's decision-rights map stays a flagged hypothesis whose confirmation question references it, not re-lists it; the walk-out crux lives in Concerns (single-home). Appendix blocks are prep-forward only (Purpose/Interviewer/Emphasis; no Outcome/Asked/debrief, which live in session_log + interview_notes). Question Bank ordered in topical clusters with sub-label insertion (Q1b) for new questions; the interview_notes projection preserves that order and prefixes priority items "(P)". Enforcement: prep_interview_qc.py adds P6 (connector tokens), P7 (heading allow-set), P8 (coaching/citations in headings), X3 (Appendix schema), advisory W1/W2, and a non-blocking WARN severity; qc-preparation-interview adds J13 (self-sufficiency), J14 (no build narration), J15 (single-home). Validated end-to-end on APP-006 (Takeda): the first fully QC-clean cumulative artifact (prep_qc 8/8, prep_interview_qc 10/10, both judgment QCs clean).
- **Scheduling metadata has one home: the session log (2026-07-08).** Resolves a three-way conflict among the *Lifecycle op* (2026-07-02), *Convention + QC hardening* (2026-07-07), and *Reschedule history* (2026-07-07) decisions, plus a prose-field problem those decisions did not address. The lifecycle op originally wrote a bold `**RESCHEDULED/CANCELLED**` annotation into the prep Appendix and notes body; the Appendix-schema hardening (X3) then made that a guaranteed QC failure, and the reschedule-history decision created a notes `Schedule changes:` line no script ever wrote. The deeper issue: the session log's `Interview date:` field packed date + time + duration + medium + interviewers into one prose line, which no program could safely update, so the reschedule op could not maintain the very record it was syncing. **Decision: an interview's scheduling metadata (date, time, duration, medium, interviewers, schedule history, status) lives ONLY in the session-log `## Interview: <stage>` section, as discrete one-fact-per-line fields.** The prep doc carries none of it: Appendix headings are `## <Audience> - <Interviewer(s)>`, no date, no status (a date in the doc read right before the interview goes stale the moment it moves, and nothing consumed the status). The notes round is a capture surface: the `Schedule changes:` line and a `[CANCELLED]` heading tag, its heading date frozen as section identity. The interview-section field set is defined once, in `templates/session_log.md`'s `## Interview section` fenced block, and read from there by both prep QC scripts via `_util.interview_section_fields` (no hardcoded field lists). The lifecycle op is now a two-file operation (session log + notes; never the prep doc): reschedule rewrites the date/time/schedule-history fields and revives a cancelled round; cancel sets Status/Outcome and tags the notes heading; a real recorded Outcome is never overwritten by a scheduling op. Reschedule is optional (the follow-up skill reconciles the date from the notes `Schedule changes:` line every run); cancel is the accurate capture path (no downstream skill sees a cancellation) and `close-application` gained a Phase 2b that surfaces provably-unresolved rounds (pending outcome, future date, cancelled-in-notes-but-not-log) as a backstop. Enforcement: `prep_interview_qc.py` X4 flips to reject any date or event-status token in an Appendix heading; S1/S2 read the field set from the template and require `Interview date:` to be a bare YYYY-MM-DD; `prep_qc.py` gains the same. Sections hold current state, not an accumulating audit trail (the earlier `- Lifecycle (<date>):` bullet idea is dropped; `Schedule history:` is one rewritten line). A cross-file date-equality check was rejected: after a legitimate reschedule the frozen notes identity date must diverge from the live session-log date. Validated on APP-006 copies: reschedule, cancel-after-reschedule, cancel-then-revive, idempotent re-runs, no-match and bad-datetime error paths, `prep_interview_qc.py` 17/17 on the mutated copy; the two real session logs (APP-006, APP-008) migrated to the field shape.
Refs: `preparation-screen-architecture-2026-06` (superseded structure; migrated 2026-07-02), `interview-notes-architecture-2026-06` (cue-card target + stage convention), GitHub #44, `interview-prep-skill-build-notes` (resolved deferral), memory `feedback_bullets_over_paragraphs`.

#### retrieval-architecture-2026-05
Retrieval is a standalone skill that runs after role-intake and serves multiple downstream consumers (gap analysis, CV creation, interview prep, career brief). It produces a single manifest at `personal/applications/<SLUG>_APP-NNN_YYYY-MM/retrieval.md` containing scored references to inventory entries, narratives, and triggered themes. Manifests do not embed full content; downstream consumers fetch entry bodies via `scripts/profile_slice.py` on demand.

**Inputs (read from role-intake outputs):**
- Critical requirements list (from `jd_needs.md` since `requirements-in-jd-needs-2026-11`; see `role-intake-critical-requirements-extraction-2026-05`).
- Axis classification (from the session log).
- JD text (from `jd.md`).

**Three parallel retrieval passes; results unioned into the manifest:**

1. **Inventory semantic pass (LLM-judgment, chunked).** EX/PR corpus split into chunks by size (`--chunk-bytes`, default 60000; changed 2026-10-21 from approximately 50 entries, since PR elements are short items; changed 2026-10-27 to `split --inv-chunk-bytes`, default 22000, measured on chunk files that carry only ID and payload, holding the per-scorer item count while cutting about 60% of each scorer's read; the merge now checks inventory ID coverage as it does narratives). Each chunk sent to Claude alongside the critical requirements list, with payload format `EX-NNN: <Description + Impact concatenated>` (PR items per `pr-objective-elements-schema-2026-10`). Returns semantic score (0-1) plus one-line reason per entry. Chunking mitigates attention degradation that affects ranking long lists in a single prompt. Cost scales linearly with corpus size: one LLM call per chunk.

2. **Inventory tag-pull pass (deterministic).** For each axis in the JD classification, include every EX/PR entry whose tag for that axis is an exact match OR an adjacency-match per the axis file's Adjacency section. Inclusion criterion: N≥1 axes (single-axis floor). Broad recall preserves the "no false-positive gaps" goal in downstream gap analysis.

3. **Theme semantic pass (LLM-judgment).** Each Signature Theme (`TH-NNN`) in `positioning.md` is scored against the critical requirements list. The LLM sees `Core message` + `Proof point` + `Use when:` triggers concatenated as the theme description (OR semantics: any one field can justify triggering). Score 0-1 with one-line reason.

**Narrative retrieval — two-signal:**
- Deterministic Linked-Inventory walk: every narrative (`ST-NNN`, `DC-NNN`) whose `Linked Inventory:` references any inventory entry already in the manifest is included.
- Independent semantic pass: every narrative is also scored by LLM-judgment against the critical requirements list, providing an arc-level relevance signal independent of inventory linkage. Scored in byte-budgeted chunks (default ~45KB per chunk file, one LLM call per chunk), mirroring the inventory chunking rationale; a one-scorer-per-narrative dispatch introduced at implementation time proved a per-application token-cost regression (~17 agents each re-reading the full requirements + JD context) and was replaced with chunked dispatch 2026-07-14. A narrative may carry either signal alone or both. Both are reported in the manifest.

**Manifest exposes raw signals; downstream consumers derive tiers locally.** No pre-computed `strong/moderate/weak` tier at retrieval time. Per-entry signals exposed:
- semantic score (float 0-1) from the LLM-judgment pass.
- axis exact-match count (int 0-5) against JD axis classification.
- axis adjacency-weighted score (float; exact match = 1.0, adjacent match per axis file = 0.5 default, axis file Adjacency section can override).
- match evidence: which axes matched, which adjacency rules fired, LLM-generated free-text reason.

Downstream consumers (gap analysis, CV creation, interview prep) apply their own tier cutoffs locally because "strong coverage" (gap analysis) and "primary bullet candidate" (CV) are different questions and a baked-in retrieval-time tier forces them into the same cuts.

**Scope boundaries:**
- Sections 1-6 of inventory (reference content: education, certifications, training, technical experience, industry exposure) are OUT of retrieval scope. Downstream skills read these directly via `scripts/profile_slice.py` when a JD requirement names a specific qualification. Gap-analysis does not leave this to the detector's judgment: `scripts/gap_context.py` copies every unscored inventory section into the gap-detector's context file on every run (2026-10-14, after a detector missed the systems list on APP-023). Since 2026-10-27 it also copies every manifest-listed inventory entry and narrative, whole, into byte-budgeted evidence files, and the detector reads those instead of `inventory.md` and `narratives.md`, which had outgrown a single read. No score cutoff (see deferral `gap-detector-read-reduction`); a manifest ID with no profile entry stops the build, so a manifest older than a retirement forces a retrieval re-run.
- Positioning scope limited to Signature Themes. Other positioning sections (Core Philosophy, Experience Profile, What Makes Me Unique, Positioning Statement) are voice/framing content; downstream skills load them whole when needed.

**Semantic mechanism: LLM-judgment, not RAG.** The inventory corpus and per-application retrieval workload are well below the scale at which RAG infrastructure (embedding model, vector store, re-indexing on inventory edits) is the right architecture. LLM-judgment via the existing Claude integration is simpler, has stronger nuance handling on cross-domain phrasing (e.g., "regulatory readiness" against "FDA compliance posture"), and avoids stale-embedding risk on inventory edits. Tradeoff: scores may shift slightly across Claude model upgrades; reproducibility within a session is sufficient and retrieval is re-runnable on demand.

**Supersedes `cv-targeted-retrieval-architecture-2026-05`.** Prior design framed retrieval as part of cv_targeted. New design separates retrieval into its own skill serving multiple consumers, uses critical requirements (not raw JD) as the matching target, adds adjacency-aware axis scoring, adds the narrative independent semantic pass, and locks LLM-judgment as the mechanism.

Resolves deferrals: `cv-targeted-hybrid-retrieval` (implementation details specified by this design), `axis-adjacency-weights-redefinition` (adjacency weights drive retrieval ranking and downstream tier derivation; per-axis-file Adjacency text remains authoritative).

Refs: `cv-targeted-retrieval-architecture-2026-05` (superseded), `role-intake-critical-requirements-extraction-2026-05`, `experience-inventory-domain-scoping`, `career-narratives-schema`, `axes-composition-precedence`.

#### retrieval-axis-multi-secondary-2026-07
`retrieval_apply.py` accepted a single `secondary` per axis (it scored `(jd_primary, jd_secondary)`), but the axis-classifier can commit more than one secondary on an axis - no registry caps the count. Genmab APP-018 classified Specialty as operations-strategy (primary) + clinical-operations + quality-compliance (secondaries); the single slot silently dropped the third value's exact-match weight and would have diverged QC's session-log-to-manifest axis-consistency check. Fix: the JD-side `secondary` field now accepts a string, a list, or null (`_secondary_values`); the score loop unions `[primary, *secondaries]`, the manifest header renders each secondary, and the jd_axes JSON carries a list. Backward compatible - a bare string, null, or a missing key all parse to the correct list, so older single-secondary axes files and re-runs are unaffected. Blast radius is contained to `retrieval_apply.py`: it is the sole reader of the jd_axes JSON; the manifest axis block's only mechanical consumers (`retrieval_qc.py`, `role_intake_qc.py`) already normalize comma-joined multi-value; gap-analysis and cv-targeted read axis value files by name, so an added secondary is one more rule file to read, not a schema change. Entry-side axis tags were already multi-value (`_score_axis` maxes over an entry's values); this lifts the same limit on the JD side. Recorded post-hoc: the multi-secondary case had never been exercised before APP-018, so the limit surfaced only when a real classification hit it.

Refs: `retrieval-architecture-2026-05`, `axes-composition-precedence`.

#### retrieval-cross-chunk-calibration-2026-11
Each scoring chunk has its own scorer, and the rubric binds consistency only within a batch. On APP-027 near-identical entries in different chunks differed by 0.15-0.40, enough to move an entry between rank ~95 and the top 15; a single-batch probe confirmed both sides had drifted. Every chunk of a multi-chunk corpus now also scores the same calibration anchors, and `retrieval_score_merge.py` maps each chunk onto the anchors' consensus with a Theil-Sen line fit, recording before/after disagreement and leave-one-out stability in the manifest's Calibration line (QC R9).

- **Anchors are picked by the scorer, from a seed chunk.** Chunk 0 is an evenly spaced sample of the corpus, scored first; `split-anchored` takes anchors at evenly spaced score values from the seed's highest to lowest and adds them to every other chunk, unlabeled. Proxies picked before scoring were measured on APP-027 and rejected: axis tags spanned only 0.04-0.55; requirement word overlap depends on shared vocabulary and would bunch low on atypical roles; embeddings add a heavy dependency or send the profile out. Cost: one chunk's scoring time as wall-clock, no extra scoring beyond the anchors.
- **Counts:** 10 inventory anchors, 3 narrative. On APP-027, 8- and 6-anchor subsets (keeping the seed's top and bottom) moved corrected scores by a median worst case of 0.025 and 0.050 against 10 (worst subsets 0.08 and 0.14), so 10 stays. Revisit with more runs.
- **APP-027 result:** chunks disagreed 0.043 before correction, 0.027 after. Matched-pair mean gap -0.071 against the single-batch probe's -0.070. This run's raw drift was small, so the effect it shows is modest; three of four cross-chunk pairs moved toward the probe's gaps. The mechanism is proven on synthetic drift in `tests/run_tests.py`.
- `max_post_residual` 0.08 and `min_anchor_span` 0.2 are provisional, from one run.

Refs: `retrieval-architecture-2026-05`, `design/retrieval_calibration_plan.md`.

#### de-emphasize-step-removed-2026-10
Gap analysis no longer builds a de-emphasize list; the pre-filter script, the `de-emphasize-identifier` agent, their config cutoffs and the artifact's `## De-emphasize` section are gone. The CV writer already ranks every entry by the retrieval scores, so the list mostly repeated what low scores say; it was not reliably followed (5 of 18 CVs cited listed entries); and after PR elements (`pr-objective-elements-schema-2026-10`) its candidates file passed the agent's read limit (#60). Its one unique value, catching an entry that scores as relevant but sends an employer a bad signal (a job-search tool signals active job hunting), moved to where the CV is written and reviewed: `cv-architect` holds such entries back while choosing content and records each in `drafting_plan.md`; the `hiring-manager` persona checks each draft for them from the employer's seat. Bad-signal judgment sits with the hiring-manager rather than the candidate-advocate because the harm happens in the employer's reading and the advocate's role is to push for inclusion; the advocate may still argue a held-back entry is undersold. Old application artifacts keep their De-emphasize sections and are not re-QC'd. Plan: `design/de_emphasize_removal_plan.md`.
Refs: `de-emphasize-prefilter-2026-07`, `de-emphasize-cited-evidence-filter-2026-06` (both superseded), `gap-analysis-architecture-2026-05`, `cv-targeted-candidate-advocate-2026-05`.

#### de-emphasize-prefilter-2026-07
**Superseded by `de-emphasize-step-removed-2026-10`.** The de-emphasize decision's three conditions split by nature: (1) not-cited-as-CV-evidence and (2) axis distance are data lookups; only (3) substantive dilution needs judgment. Previously the `de-emphasize-identifier` agent applied all three by reading the full manifest plus the full inventory (~60k tokens/app). Now `scripts/gap_de_emphasize.py filter` applies 1 and 2 deterministically — exclusion via `gap_assemble.cited_evidence_ids` (the same function the downstream safety net uses, so the two cannot drift), distance via config cutoffs `gap_analysis.de_emphasize` (max_axis_exact=1, max_axis_adj=2.5; an entry absent from the manifest counts as maximally distant) — and writes a bounded candidates file; the agent judges dilution only, reading nothing else. Cutoffs are deliberately loose (adj=2.5 admits all-adjacent entries) so borderline entries reach judgment rather than being silently excluded; tightening is a config edit. APP-017 calibration: 220 entries → 22 evidence-excluded, 62 signal-excluded, 136 candidates (~76KB vs ~242KB read before).

Refs: `gap-analysis-architecture-2026-05`, `de-emphasize-cited-evidence-filter-2026-06`, `qc-mechanical-script-retrofit-2026-07` (same script-vs-judgment split rationale).

#### qc-mechanical-script-retrofit-2026-07
The three application-pipeline QC agents built 2026-05 (qc-role-intake, qc-retrieval, qc-gap-analysis) predated the mechanical-script + judgment-agent split and ran every check via LLM, re-reading their full input sets each QC iteration (qc-gap-analysis read the entire profile corpus per iteration). Retrofit 2026-07-14 to the standard split:
- `scripts/retrieval_qc.py` (R1-R8) replaces qc-retrieval outright — its check set was fully mechanical with no judgment residue, so retrieval QC is script-only and the agent is retired.
- `scripts/gap_qc.py` (G1-G11) owns gap-analysis mechanical checks; `qc-gap-analysis` slims to Notes-substance judgment reading only the artifact (see the QC bullet of `gap-analysis-architecture-2026-05`).
- `scripts/role_intake_qc.py` (I1-I4) owns role-intake mechanical checks; `qc-role-intake` slims to judgment (classification supported by research, claims trace to sources, no partial-content sections). Both axis-line parsers accept plain and bold labels (both formats live in real session logs; same seam as the finalize metadata fill fix). Verified against real applications: current-template artifacts pass clean; historical artifacts fail exactly where they predate later schema changes.

Refs: `qc-h2-mechanical-script-check-2026-05` (pattern precedent), `retrieval-architecture-2026-05`, `gap-analysis-architecture-2026-05`, `role-intake-architecture`.

#### arc-composition-for-high-impact-roles
Atomic inventory entry structure enables broad JD matching and retrieval recall. Roles requiring high-level, enterprise-scope proof points need the composition layer to synthesize related entries into unified achievement arcs rather than treating each as an independent bullet.

Mechanism: narratives (ST-NNN entries with Linked Inventory fields) are the primary composition unit when a role's scope requires arc-level proof points. Atomic EX entries surface as supporting detail beneath the arc claim, not as parallel top-level bullets.

cv_targeted trigger: when role_evaluation identifies that the JD's primary deliverable language is at enterprise or cross-functional program scope (e.g., "led enterprise initiative," "built and scaled a capability"), the composition pass checks narratives for arcs linking the relevant EX entries before composing individual bullets. An arc claim anchors the achievement; the atomic entries (individual process improvements, governance artifacts, training activities) provide the evidence layer underneath.

role_evaluation trigger: when producing gap analysis, evaluate coverage at arc level first, not entry level. A cluster of related atomic entries that together constitute a high-impact story should be surfaced as a unified arc gap or strength, not as a list of individual entry matches.

Rationale: without this rule, cv_targeted composes atomic bullets that individually undersell scope and collective impact. The hiring panel reads a list of process improvements rather than a transformation story. The inventory is structured atomically for retrieval; the CV must be structured architecturally for persuasion.

Refs: `cv-targeted-retrieval-architecture-2026-05`, `career-narratives-schema`, `role-evaluation-and-cv-targeted-separate`.

#### level-on-entries-effective-level
Level lives only on EX/PR entries (effective level). Captures the pattern of doing higher-than-title-level work within a titled role. Prior version had Level on both RL-NNN role records (titled level) and EX/PR entries (effective level), with EX/PR defaulting from RL when missing. Removed RL Level after per-entry Level became fully populated on every EX/PR entry: cv_targeted matches JD Level against entry effective level directly; RL Level was never read in retrieval and added no signal. If a future builder skill needs role-level defaulting for new EX entries, the field can be reintroduced.

#### cv-section-structure-professional-vs-earlier-roles
CV experience uses two sections, **Professional Experience** and **Earlier Professional Roles**, split by a recency/relevance threshold: roles within ~10 years, plus older roles that close an otherwise-unaddressed critical-requirement gap, go in Professional Experience; the rest compress to `Company | Title | Dates` lines in Earlier Professional Roles. The operational spec (inclusion rules 1-4, the 10-year threshold, timeline-continuity treatment, the transformation/process-operations note, the Earlier format, and the gap-prevention principle) is the runtime rule the cv-architect applies, so it lives in `rules/cv/cv-structure.md` under **Earlier Professional Roles** and is not duplicated here, to avoid drift (moved there 2026-06 during the cv-targeted audit; cv-structure.md previously deferred back to this slug, which the skill does not load at runtime).

**Relevance source.** Whether an older role "closes a gap" (rule 2) and whether a within-threshold role is "related" versus included only for timeline continuity (rule 3) are determined by the retrieval / gap-analysis relevance signal for the specific application — the role contributed evidence to a critical requirement, or its entries cleared the relevance threshold — not by a fresh subjective judgment in the CV skill. This keeps relatedness consistent across passes and traceable, per the no-drift constraint. (Binding added 2026-05 during cv-content design; see `cv-content-structure-decisions-2026-05`.)

**Traceability constraint:** Every claim in a Professional Experience entry must trace to a specific EX inventory entry or RL role record. Level-elevation language (reframing IC work as director-level framing) is valid only when the inventory entry itself supports the elevated framing — not as a general elevation pass. Claims that cannot be defended in interview are liabilities, not assets.

Refs: `rules/cv/cv-structure.md` (operational home), `arc-composition-for-high-impact-roles`, `cv-targeted-retrieval-architecture-2026-05`.

#### cv-independent-project-placement-2026-06
Independent / self-directed project work goes in the **Selected Projects** work-output section (placed after Professional Experience), never as a role at the top of Professional Experience, regardless of recency. The canonical case is a between-roles personal build: a role record (`RL-NNN`) carrying no employment (`EX-NNN`) accomplishments and only independent-project (`PR-NNN`) content is project work, not an experience role. Inclusion remains relevance-gated (pure-leadership targets omit Selected Projects unless a project demonstrably evidences a JD requirement); this decision governs *placement* once included. The short Professional Experience gap this may leave is preferred to elevating off-experience project work above the role history (gap-prevention principle).

Trigger: on APP-013 (Thermo Fisher Innovation Director), the current independent role (`RL-021`, a self-built system during a between-roles period, content only `PR-*`) was rendered as the leading Professional Experience entry, ahead of the clinical-research role history, contradicting the work-output placement already specified in `cv-structure.md`. The placement rule existed but was not enforced and the build did not apply it.

Resolution: (1) operational rule added to `rules/cv/cv-structure.md` under **Work-output sections** ("Independent / self-directed project work belongs here, not in Professional Experience"); (2) `cv_qc.py` check **C6** added, failing when a `PR-NNN` entry is cited inside Professional Experience.

Refs: `cv-section-structure-professional-vs-earlier-roles`, `rules/cv/cv-structure.md` (operational home), `cv-content-qc-scope-2026-05`.

#### cv-qc-role-title-presence-2026-06
Every Professional Experience company block must carry its role title(s) (a `cv-structure.md` "Role line and qualifiers" hard rule). The cv-architect dropped the title when compressing within-threshold roles to scope summaries (company line + one bullet, no title line), and `cv_qc.py` had no check for it, so it passed. Added `cv_qc.py` check **C7**: a company block whose bullets precede any bold title line fails. Selected Projects / work-output entries are exempt (project-name header, not a job title). Trigger: APP-013, three scope-line roles (eClinical, AbbVie, Grifols) rendered without titles. Refs: `rules/cv/cv-structure.md`, `cv-content-qc-scope-2026-05`, `cv-independent-project-placement-2026-06`.

### Profile Documents (Schemas)

#### knowledge-document-roster
Four documents: `user-info`, `inventory`, `narratives`, `positioning`. `Questions_Library` eliminated.

#### knowledge-to-profile-rename-2026-05
`personal/knowledge/` folder renamed to `personal/profile/`. The four documents renamed to lowercase: `Experience_Inventory.md` → `inventory.md`, `Career_Narratives.md` → `narratives.md`, `Positioning.md` → `positioning.md`, `User_Info.md` → `user-info.md`. The collective term "knowledge documents" becomes "profile documents". Builder skills renamed to match: `experience_inventory` → `inventory`, `career_narratives` → `narratives`, `knowledge_update` → `profile_update`; the `knowledge-builder` type → `profile-builder`. Scaffolding folder `support/knowledge_repo_scaffolding/` → `support/profile_repo_scaffolding/`.

Rationale: three issues converged. (1) Renaming inventory Section 8 to "Experience Entries" (per `inventory-section-8-rl-grouping-2026-05`) made "Experience_Inventory" collide semantically — the file has ten numbered sections, not just experience. (2) The four documents violated the lowercase rule in `file-and-folder-naming`; they were Title_Case. (3) "knowledge" was a non-descriptive legacy folder name that could not justify one-word filenames; `profile/` describes the content (the four documents collectively are the user's professional profile). Lowercase with the folder path providing context follows the same principle as `adr-naming` (drop deliverable prefix). Three documents reduce to a single word; `user-info` is two words and is kebab-cased, because `file-and-folder-naming` kebab-cases within a field and a compound document-type token is one field (consistent with `gap-analysis`, `session-log`).

Scope boundaries: decision slugs containing "knowledge" (`knowledge-document-roster`, `knowledge-document-scaffolding`, `knowledge-doc-update-mechanism-hand-edit`, `knowledge-update-collapse`) left unchanged as immutable identifiers — only their bodies and the section header updated. The suggested GitHub repo name `career_development_knowledge` left unchanged (repo name, not folder). "Knowledge-transfer mode", "knowledge management", "domain knowledge" are unrelated term uses, untouched.

Apply: folder/file renames via `git mv` (personal repo) and `mv` (gitignored scaffolding); reference updates across 16 files via `scripts/_rename_refs.py` (ordered explicit patterns), plus manual edits to `README.md` and `.claude/settings.local.json`. Per `working-files-deleted-after-apply` the script is deleted; this decision is the durable record.

Refs: `inventory-section-8-rl-grouping-2026-05`, `file-and-folder-naming`, `adr-naming`, `knowledge-document-roster`.

#### user-info-rename-and-schema
Rename `Contact_Info.md` to `user-info.md`.
- Name field source of truth: `user-info.md`. Removed from `personal/config.yaml`. Format_spec rendering script reads name from `user-info.md`.
- Drop "Usage Notes" section per data-only-discipline.
- Metadata header: `**Used by:**` per document-metadata-header-discipline. No Stamps or Generated by.
- Placeholder values in scaffolding template like `[Your Name]`.

Schema (revised 2026-05-04 after two generalization audits; original was single-value-only and lacked Location, profile extensibility, and any fields needed by role_evaluation / interview_prep / interview_followup):
- **Used by:** cv_targeted, cv_general, role_evaluation, interview_prep, interview_followup. user-info holds durable personal data; per-application overrides (situational salary negotiation, role-specific items) live in application files.
- **Identity** section: Name (required), Preferred Name (optional), Pronouns (optional), Name Pronunciation (optional, useful for interview_prep).
- **Location** section: City, State / Region, Country, Time Zone. Split into fields; CV format spec renders the line. Time zone consumed by interview_prep / interview_followup for scheduling and send-timing.
- **Contact** section: Email and Phone as multi-value sub-bulleted lists, each entry labeled (Primary, Work, Mobile, etc.). Schema uniform whether one or many entries.
- **Online Presence** section: unified `Profiles:` labeled list (LinkedIn, GitHub, ORCID, Stack Overflow, Kaggle, Medium, Hugging Face, etc.) plus separate `Websites:` labeled list (Personal Site, Blog, Portfolio). CV format spec privileges LinkedIn/GitHub for contact line by label match; other profiles surface conditionally per CV format rules.
- **Languages** section: bullet list, format `Language — proficiency` (e.g., native, fluent, conversational, basic). Consumed by cv_targeted (CV inclusion when role-relevant) and interview_prep (small-talk anchors, multilingual role fit).
- **Work Authorization** section: Status, Sponsorship Required (Y/N). Consumed by role_evaluation as filter against role's sponsorship policy.
- **Geographic Preferences** section: Modality Preference (Remote/Hybrid/Onsite/Open), Willing to Relocate. Consumed by role_evaluation as fit signal. Travel Willingness intentionally excluded — case-by-case per role, not a static preference.
- **Exclusions** section: Industries / Company Types not under consideration. Consumed by role_evaluation as hard filter.
- Sections intentionally excluded: Availability (notice period, start date) and Compensation (target range, floor) — both change too often and are evaluated case-by-case at application time. They live in per-application files (gap_analysis or equivalent), not user-info.
- All multi-value fields use bullet sub-list pattern; consumers iterate and select by label.
- Sensitive fields (compensation, authorization) acceptable in this file because `personal/` is gitignored.

Parser conventions (markdown is the storage format; structure is regular enough for regex parsing without semantic LLM). Guiding principle: **structure the file for natural human typing; the parser absorbs format variability.** The user does not carry separator conventions in their head; the parser knows how to read what a human naturally writes.

- Section headings: `## Section Name`.
- Single-value field: `**Field:** value`.
- Multi-value field: `**Field:**` header line followed by `- ...` bullets. Per-section rules:
  - **Email / Phone** bullets carry a label that is metadata for CV rendering (Primary, Work, Mobile). Form is `- Label: value`. Parser is tolerant of separator variants (`:`, ` - `, ` — `).
  - **Profiles** bullets are URLs only; parser auto-detects platform from URL domain (`linkedin.com` → LinkedIn, `github.com` → GitHub, `orcid.org` → ORCID, etc.). Labeled form (`- LinkedIn: <url>`) also tolerated for users who prefer it.
  - **Websites** bullets follow the same pattern as Profiles (URL-only, parser identifies category by domain heuristic or accepts user label).
  - **Languages** bullets are freeform strings displayed as-is in CV (e.g., `- English (native)`). No required separator structure.
  - **Exclusions** bullets are freeform strings.
- Empty marker is forgiving: parser accepts `none`, `*(none)*`, `(none)`, `n/a`, blank-after-colon. All map to null. Recommended canonical form is bare lowercase `none` but not required.
- Scaffolding placeholders: `[bracketed]` form (e.g., `[Your Name]`, `[Yes / No]`). Parser treats any `[...]`-enclosed content as unfilled and emits warnings if encountered at consumption time.
- Multi-value field with no entries: single bullet `- none` or any tolerated empty marker.

Tolerant-parser principle applies file-wide and to other profile documents where format conventions exist. Move cognitive burden off the human (every edit) onto the parser implementation (once).

#### career-narratives-schema
Schema (revised 2026-05-12: Era replaced with `Role: RL-NNN` for inventory-schema alignment; Purpose field dropped as phantom. Prior revision 2026-05-06 after retrieval-anchor reframe; supersedes original schema that proposed Tags→Capability rename plus four new axis fields).

narratives is interview-prep primary; cv_targeted / role_evaluation consume it secondarily for bullet-framing depth via inventory linkage. Narratives are not a primary CV retrieval anchor.

- IDs: `ST-NNN` for stories, `DC-NNN` for decisions.
- Per-entry fields: ID, Role (RL-NNN reference, multi-value; matches inventory `Role:` field; rebrand-resilient), Framework, Linked Inventory (required, multi-value). (`Added` / `Last Used` dropped by `provenance-stamps-dropped-2026-07`.)
- **Era field replaced with `Role: RL-NNN`.** Original Era field used uncontrolled free-text employer strings, drift-prone and inconsistent with inventory's canonical Role reference. RL records hold authoritative title + company; narratives can carry multiple RLs since a single narrative may span multiple roles within an employer.
- **Purpose field dropped.** Phantom field: no defined content scope, no controlled vocabulary, no consumer. Schema parsimony preferred over speculative optionality.
- **Tags field dropped.** Same overlap problem inventory had with Capability/Competency: Tags values mix Specialty, Orientation, Role Level, and leadership soft-skill signals. Removing Tags reduces schema and eliminates drift risk against the axes.
- **Per-entry Industry/Specialty/Orientation/Role Level fields not added.** Narrative axes inherit from Linked Inventory at consumption time (walk linked EX/PR IDs, union their axes). Authoring per-narrative axis tags duplicates work and creates drift when the linked inventory entry's tags change.
- `Linked Inventory:` is **required**, multi-value, and becomes the retrieval anchor:
  - cv_targeted / role_evaluation: select inventory entries by axis match; pass list to narratives lookup; intersecting narratives surface for bullet framing or decision context.
  - interview_prep: retrieves narratives via semantic body match plus inventory-axis-inheritance ranking via Linked Inventory.
- **Asymmetric linkage (narrative to inventory only).** Reverse direction (inventory to narrative) rejected: the inventory corpus is much larger than the narratives corpus, so back-references on inventory would mean many inventory edits per narrative authoring event and most inventory entries would carry an empty field. Authoring burden stays on the smaller doc.
- Framework: stories use `story_personal`; decisions use `decision_adr`. **Decisions relabeled `decision_personal` by `narratives-framework-files-restored-2026-07`** (the migrated body was the personal roster all along; the `decision_adr` label was a mismatch).
- Migration body operations: rename "Who Pushed Back" → "Resistance" (keep as standalone section; scope expanded to non-person resistance including time, skill, and technology constraints); drop "What I'd Own Differently" subsections (purely reflective content; no replacement); empty subsections retained with `Not applicable` placeholder.
- APPENDIX removed; framework defs live in `rules/narratives/`. Tag Taxonomy section removed.
- Header: `**Used by:** cv_targeted, cv_general, interview_prep, role_evaluation, positioning, career-brief`. (The `**Stamps:**` line was removed with the stamps themselves per `provenance-stamps-dropped-2026-07`.)

Stale-link mitigation: validator script (deferred to skill build) grep-checks Linked Inventory IDs against actual EX/PR IDs in inventory.

Refs: `maintained-by-metadata-field` (deferral); `competency-field-and-registry-removed-2026-05`, `cv-targeted-retrieval-architecture-2026-05`.

#### positioning-schema
- Cut: Competencies (~30 bullets), Role-Targeted Accomplishments (~30 bullets). CV and role evaluation pull from inventory directly.
- Retain: Positioning Statement + Focus Bullets, Core Philosophy, What Makes Me Unique (renamed from "What Makes This Different"), Industry Trajectory, Signature Themes, Elevator Statement, LinkedIn About Me, Why I Chose to Leave BioMarin.
- Reorder: Signature Themes follows Core Philosophy.
- IDs: `TH-NNN` on themes.
- APPENDIX removed entirely; `Linked Stories:` field added to themes.
- Customization Instructions move to `career-brief`.
- Recruiter Pitch Template moves to `templates/recruiter_pitch_template.md`.
- "Avoid:" line removed from WHY I LEFT (moves to `interview_prep`).
- "Last Revised" line kept as plain text at top.
- Typo fix: "INDUSTRY TRAGECTORY" → "INDUSTRY TRAJECTORY".
- Header: `**Used by:** cv_targeted, cv_general, role_evaluation, interview_prep, career-brief`.

**Amended 2026-06-11:** the Avoid-line relocation is reversed by user direction. The WHY I LEFT section now carries "The layer beneath (when probed for specifics)" plus the Avoid guard directly in positioning.md (see `preparation-screen-architecture-2026-06` and the resolved `why-i-left-specifics-for-interview-prep` deferral); the `interview_prep` stub that briefly held the Avoid line is deleted. The planned "interview_prep" skill named throughout this document is realized as the `preparation-screen` / `preparation-interview` skill family; the Used-by headers in positioning.md and user-info.md now name `preparation-screen`.

#### experience-inventory-domain-scoping
Every retrievable entry (EX-NNN, PR-NNN) carries `Industry:` and `Specialty:` fields. Multi-value, pipe-delimited. No document-level Active Domain.
- Industry validates against `rules/industries/registry.md`. May be empty.
- Specialty required. Validates against `rules/specialties/registry.md`. Identifies specialty pack for Capability validation.
- Capability validation: any-specialty rule.
- Reference sections (Education, Certifications, etc.) untagged.

Per-entry fields for Orientation and Work-state pending `retrieval-method-for-discrete-elements` resolution.

#### experience-inventory-entry-types
`EX-NNN` (employment, Section 8), `PR-NNN` (independent and volunteer, Section 10). Same field schema (superseded for PR by `pr-objective-elements-schema-2026-10`). Differ in ID prefix, the `Project:` descriptor field PR adds, and section. New categories add new prefix ad hoc. (Both reference their role record via `Role: RL-NNN` per `pr-role-reference-2026-07`; before that, PR named its employer directly.)

#### experience-inventory-section-6-rename
Renamed "Therapeutic Area and Domain Exposure" → "Industry Exposure Profile". `**Bold:**` lines → `### Sub-section` headings.
Sub-sections: Therapeutic Areas, Trial Phases, Study Types, Geographic Scope, Data Sources (renamed from Data Modalities), Standards (new), Regulatory Frameworks, Functional Experience (renamed from Functional Domains). Data Modalities sub-section dropped — content folded; "Data Sources" carries the operative meaning (EDC, central lab, ePRO, IXRS, etc.).

**Sub-section roster reclassified as per-user content by `industry-exposure-categories-user-defined-2026-07`** (the rename and the heading mechanism stand; the named set is this user's instance, not schema).

#### industry-exposure-categories-user-defined-2026-07
The `### Sub-section` headings inside Industry Exposure Profile are per-user content, not schema. The schema defines the section heading, the category mechanism (`### <Category>` followed by flat item lines), and nothing else. The category set is generated per user to fit their industry: a clinical-research profile carries Therapeutic Areas / Trial Phases / Study Types; a profile from another field carries whatever exposure categories its hiring panels recognize.

Rationale (2026-07-16 profile-generalization pass, driven by the creation-for-other-users goal): the field-consumption audit confirmed no script, skill, agent, or rules file consumes the sub-section names — the section's retrieval classification is itself an open deferral (GitHub #27) — so the domain-specific roster existed only in the schema record. The current inventory.md conforms as-is; no document edit was needed.

Builder implication: the inventory builder derives each user's category set from their artifacts and the relevant industry pack at build time rather than copying any recorded roster (same derive-don't-hardcode principle the scripts follow for ID-prefix vocabularies).

Refs: `experience-inventory-section-6-rename` (roster reclassified), `experience-inventory-tagging-granularity` (sub-section heading anchors unchanged), GitHub #27 (deferral, unaffected), `feedback_design_for_generalization`.

#### experience-inventory-section-1-structured-fields
Section 1 (Education) entries carry structured fields, no IDs: Degree, Discipline, Institution, Start Date, End Date. Year-only date granularity (YYYY). Honors/GPA omitted. No retrieval tagging — section remains reference content per `experience-inventory-tagging-granularity`; structure exists to give cv_targeted's renderer reliable field handles instead of comma-parsing a flat line (which broke on disciplines containing commas).
Refs: `experience-inventory-tagging-granularity`.

#### experience-inventory-section-2-structured-fields
Section 2 (Professional Certifications) entries carry structured fields, no IDs: Certification, Issuer, Date Earned, Expiration Date, Status. Year-only date granularity. Expiration Date optional (blank for non-expiring or unknown). Status enum: Active | Inactive. No retrieval tagging — reference content. Schema designed for generalization (other users may hold active expiring certs); blank fields acceptable.
Refs: `experience-inventory-tagging-granularity`, `feedback_design_for_generalization`.

#### experience-inventory-section-3-structured-fields
Section 3 (Professional Affiliations) entries carry structured fields, no IDs: Affiliation, Role, Start Date, End Date, Status. Year-only date granularity. Role field accommodates Member through Board/Officer/Committee Chair (general-utility, not just current user's "Member"). Status enum: Active | Inactive (extensible). No retrieval tagging.
Refs: `experience-inventory-tagging-granularity`, `feedback_design_for_generalization`.

#### experience-inventory-section-4-restructure
Professional Training: Completed and In Progress sub-sections. Year dropped from In Progress sub-header. Structured fields per entry, no IDs: Training, Provider, Format, Start Date, End Date. Date granularity YYYY-MM. Format optional (Online | In-Person | Hybrid). Sub-section split provides Status indicator (no separate Status field). No retrieval tagging — reference content. Schema designed for generalization.
Refs: `experience-inventory-tagging-granularity`, `feedback_design_for_generalization`.

#### experience-inventory-section-5-restructure
Technical Experience: three sub-sections.
- Programming, Data & Analytics (Languages & Data Engineering, ML & Analytics, Cloud & Platforms, Visualization & Reporting, Development Tools, Project Management Tools)
- Office & Collaboration (SharePoint, MS Teams, OneNote, Visio, Adobe Acrobat Pro, Adobe LiveCycle Designer)
- Clinical Application Systems (9 categories carried forward) Methodologies sub-section dropped; items relocated. Recategorizations: Minitab → ML & Analytics; MS Access → Languages & Data Engineering; JIRA, MS Project → Project Management Tools. Oracle Apex dropped.

Tools-only discipline: Section 5 lists named tools, products, libraries, and platforms only. Capability descriptions, methods, algorithms, and work-scope descriptors do not belong here — that content lives in Section 8 (EX entries) or other sections. Cleanup pass stripped: ETL/ELT workflows, file parsing, ML methods (ARIMA, regression, clustering, PCA, NLP, EDA, etc.), simulation/optimization, decision analytics, Python/R viz libraries (generic), custom user-built apps, "(generic)" placeholders.

Flat-list convention: one tool/product per token, comma-separated. Sub-products enumerated separately (Jupyter Notebook, JupyterLab — not Jupyter (Notebooks, Lab); Git, GitHub — not Git/GitHub). Acronym-expansion parens permitted (eRT (e-Research Technology)) since JDs may use either form. Scope/role descriptors stripped from parens. Generic category mentions (ePRO platforms, eCOA platforms) retained when no specific named platform exists — supports JD category-level matching. Versions dropped from tool names (Minitab, not Minitab17).
Refs: `feedback_design_for_generalization`.

#### experience-inventory-section-7-flat-records
Flat records, each role self-contained, company as a field. Stable ID `RL-NNN`. EX entries reference Section 7 via `Role: RL-NNN` field per `inventory-role-rl-reference-applied-2026-05`. RL Title and Company are canonical; EX entries do not carry duplicate Title/Company fields. Resolves the rebrand-resilience problem that motivated the original "Title | Company" coexistence design.

`Type:` enum: `Direct | Contract | Freelance | Military | Independent`. `Independent` added 2026-05-12 to support self-directed work periods with no external employer (distinct from `Freelance`, which is paid work for an external client). Independent RLs use `Company: Independent` uniformly; Title carries the discrimination between different independent focuses (parallels how a single company holds multiple RL records with different titles for different focuses).

#### experience-inventory-section-ordering
Sections 9 and 10 swap. Independent & Volunteer Projects → 9. Academic Coursework Detail → 10. Education stays at top.

**Superseded by `inventory-section-denumbering-and-reorder-2026-07`** (headings de-numbered; full reorder into clusters).

#### experience-inventory-tagging-granularity
Reference sections addressable at sub-section level via heading anchors. Per-item tagging not added.

#### inventory-section-8-rl-grouping-2026-05
Section 8 renamed "All Tasks Performed" → "Experience Entries" (the `EX-` prefix denotes experience units, not to-do tasks). The ten hand-curated topical sub-headings are replaced with one `### RL-NNN` sub-heading per role; heading text is the RL ID only, preserving the rebrand resilience of `inventory-role-rl-reference-applied-2026-05`.

Structure: RL sub-headings ordered to match Section 7 (reverse-chronological by Start Date). Within each RL, entries sort by primary Orientation value, then primary Specialty value, then EX-ID ascending (within-RL sort superseded by `ex-topic-groups-2026-10`). "Primary value" is the value before the pipe in a multi-value field per `inventory-entry-multi-value-orientation-2026-05`.

Rationale: the topical sub-headings had no assignment rule and no naming rule, and did not map to any tag axis (one heading spanned 12 Specialty combinations across 3 Orientations). The Specialty/Orientation/Industry/Level/Work-state tags already carry the classification, and cv_targeted retrieval (`cv-targeted-retrieval-architecture-2026-05`) reads tags from entry fields, not document position — so the sub-heading scheme had no retrieval role. RL grouping is deterministic and self-maintaining: every entry's `Role:` field assigns it unambiguously.

ID-matching convention: `### RL-NNN` adds a third occurrence pattern for an RL ID alongside `ID: RL-NNN` (Section 7 record) and `Role: RL-NNN` (Section 8 reference). RL/EX/PR ID matching uses anchored line patterns (`^ID:`, `^Role:`, `^### `, `^Linked Inventory:`), never bare substring.

Background Roles: the `Background Roles (Not Tagged)` block formerly after Section 8 is removed — its three roles already exist as full Section 7 records (RL-001, RL-002, RL-004), so the block was redundant. The QC-exemption function it served is now carried by an `Experience Entries: None` field on those three RL records, machine-checkable per-record. This implements the Background Roles exception to the per-RL completeness rule in `design/inventory_builder_quality_checks.md`.

Closes `inventory-section-8-subsection-reassignment` (the deferred Step 6 sub-section remap, already moot since `competency-field-and-registry-removed-2026-05`; the structural question is now resolved by this decision). Apply executed via `scripts/_reorg_section8.py` against 212 EX entries; per `working-files-deleted-after-apply` the script is deletable, this decision is the durable record.

Refs: `inventory-role-rl-reference-applied-2026-05`, `inventory-entry-multi-value-orientation-2026-05`, `cv-targeted-retrieval-architecture-2026-05`, `competency-field-and-registry-removed-2026-05`, `experience-inventory-section-7-flat-records`, `inventory-section-8-subsection-reassignment` (deferral, closed), `design/inventory_builder_quality_checks.md` (parallel-construction scope + §5 background-role exemption updated), `design/narratives_builder_quality_checks.md` (anchored-matching note added).

#### inventory-external-visibility-sections-2026-07
Closes the inventory's external-visibility gap (publications, speaking, recognition, professional service). Research pass over clinical-research / life-sciences CV conventions collapsed the candidate space into three homes; like items are categories or fields within a section, not sections of their own.

- **New Section 11: Publications (`PB-NNN`). New Section 12: Presentations (`PS-NNN`).** Separate sections rather than one combined section: the two carry different field schemas (written artifact vs. delivered event — the decisive argument, per the one-schema-per-section convention of `experience-inventory-section-1/2/3-structured-fields`), and section-level prefixes keep IDs self-describing for structure-independent extraction (`^ID: PB-` pulls every publication with no heading parsing). Boundary rule: **written vs. delivered.** Publications = peer-reviewed articles, published abstracts, white papers, industry articles. Presentations = conference talks, keynotes, panels, posters, webinars, media/podcast appearances. A per-entry `Type:` field carries granularity within each section. CV display may merge the two at render time; the inventory keeps them apart.
- **Both participate in retrieval** — axis-tagged and scored like EX/PR (JDs in this industry ask for external visibility; participation lets these entries surface as ranked evidence). Entry schemas defined at scaffold time.
- **New Section 13: Awards & Honors (`AW-NNN`).** Reference content, not retrieval-scored: an award recognizes work that already lives in an EX entry, and that entry is the scoring-pool evidence. Optional `Recognizes: EX-NNN` field links the award to the recognized work so cv-targeted can pull it alongside a cited entry. IDs assigned anyway for portability and citation (cf. `education-citable-ids-2026-06`). Reference status does not limit CV presence, same as Education/Certifications today.
- **Section 3 (Professional Affiliations) expands to carry active professional service** — committee and working-group roles, advisory boards, peer review, conference organizing, board service — alongside passive memberships. Flat list, no subsections: the distinction is carried by the existing schema's `Role` field, already designed for this range (`experience-inventory-section-3-structured-fields`) — a heading split would force false either/or filing (a committee chair is simultaneously member and in service). Heading text unchanged; slug callers unaffected.
- **Placement:** superseded same-day by `inventory-section-denumbering-and-reorder-2026-07` — the three new sections join the professional-standing cluster (after Professional Affiliations) in the de-numbered document order.
- **Empty-section convention:** new sections are scaffolded even when empty; a section with no entries carries a single machine-checkable `Entries: None` line (extends the RL-record convention from `inventory-section-8-rl-grouping-2026-05`). Explicit None records observed absence — gap analysis can confirm a JD-demanded item is genuinely absent without a user query. This supersedes prior case-by-case advice to omit data-less sections, which was scoped to rendered CVs, not the source-of-truth inventory.
- **Script registration at apply time:** PB/PS join the retrievable-entry scan in `retrieval_payload.py` and the ID-fetch prefixes in `scripts/profile_slice.py`; AW joins ID-fetch only. Repo-wide sweep for EX/PR prefix enumerations (scoring, staging, QC scripts, skill docs) so nothing silently ignores the new IDs.

Researched but rejected as sections: patents/IP, grants and funding, teaching/mentoring, languages — academic-CV furniture for this profile, or better carried as EX entries under their roles. Any can join later as a category or new section without restructuring.

Refs: `experience-inventory-entry-types` ("new categories add new prefix ad hoc"), `experience-inventory-section-3-structured-fields`, `inventory-section-8-rl-grouping-2026-05`, `education-citable-ids-2026-06`, `retrieval-architecture-2026-05`.

#### inventory-pb-ps-aw-entry-schemas-2026-07
Entry schemas for the three new sections of `inventory-external-visibility-sections-2026-07`. Governing principle: minimum lines per entry — optional fields are omitted when empty, never carried blank (departure from EX/PR's carried-blank style). Every field must name its consumer.

**Publications (PB) — common case 10 lines:**
```
ID / Title / Type / Venue / Authors / Published (YYYY-MM) / Industry / Specialty / Added / Description
```
Type enum: `peer-reviewed article | published abstract | white paper | industry article`.
Optional: `Link:` (DOI/URL), `Role: RL-NNN` (provenance when authored in a role; no Company field — nothing renders employer next to a publication), `Orientation:` (tag only when obvious), `Impact:` (only when real — strengthens payload and CV line), ad hoc `Status: In Press`.

**Presentations (PS) — common case 10 lines:**
```
ID / Title / Type / Event / Location / Delivered (YYYY-MM) / Industry / Specialty / Added / Description
```
Type enum: `conference talk | keynote | panel | poster | webinar | podcast | media interview`. Location takes `Virtual` as a value.
Optional: `Presenters:` (co-presented only; solo is default), `Link:`, `Role: RL-NNN`, `Orientation:`, `Impact:`.

**Awards & Honors (AW) — common case 4 lines:**
```
ID / Award / Issuer / Date (YYYY)
```
Optional: `Recognizes: EX-NNN`, `Description:` (only when the award name doesn't self-describe). No axis tags, no Added/Last Used — reference content per the credential-section pattern.

Axis-tag trimming on PB/PS: **Industry and Specialty required** (the domain axes carry the retrieval signal); **Orientation optional**; **Level and Work-state omitted** — a publication or talk has no honest seniority or operating state, and blank axes simply never match in the tag-pull pass. Retrieval payload = Description (+ Impact when present), riding the existing parser unchanged.

Eligibility floors (recorded here, not as inventory preambles — `data-only-discipline` keeps rules out of knowledge docs; enforcement happens at entry-addition time): PB = accepted or better (nothing in preparation); PS = delivered (accepted-not-yet-delivered items wait). No per-entry Status field.

Resolved at apply (2026-07-13): repo-wide grep found no script, skill, or rule that stamps or consumes `Last Used` on inventory entries — the field is an unconsumed carried-blank convention on EX/PR. PB/PS entries omit it entirely (rosters above reflect this). Whether EX/PR should shed their dead `Last Used:` lines is a separate cleanup, not decided here. **Decided 2026-07-16: dropped repo-wide per `provenance-stamps-dropped-2026-07`.**

Refs: `inventory-external-visibility-sections-2026-07`, `experience-inventory-section-2-structured-fields` (credential pattern), `retrieval-architecture-2026-05`, `last-used-stamping`.

#### inventory-section-denumbering-and-reorder-2026-07
Two structural changes to inventory.md, applied together in one sweep.

**De-numbering.** Section headings drop the numeric prefix (`## 7. Employment & Role History` → `## Employment & Role History`). Heading text becomes the sole section identifier. Rationale: the number was a duplicate identifier carrying no information the name doesn't, going stale on every insert or reorder, and inviting number anchors in code. Heading text is already the operative contract — `profile_slice.py` slug matching strips numeric prefixes (verified: the strip regex is a no-op on unnumbered headings) and EX/PR entry parsing ignores headings entirely. The ToC communicates order by being an ordered list.

**Reorder into three clusters.** New document order:
- Work: Employment & Role History, Experience Entries, Independent & Volunteer Projects, Industry Exposure Profile, Technical Experience.
- Credentials: Education, Academic Coursework Detail, Professional Training, Professional Certifications.
- Professional standing: Professional Affiliations, Publications, Presentations, Awards & Honors.

Rationale: the prior order interleaved work content and reference content with no grouping logic. Clusters make the document navigable and give every future section an obvious insertion point instead of dangling off the end.

Apply-time sweep (runs with the scaffolding step of `inventory-external-visibility-sections-2026-07`):
- `retrieval_payload.py` Section 7 bounds anchor (`'## 7. '`, the sole number-dependent seam in inventory-consuming scripts) re-anchored on heading text. Mandatory, not cosmetic: on a heading miss the current code returns an empty RL→Company map, silently stripping company data from the payload.
- Live prose references to section numbers (script docstrings, skill docs — e.g. "Sections 1-6 of inventory are OUT of retrieval scope") reworded to section names or structural terms ("untagged reference sections"). Historical design-decision entries keep their numbers as records of past states.
- inventory.md ToC rebuilt un-numbered in the new order.

Supersedes `experience-inventory-section-ordering` and the placement bullet of `inventory-external-visibility-sections-2026-07`.

Refs: `inventory-external-visibility-sections-2026-07`, `experience-inventory-section-ordering` (superseded), `experience-inventory-tagging-granularity`.

#### education-coursework-field-2026-07
The Academic Coursework Detail section is retired; its content folds into the owning Education entries as an optional multi-line `Coursework:` field (indented `Category: items` lines under the field label). Applied to ED-001 (MS coursework) and ED-002 (MBA coursework); ED entries without coursework detail omit the field (minimum-lines principle of `inventory-pb-ps-aw-entry-schemas-2026-07`).

Rationale: the 2026-07-16 field-consumption audit found no consumer of the standalone section — no script parses it and no skill or agent is directed to it, while its substance had demonstrably closed a gap under the pre-pipeline process (APP-001 biostatistics-depth requirement). Homing the content on ED entries gives it two existing consumer paths with no new machinery: gap-detector's ED-NNN credential matching and cv-architect's Education-block read for the CV tail. The inventory also keeps the content for its stand-alone reference role.

Apply-time sweep: inventory.md ToC entry removed; `retrieval_payload.py` docstring example of a non-entry section re-pointed (parser behavior unchanged — ED is not a retrievable prefix and entry parsing closes on any `## ` heading). The Credentials cluster roster in `inventory-section-denumbering-and-reorder-2026-07` stands as a record of that decision's state.

Refs: `inventory-section-denumbering-and-reorder-2026-07`, `education-citable-ids-2026-06`, `inventory-pb-ps-aw-entry-schemas-2026-07` (minimum-lines principle).

#### industry-axis-is-a-matching-vocabulary-2026-08
`Industry` is optional on EX and PR entries, and is omitted when the work has no industry the registry recognizes.

**The registry is target-side.** `rules/industries/registry.md` lists the industries the candidate applies into (`used_by: cv-targeted, axis-classifier`, and the classifier classifies the job). An entry's Industry tag is therefore only useful when the industry the work was performed in is also an industry the candidate targets. Two cases fall outside that: self-directed work with no client industry at all, and work performed for an industry the candidate does not apply into (a consultant's landscaping or widget-manufacturing client). In both, no honest value can ever match, so the field is omitted rather than filled.

**Why not the alternatives.** Inventing a value (`Industry: independent`, applied to all 13 PR entries before this decision) puts a non-industry into an industry vocabulary and trips axis validation. Giving such a value blanket adjacency to every industry would score 0.5 everywhere, but adjacency encodes a substantive translation claim (pharma to biotech via analogous submission pathways); "independent translates to everything" is not that claim and degrades the mechanism wherever it is used honestly. Widening the registry to cover source industries turns a matching vocabulary into a personal work history and grows it per user with values no JD will ever carry. Multi-valuing across the registry asserts the work was performed in industries where it was not.

**Not a scoring change.** Excluding a non-applicable axis from the score was considered and rejected: it would make analytics work for a landscaping business score identically to analytics work for a biotech, erasing a ranking difference that is real. The existing three-state model is correct as built - direct match 1.0, adjacency 0.5, no match 0.0 - and an unmatched axis does not suppress the entry, because manifest inclusion is a union across the semantic pass and any single axis match (`scripts/retrieval_apply.py:215`). Independent work still reaches retrieval on specialty, orientation, level, and work-state, and sorts below directly-relevant work. That is the intended behavior.

**Where the fact goes instead.** The real industry stays as prose in `Context:` when worth recording; for self-directed work the role record already carries `Type: Independent` and `Company: Independent`. Applied 2026-08-24: the 13 `Industry: independent` lines removed from PR entries, no other change; `retrieval_payload.py` initializes the field to an empty list, so a missing field parses and scores exactly as an unmatched one did.

Consistent with `inventory-pb-ps-aw-entry-schemas-2026-07`, which already omits Level and Work-state from PB/PS entries on the same reasoning: a publication or talk has no honest seniority or operating state. This decision applies the established rule to Industry rather than introducing a new one.

Refs: `inventory-entry-structure-applied`, `industry-value-granularity`, `retrieval-architecture-2026-05`, `inventory-pb-ps-aw-entry-schemas-2026-07`, `templates/inventory.md` (field note).

#### narratives-placeholder-convention-2026-07
A narrative terrain gap gets a placeholder block in narratives.md rather than a blank stub or an out-of-band note. Shape: H2 working title suffixed `(placeholder)`, **no `ID:` line and no `Linked Inventory:`** — the narratives parser skips ID-less H2 blocks (verified against `retrieval_payload._parse_narratives`), keeping placeholders out of retrieval and scoring with zero code change. Body fields: `Placeholder:` (marker line), `Gap:` (the recurring demand the story should evidence, with application evidence), `Sought:` (the raw material to capture), `Source:` (where the gap surfaced). ToC entry carries no ID prefix.

Fill-in path: assign the next ST/DC ID, write the framework sections, add `Linked Inventory:`, update the ToC entry with the ID prefix. Placeholders are deposit targets: gap-analysis staging or any prep session that solicits matching material can route content against a named placeholder. Placeholder blocks are exempt from the builder QC entry checks (noted in `design/narratives_builder_quality_checks.md`).

First instance: "Executive Persuasion Story (placeholder)", from the 2026-07-13 demand-profile scan (executive persuasion demanded in 8 of 14 applications; the events exist in ST-004/ST-006/DC-001 but the persuasion arc was never captured).

Refs: `career-narratives-schema`.

#### narratives-placement
`rules/narratives/` with five files: `decision_adr`, `decision_personal`, `story_atola`, `story_star`, `story_personal`.

Implemented by `narratives-framework-files-restored-2026-07`.

#### narratives-framework-files-restored-2026-07
`rules/narratives/` created with the five framework files per `narratives-placement`. The definitions were recovered from the prior repo (`career_development/rules/career_narratives/`, still on disk) rather than re-invented, then reconciled to the current schema: the obsolete Tags/Archetype/Era metadata block replaced with the `career-narratives-schema` block (ID / Role / Framework / Linked Inventory; the Added / Last Used stamps were carried in the first draft and dropped hours later by `provenance-stamps-dropped-2026-07`), the migration body ops applied to `decision_personal` ("Who Pushed Back" renamed to Resistance with scope expanded to non-person resistance; "What I'd Own Differently" dropped), the empty-section `Not applicable` convention noted in each file, em dashes removed (rules files are products), and stale `knowledge/Career_Narratives.md` references dropped.

**DC entries relabeled `decision_adr` to `decision_personal`** (5 entries). The migrated decision bodies follow the personal roster (The Decision / The Context / The Options and What Each Cost / My Criteria / My Reasoning / Resistance / The Outcome), not ADR's lean Context / Decision / Alternatives / Consequences; `career-narratives-schema` had assigned the `decision_adr` label while its own migration ops described personal-format sections. Relabeling keeps ADR's industry-standard meaning intact and available. Verified before the change: no script consumes the Framework field, so the relabel is metadata-only.

Gap origin: `career-narratives-schema` removed the in-document APPENDIX on the premise the definitions would move to `rules/narratives/`; the move never executed, leaving every `Framework:` value a dangling reference until now. Surfaced by the 2026-07-16 profile-generalization pass; the inventory/narratives builder skills cannot draft or QC entries without these files.

Refs: `career-narratives-schema` (Framework bullet amended), `narratives-placement` (implemented), `design/narratives_builder_quality_checks.md` (references now resolve).

#### tag-taxonomy
`rules/tags.yaml` holds only global tag vocabularies that apply to every entry: Role Level, Purpose. YAML. Org Context absorbed into the Work-state axis. Specialty-specific tags do not live here. Specialty-pack capability vocabulary (fine-grained, specialty-specific) in `rules/specialties/<specialty>.md` Capability vocabulary section. Industry packs hold industry content but not Capability lists. Orientation values in `rules/orientations/`. Industry/Specialty registries: `rules/industries/registry.md`, `rules/specialties/registry.md`. (Competency registry previously lived at `rules/competencies/registry.md`; removed per `competency-field-and-registry-removed-2026-05`.)

#### initial-industry-pack-content-design
Pharma industry pack (`rules/industries/pharma.md`) content-validated through manual research against current practitioner sources (FDA, ICH, ACRP, regulatory publications, hiring keyword surveys). Vocabulary, dialect, emphasis, adjacency captured. Future industry packs trigger `industry_builder` build at that time; pharma serves as the worked example.
Refs: `design/axis_research_notes.md`, `foundation-execution-order`, `five-orthogonal-axes`.

#### initial-specialty-pack-content-design
Five specialty packs (`rules/specialties/clinical-operations.md`, `data-engineering.md`, `ai-engineering.md`, `quality-compliance.md`, `people-leadership.md`) content-validated through manual research against current practitioner sources (industry frameworks, hiring keyword surveys, regulatory publications, framework authorities). Capability vocabulary, terminology, adjacency captured per specialty. Future refresh runs through `specialty_builder` if/when built.
**Extended by `specialty-axis-extension-data-science-operations-strategy-2026-05`.** Two additional specialty packs (`data-science.md`, `operations-strategy.md`) added 2026-05 with research-validated capability vocabulary, terminology, and adjacency. Original 5 packs received bidirectional adjacency entries for the new specialties; people-leadership.md received a capability-vocabulary tightening on the "Organizational design" line to specify "from the people-management lens".
Refs: `design/axis_research_notes.md`, `foundation-execution-order`, `five-orthogonal-axes`, `tag-taxonomy`, `specialty-axis-extension-data-science-operations-strategy-2026-05`.

#### specialty-axis-extension-data-science-operations-strategy-2026-05
Specialty axis extended from 5 to 7. Two new specialties added:
- `data-science`: statistical programming, statistical and quantitative methods, exploratory and applied analysis, analytic-application development carrying method, applied modeling in research/POC mode. File: `rules/specialties/data-science.md`.
- `operations-strategy`: operating-model design, capability strategy and roadmapping, process architecture and improvement, technology and vendor strategy, transformation program design. File: `rules/specialties/operations-strategy.md`.

Driven by recognition that the 5-specialty set forced misclassification of (a) statistical/analytical/programmatic work that was not engineering or production AI, and (b) function- or portfolio-level operating-model and capability-strategy work. Both clusters were defaulting to `clinical-operations` (as functional anchor) or `people-leadership` (via vision-setting / cross-functional-influence vocabulary), diluting both specialties.

Practitioner-usage validation (search-confirmed 2026-05): "data-science" is the dominant cross-industry umbrella covering statistical programming, applied analytics, applied non-production ML; "Clinical Data Science" replaced "Clinical Data Management" in pharma. "Operations strategy" is the LinkedIn-volume term (85K+ postings); "Operating Model" is the McKinsey/EY/BCG canonical practice.

Bidirectional Adjacency populated across all 7 specialty files. Capability vocabulary tightened on `people-leadership.md` ("Organizational design from the people-management lens") to disambiguate from operations-strategy's capability-lens org-design work. Registry description tightenings: `ai-engineering` qualified as "production... as deployed services"; `people-leadership` qualified as "from the people-management lens".

Schema unchanged per `axes-file-schema`: Capability vocabulary + Terminology + Adjacency. A `## Boundary rules` section was prototyped during the session and removed; OUT-rules duplicated Adjacency content and did not scale beyond a small specialty count. Boundary qualifiers remain inline in Capability vocabulary.

Inventory retag against the extended axis is the next session's work. All specialty files' `last_researched` updated to 2026-05.

Resolves: `people-leadership-scope-or-new-strategy-specialty` (operations-strategy absorbs the strategy/influence work that was driving people-leadership's broader scope; people-leadership stays narrowed by the explicit "people-management lens" qualifier on org-design). Closes proactively: `regulated-industry-cross-specialty-adjacency` (bidirectional adjacency between quality-compliance and data-engineering / ai-engineering / data-science added in this session).

Refs: `axes-file-schema`, `initial-specialty-pack-content-design` (extended here), `specialty-axis-tagging-by-work-nature`, `experience-inventory-domain-scoping`, `five-orthogonal-axes`.

#### outcome-folded-into-impact
`Outcome:` field removed from inventory entries. Closed-enum value (Capability Building, Risk Reduction, Quality Improvement, Efficiency Gain, Cost Savings, Scalability/Growth Enablement) folded into `Impact:` field as a colon-delimited prefix: `Impact: <value-type>: <prose>` when prose exists, `Impact: <value-type>` when prose was absent.
Rationale: Outcome was not called out as a retrieval signal in `cv-targeted-content-rules-from-axes`; coverage was 64% (126/197) so it added a sparse field with no committed downstream consumer. Folding into Impact preserves the value-type signal (grep-extractable via the leading colon-delimited token) while collapsing schema. Reads as natural narrative — the value-type clause is not "wrong" as the leading word of impact prose. Supersedes the prior `field-rename-outcome-purpose` decision (Outcome was to be renamed to Purpose; now removed entirely). **Superseded for PR by `pr-objective-elements-schema-2026-10`**, which restores an observed-result `Outcome:` line under PR elements; EX unchanged.
Refs: `inventory-entry-structure-applied`, `inventory-field-drift-cleanup` (deferral), `cv-targeted-content-rules-from-axes` (deferral).

#### competency-field-and-registry
Inventory entry field `Capability:` renamed to `Competency:`. Controlled vocabulary at `rules/competencies/registry.md`. Validator (deferred to script build) parses inventory Competency lines, splits on `|`, rejects unknown tokens; aliases auto-canonicalize near-misses.
Rationale: name-collision avoided with specialty-pack `Capability vocabulary` sections; "Competency" links semantically to CV format spec's "Core Competencies" section. Initial 16-term registry derived from existing inventory tags. **Superseded by `competency-registry-bottom-up-redesign-2026-05`** which replaced the registry contents with 31 lowercase-kebab values via bottom-up phrase extraction across all 197 entries. The Capability→Competency rename and registry-as-controlled-vocabulary concept established here remain valid; only the value list was replaced. **Further superseded by `competency-field-and-registry-removed-2026-05`** which removed the field and registry entirely.
Refs: `tag-taxonomy`, `inventory-entry-structure-applied`, `competency-registry-bottom-up-redesign-2026-05`, `competency-field-and-registry-removed-2026-05`.

#### competency-registry-bottom-up-redesign-2026-05
Replaced prior 16-term coarse Competency registry with a 31-term granular registry. Format changed from Title Case to lowercase kebab to match other axis value formats. **Superseded by `competency-registry-activity-level-redesign-2026-05`**, which replaced the 31-term inventory-derived shape with a 36-term activity-level taxonomy. The bottom-up extraction approach was found to produce inventory-shaped clusters (over-fit to the specific texture of the user's work) rather than activity-level competencies that transcend industry and specialty.
Refs: `competency-field-and-registry`, `competency-registry-activity-level-redesign-2026-05`.

#### competency-retagging-applied-2026-05
Re-tagged all 197 EX/PR inventory entries (`Competency:` field) against the 36-term activity-level Competency registry. JD-blind authoring; consistency-validated against a tagging-pattern reference (site-monitoring lifecycle → `operations-management` + `regulatory-compliance`; safety surveillance / SAE handling → `risk-management`; specifications → `standards-and-specification-development`; SOP / form authoring → `procedure-authoring`; etc.). Prior 16-term and 31-term Competency values fully replaced. All 36 slugs used at least once. Apply executed via `apply_competency_retagging.py` against per-EX-ID Competency mapping. Both deleted later in same session per `working-files-deleted-after-apply`. Resolves the work component of the prior `competency-retagging-step-5` deferral. Whether the registry remains in cv_targeted's runtime retrieval path is still pending prototype outcome (`competency-registry-runtime-value` open question); if semantic-only retrieval wins, the new Competency tags become informational rather than active retrieval signal but the labor is not wasted. Registry-gap candidates surfaced and resolved during user QC: `regulatory-document-authoring` (dropped — re-framed as `risk-management` + `cross-functional-collaboration`), `clinical-operations-execution` (dropped — entries won't surface in any CV), `vendor-management` ↔ `technology-evaluation` (split confirmed: service vendors → vendor-management; tool/platform vendors → technology-evaluation), audit-conducting (no separate slug — sponsor-SME audit support belongs under `audit-and-inspection-response`).
**Superseded by `competency-field-and-registry-removed-2026-05`.** Prototype outcome was semantic-only wins; the retagging labor is not lost — it stress-tested the registry design and confirmed the orthogonality problem with Specialty. Field stripped from inventory.
Refs: `competency-registry-activity-level-redesign-2026-05`, `competency-registry-runtime-value` (resolved by `cv-targeted-retrieval-architecture-2026-05`), `inventory-section-8-subsection-reassignment` (deferral — Step 6 trigger fires here but action deferred pending prototype outcome), `competency-field-and-registry-removed-2026-05`.

#### inventory-role-rl-reference-applied-2026-05
Cluster C migration applied: EX entry `Title:` and `Company:` fields collapsed into a single `Role: RL-NNN` reference to Section 7. RL becomes canonical for role title and company; rebrand resilience is now one record's update instead of 192. PR entries unchanged (no RL counterpart at the time; `pr-role-reference-2026-07` extended the same reference to PR once `Type: Independent` created one).

Reconciliation produced two RL Title corrections (Section 7 was holding contracted/HR titles where EX entries held operational/working titles; user resolved each by adopting the operational title as canonical):
- RL-017: `Clinical Data Quality Consultant` → `Sr. Data Scientist, Data Management Sciences`.
- RL-012: `Central Statistical Monitoring Lead` → `Central Statistical Monitoring Deployment Lead`.

One compound EX Title (`Regional/Global Clinical Trial Manager`, Amgen-via-DOCS, 10 entries) split between RL-011 (Regional CTM) and RL-013 (Global CTM) per per-entry user assignment based on Description content. 7 → RL-011; 3 → RL-013 (EX-088, 089, 091).

Mapping logic: explicit per-EX-ID overrides for the compound-title cluster, then exact (Title, Company) match, then whitespace+slash-normalized title match within company, then EX-title-as-substring of RL Title within company. Whitespace+slash normalization handled `Clinical Research Associate I/II` (EX) vs `Clinical Research Associate I / II` (RL-005, 19 entries).

Apply executed via `_apply_role_rl_reference.py`. Line count 3045 → 2853 (delta -192). Script deleted later per `working-files-deleted-after-apply`; this decision is the durable record.

Closes the company-field RL-reference work and inventory Cluster C.

Refs: `experience-inventory-section-7-flat-records`, `inventory-entry-structure-applied`.

#### competency-field-and-registry-removed-2026-05
Inventory `Competency:` field removed from all EX/PR entries. `rules/competencies/registry.md` deleted; `rules/competencies/` folder removed.

Removal driven by the `cv-targeted-retrieval-architecture-2026-05` decision: tags become composition-time data, not retrieval filter, and Industry/Specialty/Orientation/Level/Work-state already cover the framing and ranking signals cv_targeted needs. Competency added no orthogonal axis once the activity-level redesign was understood as overlapping with what Specialty already captures (specialty-pack capability vocabularies). The bottom-up and activity-level redesign attempts (16→31→36 terms) confirmed the registry could not stably partition the corpus without either over-fitting to inventory texture or duplicating Specialty content.

Strip executed via `_strip_competency_field.py` (line count 3242 → 3045). Folder deletion via filesystem.

Supersedes: `competency-field-and-registry`, `competency-registry-bottom-up-redesign-2026-05`, `competency-registry-activity-level-redesign-2026-05`, `competency-retagging-applied-2026-05`. Closes the work component of all four. Per `working-files-deleted-after-apply`, the proposal/extraction `.md` files and the apply scripts (`apply_competency_retagging.py`, `_strip_competency_field.py`) were all deleted on 2026-05-06; this decision and `competency-retagging-applied-2026-05` are the durable record.

Updates:
- `inventory-entry-structure-applied`: field list shortened (Competency removed). EX/PR entries now carry: ID, Title-or-Project, Company, Industry, Specialty, Orientation, Level, Work-state, Added, Last Used, Description, Impact, Context.
- `tag-taxonomy`: registry reference removed. `rules/tags.yaml` retains global tag vocabularies (Role Level, Purpose); axis files retain their own vocabularies. No entry-level coarse functional grouping field.

Refs: `cv-targeted-retrieval-architecture-2026-05`, `inventory-entry-structure-applied`, `tag-taxonomy`, `competency-registry-runtime-value` (resolved).

#### competency-registry-activity-level-redesign-2026-05
Replaced 31-term inventory-derived registry with 36-term top-down activity taxonomy. Each value names a unit of work that means the same thing across industries (e.g., `budget-management` is the same competency for a clinical PM and a small-business owner). Industry- and specialty-agnostic by design; industry/specialty context is captured by the dedicated axes.
Rationale: the bottom-up approach over-fit to the user's inventory texture, producing artificial splits like `vendor-and-cro-operational-management` vs `vendor-and-cro-selection-and-partnership-design`. JDs do not distinguish at this granularity, and granular splits prevent transferable-skill surfacing (vendor-selection experience IS relevant to a vendor-oversight JD; programming-in-R IS relevant to a Python JD). The activity-level reframe asks: "could a hiring manager in any industry write 'looking for someone with __ experience' and have it sound like a real ask?" Tools and clinical-specific terms (TMF, RBM, CSM, CSV, site monitoring, investigator training) leave the registry; tools live in `inventory.md` Section 5; clinical-specific work is captured at the underlying activity level (RBM strategy → `risk-management` or `quality-management`; TMF reconciliation → `procedure-authoring` or `regulatory-compliance`; site monitoring → `operations-management`).
Format: lean. Each entry is `- **slug**: one-line scope phrase`. No `Aliases:` section in this iteration; JD-language → slug mapping deferred to cv_targeted matching layer (semantic vs alias-list approach undecided).
Process: top-down draft of activity categories validated against extracted Competency phrasing for coverage (the user's 197 inventory entries should all map cleanly into the new taxonomy via Step 5).
Status: registry written. Step 5 (re-tag 197 entries against new 36-term registry) and Step 6 (Section 8 sub-section reassignment) remain deferred.
**Superseded by `competency-field-and-registry-removed-2026-05`.** Field and registry removed entirely.
Refs: `competency-registry-bottom-up-redesign-2026-05` (superseded), `competency-field-and-registry`, `tag-taxonomy`, `inventory-entry-structure-applied`, `competency-retagging-step-5` (deferral), `inventory-section-8-subsection-reassignment` (deferral), `cv-targeted-content-rules-from-axes` (deferral — owns JD-to-slug matching mechanism), `competency-field-and-registry-removed-2026-05`.

#### knowledge-document-scaffolding
`support/` folder at repo root holds scaffolding files; user copies into private personal repo on first clone. Career repo never holds user's personal data.
- Scaffolded: `user-info.md` (placeholder), `README.md`, `SETUP.md`, `.gitignore` for personal repo.
- Not scaffolded (built by skills): `inventory.md`, `narratives.md`, `positioning.md`.
Refs: GitHub #37.

#### questions-library-eliminated
Originally context-free interview question library; drifted to per-application questions. Eliminated. Per-application questions live in application folder.
Refs: `questions-library-deletion` (deferral).

#### knowledge-doc-update-mechanism-hand-edit
Existing profile documents (user-info, inventory, narratives, positioning) updated by hand-edit. Builder skills become refresh tools later, only if refresh demand recurs. Mechanical sub-tasks may use one-off scripts (deleted after apply per `working-files-deleted-after-apply`). Resolves the open question `knowledge-doc-update-mechanism`.

#### inventory-entry-structure-applied
EX-NNN entries carry, in order: ID, Role, Industry, Specialty, Orientation, Level, Work-state, Description (`Description:` label, bold preserved on value), Impact, Context. PR-NNN entries carry, in order: ID, Project, Role, Industry, Specialty, Orientation, Level, Work-state, Description, Impact, Context. **PR shape superseded by `pr-objective-elements-schema-2026-10`**; the EX shape stands. Schemas diverge on the descriptor field: EX has none (the RL record names the role); PR carries `Project:` for the project name. Both reference their role record via `Role: RL-NNN` (per `inventory-role-rl-reference-applied-2026-05`, extended to PR by `pr-role-reference-2026-07`). Title field on EX entries dropped; RL is canonical for role title and company. PR's `Company:` field is retired in favor of the RL reference, retained in the schema only as the fallback for a project with no role record (see `pr-role-reference-2026-07`). Prose section order at end of block: Description (Action), then Impact (Result), then Context (Situation). Impact is sparse-permitted, may carry a colon-delimited value-type prefix per `outcome-folded-into-impact` (e.g., `Impact: Risk Reduction: <prose>` or `Impact: Risk Reduction`). Context is sparse-permitted, free prose. Competency field removed per `competency-field-and-registry-removed-2026-05` (originally listed between Work-state and the since-dropped Added stamp). `Added` / `Last Used` dropped per `provenance-stamps-dropped-2026-07`. `Company:` replaced by `Role:` on PR entries per `pr-role-reference-2026-07`.
Refs: `experience-inventory-domain-scoping`, `experience-inventory-entry-types`, `outcome-folded-into-impact`, `impact-field-semantics-2026-05`, `competency-field-and-registry`, `inventory-role-rl-reference-applied-2026-05`, `pr-role-reference-2026-07`, `inventory-field-drift-cleanup` (deferral).

#### pr-role-reference-2026-07
PR entries reference their role record via `Role: RL-NNN`, the same linkage EX entries use. Applied to all 13 PR entries (`Role: RL-021`); each entry's `Company: Independent` line was replaced in place, so field order is preserved. RL-021's `Entries: Independent & Volunteer Projects` back-pointer is deleted.

**The pointer was a patch over a falsified premise.** The original PR schema (`inventory-entry-structure-applied`) held that "Independent & Volunteer projects have no RL counterpart", so PR named its employer directly and carried no Role. `Type: Independent` (added by `experience-inventory-section-7-flat-records`, 2026-05-12) then created RL-021 for a self-directed work period whose products are PR entries, which made the premise false. Rather than restore the child-to-parent linkage every other entry type uses, a back-pointer naming a *section* was added to the parent (2026-05-14, under time pressure), and the per-RL completeness check grew a special case to follow it.

**Consequence: `Entries:` collapses to one meaning.** The field was carrying three statements: section-level `Entries: None` (empty by fact, per the empty-section convention of `inventory-external-visibility-sections-2026-07`); RL-level `Entries: None` (background role, zero entries expected, exempt from the per-RL completeness and density checks); and RL-021's section pointer. Only the pointer was a workaround. With it gone, `Entries:` means intentional absence at both section and record level, and per-RL completeness is one uniform scan (`does any EX or PR entry carry Role: RL-NNN?`) instead of a rule plus a follow-the-pointer branch. `Entries: None` stays: absence alone cannot distinguish an intentional zero-entry role from an oversight, so that assertion is not derivable.

**`Company:` retained in the PR schema as a fallback**, populated only when a project has no role record (mutually exclusive with `Role:`, never both). Kept per `feedback_design_for_generalization`: another user's volunteer project may have no corresponding role record, and the parser already resolves `role_companies[role] or company` with no code change. Every current PR entry has an RL, so none carries it.

Verified behavior-neutral before and after apply: `retrieval_apply._employer` resolves `role_companies['RL-021']` = `Independent`, the same string the dropped `Company:` lines held; all 13 PR entries resolve to `Independent`, all 225 inventory entries still parse, and no EX or PR entry has an unresolved employer. cv-structure renders PR content as Selected Projects citing `PR-NNN` with no employer line, so the CV path is untouched.

Apply-time sweep: `retrieval_payload.py` / `retrieval_apply.py` docstrings and the manifest's `Employer` column note corrected (all three asserted PR entries carry no Role reference); the per-RL completeness and density rules in `design/inventory_builder_quality_checks.md` rewritten to the uniform scan. Applied via a one-off script, deleted after apply per `working-files-deleted-after-apply`; this decision is the durable record.

Refs: `inventory-entry-structure-applied`, `inventory-role-rl-reference-applied-2026-05`, `experience-inventory-entry-types`, `inventory-section-8-rl-grouping-2026-05` (the `Entries:` field's origin), `inventory-external-visibility-sections-2026-07` (empty-section convention, unaffected), `feedback_design_for_generalization`.

#### impact-field-semantics-2026-05
Refines `outcome-folded-into-impact` based on 2026-05-04/05 reconciliation pass against existing entries. **Superseded for PR by `pr-objective-elements-schema-2026-10`**; EX unchanged.

**Multi-value-type prefix permitted.** Impact value-type prefix may be a single value or comma-delimited list (e.g., `Impact: Capability Building, Quality Improvement, Risk Reduction` or `Impact: Capability Building, Quality Improvement, Risk Reduction: <prose>`). The Impact field is free-text prose with structured value-type prefix; the prefix is grep-extractable in either single or multi-value form. Multi-value reflects that real work often produces value across multiple types.

**Bare-tag is the fallback, not drop.** When an entry has no recoverable residual outcome beyond the Description, the value-type tag stays bare (`Impact: <value-type>` or `Impact: <type>, <type>`). The "substantiate or drop" wording in earlier `inventory_builder_quality_checks.md` was too aggressive: substantiate where possible, otherwise keep bare. Dropping the Impact line entirely is not the convention.

**Strip-aggressively rules for Impact prose.** When prose is present, it must be only outcome content. Strip:
- Audit/diagnostic findings ("revealed that X was opaque"). Move to Description as activity output, or Context as situational state.
- Pattern descriptions ("a pattern that consumed significant effort"). Move to Context.
- Qualifiers and explanatory clauses ("from sample receipt to dataset exchange"). Move with the finding.
- Mechanism narratives ("CDISC-terminology standardization eliminated non-standard legacy terminology that had been creating downstream programming overhead"). Mechanism is in Description; outcome stays as the bare residual.
- Purpose/aspirational framing ("to support enterprise data quality and regulatory submission objectives"). Drop entirely; the value-type tag carries this.
- Attribution caveats ("Full attribution to the redesign alone is not claimed; concurrent improvements contributed"). Move to Context.
- Restatements of Description's purpose clause as Impact ("worked X to support Y" with Impact "supported Y"). Description's purpose is not residual.

**Context narrative trim rules.** Cut from Context:
- Granular numbers (step counts, person counts, function counts) when generic descriptors preserve the signal.
- Colorisms ("symbolic comfort", "concentrated risk") if they restate a plain claim already made.
- Implementation tactics (how skepticism was overcome, what filtering choices reduced noise).
- Designer-decision defenses unless the boundary itself is residual signal.

Keep in Context: prior state when it makes the outcome legible; constraint envelope (resource model, headcount, organizational positioning); deliberate scope decisions when the bound is load-bearing.

**Restructure license.** Status-reached outcomes mistakenly placed in Description (e.g., "Developed roadmaps that shaped functional priorities") should be moved to Impact. Activity verbs and methodology stay in Description; realized outcomes move to Impact.

Refs: `outcome-folded-into-impact`, `inventory-entry-structure-applied`, `design/inventory_builder_quality_checks.md`.

#### industry-value-granularity
Industry registry values: pharma, biotech, cro, med-device, eclinical, generics, diagnostics. Discrete rule files for pharma, biotech, cro, med-device (all research-validated 2026-04). eclinical = registry-only (single inventory entry; pharma adjacency handles translation). generics, diagnostics = file authoring deferred.
Reasoning: GICS/NAICS treat pharma and biotech distinct; submission pathway (NDA via CDER vs BLA via CBER) is meaningful CV signal. CRO is service-side perspective with distinct hiring emphasis (cross-sponsor, contract delivery). Med-device has fundamentally different regulatory framework (510(k)/PMA/De Novo, ISO 13485, design controls).
Refs: `industry-files-full-enumeration`, `initial-industry-pack-content-design`.

#### industry-files-full-enumeration
Each industry file (`pharma.md`, `biotech.md`, `cro.md`, `med-device.md`) enumerates its full vocabulary, dialect, and stakeholder content. No `inherits from <other>.md` shorthand. Shorthand was attempted in initial biotech.md and cro.md drafts and broke `role-evaluation-axis-matching-protocol` (vocabulary axes match by overlap against the file's data sections; a matcher reading the file alone misses inherited terms). Resolution: full enumeration accepts cross-file content redundancy as the cost of discrete-industry granularity. Update propagation tracked via GitHub #43.
Refs: `axes-file-schema`, `role-evaluation-axis-matching-protocol`, `industry-value-granularity`, GitHub #43.

#### pr-objective-elements-schema-2026-10
Decided 2026-10-16; built and in force 2026-10-21. Build plan: `design/pr_schema_plan.md`.

PR entries stop sharing the EX shape. A project was being split across several EX-shaped entries (the career system across 8), each repeating name, role, axes and boilerplate, with free text drifting between Description and Context and Impact lines that were mostly restated descriptions (1 of 17 carried an observed result).

**Block shape.** One block per objective:
```
ID: PR-NNN
Project: {name}
Role: RL-NNN            (or Company: {employer}; mutually exclusive, per pr-role-reference-2026-07)
Start Date / End Date: {YYYY-MM}   (added 2026-11-13; see Project dates below)
Industry: {value}       {optional}
Specialty / Orientation / Level / Work-state: {values}   (separate lines, as today)
Objective: {one sentence}
Elements:
  - PR-NNN.01: {what it is}
    Outcome: {observed result}   {optional}
  - PR-NNN.02: ...
```
- A project with a second objective gets a second block with the same `Project:`; blocks sharing a project must agree on Role/Company, Orientation, Level, Work-state. Test for a new objective vs a new element: could it stand on a CV alone?
- `Elements:` is one multi-line field (modeled on `Coursework:`), so field-order checks and `set` treat the list as one field.
- Element IDs are stable sub-IDs (`PR-NNN.NN`), assigned max+1 within the block, never reused. A removed element retires to `inventory-ret.md`; `profile_slice.py` falls back to it, so a sent CV's citations still resolve during interview prep.

**Writing rules.**
- Objective: one sentence stating the goal or problem; no methods, tools, or status (dates carry ongoing status). An exploratory project's Objective says so ("An exploration of..."); no flag field, because nothing would read one.
- Element: the technique and the problem it solves (e.g. "Deterministic scripts build every subagent prompt, reducing errors and variation in LLM output"). No benefit claims (the root of padded Impact). One line; a second only when the element is too complex for one. Techniques named by the field's standard term, never coined or internal terms, so retrieval and ATS match the market's vocabulary. Unbuilt work opens with Designed, Proposed or Planned; built work is stated plainly; no progress wording.
- Outcome: observed results only (a number or a concrete event). Optional, never padded. No block-level outcome field.
- No Description, Impact, Context, or value-type labels on PR. Value-type labels were confirmed unread by any script, agent, or rule as data (2026-10-16 survey); they entered retrieval only as payload text.

**Retrieval.** Scores the Objective as item `PR-NNN` and each element as item `PR-NNN.NN`, both inheriting the block's axes. Element payload = project name + element text + Outcome. Retrieval has no top-N cut (every scored item enters the manifest), so more items lengthen the manifest without displacing EX entries.

**CV.** A project appears as its objective, framed for the role, with relevant elements folded in; never one bullet per element. A line citing an element must also cite its objective (`PR-015, PR-015.03`); `cv_qc.py` enforces this.

**Checks.** Every ID pattern accepts an optional `.NN`, and every valid-ID set includes element IDs, so a fabricated element fails like a fabricated entry (today `\b...-\d+\b` reads `PR-015.03` as `PR-015`).

**Architecture.** Entry parsing moves to a small shared core (entry boundaries, ID format, template roster) plus one module per entry type, so a PR change cannot break EX. Built first; the PR schema is chosen on its merits, not to fit the shared parser.

**Migration.** Each project keeps its lowest existing PR ID as its block ID; the others retire to `personal/profile/inventory-ret.md` with a Notes value naming the block that absorbed them (e.g. "Merged into PR-001"); an old entry's content usually spread across several elements, so no single element is named. Narrative `Linked Inventory` refs repoint to surviving IDs. Content is rewritten one project at a time with user approval. Old application artifacts keep their old IDs.

**Project dates (user, 2026-11-13).** PR blocks gain `Start Date: YYYY-MM` and `End Date: YYYY-MM` (blank while in progress) after Role/Company: the project's own months of work, not its role's. Why: the CV shows each project's range and orders projects newest first (principle 12; the Faro edit used per-project months), and the role record gave every project the same range. Blocks sharing a project agree on both dates (P14, `pr.SHARED_FIELDS`). Backfilled for the 8 live projects from the user's dates.

**Supersedes, for PR only:** the Description/Impact/Context rules of `inventory-entry-structure-applied`, `impact-field-semantics-2026-05` and `outcome-folded-into-impact`; the "same field schema" clause of `experience-inventory-entry-types`; the PR half of the Description + Impact payload in `retrieval-architecture-2026-05`. EX is unchanged.

Refs: `pr-role-reference-2026-07` (Company fallback kept), `cv-independent-project-placement-2026-06`, `feedback_design_for_generalization`, `feedback_in_progress_projects_positive_framing`.

### Skills System

#### skill-registry-and-control-dissolved
Pattern A removes custom `skill_registry` and `control.md`. Framework discovery + slash-command picker. Per-skill metadata in SKILL.md frontmatter.

#### role-evaluation-and-cv-targeted-separate
Kept distinct. Shared inputs resolved by retrieval scripts (slice-level lookup). GapAnalysis is the handoff artifact and a stopping point. "Application" is a data-model concept (folder name), not a skill name.

#### knowledge-update-collapse
One skill with mode parameter, replacing `profile_update_adhoc` and `profile_update_inline`. Retrieval script fetches relevant slice at read time.

#### builders-axis-parity
One builder per axis. Each wired to its corresponding research sub-agent.

#### builder-mode-parameter
- `create`: drafts new rule file from research output. Greenfield.
- `refresh`: targets existing rule file, re-runs research, redrafts it, and ships through QC with auto-fix (`builder-refresh-qc-with-auto-fix-2026-05`). Both invoke research sub-agent.
Refs: `builder-refresh-mechanics` (deferral).

#### research-sub-agents-roster
Seven sub-agents in `.claude/agents/`:
- `role-research` (used by role_evaluation)
- `organization_research` (used by interview_prep)
- `industry-research` (used by industry_builder)
- `specialty_research` (used by specialty_builder)
- `orientation_research` (used by orientation_builder)
- `level_research` (used by level_builder)
- `work_state_research` (used by work_state_builder) All seven built (end-to-end testing requires all pieces).
Refs: `research-output-location-and-format` (deferral).

#### qc-organization
Specs in `rules/quality_control/`. Executors as sub-agents in `.claude/agents/`. Skills call QC; sub-agents execute in isolated context.
Naming: `qc-<scope>-<aspect>.md` for both specs and executors, fully kebab per `file-and-folder-naming`. Examples: `qc-cv-format`, `qc-cv-structural`, `qc-gap-analysis-completeness`. The `qc-` prefix is kept on both sides.
Amended 2026-05-14: was `qc_<scope>_<aspect>` with underscores; changed to all-kebab so QC agent and spec filenames match the general naming rule and the rest of the agent roster.

#### skill-authoring-template-library
Location: `engops/cheatsheets/skill-templates/`. First template: `human-gated-workflow.md`. Authored alongside the first skill that uses it. Conventions recorded here in the interim.

#### workflow-communication-conventions
Three communication points in skills.

**Introduction (skill start):**
- Full: multi-activity skills. Invokes `python scripts/display/introduce.py <skill_name>`. Reads from `scripts/display/introductions.yaml`. Ends with "Ready?" consent gate.
- Brief inline: single-activity skills. One-sentence declaration in SKILL.md.
Heuristic: name conveys arc → brief; otherwise → full.
Roster: `scripts/display/introductions.yaml` lists the full-introduction skills; every other skill is brief. Unbuilt skills are classified by the heuristic at build.

**Mid-flight narration:** before tool calls > a few seconds, narrate What/Why (one clause)/Duration (optional). Skip for fast operations. On return, brief acknowledgment.

**Phase lead lines:** each phase opens with a one-line present-tense active-voice announce, specified verbatim in the skill's SKILL.md. Renders identically on new runs and resumes. Guide, not requirement — skills may diverge where different UX needs apply. First applied 2026-05 in role-intake. Replaced in role-intake and role-research 2026-11-16: with one activity per phase the lead line only restated the heading, so the phase title is a verb and object and the announce is "The next step is to" plus the title after the dash. Other skills keep lead lines until each is reviewed.

Folder: `scripts/display/`.
Refs: `introduce-py-implementation`, `introduction-roster-ambiguous-skills` (deferrals).

#### builder-research-agent-naming
The five builder research agents are named `<axis>-builder-research`: `industry-builder-research`, `specialty-builder-research`, `orientation-builder-research`, `level-builder-research`, `work-state-builder-research`. Separate from role-intake's research agents (`industry-research`, `company-research`, `role-research`), which serve role-intake's lighter classification needs. Selected over `<axis>-axis-research` and `<axis>-rule-research` for naming explicitness about the caller and parallelism with the existing `<purpose>-research` convention.
Refs: `builders-axis-parity`, `research-sub-agents-roster`.

#### builder-adjacency-back-edge-handling
When a builder creates a new value file, it also drafts back-edge bullets for the new value into each sibling file's Adjacency section, using the same research; the edits pass through the Phase 5 QC loop with the value file and are written by `axis_apply.py create`. No user-approval gate (amended 2026-11-05 to match the built skills; same model as `builder-refresh-qc-with-auto-fix-2026-05`). Builder takes responsibility for back-edges; user does not hand-author them.
Refs: `builders-axis-parity`, `builder-refresh-qc-with-auto-fix-2026-05`.

#### builder-refresh-diff-presentation
**Superseded by `builder-refresh-qc-with-auto-fix-2026-05`.** The per-change interactive user-approval flow described here was replaced by the QC-with-auto-fix loop (no per-change approval; loop ships clean or provisional with unresolved findings logged). Subsequent audit (2026-05-18) further removed the change list from the apply mechanism entirely. Original body retained for history: Refresh mode presents changes one at a time in a fixed structure: change number, file, section, type (add/remove/modify), Current (exact text or `(none - new entry)`), Proposed (exact text), Reasoning (one sentence from research). User reply required: `approve`, `reject`, `modify: <edit>`, or `defer: <reason>`. No batching, no "approve all", non-answers do not advance.
Refs: `builder-mode-parameter`, `builder-refresh-mechanics` (deferral), `builder-refresh-qc-with-auto-fix-2026-05`.

#### builder-research-value-agnostic
Each builder research agent operates value-agnostically within its axis. Given `(axis, value)`, the agent produces appropriate research output without value-specific hardcoding, so registry additions (e.g., a new `senior-leadership` level value) work without agent rework.
Refs: `builder-research-agent-naming`.

#### builder-sequencing-industry-first
`industry-builder` is built end-to-end first and validated by authoring `generics.md` and `diagnostics.md` (the two `File deferred` values in `rules/industries/registry.md`). Pattern replicated to the other four builders once industry-builder's flow is proven.
Refs: `builders-axis-parity`.

#### builder-refresh-qc-with-auto-fix-2026-05
Refresh runs through QC with auto-fix: Phase 5 mechanical checks correct script-fixable issues in place on a temp drafted file; the QC subagent runs judgment checks; the skill loops up to 3 iterations; ship clean or provisional with unresolved findings logged to `design/build_issues.md`. No user-approval-per-change gate. Phase 6 `apply-refresh` overwrites the existing value file wholesale from the post-QC drafted text (`--value-file`); the reconciler's change list survives only as informational input to QC's I3 no-op-detection check, not as the apply mechanism. This ensures Phase 5 auto-fixes always reach disk. Supersedes `builder-refresh-diff-presentation`.
Refs: `builder-mode-parameter`, `builders-axis-parity`.

#### builder-em-dash-judgment-not-regex-2026-05
Em-dash removal in axis value files is owned by the qc-industry-builder subagent (judgment), not `scripts/axis_builder.py` (regex substitution). Removing an em dash usually requires rewriting the surrounding sentence; mechanical replacement leaves the sentence broken, and a naive `--` regex would also corrupt `---` frontmatter fences and horizontal rules. General rule for the builder family: judgment-grade text edits belong in the QC subagent, not the script.
Refs: `builders-axis-parity`.

#### builder-case-sensitivity-scope-2026-05
`scripts/axis_builder.py` does not enforce display capitalization for axis values. A4 (title check) verifies only the structural suffix `- CV Framing Rules` (case-insensitive on the suffix); the display form (e.g. `CRO` vs `Cro`, `IVD` vs `Ivd`) is the drafter's responsibility. General rule: case-sensitive structural checks should only fire when case itself carries meaning. Initialisms, acronyms, and brand forms cannot be derived deterministically from kebab-case registry keys.
Refs: `builders-axis-parity`.

#### builder-e1-all-non-self-2026-05
E1 (script) requires the new value file's `## Adjacency` section to contain one bullet per non-self entry in the axis registry: file-backed, file-deferred, AND registry-only. The reconciler still drafts back-edges only into file-backed siblings (the other states have no file to edit); E1 enforces the new file's own Adjacency completeness, not the back-edge fan-out. SKILL Phase 1 carries the siblings list as `{value, state, path}` for every non-self entry so Phase 2 research can cover adjacency reasoning for all states (drafter needs source material for the bullets E1 requires).
Refs: `builders-axis-parity`, `builder-adjacency-back-edge-handling`.

#### builder-phase-3-registry-entry-output-2026-05
SKILL Phase 3 (drafter) produces two artifacts in create mode: the value file content AND the one-line registry-entry text (`- **<value>** - <scope description>. File: <value>.md.`). Phase 5 fix routing for E1, G1, G2 returns to Phase 3 for redraft (the reconciler does not produce these artifacts and routing them there wastes loop iterations). For a value currently `File deferred`, the existing registry description may be reused if it still fits the drafted scope; otherwise the drafter rewrites from the value file's content.
Refs: `builders-axis-parity`, `builder-refresh-qc-with-auto-fix-2026-05`.

#### builder-required-inputs-fail-loud-2026-05
`scripts/axis_builder.py qc` raises an invocation error when a mode-required input is missing, rather than silently skipping the corresponding check. Refresh mode requires `--changes`; create mode requires `--sibling-edits` and `--registry-entry`. The script previously skipped the relevant check (I3, E4, G1) when its input flag was absent and reported the run as clean, indistinguishable from genuinely passing. General rule for the builder family: mode-required inputs are part of the invocation contract; an absent input is itself the bug, not a license to skip the check.
Refs: `builders-axis-parity`, `builder-refresh-qc-with-auto-fix-2026-05`.

#### builder-apply-step-structural-invariants-2026-05
`scripts/axis_builder.py apply-create` re-runs structural-coherence checks at the apply step, after the QC loop, even when the loop has hit its 3-iteration cap and shipped a provisional draft. Today this enforces G1 (the registry-entry's `File:` pointer must name the value file the script will write); a mismatch refuses the apply rather than commit corruption. Rationale: the provisional path is for content-imperfect drafts (a weak source, an unresolved citation) that a human can triage from `design/build_issues.md`. A wrong `File:` pointer is structural corruption, not a triage candidate: every downstream consumer that resolves the registry entry would follow the pointer to a missing file. General rule for the builder family: structural-coherence invariants run at the apply step too, not only inside the QC loop that can give up.
Refs: `builders-axis-parity`, `builder-refresh-qc-with-auto-fix-2026-05`, `builder-phase-3-registry-entry-output-2026-05`.

#### builder-script-owns-registry-parsing-2026-05
`scripts/axis_builder.py` exposes a `list <axis>` subcommand that emits every registry entry as `{value, state, value_file_path}` JSON. SKILL Phase 1 consumes that output rather than parsing `rules/<axis>/registry.md` itself. The script already owns the registry-format parser (`_BULLET_RE`, `_classify_bullet`); two parsers for the same format means two places that drift if the registry format ever changes, and the skill's natural-language parsing has already produced a documentation mismatch once. General rule for the builder family: where the script owns a format, the calling skill consumes parsed output via subcommand, never by re-parsing the file. Carries to specialty-builder, orientation-builder, level-builder, work-state-builder as the pattern is replicated.
Refs: `builders-axis-parity`.

#### builder-plain-english-narration-2026-05
SKILL.md for every builder includes an Operating Rule requiring plain-English user-facing status updates. No internal check IDs (A1, B2, E4, G1, H2, etc.), no implementation jargon (subagent, iteration, script half, judgment half, JSON, regex). Every phase summary, loop status note, and error message must translate to what the user needs to wait, decide, or act on. Technical detail is reserved for explicit dev-triage destinations: the `design/build_issues.md` log, deferral entries, the SKILL files themselves. Surfaced 2026-05-18 during /industry-builder generics end-to-end test when the operator narrated Phase 5 as "Script half: 13/13 pass across all 3 iterations; Subagent half: 3 iterations needed; H2 was the only failing check" — incomprehensible to a non-developer user. Cross-cutting memory `plain-english-phase-narration` captures the same principle for any skill the operator runs.
Refs: `builders-axis-parity`, `artifact-skill-qc-internal`.

#### builder-state-derives-mode-2026-05
Builder skills do not ask the user to pick a mode. Phase 1 looks up the registry state via the script's `list` subcommand and derives the only valid mode from the state: `not-in-registry` or `file-deferred` → create; `file-backed` → refresh; `registry-only` → refuse. The user gets a plain-English yes/no continuation prompt ("No file exists yet for `<value>`. Want me to create one now?"), not a multiple-choice mode picker. Mode is no longer a user-supplied invocation argument; any `create`/`refresh` token passed in invocation is ignored. Surfaced 2026-05-18 during the generics test when the operator asked the user "create or refresh?" after the state had already determined that only create was valid. General rule for the builder family: when state determines the only valid mode, do not present mode as a choice. Carries to the four remaining axis builders.
Refs: `builders-axis-parity`, `builder-mode-parameter` (superseded for user-facing prompt; mode arg removed from invocation contract), `builder-script-owns-registry-parsing-2026-05`.

#### builder-reconciler-adjacency-slice-2026-05
The Phase 4 reconciler subagent receives each file-backed sibling's `## Adjacency` section body as text, NOT the file path. The dispatching skill extracts the slice via the `scripts/axis_registry.py slice <axis> <value> --section Adjacency` subcommand before dispatching the reconciler. Rationale: the reconciler's job in create mode is to draft a back-edge bullet in each sibling's voice; the existing translation bullets in the sibling's Adjacency section are the correct voice reference for drafting a new translation bullet (more relevant than Vocabulary, Dialect, or Emphasis). Passing only the slice bounds the reconciler's context cost regardless of how many siblings the axis registry holds, which becomes load-bearing as the four remaining axis builders are built against axes with potentially more values. The QC subagent's D1 check (cross-sibling-content redundancy) still receives full sibling file paths and reads whole sibling files. This is a deliberate choice at current axis sizes (no axis exceeds ~7 file-backed values), where the cost is trivial; it is NOT because D1 needs whole files (D1 compares only the Vocabulary and Dialect sections). Slicing D1's input would be a constant-factor saving and would not change its O(N-siblings) scaling; the proper fix if an axis ever approaches context pressure is to mechanize D1's verbatim-overlap detection against an inverted term index, per the GitHub #43, not to slice. The slice optimization applies only to the reconciler. Surfaced 2026-05-18 during generics test when discussing scale concerns. General rule for the builder family: when a subagent's task is narrowly scoped to one section of each sibling, pass the slice via the script's `slice` subcommand, not the file path.
Refs: `builders-axis-parity`, `axes-file-schema`, `adjacency-graph-fully-connected-rule-revisit` (deferral; the slice optimization is independent of whether the graph stays fully connected).

#### builder-script-accepts-wrapped-or-bare-2026-05
`scripts/axis_builder.py` accepts both the reconciler subagent's self-describing wrapper objects (`{"mode": "create", "sibling_edits": [...]}` or `{"mode": "refresh", "changes": [...]}`) AND the bare list shape its own docstring originally specified. Implementation: `_unwrap_list(parsed, key)` helper at each subagent-fed `_load_json` site (three sites: qc's `--sibling-edits` and `--changes`, apply-create's `--sibling-edits`). Surfaced 2026-05-18 during generics test when the dispatching skill wrote the reconciler's wrapped output to the temp file and the script crashed with "'str' object has no attribute 'get'" because it iterated dict keys instead of array elements. Rationale: a contract mismatch between a subagent's output and a script's input should never reach the user as a Python traceback; the script tolerating both shapes makes the contract resilient to drift in either direction. Issues files (constructed by the skill from aggregated QC findings, not by a subagent) remain bare-list-only and are not at risk. General rule for the builder family: script inputs that come from a subagent must tolerate both wrapped and bare JSON shapes. The deeper systemic concern (any contract drift should fail inside the build loop with a triage log, not as a user-facing traceback) is tracked separately as `builder-contract-drift-guardrails` deferral.
Refs: `builders-axis-parity`, `builder-contract-drift-guardrails` (deferral; this decision patches the immediate symptom; the systemic guardrail is the deferred work).

#### qc-h2-mechanical-script-check-2026-05
H2 (Dialect acronym list reconciles with body usage) moves from the `qc-industry-builder` subagent to `scripts/axis_builder.py qc`. The check is deterministic regex extraction in both directions: acronyms used in body sections (Vocabulary, Emphasis, Adjacency) that are missing from the Dialect catalog, and acronyms in the catalog that are unused in body. Surfaced 2026-05-18 during the generics end-to-end test where the subagent oscillated across iterations catching different subsets of the same all-caps tokens each pass (iter 1 missed 9; iter 2 caught 7 of those but still missed 2; only converged on iter 3 with user manually catching gaps). Subagents are inconsistent at exhaustive token enumeration; the check definition is deterministic and belongs in the script. Implementation: regex `\b[A-Za-z]{2,6}\b` with filter "at least 2 uppercase letters" (captures pure all-caps and CamelCase initialisms like eCTD, QbD, SaMD; skips single-uppercase like Cmax/Tmax which the spec does not target); plural normalization so `ANDAs`/`ANDA` and `CRFs`/`CRF` match (lowercase 's' suffix where pre-'s' is uppercase); hardcoded exclusion set for Roman numerals (II..XII), the `CV` artifact from the canonical title suffix, and cross-domain world acronyms (DNA, RNA, UN, EU, UK, USA, XML) that no industry file would reasonably catalog as industry-specific. Report-only in both directions; the drafter handles in Phase 3 (add to list, rewrite to drop, or prune unused). Auto-fix on the "listed-but-unused" direction (splicing tokens out of the comma-separated catalog safely) is deferred to a v2 if it earns the complexity. Smoke test on the shipped generics.md drops from 21 raw findings (with 12 plural false positives + 3 cross-domain noise) to 6 actionable items (TE codes AA/AB/BX, brand-reference GSK, genuine misses KOL and PMA). Resolves deferral `qc-h2-acronym-reconciliation-should-be-mechanical`. General rule for the builder family: checks whose definition is deterministic regex extraction belong in the script, not a subagent.

**Amended 2026-11-05 (GitHub #10).** The two-way comparison measured the wrong thing: the catalog names acronyms the hiring panel reads without expansion (`axes-file-schema`), not the acronyms the file's own prose happens to use. Across the industry files it raised 122 findings, and its "listed but unused" direction asked for valid entries (SDTM, eTMF in biotech) to be removed. Now H2 drops that direction, never fails, and returns the body acronyms missing from the catalog as `suggestions`; a new subagent check H3 judges which of those the panel reads unexpanded and only those become findings. Extraction stays in the script, judgment moves to the subagent, per the rule above. Test: `test_acronym_list_is_not_an_index_of_the_text`.
Refs: `builders-axis-parity`, `builder-plain-english-narration-2026-05`, `builder-em-dash-judgment-not-regex-2026-05` (the inverse case: H1 stays subagent because em-dash removal requires sentence rewriting, not pattern matching).

#### axis-builder-script-split-applied-2026-05
`scripts/axis_builder.py` (1315 lines, 6 subcommands) is split into four concern-scoped scripts plus two shared helper modules. Concern split: `scripts/axis_registry.py` owns `lookup` / `list` / `slice` (read-only registry parsing + section extraction); `scripts/axis_qc.py` owns mechanical QC with auto-fix (single command, no subcommand); `scripts/axis_apply.py` owns `create` / `refresh` (file writes with transactional rollback). Helper modules: `scripts/_util.py` holds general I/O and date helpers (`read`, `write`, `load_json`, `today_ym`, `today_iso`) usable by any script and adopted in this change by `scripts/assemble.py`; `scripts/axis_utils.py` holds axis-builder-internal helpers (path resolution, markdown section bounds, frontmatter split, subagent-JSON-shape unwrap). CLI substitutions across all spec files: `axis_builder.py list` → `axis_registry.py list`; `axis_builder.py slice` → `axis_registry.py slice`; `axis_builder.py qc` → `axis_qc.py` (no subcommand); `axis_builder.py apply-create` → `axis_apply.py create`; `axis_builder.py apply-refresh` → `axis_apply.py refresh`. No back-compat shim; the old script is deleted. Naming caveat: `_io.py` was the original helper-module name following the `_config.py` convention, but it shadowed CPython's stdlib private `_io` module and broke import resolution at runtime; renamed to `_util.py`. Rule for the rest of the axis-builder family: replicating the pattern to specialty / orientation / level / work-state builders uses the same four-script + two-helper structure, not a single bundled CLI. Resolves deferral `axis-builder-script-split`.
Refs: `builders-axis-parity`, `scripts-separate-by-concern` (memory), `builder-contract-drift-guardrails` (parallel deferral on systemic resilience, still open).

#### builder-contract-drift-guardrails-applied-2026-05
Contract drift between subagent JSON outputs and the consuming scripts (`axis_qc.py`, `axis_apply.py`) now fails with a categorized error rather than a Python traceback. Implementation: a `ContractError` exception class and a centralized `validate_list_of_dicts` function in `scripts/axis_utils.py`, plus three shape constants (`SIBLING_EDIT_SHAPE`, `CHANGE_SHAPE`, `ISSUE_SHAPE`) that every JSON input is validated against at the script boundary. Validation enforces top-level shape (list), required keys per element, unexpected-key rejection, string-type per field, and enum values for `type` in the change shape. CLI entry points catch `ContractError` and exit with code 2 plus a `ContractError:` stderr prefix, distinct from the generic `Error:` / exit 1 path. The dispatching SKILL recognizes the prefix and translates to a user-facing message ("the build couldn't continue because one of the helper outputs didn't match the expected shape; details logged for dev triage"), appending the full stderr text to `design/build_issues.md` under a `(contract failure)` section header. Why option (b) of the three deferral options: (a) documentation-only would rely on every future builder author following the SKILL template, drift recurs the moment discipline lapses; (c) try/recover wrapper hides the error from the user but does not prevent it, dev still pays the cost. Only (b) eliminates the class — the validator lives in the shared script tree so future axis builders (specialty, orientation, level, work-state) inherit the protection without per-axis discipline. `unwrap_list` retained for the dual-shape tolerance (bare list vs. `{"<key>": [...]}` wrapper) but now raises `ContractError` instead of `ValueError` so its failures route through the same categorized path. Resolves deferral `builder-contract-drift-guardrails`. General rule for the builder family: every subagent/script JSON boundary is validated against a declared shape; raw input shape failures are categorized errors, not script crashes.
Refs: `axis-builder-script-split-applied-2026-05`, `builders-axis-parity`, `feedback_artifact_qc_internal.md` (memory: dev-triage log discipline for end-user-facing skills).

#### f1-source-authority-tiering-2026-05
F1 (source authority) tiers acceptable source classes by claim type rather than applying one strict standard. Regulatory / standards-body / quantitative / temporal claims continue to require authoritative sources (issuing body, peer-reviewed literature, government statistics, recognized standards body). Hiring-pattern and qualitative-industry-sentiment claims accept "verified industry intelligence" (recognized recruiter firms, established trade publications, sector-specific newsletters with editorial accountability) when authoritative survey data is structurally unavailable at the claim's granularity. In any tier, marketing pages, unsourced blogs, sponsored content, and AI-generated summaries without attribution still fail. Surfaced 2026-05-18 during the diagnostics test: F1 fired on the Emphasis section's hiring-pattern claims sourced from Cerca Talent (an IVD-specialist recruiter); scoped Phase 2 re-research confirmed AAMI / AdvaMed / ACLA / CAP / AMP / CLSI / BLS publish no IVD-manufacturer hiring-panel survey data at the relevant granularity (gap is structural, not addressable by more iteration). Treating all non-authoritative sources identically was forcing every industry create / refresh to ship provisional whenever the Emphasis section had hiring-pattern content. The fix tiers F1 so the subagent classifies each claim and matches against the acceptable source class for that claim's tier. Knock-on: under the new rule, the diagnostics F1 finding clears (Cerca Talent qualifies as verified industry intelligence per user framing "a verified recruiter's blog is on the cusp but I wouldn't totally ignore it"); `rules/industries/diagnostics.md` provisional flag removed; `design/build_issues.md` 2026-05-18 entry removed. Resolves deferral `f1-source-authority-tiering-revisit`. General rule for the builder family: checks against source authority tier by claim type, not a single across-the-board standard, when authoritative coverage is uneven across claim types.
Refs: `builders-axis-parity`, `qc-h2-mechanical-script-check-2026-05` (parallel pattern: an over-strict subagent check was relaxed once the claim definition was sharpened).

#### builder-qc-file-single-routing-source-2026-05
Builder Phase 5 no longer carries a QC-failure routing table. Each builder's `rules/quality_control/qc-<axis>-builder.md` is the single routing source: every check's `Fix on fail` entry names the phase to re-enter (or directs a halt for invocation errors), and the skill's Phase 5 instruction is simply to follow that entry. This removes a ~26-line routing table that was duplicated in the industry-builder and specialty-builder SKILL files and had already drifted from the QC files (the A5 entry described the auto-insert rather than the routed buried-header failure). Surfaced during the 2026-05-20 six-skill audit, which also found orientation-builder cross-referencing "the table used by the other axis builders" (not self-contained) and work-state-builder and level-builder missing the routing step entirely (judgment-check failures could not be fixed); all three corrected by this decision. The QC files' `Fix on fail` entries were swept so each names its phase, auto-fix, or halt disposition. General rule for the builder family: QC-failure routing lives in the per-axis QC rule file, not in the skill.
Refs: `builders-axis-parity`, `builder-refresh-qc-with-auto-fix-2026-05`, `axis-builder-script-split-applied-2026-05`.

### Lineage & Traceability

Application lineage only. Knowledge-doc version history handled by git.

#### application-id-format
`<company-slug>-NNN`. Lowercase. Per-company counter. Examples: `pfizer-001`, `jnj-003`.

#### company-slug-registry
User enters slug at first encounter. Stored in `rules/organizations/company-slugs.yaml` with full company name. Counter increments on each ID issue.
Schema: YAML keyed by slug. Three fields: slug (key), `name`, `counter`.
```yaml
pfizer:
  name: Pfizer Inc.
  counter: 3
```
Cut fields: aliases, former_names, first_seen, applications list, access stamp.
Refs: `application-id-script-implementation` (deferral).

**Built, decoupled from the dead counter (2026-06-23).** This registry was specced but never built: it was tethered to `application-id-format` (the `<company-slug>-NNN` per-company counter), which was superseded by a single global `APP-NNN` counter (`app_id.py`). With the per-company counter gone, the `counter` field has no purpose and is dropped; the schema is now just `slug: {name: <full company name>}`. The registry's surviving job is slug *consistency* across applications for the same company. Implemented as `scripts/company_slug.py` with three subcommands: `lookup --company` (prints the mapped slug, or nothing on a miss - a miss is not an error, it means "ask the user"), `record --company --slug` (adds/updates a mapping; warns non-fatally on a slug/company collision), and `backfill` (seeds the registry from existing application folders - slug from the folder name, company from the session log's `- Company:` line; idempotent, first folder per slug wins). role-intake Phase 3 now calls `lookup` before prompting and `record` after a new slug is chosen. Path/filename come from config.yaml (`paths.organizations`, `filenames.company_slugs_file`). Limitation accepted per the original cut of `aliases`: lookup is exact-match on the company name (case-insensitive, trimmed), so company-name drift (e.g., "BeOne" vs "BeOne Medicines", observed during backfill) can cause a re-ask rather than a reuse; acceptable for a non-critical convenience.

**Location: `personal/` root (2026-06-23).** The original spec put the registry under `rules/organizations/`, but `rules/` is tracked by the (shareable) career repo while application history is deliberately isolated in the gitignored nested `personal/` repo. A committed company list would leak which companies the user applied to, so the registry is application data and lives in `personal/`. It sits directly at the `personal/` root as `personal/company-slugs.yaml` (config `paths.personal` + `filenames.company_slugs_file`) - no `organizations/` subfolder; that folder was considered and dropped (see `organizations-folder`). The career repo ignores it (it commits only to the private nested `personal/` repo).

#### session-log-location-and-creation
Created at start of role_evaluation regardless of apply decision. `personal/sessions/<slug>-NNN_session-log.md`. (Location superseded by `session-log-in-application-folder-2026-06-08`: the log now lives in the application folder.)

#### session-log-frontmatter-schema
YAML frontmatter, five fields:
```yaml
---
application_id: pfizer-001
company: Pfizer Inc.
role: Director, Clinical Data Operations
created: 2026-04-24
state: evaluating
---
```
- `application_id`: required. Mirrors filename prefix.
- `company`: snapshot at creation. Denormalized for self-containment and historical accuracy under rebrand.
- `role`: free-text.
- `created`: YYYY-MM-DD.
- `state`: enum `evaluating | applied | interviewing | do-not-pursue`. (Location clause superseded by `session-log-in-application-folder-2026-06-08`: the log now lives in the application folder, not `personal/sessions/`.)
Cut fields: role_slug, last_updated, outcome/fit_verdict, access stamps.
Refs: `session-log-body-schema`, `session-log-parser-tests` (deferrals).

#### per-application-folder
`personal/applications/<slug>-NNN-<role-slug>-<yyyy-mm>/`. Created on apply decision. User enters role slug at application start. Files inside use `<slug>-NNN` alone.

#### do-not-pursue-folder
`personal/do-not-pursue/` for role_evaluations not advancing.

**Superseded 2026-06-09.** The folder was never built and was referenced only by gap-analysis's Phase 8 "no" path. A declined application now records its decision on the session log via the `## Closed` section (`Outcome: not-pursued`), the same mechanism `close-application` uses; the application folder is the durable record, so a separate index folder is redundant. gap-analysis's "no" path and `close-application` both write that `## Closed` outcome and wipe scratch (the two documented scratch-cleanup triggers).

#### lineage-file-naming-convention
Per file-and-folder-naming. Compound application ID embedded. Examples: `gap-analysis_pfizer-001.md`, `cv_pfizer-001.docx`.

#### last-used-stamping
Skills stamping accepted outputs add `Last Used: YYYY-MM` to cited entries in `inventory` and `narratives`.

**Superseded by `provenance-stamps-dropped-2026-07`.** The stamping was never wired into any skill, so the field sat blank or stale for the life of the repo.

#### provenance-stamps-dropped-2026-07
The `Added:` and `Last Used:` fields are dropped from every inventory and narrative entry (450 lines removed from inventory.md, 34 from narratives.md), along with the narratives header's `**Stamps:**` line. Neither field had a consumer: the 2026-07-16 field-consumption audit found no script, skill, agent, or rule reading either one, and `last-used-stamping` (the decision that created the write path) was never implemented.

**Both are derivable from artifacts, at higher fidelity than the fields carried.**
- *Last Used*: every application folder permanently records which entries were used — the retrieval manifest lists what surfaced, `cv_content.md` carries a `<!-- src: EX-NNN -->` citation per claim, and gap analysis and prep artifacts cite evidence IDs. Usage is reconstructable for every application ever run, including the ones the stamping would have missed.
- *Added*: the personal repo's git history dates every entry's first appearance to the day (`git log -S "ID: EX-214"`), where the field held month granularity at best (most entries read `pre-2026-04`).

**Why derive rather than stamp.** Stamping is a discipline that must fire on every run; the repo's own history shows it silently rots when it does not. A derived report cannot drift from reality, needs no write-back, and answers questions the fields could not (usage strength — merely surfaced by retrieval versus actually cited in a CV — and full change context). Raw event logs (application artifacts, git) are preserved; the dropped fields were lossy projections of them.

Consequence accepted: corpus-level questions ("what was added this year") now need a script rather than a column scan. Not a blocker, and deliberately untracked: the user will build the aggregation/visualization layer when he wants it (2026-07-16). The derivation sources are named above, so nothing needs re-deriving if he does.

Applied 2026-07-16: fields stripped from both profile docs; `**Stamps:**` header line removed from narratives.md; the five `rules/narratives/` framework files' metadata blocks updated; `career-narratives-schema` and `inventory-entry-structure-applied` field rosters shortened; both builder quality-check docs synced.

Refs: `last-used-stamping` (superseded), `career-narratives-schema`, `inventory-entry-structure-applied`, `inventory-pb-ps-aw-entry-schemas-2026-07` (its open cleanup question, now closed), `document-metadata-header-discipline`.

#### state-detection
Ordered checks combine file existence and session log entries.
Refs: `state-detection-logic-and-location` (deferral).

#### tracker-integration-out-of-scope
External Google Drive tracker not in current scope.
Refs: GitHub #46.

### Documentation Discipline

#### dispatch-prompts-are-script-printed-2026-11
Subagent prompts that carry source documents are printed by a script and sent exactly as printed (`dispatch_prompt.py`; `retrieval_payload.py`, `gap_context.py`, `profile_update_qc.py` for their steps), because hand-composed prompts drifted silently (GitHub #71). Sources go by file path, so the three role-intake research agents gained `Read`: a JD inside a prompt is still retyped when sent. The five axis builders share `axis_dispatch.py`, which also replaced the input lists repeated in each builder skill. Not converted: `prep-research`, which passes per-run values such as a target name or interviewer.

#### backlog-tracking-2026-07
GitHub issues hold bugs and decided-but-unbuilt work. This file holds closed decisions. `deferrals.md` holds only items whose need is undecided (its header has the entry tests). `open_questions.md` holds questions blocking work now.

#### component-documentation-discipline
Every skill, sub-agent, standalone script has a `COMPONENTS.md` entry: inputs, outputs, triggers, update triggers. Authored alongside the component. Component evolution requires entry update in same change. Repo `CLAUDE.md` references `COMPONENTS.md`.

Roster conventions (added 2026-05-23):
- **Drafted** tier sits between Built and Planned. Use when a skeleton SKILL.md exists (frontmatter + a `Status: Draft` note + reserved content) but orchestration is not yet designed. No detailed entry until the design lands.
- **Family entries** under Detailed Entries collapse parametric component families (N variants differing only by one parameter) into a single entry naming all variants in the heading and using a placeholder in the body. Used for the axis-builder ecosystem (5 builder skills + 15 supporting agents).

#### document-metadata-header-discipline
Every doc programmatically consumed by skills/sub-agents/scripts carries a metadata header below the title.
Scope in: profile documents, rule files, templates.
Scope out: skills/sub-agents (have YAML frontmatter and COMPONENTS.md entries), meta docs, outputs, scripts.
Format: plain markdown lines, `**Field:** value`, multi-value comma-separated. Selected over YAML frontmatter (renders invisibly in VS Code preview). Fields v1, applied minimally:
1. **Used by**: required when consumed.
2. **Stamps**: optional, only where stamping happens.
3. **Generated by**: optional, only for script-generated docs. Inline prose references to component names discouraged; named refs belong in metadata header.
Refs: GitHub #39, `maintained-by-metadata-field` (deferrals).

#### data-only-discipline
Knowledge documents and rule files hold data and metadata only. No procedural instructions. Procedural logic lives in skills, format specs, scripts.
What belongs: data, metadata header, brief one-line purpose at top.
What does not: Usage Notes sections, field-level conditional logic, layout/composition rules, self-referential meta-instructions.

#### working-files-deleted-after-apply
Working files in `temp/` (proposals, drafts, intermediate artifacts, apply scripts) are deleted after the operation they describe is applied. The closed decision in `design/design_decisions.md` is the durable record of what was done, the rule that governed the operation, and the verification result. The inventory and other affected files reflect the applied state. Apply scripts may be retained locally at user discretion if there is a concrete future need to re-run them, but they are not committed evidence trail and the closed decision must be self-sufficient as the historical record.

Rationale: retaining proposals or apply scripts alongside the closed decision creates overlapping records of the same operation. Proposals can drift from the applied state during a session (a mid-session refinement reverses a removal, but the proposal file is not re-written). Apply scripts can become orphaned when the data shape they operate on is later changed by subsequent decisions (e.g., the Competency apply script targeting a field that was later removed). Either creates conflicting statements across documents. The closed decision text is the only artifact that stays correct as the design evolves; the rule treats it as such and forces it to be complete.

Applied 2026-05-06. Files deleted under this rule include: proposal/extraction `.md` files (`specialty_retag_proposal_2026-05.md`, `competency_extraction.md`, `competency_clustering_proposal.md`, `competency_retagging_proposal.md`, `inventory_tagging_proposals.md`, `_inventory_backup_pre_tagging.md`) and the corresponding apply scripts (`_apply_specialty_retag_2026-05.py`, `apply_competency_retagging.py`, `_strip_competency_field.py`, `_apply_role_rl_reference.py`, `_apply_tagging.py`, `migrate_inventory.py`, `build_cv_*.py`). All affected closed decisions updated to remove "retained as evidence trail" language and reference this rule instead.

Subsumes the prior "apply script retained as evidence trail" pattern that ran across multiple closed decisions before this rule existed.

Refs: `data-only-discipline`, `component-documentation-discipline`, `document-metadata-header-discipline`, `competency-field-and-registry-removed-2026-05` (decision whose orphaned scripts proved that retained scripts go stale).

#### memory-vs-project-files-discipline
Operating rule for where information lives:

- **Memory (`~/.claude/.../memory/feedback_*.md`):** cross-cutting behavioral feedback to Claude that applies across projects and sessions (pacing, asking-too-much, audit-before-applying, communication style). Project-agnostic.
- **`design/design_decisions.md`:** all project-specific closed decisions, including design principles applied within this project (schema rules, parser conventions, file organization, retrieval architecture).
- **Topical files in `design/` (e.g., `inventory_builder_quality_checks.md`):** used only when a decision area outgrows an inline block in `design_decisions.md` and needs a dedicated file referenced from there.

Established 2026-05-06 after audit found 5 project-specific feedback memories misplaced in memory (cv_role_completeness, atomic_inventory, impact rules, context_trim_narrative). Content was either already in `inventory_builder_quality_checks.md` or folded in during the audit; memory entries deleted.

When in doubt: if the rule applies only when working in the career repo, it goes to `design/`. If the rule applies whenever Claude is working with the user regardless of project, it goes to memory.

#### skills-resolve-paths-via-script-2026-11
Skill, agent, template and rule files (everything the model reads while running a skill) name no `personal/` path; `design/` and the root docs describe locations for the reader and are out of scope. An application folder is found with `python scripts/paths.py app <APP-NNN>` and the profile folder with `paths.py profile`, both resolved from `config.yaml`; descriptive mentions say "the application folder" or "the profile folder". Chosen over writing config-lookup instructions into each skill (GitHub #22, the user's 2026-08-24 comment): moving the lookup into a script shortens the skills instead of lengthening them, and makes the by-hand folder search deterministic. Applied to 31 mentions across 19 files; `test_skills_look_up_paths_instead_of_spelling_them` fails on any new one. Cost is neutral, not a saving: the application-folder search becomes one script call, and a profile read may add one short call where an inline path needed none; the gain is one source of truth.

#### markdown-no-hard-wrap-2026-11
Markdown prose is never hard-wrapped: one paragraph or bullet per line. Chosen over 80-column wrapping (GitHub #5, 2026-11-05) because a wrap forces a reflow on every edit, spreads a one-word change across several diff lines, makes multi-line text matches fragile, and split code spans across lines. Mixed conventions also meant every tool touching the files had to handle both.
- Machine-read layers are exempt and untouched: fenced blocks (template skeletons and schemas), frontmatter, HTML comments, headings, tables. Field lines (`- Label:`, `Route-back:`, `**Label:**`) stay one per line.
- `scripts/md_unwrap.py check` / `apply` enforce it over the globs in `config.yaml` `markdown_no_wrap`; `tests/run_tests.py` `test_markdown_has_no_hard_wraps` fails on any new wrap. The fixture corpus is test data and out of scope.
- Applied 2026-11-05 across templates, skills, agents, rules, design and root docs (71 files). Verified per cluster: template parser output and `rules_slice.py` sectioning identical before and after, and every file's word sequence unchanged.

### Rule Refresh & Staleness

#### rule-refresh-user-triggered
Axis rule files refresh via builder in `refresh` mode. User-triggered. No automation.

#### rule-staleness-metadata
`last_researched: YYYY-MM` in YAML frontmatter. Builders stamp on every successful run.

#### rule-staleness-detection-at-use
Consuming skills read the stamp on load. If older than threshold, present binary choice:
> "Rule X was last researched N months ago. Proceed with existing information, or perform a research refresh first?"
On refresh: skill invokes builder in `refresh` mode, reloads, continues.

Wired 2026-11-05 (GitHub #47): consuming skills call `scripts/staleness.py --file ...` on the rule files they load. First consumer is cv-targeted Phase 1 (both CV rule files plus the role's resolved axis files); `cv-best-practices.md`, which has no builder, carries its own manual refresh procedure. `staleness.py --all` lists every stale stamped file under `rules/` on demand.

#### rule-staleness-grouped-prompt
Multiple stale rules at skill start: one grouped prompt, not a series.

#### rule-staleness-threshold
9 months as repo-wide constant. Machine-readable since 2026-11-05 as `config.yaml` `staleness_months`, read by `scripts/staleness.py`; the ~12-month figure that had drifted into cv-targeted and `cv-best-practices.md` is gone, and a test pins the value.
Refs: `staleness-threshold-revisit`, `staleness-per-axis-overrides` (deferrals).

#### organizations-folder
**Abandoned as a folder (2026-06-23).** Originally `rules/organizations/` was to hold two org-level reference files. Neither now lives there, and no `organizations/` folder exists in the repo:
- `company-slugs.yaml` (slug registry) was built and placed at the `personal/` root instead, because it holds the user's actual company list and must stay private (see `company-slug-registry`).
- `org_industry.md` (renamed from `registry_company_type`) is **planned but unbuilt**, and whether it should be built at all is undecided (see clarification below).
- `org_maturity.md` was dropped earlier; the Work-state axis supersedes an org-level maturity modifier.

Since the two intended occupants have different privacy classes and split across the `personal/` and (eventual) `rules/` trees, a shared `organizations/` folder buys nothing; the concept is retired. If `org_industry.md` is later built, it lives wherever fits its data class (generic taxonomy → committed `rules/`), not in a dedicated org folder.

**What `org_industry.md` is for (clarification, 2026-06-23).** It is a *research-scoping* reference for the interview-prep skill, not stored research: a map from company type / industry to the org-specific things prep research should target, so the per-application research goes after the right things for that kind of organization. The distinction it captures: an asset-holding org (e.g., a biotech or pharma) should be researched for its major therapeutic areas, pipeline assets, and clinical-stage candidates; a services org with no drug/biologic assets of its own (e.g., a CRO) has nothing of that kind, so research instead targets its service model, client industries / therapeutic-area focus, and platform/technology investments. The draft branch list lives at `design/registry_company_type.md`. Open question: whether a static scoping checklist earns its keep, or the prep research agent can derive the right branches from company context on its own; settle when interview-prep is built.

### Templates & Format Specs

#### format-spec-cv-boundary
Format spec = rendering config (fonts, margins, spacing, bullet chars, file-naming). Deliverable-specific, axis-agnostic. `design/format_spec.md` transfers with two cleanups: (1) move embedded python-docx code (lines 95-123) to a script under `scripts/`; (2) parameterize hardcoded name in output filename (line 182), pull from `user-info.md`.

#### interview-template-artifacts
`interview_completion` and `interview_scratch` exist as blank skeletons (in `templates/`, copied per round) and as populated instances (in application folder).

#### workflow-sequence-diagram-deleted
Old registry's ASCII diagram does not carry over.

#### template-optional-heading-tag-2026-08
A template heading tagged `{optional}` is standard vocabulary that is not required in every artifact. P7 whitelists it (so a heading cannot be deleted or replaced with an invented name); P2 excludes it from the required set (so a section the run left empty is dropped rather than carried as a bare heading). The tag is template-only and never reaches the artifact. Implemented in `_prep_checks.py` (`_is_optional` / `_strip_optional`, and the P7 allowed-set strip) and consumed by both `prep_interview_qc.py` and `prep_qc.py`, which share `templates/interview_prep.md`.
Chosen over two alternatives: making the sub-headings required (forces empty sections on every application) and widening P7 by depth (loses the guarantee that heading names are controlled).

#### subheadings-and-bold-labels-are-different-tools-2026-08
A `###` sub-heading is the navigation layer, so a topic can be reached without scanning its whole section. A bold label breaks discrete content up **within** a sub-heading. Neither outranks the other, and a section needing more internal shape gets a bold label rather than a new sub-heading; the fixed set is meant to be sufficient. Replaces the prior rule ("Do not promote any other sub-topic to a heading; those are bullets"), which caused a real regression: a run flattened the user's hand-added sub-headings back into bold labels, recreating sections with no navigation. Recorded because the failure was the rule working as written.

#### new-subheading-is-a-template-change-2026-08
A genuinely new sub-heading is a template change, never artifact-local. Three tests, all required: (1) the material is decision-relevant for the round; (2) it does not fit under an existing sub-heading even as a bold label; (3) the heading name is role-agnostic, carrying no company, product, or person name. Fail (3) and it is role content, so it becomes a bold label under the closest existing heading. Pass all three and the proposal goes to the user with the material that forced it; on approval it enters the template tagged `{optional}` and only then gets used. An unapproved heading never enters an artifact.
Rationale: a local heading is invisible and free, so it proliferates. A template change is visible, approved, and permanent, so it gets weighed. Test (3) does most of the filtering.
Refs: `template-optional-heading-tag-2026-08`.

#### the-role-precedes-positioning-2026-08
`## The Role` sits before `## Positioning & Approach` in `templates/interview_prep.md`, reversing the prior order. The role read is the input to the positioning built on top of it, and `### Confirmed scope` (the first-hand, dated account of the job) is the highest-confidence content in the doc, so it belongs above the framing rather than below it.
Accepted cost: P2 judges the required headings as an ordered subsequence, so an artifact written under the prior order fails P2 on order alone. APP-006 is the only such artifact, it is closed, and it is left as is.

#### appendix-priority-list-is-asking-order-2026-08
The Appendix block's `Prioritize from Question Bank` list is written in the order the questions should be ASKED, and `interview-notes` projects it verbatim: priority items lead the round's checklist in that order, non-priority items follow below in Question Bank topical order. The Appendix block is the only place a round's asking order is recorded, so re-sorting the projection destroys it. Supersedes the projection clause of the 2026-07-07 convention hardening entry above ("the interview_notes projection preserves that order"), which held the checklist to Question Bank order for every item. Topical order still governs the Question Bank itself and the non-priority tail. Written into the three documents that execute it: `preparation-interview/SKILL.md` Phase 4 (author), `templates/interview_prep.md` Appendix block comment, `interview-notes/SKILL.md` Phase 2 (the sole writer of `interview_notes.md`). Still model-followed, not enforced; the cross-artifact check and its ownership question stay open in GitHub #67.

#### p7-checks-heading-placement-not-just-name-2026-08
P7 judges a heading as a `(depth, text)` pair under its template section, and rejects a duplicate, rather than matching the bare name against a flat set. Forced by `template-optional-heading-tag-2026-08`: the fixed vocabulary went from 14 headings to 30, and the 16 new ones are short generic labels (Scale, Traction, Financials, Posture, Stakeholders, Miscellaneous) that read as plausible under more than one section. Name-only matching accepted a sub-heading under the wrong section, at the wrong depth, or twice, so the widened vocabulary bought control over heading NAMES while silently dropping control over heading PLACEMENT. Implemented in `_prep_checks.py` (`_template_heading_map`, rewritten `check_headings`); the three dynamic families keep their positional exemption.

#### technical-briefing-section-2026-08
`templates/interview_prep.md` carries a `## Technical Briefing {optional}` main-body section between `## Company & Industry` and `## The Role`. It holds the SPEAKABLE layer of domain substance for a technical round: working vocabulary, the position the candidate can defend under questioning, and any accuracy trap or hedge that must survive into the room. `research.md` keeps the depth, the full hedges, and the sources. Forced on 2026-08-07 by the APP-020 technical panel: three research runs produced material with no home, which the fixed vocabulary would otherwise have dispersed across `Fit and Gaps`, `Anticipated Questions`, and the Question Bank, leaving the candidate to reassemble it live. Passed all three heading tests in the template's Conventions block. Internal shape is bold labels, one per topic, never new sub-headings: the topic set varies by role and a fixed sub-heading list would be wrong for the next application. Questions stay single-homed in the Question Bank; each briefing topic ends with a label pointer (`Ask Q10.`), so `interview-notes` still projects the asking order per `appendix-priority-list-is-asking-order-2026-08`. Jargon rule, from user feedback the same day: domain terms are defined INLINE in parentheses at first use, and square brackets stay reserved for coaching so the two never blur. Term lists become one term per line with a short plain gloss.

**Enforced 2026-11-05 (GitHub #67).** `notes_assemble.py add-round`, the file's sole writer, refuses a checklist whose order or (P) marks disagree with the Appendix list. Skipped, reworded, and added questions pass.

Refs: `templates/interview_prep.md`, `.claude/skills/preparation-interview/SKILL.md`, memory `feedback_jargon_pervasive_in_written_outputs`.

### Stack & Infrastructure

#### stack-orchestration
Claude Code native for most workflow. LangGraph approved for the CV generation loop only as a bounded learning experiment.
Constraints:
1. No dual state management. One state model, one integration handoff.
2. If friction beyond initial learning curve materializes, the experiment stops at the CV loop; does not extend to other skills.

#### stack-retrieval
Mixed by content shape. Structured lookup (Python script) for structured documents. RAG reserved for genuinely unstructured content (interview_scratch). Default structured.

#### stack-execution
Skills are markdown. Deterministic logic = Python scripts via Bash. LLM-judgment in skill or LLM sub-agents. Build scripts alongside the skill that uses them. Never use an LLM where a script can verify deterministically.

#### configuration-file
Two-tier:
- **Repo-structure config** at the career-repo root (`config.yaml`, version-controlled): the repo-structure constants scripts depend on - relative folder paths, filename patterns, the APP-NNN scheme. Identical for every clone; not edited on clone. Scripts resolve the repo root from `__file__` (never an absolute literal) and read these from `config.yaml`. Section-heading strings stay inline in scripts (config indirection for those is overkill). It grows by adding semantically-named keys in the appropriate section (e.g. a CV naming convention as a new `naming` key); never numbered-suffix keys (`foo2`), and nest into a named sub-map only when a genuine second variant of one concept appears.
- **Personal config** (`personal/config.yaml`, nested private repo): reserved for genuinely user-specific values - output destinations outside the repo, future tracker placeholder. Created only when a script actually needs one. The `name` field is in neither (lives in `user-info.md`).

Amended 2026-05-14: the original single-`personal/config.yaml` decision assumed the config would hold personal/absolute paths. With `__file__`-resolved root and relative paths, repo-structure config carries nothing clone-specific and belongs in the version-controlled career repo. See memory `feedback_no_hardcoded_repo_values`.

#### temp-cleanup-script-2026-06
Superseded 2026-06-05 by `run-scratch-per-application-2026-06`. The original model (a standalone `scripts/temp_cleanup.py` clearing the shared gitignored `temp/` of fixed-name per-application run artifacts by allowlist, deletion manual with a reminder at `cv-render`) collided cross-application and was replaced by per-application scratch folders. `temp_cleanup.py` deleted.

#### run-scratch-per-application-2026-06
Per-application scratch model. Every pipeline skill (role-intake, retrieval, gap-analysis, cv-targeted, cv-render) and every sub-agent it spawns writes run-scratch into `<app_folder>/scratch/` (config `filenames.scratch_subdir`), never the shared `temp/`. The Write tool and the retrieval scripts' `makedirs` create the folder on first use.
- **Why per-application, not shared `temp/`.** The prior shared-`temp/` + fixed-name model collided cross-application: on the APP-008 run, the Write tool refused to overwrite APP-007's leftover fixed-name scratch (it requires a prior Read), and stale APP-007 data blended into the new run. Per-application folders isolate scratch by construction, so fixed names can never collide, and cleanup becomes a dumb folder wipe (no allowlist needed).
- **Single cleanup call:** `python scripts/scratch_cleanup.py --app-folder <abs path> [--apply]`. Dry-run by default; `--apply` wipes the whole `scratch/` subfolder. Refuses any `--app-folder` not a direct child of `applications/`, so it can never delete outside an application folder.
- **Lifecycle: keep until terminal.** Scratch persists for the life of the application (a resumed, often-interrupted skill reuses what it already wrote) and is wiped in one shot only at a terminal trigger: the gap-analysis "not pursuing" path, or the `close-application` skill (records the outcome + outcome date in the session log, then wipes). The per-skill verification gate (only needed for mid-pipeline deletion) was dropped in favor of the dumb wipe; users may also run the cleanup manually.
- **One convention:** an identical operating-rule paragraph defining `<scratch>` = `<app_folder>/scratch/` appears verbatim in every skill that writes scratch.

**Axis-builder variant.** The axis-builder skills (industry/specialty/orientation/level/work-state) are not per-application, so they write run-scratch to `rules/scratch/` (config `paths.rules` + `scratch_subdir`) and remove it at the end of each build via `scratch_cleanup.py --builder --apply` - a second, mutually-exclusive scope of the same tool. Builder scratch is per-build (not kept), since each build is one self-contained run. `rules/scratch/` is gitignored.

The `temp:` path in `config.yaml` is retained for dev-reference material only. Decided 2026-06-05 (user direction). Verified 2026-06-05: `scratch_cleanup.py` dry-run + safety guard pass; the Write tool auto-creates parent dirs; `assemble.py ingest` tolerates the pre-created folder.
Refs: `temp-cleanup-script-2026-06` (superseded), `configuration-file`, `retrieval-architecture-2026-05`, `cv-render-build-2026-06`.

#### de-emphasize-cited-evidence-filter-2026-06
**Superseded by `de-emphasize-step-removed-2026-10`.** The gap-analysis de-emphasize list must never include an entry the CV cites as evidence (de-emphasizing a cited entry is contradictory). This is a deterministic set-membership constraint, so it is enforced by `gap_assemble.py`, not left to the `de-emphasize-identifier` sub-agent: at assemble time the script computes the set of evidence IDs across all CV-citing requirements (status `covered` / `closed` / `language-shift` / `partial-match`) and drops any de-emphasize entry in that set, printing what it dropped. Surfaced on APP-008: the sub-agent was handed a prose outcome summary instead of the per-requirement records with evidence IDs (its Inputs spec requires the records), so it could not cross-check and returned 4 cited entries; the dispatcher had to hand-reconcile. Three-part fix: (1) the deterministic script filter (the guarantee); (2) Phase 5b now passes `<scratch>/gap_requirements.json` (the records with `status` + `evidence`), not a summary; (3) the agent's criterion #1 was missing `partial-match` (whose evidence the CV also cites) - added. Per `stack-execution` (never use an LLM where a script can verify deterministically). Verified 2026-06-05: `_cited_evidence_ids` handles both evidence shapes (flat IDs, `{id}` dicts) and excludes non-CV-cited statuses.
Refs: `stack-execution`, `feedback_follow_skill_spec_exactly` (memory).

#### education-citable-ids-2026-06
The candidate's education lived in `inventory.md` Section 1 with no entry IDs, while every other inventory item (RL/EX/PR) and narrative (ST/DC) carries one. The gap-detector cites IDs for traceability and can only emit IDs that exist, so for a degree requirement it had nothing real to cite and substituted the nearest work entry as a bogus proxy, marking the requirement `covered` with a false trace. This was latent in every application with a degree requirement - APP-006 cited EX-083, APP-007 cited EX-097 for both degree CRs, APP-008 cited EX-076 - and looked fine only because the conclusion was coincidentally correct (the candidate does hold the degrees) and the bogus citation went unexamined (`Notes: _(none)_`). Fix: give Education entries `ED-NNN` IDs (ED-001..ED-004) and make credential requirements first-class in the gap-detector - degree/certification/license requirements match against Section 1 (Education, cite `ED-NNN`) and Section 2 (Certifications), never a work entry, and return `gap` if the credential is absent. `qc-gap-analysis` check 8 and the gap-analysis routing table now recognize `ED`. Blast radius is contained to the gap side: retrieval parses only Section 8 (`_ENTRY_RE` matches EX/PR), so ED is invisible to it; the CV renders Education structurally from Section 1 (not by ID citation, per `cv-structure.md`), so `gap_assemble.py`, the CV pipeline, and `qc-cv-targeted` are unaffected. Extended same day (user direction): Section 2 Certifications now carry `CERT-NNN` and Section 4 Training carry `TR-NNN`; the gap-detector cites all three credential prefixes (`ED`/`CERT`/`TR`) for degree / certification / license / training requirements, and `qc-gap-analysis` check 8 plus the routing table recognize them. Professional Affiliations (Section 3) also carry `AFF-NNN` now, so every credential section (Education, Certifications, Affiliations, Training) is citable. Decided 2026-06-05 (user direction).
Refs: `stack-execution`, `retrieval-architecture-2026-05`.

#### config-path-normalization-2026-06
`config.yaml` authors directory paths with forward slashes for cross-platform readability, but on Windows `os.path.join(repo_root, 'personal/applications', ...)` joins a backslash root with a forward-slash value, yielding a mixed-separator path (`C:\repo\personal/applications\...`). It functions, but is cosmetically wrong and tripped `qc-role-intake` on the stored JD-source field (hand-fixed on the Medable run). Fixed once at the chokepoint: `_config.load()` runs `os.path.normpath` over each `paths` value on load - a no-op on POSIX (keeps `/`), a `/`->`\` fix on Windows - so every script's joined / printed / stored paths stay consistent without per-call-site changes. Verified: `assemble.py ingest` output is all-backslash and the profile/rules/applications path joins resolve clean.
Refs: `configuration-file`, `feedback_no_hardcoded_repo_values` (memory).

### Operational Discipline

#### approach-foundation-first
Foundation-up order:
1. Lineage and traceability requirements.
2. Knowledge documents.
3. Session-log and application-ID.
4. Each workflow skill in sequence.
5. Remaining items. Qualified by `feedback_build_incrementally.md`: per-skill detail at skill build time, not in advance.

#### foundation-execution-order
Hand-edit axis rule files first → finalize profile documents next → build axis_builder skills later, only if refresh demand recurs. Builder skills become refresh tools, not validation gates that block progress. Decision driven by avoiding the planning-paralysis pattern that killed the prior build (deferring real work because a hypothetical future skill might do it differently).
Refs: `initial-industry-pack-content-design`, `initial-specialty-pack-content-design`, `cross-axis-reconciliation` (deferral), `approach-foundation-first`, `builders-axis-parity`.

#### decision-filter
Order: value, friction, scalability, learning tiebreaker. Scope creep and gold plating route to "enhancements" list, not inline.

#### global-rules-minimized
`rules/global-rules.md` as single file. Six rules: never fabricate content; failure handling protocol; never proceed with partial content; stay inside the phase; approval gates open with two lines; stage new candidate facts.
**Plain English lives in the project `CLAUDE.md` (2026-11-16),** not here and not in each skill. It binds only what the user reads, which only the main session produces, and `CLAUDE.md` loads in every session without a skill having to read it (four skills never read this file). It replaced a near-identical bullet in every skill's operating rules; step-level "translate this to plain English" instructions stay in the skills.
**Minimal means operative text only.** The file is loaded by every skill on every run, so rationale, worked examples, quotes, and the reasoning for a rule's placement belong here in `design_decisions.md`, never in the rules file. On 2026-09-01 all three new rules were first written with "Why" paragraphs and placement arguments inline, duplicating what this file already held; the user caught it and they were cut back to the rule text.
Refs: `stay-inside-the-phase`, `approval-gates-two-lines`, `candidate-facts-are-staged`.

#### candidate-facts-are-staged
A fact about the candidate that the profile documents do not already carry is staged with `scripts/staging_append.py` and nothing else. Never written into `inventory.md`, `narratives.md`, or `positioning.md`; `profile-update` is the sole writer of those. Amending a staged entry before promotion is expected, since the staging file is a queue rather than a record; better information is edited into the existing entry rather than accumulated as a second entry to reconcile later.
**Global rather than per-skill** because the trigger is stage-independent: a fact can surface during metadata confirmation, gap closure, interview-answer checking, follow-up drafting, or in conversation with no skill running. `staging_append.py` needs no application folder, so writing direct is never the only option.
**Why:** an entry written direct has no provenance. EX-232 reached the inventory that way on 2026-08-25; whether it credited the candidate correctly stayed open until 2026-09-01 because the conversation behind it was gone. It did in fact understate him. Refs: `global-rules-minimized`.

#### stay-inside-the-phase
Added to `rules/global-rules.md` 2026-08-31. A phase produces its declared output and nothing else: no commentary, no forward-looking assessment, no work belonging to a later phase or a later skill. Standing instructions to proactively flag gaps, risks, blind spots, and opportunity costs govern building and improving this workflow; they do not apply inside a skill run.

Two carve-outs the rule does not restrict: halting on a genuine failure per Failure Handling, and reporting an observation about the phase's own subject matter. The worked example in the rule: role-intake may report that a job description contradicts itself, because understanding the job is its subject; it may not report how the candidate would score against that job, because that is gap analysis.

**Why.** The repo is simultaneously in development (the user building and improving the workflow) and in production (the user applying to jobs), with one CLAUDE.md serving both. The global CLAUDE.md directive "proactively flag logical gaps, blind spots, risks" is always on and phase-blind, and it is correct during development. During a skill run it produces unrequested gap analysis at phase boundaries. On 2026-08-31 that mechanism generated a fabricated claim at the end of a role-intake run: an assertion that the advanced-degree requirement would surface as a gap, with no source and no reading of the profile, when the only record of the user's education says the opposite.

**Why here rather than a dev/prod branch.** The user considered branching and rejected it as too much logistical overhead while another project is active. The dev/prod boundary already exists without a branch: it is whether a skill is running. Development work never invokes a skill, and every skill reads `rules/global-rules.md` first, so this file is a production-only surface that stays invisible during development with nothing to keep in sync.

**Known limitation, stated to the user at the time.** This is a prose rule, the same class of instruction as the ones the incident violated. It lowers the odds; it does not close the hole. Nothing scripted can gate model commentary in chat.

#### pacing-consolidation
User-level CLAUDE.md holds general response-shape pacing. Skill approval-gating lives in skill authoring template as Presentation Phase convention.
**Amended 2026-09-01:** no skill authoring template file exists in the repo, so that home was notional and the convention lived only in a memory, where no skill reads it. Approval-gating moved to `rules/global-rules.md` ("Approval Gates Open With Two Lines"), which every skill reads first. Refs: `approval-gates-two-lines`.

#### approval-gates-two-lines
Every skill approval, choice, or decision point opens with exactly two lines: what breaks in plain words, then what the model would do about it. No file names, IDs, or code above the fold; detail underneath and only on request. The user replies "plain" and it is redone if the format is missed. Agreed with the user 2026-08-26, enforced by him since, moved into `rules/global-rules.md` on 2026-09-01.
**Why:** rework traces to approvals granted without understanding, not to bad proposals. An approval gate the user cannot parse is not a gate. Refs: `pacing-consolidation`.

#### qc-checks-tolerating-two-formats
A QC check written to accept both the correct format and a drifted one has stopped checking. Root cause of the 2026-08-25 axis-classification drift: three separate QC scripts tolerated both forms, so the drift was invisible for weeks and had reached five session logs. When a format is wrong, fix the producing seam and make the check reject the drifted form.

#### rules-must-trace-to-an-executor
A rule written into a document that does not perform the action is not a fix. Before recording a new rule, name the file that executes it: a skill phase, a rules file a skill reads, a script, or a QC check. If no such file exists, the rule is a note, not a control. This is why deliverable-shaping guidance belongs in `rules/` and skills rather than in memory, which no skill reads.
**Corollary, from the 2026-09-01 memory audit:** application-specific facts must not be recorded in always-loaded memory. A memory does not carry its preconditions, so a fact derived from one application's parameters arrives at the next application stripped of the conditions that made it true. Per-application state lives in the application folder; derived facts about the candidate (career span, counts, scope) are computed from `inventory.md` at run time, never stored. The second half is what makes the workflow usable by a second candidate at all.

---

## Foundation Stage

Empty. Stage-specific items populate as builder skills surface them at build time.

## Application Workflow Stage

### role-intake

The first skill. Ingests a job description, researches it, classifies it against the five axes, and produces a session log + a research file for the downstream gap-analysis skill. Supersedes the old `role_evaluation` design — that skill's scattered pre-build specs are reference only, not spec. Gap analysis is a separate later skill.

#### role-intake-architecture
Plain Claude Code skill: `career/.claude/skills/role-intake/SKILL.md` orchestrates ten separable phases (0-9), each with an explicit input/output contract so a LangGraph orchestrator could wrap the system later without rewriting work units. No LangGraph now. Deterministic work in scripts, web research and QC in subagents, to keep the main session context light.
- Scripts: `scripts/ingest/jd_extract.py` (JD/comms → text), `scripts/app_id.py` (next global APP-NNN), `scripts/display/introduce.py` + `introductions.yaml` (phase-0 user guidance), `scripts/assemble.py` (deterministic artifact writing; see role-intake-artifacts).
- Subagents: `company-research`, `role-research`, `industry-research` (Phase 4, parallel), `qc-role-intake` (Phase 8).
Resolves deferrals: `application-id-script-implementation`, `introduce-py-implementation`.

#### role-intake-research-scope
Research is three parallel subagents (company / role / industry), each in isolated context returning a fixed `Summary / Key facts / Sources` block. Scoped to only the information that supports the skill's own decisions (title/company/level confirmation, axis classification, first-pass context) — not exhaustive dossiers. Subagents return structured markdown to the caller; the caller owns persistence. Resolves deferral: `research-output-location-and-format`.

#### company-mission-values-at-role-intake-2026-06
Company mission/purpose and core values (plus any named leadership principles or behavioral competencies) are captured at role-intake by `company-research`, recorded in `research.md`'s `## Company` section, and consumed by every downstream skill. They are the one research item deliberately kept beyond classification support: stable, high-reuse company attributes (CV tone, interview prep, career brief), not exhaustive-dossier creep. interview-prep does not own this research; it consumes the facts into an Orientation `#### Mission and Values` chunk under Company and adds interview-specific "how to speak to them" hooks (tying 1-2 values to the candidate's themes). A `company-values` target on the `prep-research` subagent remains as the interview-prep top-up for an application whose intake predated this capture. Amends `role-intake-research-scope`.

#### role-intake-axis-classification
Phase 6 dispatches the `axis-classifier` subagent, which classifies the job against the five axes (primary + secondary where applicable) in isolated context — keeping axis files out of the main session, consistent with research and QC. It is registry-first for every axis: read the axis registry, pick candidate value(s) from the one-line identities, read only the candidate value file(s), then confirm each pick against the value file's Identity / selection criteria before recording it. A pick that does not confirm is re-picked; if no registry value confirms, an axis gap is flagged (recorded in both artifacts, not blocked, not routed to the unbuilt builder skills). Three registries were created so this is consistent across all five axes — `rules/orientations/registry.md`, `rules/levels/registry.md`, `rules/work-states/registry.md` — matching the pre-existing `rules/industries/registry.md` and `rules/specialties/registry.md`.

#### role-intake-artifacts
- Session log → `personal/applications/<SLUG>_APP-NNN_YYYY-MM/session_log.md`: Metadata (APP-NNN, company, role, role level, session-start + research-completed dates), Axis Classification, Axis Gaps. (Relocated from `personal/sessions/` per `session-log-in-application-folder-2026-06-08`.)
- Research file → `personal/applications/<SLUG>_APP-NNN_YYYY-MM/research.md`: the three research blocks. A current-state document; re-running research overwrites stale sections, it does not accumulate history.
- APP-NNN is a global sequential counter derived from existing `personal/applications/` folders. No registry or slug-counter machinery.
- Canonical schemas live in `templates/session_log.md` and `templates/research_file.md`. Skills reference the templates rather than inlining the schema, so it stays single-source across role-intake and downstream skills.
- `scripts/assemble.py` performs all deterministic file-writing (folder creation, initial session log, research file, session log finalization) by rendering the templates, rather than the skill's LLM hand-writing artifacts. Every write is section-scoped: it replaces only role-intake's own sections, so re-runs and any sections added by downstream skills are not clobbered.
- The session log and research file are shared multi-skill artifacts: each writing skill owns its own sections and its own portion of the template/spec. Downstream skills (e.g. interview-prep) append their own sections rather than editing role-intake's templates or `assemble.py`. interview-prep's deeper, less-structured research is where the deterministic-script + LLM-free-text hybrid earns its place.
Resolves deferral: `session-log-body-schema`.

#### role-intake-control-flow
The skill operates under `rules/global-rules.md` (loaded in Phase 0): halt and ask on failure/ambiguity, never fabricate, never proceed on partial content. Resume rule superseded 2026-05 by `role-intake-resume-ladder-2026-05`. QC failure (Phase 8) and user approval rejection (Phase 9) both route per `role-intake-phase-routing-standalone-2026-05`. Resolves deferral: `state-detection-logic-and-location`.
Refs: `role-intake-resume-ladder-2026-05`, `role-intake-phase-routing-standalone-2026-05`, `role-intake-user-approval-gate-2026-05`.

#### role-intake-resume-ladder-2026-05
On re-invocation the user is asked new or resume, then supplies the APP-NNN. The skill probes artifacts in the application folder and lands at the right phase via a ladder (first match wins):
1. Folder missing → halt, ask user (likely wrong APP-NNN).
2. `research.md` missing → Phase 4.
3. Axis classification section still `_(pending)_` in the session log → Phase 6.
4. All filled → Phase 8 (re-QC).

One-line announce, auto-proceed, no interactive confirm. The probe relies on Phase 3 atomicity (folder + `jd.md` + session log written together per `role-intake-jd-persistence-2026-05`). Phase 6 → Phase 7 split deliberately not introduced — re-running axis-classifier is a cheap recovery from interruption in that narrow window, and avoids splitting `assemble.py finalize`. Supersedes resume rule in `role-intake-control-flow`.
Refs: `role-intake-jd-persistence-2026-05`.

(Amended 2026-11-16: the ladder now reads folder missing, `jd.md` missing (Phase 1, keeping the APP-NNN), session log missing (Phase 2 then Phase 4), `research.md` missing (Phase 5), otherwise Phase 7. The `jd.md` case exists because the folder is created before the JD is saved, so "folder present" never meant "JD saved". A resume never claims a new APP-NNN; the slug and month come from the folder name. The SKILL.md is authoritative.)

**Folder and session log split (2026-11-16).** The application folder used to appear as a side effect of the first scratch write, inside a phase that also wrote the session log. Phase 3 now creates the folder on purpose and saves `jd.md` / `comms.md`. `assemble.py folder` claims the APP-NNN (`app_id.claim_app_id`) and creates its folder in one call, so the ID never lives only in the conversation; the old "run `app_id.py` once and use that ID for the whole run" instruction is gone, and a resume skips the step because its folder exists. It also takes the confirmed company rather than a slug and month: it resolves the slug from the registry (`company_slug.choose`; a new company stops before any ID is claimed until the user gives a slug, which is then recorded) and takes the month from today, so Phase 3 has no hand-done prep before its first step. `relabel` uses the same slug rule. `ingest` and `init` take `--folder` rather than slug, ID and month, and `init` reads the ID and month from the folder name, so no step reassembles them by hand. `research` reads the APP-NNN, company and role from the session log, which retired the resume check's instruction to carry earlier phases' outputs over from disk by hand. The JD is written to a file once, in Phase 1 (`jd_extract.py --out` for a file or URL; the model writes a paste unchanged), in `temp/intake/` since no folder exists yet, and Phase 3 passes that file to `ingest`: the model never re-types a long JD and the text is never echoed into the conversation. `ingest` deletes those input files once saved, only when they sit inside `temp/`, so a file passed from anywhere else is never removed. Not done: `ingest` reading the source itself, which would fetch a URL twice and leave pastes on a different path; `ingest` refuses a folder that was never created. Phase 4 writes the session log and nothing else. Research, QC and approval moved to Phases 5 to 8. The folder cannot come earlier: its name carries the company slug, known only after Phase 2.

**Title or company corrected after Phase 3 (2026-11-16).** Routing such a correction back to Phase 2 and running forward repeated Phase 3, which claims a new APP-NNN and makes a second folder. Once Phase 3 has run the APP-NNN is final and only labels are wrong, so `assemble.py relabel` rewrites them in place (session log H1 and Company/Role lines, research H1, `jd.md` identity header), renames the folder on a slug change, and the run continues at Phase 5, since research targeted the wrong company or title. It refuses a folder holding later skills' files, which carry the old labels too. Known limit: a wrong company name already recorded in the slug registry stays; it matters only if the same wrong name is entered again. `relabel --slug` alone changes a recorded company's slug (registry and folder), refused while another application folder carries the old slug, since the company would then live under two slugs (2026-11-16).

#### role-intake-metadata-confirmation-gate-2026-05
Phase 2 infers title, company, level, and industry from the JD; prompts the user for any value that couldn't be inferred; presents the full set for explicit confirmation before Phase 3 persistence:

```
Confirm role metadata:
  Title:    <inferred or supplied>
  Company:  <inferred or supplied>
  Level:    <inferred or supplied>
  Industry: <inferred or supplied>
Reply with corrections or "confirmed".
```

Universal gate — every value, not just conflicts. Reason: extraction can be wrong silently (multi-title JDs, ambiguous parent-vs-subsidiary names) and Phase 3 persists the values; better to confirm before persistence. Industry is confirmed here so Phase 4 `industry-research` runs against a user-approved target — a wrong industry inference wastes a parallel research pass.

**Level and industry deferred to the axis pass (2026-06-23).** Phase 2 no longer infers or confirms level and industry — only title and company (the facts that are reliably extractable and needed early for the folder slug and session-log identity). Reason: inferring level and industry from the JD alone is unreliable — a JD's stated industry is often recruiter-facing or generic (APP-013: JD said "clinical research"; the real operating sector, CRO, only emerged from research), and level is a registry judgment better made against the value files. Both are now decided once, authoritatively, by the axis-classifier (Phase 6) after the research is done and the axis files are read, and written into the session-log metadata by `finalize` (Phase 7). The prior "user-approved research target" rationale is withdrawn: `industry-research` already determines the real sector from company + JD without a Phase 2 hint, and the user still validates everything at the Phase 9 approval gate. Mechanics: `assemble.py init` no longer requires `--industry` (both `--level` and `--industry` optional); init writes both metadata lines as `_(pending)_`; `finalize` parses the axis-classifier's Level and Industry results and fills them. The session-log metadata Level/Industry are now the Level-axis and Industry-axis values (canonical registry tokens), not a separate human-readable label.

#### role-intake-jd-persistence-2026-05
Phase 3 writes the JD into the application folder as `jd.md`. If the user supplied role communications in Phase 1, those are written as `comms.md`. Both files plus the initial session log are written atomically by `scripts/assemble.py init` — when the folder exists, all three exist.

Session log metadata block gains four fields:
- `JD file:` — `jd.md`
- `JD source:` — URL, original file path, or `"pasted"`
- `Comms file:` — `comms.md` (or blank if no comms)
- `Comms source:` — URL, original file path, `"pasted"`, or blank

Resume relies on this atomicity per `role-intake-resume-ladder-2026-05`. Source fields preserve traceability when the original file location is later cleared.

**Source is never the folder copy (2026-11-17).** The skill had drifted to recording the `jd.md` path as the JD source for anything not from a URL (25 of 29 applications by APP-029), which repeated `JD file:`, dropped the fact that the JD was pasted, and went stale when `relabel` renamed the folder. `assemble.py init` now refuses a source inside the application folder. Earlier session logs are left as written.

**Identity header on `jd.md` (2026-06-23).** Some JDs carry no in-text identifiers (a pasted body with no role title or company name), which makes the `jd.md` file untraceable when read detached from its application folder. `assemble.py ingest` now optionally prepends an identity header (`**Role:** ... / **Company:** ...` followed by a `---` rule, then the verbatim JD) using the Phase 2 confirmed values. Non-critical, traceability-only; the JD body is otherwise written verbatim as before. **Amended 2026-11-17: both lines are always written.** Writing a line only for a value the JD did not name failed in three ways: a name found somewhere in the text does not identify the role (APP-029's title appeared only mid-sentence), header shape varied by application, and `relabel` could not correct a line that was never written. The repetition of the session log's values is accepted; `relabel` keeps them in sync.

**Original JD kept as `jd_raw.txt` (2026-11-26).** `ingest` deleted Phase 1's text once `jd.md` was written, and `jd.md` is then changed (wrapped lines rejoined, the identity header, Phase 5 heading marks and the user's deletions), so no copy of the JD as it arrived survived. A wrong edit or a wrongly marked heading meant fetching the posting again, which often has expired. `ingest` now saves its input unchanged as `jd_raw.txt` before building `jd.md` from it; nothing edits it afterwards, and a re-ingest may take it as its input. It holds the extracted plain text, not the source PDF or HTML: that text is what `jd.md` is built from. `jd.md` stays the only file downstream skills read. Applications saved before this date have no `jd_raw.txt`, and no check requires one.

#### role-intake-user-approval-gate-2026-05
Phase 9 grows from bare handoff into user-approval-and-handoff, running after Phase 8 PASS. Surfaces:
- Metadata: title, company, level, industry
- Per-axis primary/secondary classification
- Axis gaps
- Paths to session log and research file

User approves or raises issues. For each issue the skill assesses impact and recommends a path:
- **Could alter conclusions or outcomes** (e.g., level shift affecting axis, industry shift invalidating industry research) → recommend re-run, route back per `role-intake-phase-routing-standalone-2026-05`.
- **No downstream impact** (typo, capitalization, swap primary/secondary between already-confirmed values) → recommend direct edit to the session log, then re-QC.

User chooses path. Apply, re-QC, re-present the approval block. Loop until approval. Separation rationale: QC validates structure and consistency mechanically; user validates content judgment; both gate handoff.

#### role-intake-phase-routing-standalone-2026-05
The route-back table sits as a standalone section after Phase 9 in SKILL.md, consumed by both Phase 8 (QC failures) and Phase 9 (user approval rejections). Renamed from "QC failure routing" to reflect dual use. Maps finding type to owning phase:
- Metadata wrong → Phase 2
- Research incomplete or wrong → Phase 4
- Axis classification wrong, or gap recorded incorrectly → Phase 6
- Session log field missing → Phase 7

Re-run forward from the routed phase, re-QC, then (Phase 9 path) re-present the approval block.

#### role-intake-phase-6-gap-recommendation-2026-05
When Phase 6 flags an axis gap, the skill surfaces it at Phase 6 (not Phase 9) with a brief explanation and a choice per gap:
- (a) halt and invoke `<axis>-builder` to author a new value file; re-invoke role-intake afterward (resume ladder returns to Phase 6).
- (b) record the gap in the session log and proceed to Phase 7.

Placement at Phase 6, not Phase 9, avoids running Phases 7-8 on a known-incomplete classification.
Refs: `role-intake-axis-classification`, `builder-sequencing-industry-first`.

**Hard resolution gate; option (b) removed (2026-06-23).** Option (b) is withdrawn. An axis is "resolved" only when it carries a confirmed registry value AND that value's rule file exists; all five axes must be resolved before role-intake advances to Phase 7. Reason: the cv-architect applies the per-value rule files at bullet-composition time (`role-intake-artifacts` / inventory framing: "Level / Orientation / Work-state drive voice-translation rules per the axis files"), so a value with a `File deferred` rule file cannot actually be handed off - the CV writer has no framing to apply. An axis gap therefore blocks at the Phase 6 gate and is resolved by running the relevant builder (to author the missing rule file, or to add a missing registry value), after which role-intake is re-invoked and the resume ladder returns to Phase 6. No gap is recorded-and-carried to Phase 7/8/9. The Phase 9 approval block's "Axis gaps" line becomes a backstop that must read "none."

This was prompted by an observed failure (APP-013, 2026-06-23): the axis-classifier punted on work-state - where both `greenfield` and `scaling` confirmed and both files existed - by recording a fake "unresolved" gap "rather than guess," and the gap rode silently to the Phase 9 approval block (the built SKILL.md had never implemented the Phase-6 gate this decision specifies). Two fixes followed:
- *Indecision is not a gap (`axis-classifier.md`).* An axis gap has exactly two legitimate causes: no registry value confirms, or a confirmed value's file is `File deferred`. Two confirming candidates resolve to primary + secondary (or a single dominant primary); a thin/ambiguous JD still gets the best-supported call with the uncertainty in the rationale, never in the gap list. "Never fabricate" was narrowed to mean never invent a registry *value*, not refuse to classify among existing ones.
- *Phase-6 gate implemented (`SKILL.md`).* Phase 6 now halts on any gap and routes to the builder before proceeding, per this decision.

#### role-intake-critical-requirements-extraction-2026-05
Role-intake gains a critical-requirements extraction step. A new sub-agent `critical-requirements-extractor` reads the JD and writes a structured list of competency requirements into `research.md` as a new top-level `## Critical Requirements` section.

**Why in role-intake, not retrieval.** Critical requirements describe the JOB, not the candidate's matched experience. They belong alongside other JD-understanding artifacts (axis classification, role/company/industry research), not inside retrieval's manifest. Centralizing extraction in role-intake means every downstream consumer (retrieval, gap analysis, CV creation, interview prep) reads the same canonical artifact rather than re-extracting.

**Three-field schema per requirement:**
- **Text:** the requirement in the JD's own words (amended 2026-11; see the modifier guard below).
- **Type:** one of `must-have` (explicit hard requirement), `preferred` (explicit nice-to-have), `duty-derived` (implied by duties/responsibilities), `contextual` (implied by company/role/team context).
- **Source:** the JD section plus one verbatim quote; other JD locations for the same competency follow as unquoted section pointers (amended 2026-11).

**Comprehensive JD scan.** The sub-agent reads the entire JD, not just sections labeled "Requirements" or "Qualifications." Duties, responsibilities, "about the role" paragraphs, and team/company-context language often carry competency signals the hiring panel will use even when not labeled as requirements. The `Type` field captures the source nature so downstream consumers can weigh accordingly.

**Modifier guard (2026-11-05, GitHub #83).** APP-027's extractor dropped "familiarity with" from a must-have, which turned a closable requirement into a false gap. Text now uses the JD's words and order (cut only), and `role_intake_qc.py` I7 fails a row whose quote is not in `jd.md` or whose Text lacks a modifier (`requirement_qualifiers` in `config.yaml`) from the JD clause holding the quote. The clause is checked rather than the quote because the extractor chooses the quote, so a narrow one could step around the check. Word-order checking and stemming were considered and rejected: the goal is keeping the bar, and rewording that keeps every listed modifier does not change it. A cut word missing from the list goes uncaught, so add a word when a run shows it being dropped. Amended 2026-11-05 (APP-028): a year count (`requirement_year_count`) must survive on at least one row quoting the clause rather than on every row, because "10 years..., with at least 5 years..." holds two requirements and the per-row rule failed the correct split. A script cannot tell which part of a clause a modifier binds, so a count missing from one split row while a sibling keeps it goes uncaught, and a wording modifier that binds only one part still fails the split visibly; that case is fixed when a real JD hits it.

**Type validation guard (2026-06-09).** The extractor is an LLM and has been observed emitting an off-spec `Type` vocabulary (e.g., `Competency`/`Knowledge`/`Experience`/`Credential` describing the *kind* of requirement) instead of the four severity values above. Off-spec types carry no weight in the gap-analysis fit-score formula and silently corrupt scoring. `scripts/assemble.py` (the `research` write-point) now validates the `Type` column and fails loudly on any value outside `{must-have, preferred, duty-derived, contextual}`, so the deviation is caught at generation time rather than reaching gap analysis. Pre-existing `research.md` files written before the guard may carry off-spec types; they are corrected inline at gap-analysis time.

**Guard refined to recover-then-reject (2026-06-23).** The 2026-06-09 guard was a pure detector: it hard-failed every off-spec value and the orchestrator hand-corrected the table and re-ran on every occurrence. Practice showed two distinct deviation modes that warrant different handling, so the guard now distinguishes them (`_normalize_requirement_types` in `assemble.py`):
- *Compound (recoverable):* a category label is bolted onto a valid severity token, e.g. `education (must-have)`. The severity is unambiguous and the category has no schema field, so the guard strips the decoration, keeps the bare token, and emits a stderr warning (the deviation stays visible without halting the pipeline). Recovery fires only when exactly one of the four tokens is present in the cell.
- *Substitution / ambiguous (unrecoverable):* a "kind of requirement" word with no severity token (`Competency`), or two-plus tokens. Severity cannot be inferred without guessing, which is the exact corruption the 2026-06-09 guard protects against, so the write still fails loudly. The agent prompt (`critical-requirements-extractor.md`) was hardened in the same change to forbid compounding/substituting the Type cell at source (defense in depth; the guard remains the deterministic gate). No `Category` column was added: the *kind* of requirement has no downstream consumer (gap-analysis weights severity only), so carrying it would be the speculative optionality rejected elsewhere (cf. the dropped `Purpose` field).

**Downstream consumption:**
- Retrieval: critical requirements are the matching target for the LLM-judgment passes (inventory entries, narratives, themes), replacing raw JD text as the matching target.
- Gap analysis: `Type` drives severity. Unmet `must-have` = high severity; unmet `preferred` = low; unmet `contextual` may not constitute a real gap.
- CV creation: `must-have` requirements receive explicit CV bullets; `preferred` and `duty-derived` widen the matching surface; `contextual` informs framing/voice rather than bullets. (Superseded for priority by `role-intake-ranked-needs-2026-11`: Type is where a row appeared, not how much it matters.)
- Interview prep: requirements inform anticipated panel questions.

**Architecture:**
- New sub-agent: `critical-requirements-extractor`. Parallel to the existing `company-research`, `role-research`, `industry-research` subagents. Keeps role-intake SKILL.md from accumulating inline extraction logic.
- Invocation phase TBD at build time (likely Phase 4 alongside the three research subagents, or a Phase 5 JD-understanding consolidation). Output flows through `scripts/assemble.py` writing into `research.md`.
- `templates/research_file.md` gains a new `## Critical Requirements` section carrying the per-requirement Text / Type / Source structure, rendered as a `| # | Text | Type | Source |` table (the `#` column indexes CR-NNN). (Extractor output moved from a bullet list to this table 2026-06-04; see `gap-analysis-architecture-2026-05` interface amendments.)

Refs: `retrieval-architecture-2026-05`, `role-intake-architecture`, `role-intake-research-scope`, `role-intake-artifacts`.

(Amended by `requirements-in-jd-needs-2026-11`: extraction runs in role-classify and writes to `jd_needs.md`; the Type guard is in `requirement_kinds.py` and the modifier guard is `role_classify_qc.py` C8.)

#### role-intake-ranked-needs-2026-11
Role-intake ranks the JD's needs (GitHub #89; moved to role-classify, see the amendment below). On APP-028 the JD's "primary focus of this role" paragraph became requirements 33 and 34 of 35, typed `contextual`, and every downstream step read the flat list in which it sat last. Type records which JD section a row came from; nothing recorded importance.

**Design.** A new agent, `jd-needs-ranker` (Phase 5b, after the research file is assembled), groups every requirement row into one of a handful of needs and ranks them by the JD's own signals: priority words first, then the sentence that says what the role is (said once, so repetition never counted it; APP-028 ranked its roadmap need 7th of 8), then repetition across sections, then gating minimums, with space as a tiebreaker. Each need is `stated` or `derived` (the JD never names the grouping) and carries one verbatim quote. (Basis removed 2026-11-12, user: no skill, script or agent downstream read it, and it flipped between two runs on the same input, Summit APP-023 N-06 and N-08; tightening its definition would have added rule text for a label nothing used.) `assemble.py needs` writes `## Ranked Needs` to `research.md`; `role_intake_qc.py` I8 checks ids, Basis and Signals values, that every requirement row sits in exactly one need, and quotes; `qc-role-intake` check 5 judges whether the ranking follows the signals. The user confirms the ranking at Phase 9 Step 9b as its own decision, because a wrong ranking steers every later skill.

**Choices.** A separate agent, not more extractor output: extraction copies the JD's words under a modifier guard, ranking is a judgment, and the ranker reads the final numbered table so its row references are stable. Re-extracting requirements resets the ranking to pending, since row numbers may change. Every row must land in a need so grouping can never drop a requirement. Grouping follows how the JD groups items (shared bullet, heading, or a join in another section), since the layout is the author's view of the work; a single shared bullet with no other link is weak evidence and a need grouped on it is `derived`. Similar-item lists take a parent term to save space. The JD sets the count.

Refs: `role-intake-critical-requirements-extraction-2026-05`, GitHub #88 (CV bullets will be tagged by ranked need).

(Amended by `role-classify-split-2026-11`: the ranker, its checks and the user's confirmation now live in role-classify. I8 is `role_classify_qc.py` C6, `assemble.py needs` is `role_classify_assemble.py needs`, `qc-role-intake` check 5 is `qc-role-classify` check 3.)

#### role-classify-split-2026-11
Ranking the JD's needs and classifying the five axes moved out of role-intake into a new skill, role-classify. role-intake had grown to 193 lines, and long skills follow their own rules less reliably. Both steps read only files (`jd.md`, `comms.md`, `research.md`), so the new skill runs in a fresh session, and a ranking or classification can be redone without redoing the research.

- role-intake ends after the research: Phases 0 to 5, then QC (6) and approval (7). `assemble.py research` now also fills the session log's research-completed date. It hands off with Ranked Needs, Axis Classification, Axis Gaps, Role Level and Industry pending; `role_intake_qc.py` skips those.
- role-classify: rank (Phase 1), classify with the axis-gap gate and write the result (Phase 2), QC (3), the user's review (4: findings one at a time, then the ranking, then approval). `role_classify_assemble.py` writes the ranker's and classifier's output and prints the approval block, so no template is filled by hand. Checks: `role_classify_qc.py` C1 to C6 and the `qc-role-classify` agent.
- Retrieval now halts if the classification is pending and points to `/role-classify`.
- Axis rationales are reviewer context, at most 30 words (config `axis_rationale_max_words`, enforced by C4): the deciding rule criterion and the JD line it rests on. Only `qc-role-classify` reads them; retrieval and cv-targeted take the values. The approval block prints values only. 2026-11-11: Medtronic's rationales ran 39 to 133 words and the block past 400.

Refs: `role-intake-ranked-needs-2026-11`, GitHub #89.

(Amended by `role-extract-split-2026-11`: extraction and ranking moved to role-extract; role-classify keeps the axes.)

#### role-research-split-2026-11
Research moved out of role-intake into a new skill, role-research (user, 2026-11-16). The pipeline is now role-intake, role-research, role-classify.

- role-intake does one activity per phase: read the JD, confirm title and company, create the folder, save the JD, start the session log, hand off. The hand-off runs a small mechanical check (`scripts/role_intake_qc.py`, S1 to S5: folder name, `jd.md`, `comms.md` against the log, log fields, APP-NNN against the folder), then gives the user every path to review in one place before approval; no judgment agent, since every file comes from a script fed confirmed values. Its resume check ends at "session log exists", which hands off to `/role-research`.
- role-research dispatches the three research agents, writes `research.md` (`scripts/role_research_assemble.py`, moved out of `assemble.py`), runs QC (`scripts/role_research_qc.py`, renamed from `role_intake_qc.py`; check IDs kept their I prefix) and the `qc-role-research` agent (renamed from `qc-role-intake`), then the user approves.
- The three research agents write their own blocks to the output files `dispatch_prompt.py` names (`<scratch>/research_company.md`, `_role`, `_industry`), which Phase 2 passes to the assembler; the orchestrator never copies research text, the same rule as the JD.
- The role-research agent was renamed `title-research`, so the skill could take the name `role-research` without two components sharing one name.
- `assemble.py relabel` stays in role-intake's script and serves both skills: it accepts a folder holding role-intake's and role-research's files.
- **Citation markers (user, 2026-11-17).** Key facts cite `[c1]` / `[r1]` / `[i1]` (the letter is the section heading's initial: Company, Role, Industry) against their section's Sources list (`- [c1] <URL>`), and `[JD]` for the job description. Before, every fact carried its URL inline and Sources repeated them all (APP-029: 42 of about 115 lines, in a file eight later agents read whole). Markers over inline-only URLs: facts read without skipping URLs, a source cited by several facts is listed once, and the prep-research blocks in the same file already cite by number. The prefix makes every marker unique across the file, so a copied fact still points to one source; prep blocks keep plain per-block numbers. `role_research_qc.py` I1 checks that markers resolve, entries are cited, and prefixes match the section; older inline-URL files still pass.
- **Axis Gaps leaves research.md (user, 2026-11-17).** The research file carried a pending `## Axis Gaps` that role-classify mirrored from the session log, a holdover from when a gap could be recorded and carried forward (`role-intake-axis-classification`: "recorded in both artifacts"). Since the 2026-06-23 hard resolution gate, a gap blocks role-classify until resolved, so the copy could only read None, and nothing read it except `role_classify_qc.py` C3, which compared the two copies. The section now lives in the session log only; C3 is retired. Existing research files keep their section.
- **Reading order and one Sources list (user, 2026-11-17).** research.md reads Industry, Company, Role, widest context first, and every source sits in one `## Sources` list at the end of the file, in the order the body cites them. `role_research_assemble.py` moves each agent block's `### Sources` there and renumbers each section's markers by first citation, so the order holds whatever the agent numbered; I1 checks the section order and the citation order. The heading stays `Role`, which five later steps look up by name. The prep skills' research is covered by the next entry.
- **Interview prep section (user, 2026-11-17).** The template carries `## Interview prep` before `## Sources`. The prep skills used to append each `prep-research` result by hand as its own `##` section at the end of the file, after the Sources list (Faro: 12). `scripts/research_ledger.py add` now files each result as a dated `### <target>` entry under that section and moves its sources to the end list as `[pN]`, numbered across entries. Both prep QC scripts' R1 moved into `_prep_checks.research_ledger_problems`, which checks the new entries' markers resolve and still accepts the older `##` prep sections.
- **`## Role` renamed `## Title` (user, 2026-11-17).** Supersedes "the heading stays `Role`" above, and the `[r1]` marker letter becomes `[t1]`. The section holds what title-research finds about the job title (market meaning, level calibration, variants, pay bands; the agent is told not to restate the job's scope), so `Title` names its content. `Job` was rejected: `jd_needs.md`'s `## The job` already holds the job itself. `Role` was ambiguous with the candidate's held roles (the inventory's RL-NNN records). The 26 earlier research files keep `## Role`: `role_research_qc.research_heading` resolves either name for every reader (`role_research_qc.py`, `role_research_assemble.py`, `gap_context.py`), and laying a file out renames the old heading. The session log's `Role:` metadata field and the research H1 (`# Research: <company> | <title>`) are unchanged.
- **Renumbering after a hand edit (user, 2026-11-17, APP-029).** Sources were renumbered only while an agent block still carried its own `### Sources`; once laid out, a passage edit that cited a source earlier failed I1 with no fix but hand renumbering. `_layout` now renumbers a laid-out section from the end list too, and `role_research_assemble.py layout` re-lays out a file without new research. The skill's passage-edit route runs it after every edit, so the order is a tool step, not a thing to remember. Loosening I1 was rejected: the list would stop following the text.
- **qc-role-research scope (user, 2026-11-17, APP-029).** On APP-029 the agent reported 3, 2 and 1 findings over three rounds, and the later ones were in the file from the start; every finding said phase 1 though each was a one-sentence fix; and with Read and Grep only, it never opened a source. Now: it checks every Summary sentence and Key fact in one pass; check 1 routes to a passage edit unless a whole section is wrong; it has WebFetch and opens the source behind each Key fact a Summary claim rests on, listing sources that will not open under `### Unverified sources` rather than as findings; a third check, Sections agree, catches contradictions between the three parallel agents (APP-029: company research found a Practice Exchange posting, title research said no source named the unit).
- **No duplicate-fact check (user, 2026-11-17).** Considered and rejected: a duplicate is often half of a mixed sentence (APP-029 industry line 13: sub-sector placement plus the company's sales share), so removing it is a judgment rewrite and an approval each run. Duplicates that agree cost little; duplicates that drift become contradictions, which check 3 catches. Overlap is cut at the source instead (next entry).
- **One owner per kind of fact (user, 2026-11-17).** Company research owns the company and its organization (internal units, related postings read for whether the function is new or backfilled); title research reads sibling postings only for title, level and pay; industry research names the company's sub-sector without its figures. No research agent restates the JD's own content (role-extract owns the JD); `[JD]` only ties a web finding to the role. Before, company and title research were both told to cover sibling postings, and both wrote up the same units.
- **Research agent rules (user, 2026-11-17).** A claim whose source cannot be listed by URL is left out, never placed under another source's marker (APP-029: unlisted tariff figures sat under BCG's `[i2]`). Before writing, each agent compares every Summary sentence with the Key fact it restates for the same cause, scope and certainty; all three of round 1's APP-029 findings were Summaries saying more than their facts.
- **Resume after research, before the file (user, 2026-11-17).** If all three blocks are in `<scratch>` and `research.md` is not, the resume check goes to Phase 2 instead of re-running the agents (about 155k tokens on APP-029). One or two blocks still restarts from Phase 0. A reset for a clean re-run must delete the scratch blocks as well as `research.md`.
- **Research completed means approved (user, 2026-11-19, APP-029 role-extract review).** The session log's `Research Completed Date` was written in Phase 2, before QC and approval, so a run stopped mid-check looked finished and role-extract's resume check (`research.md` exists) let it through. Now `role_research_assemble.py research` and `layout` set it to pending, `complete` writes the date at Phase 4 approval, and `role_research_qc.py` accepts the pending value (a non-pending value must still be a date). role-extract stops if `research.md` is missing or the date is pending. A separate approval field was rejected: the date already exists and now means what it says.
- **research.md drops its completed-date line (user, 2026-11-19).** `**Research completed:**` copied the session log's date and only QC I1 read it (to check it existed). It is gone from the template and I1; laying out an older file removes its copy, so the two can never disagree.

Refs: `role-intake-architecture`, `role-classify-split-2026-11`.

#### role-extract-split-2026-11
Extracting and ranking the requirements moved out of role-classify into a new skill, role-extract (user, 2026-11-16). role-classify was doing two kinds of work: turning the JD into a usable format (`jd_needs.md`) and classifying the job on the five axes. The pipeline is now role-intake, role-research, role-extract, role-classify.

- The ranking moved with the extraction. The axis classifier reads the job section the ranker writes (Role statement, lead-or-do), so ranking must finish first, and leaving it behind would have had two skills writing `jd_needs.md`.
- role-extract: extract (Phase 1), check the extraction against the JD before ranking (2), rank (3), QC (4), the user's section-by-section confirmation of `jd_needs.md` as approval (5). Scripts `role_extract_assemble.py` (`requirements`, `needs`) and `role_extract_qc.py` (X1 to X3, formerly `role_classify_qc.py` C7, C8, C6); judgment agent `qc-role-extract` (formerly `qc-role-classify` checks 3 and 4).
- role-classify keeps the axis classifier, the gap gate, C1 to C5, `qc-role-classify` checks 1 and 2, and the approval block. It stops if `jd_needs.md` has no ranked needs.
- The extractor stays an agent inside the skill. The recorded 2026-05 reason (running in parallel beside the research agents) no longer holds; what holds is a clean read of the JD alone, with no research or conversation to anchor on, and the extraction's tokens kept out of the main session.
- The `role-` prefix stays (user, 2026-11-16): `role` and `job` are synonyms, so a rename buys no accuracy; bare names would collide with `prep-research`, `company-research` and prep skills' intake steps.

Refs: `role-classify-split-2026-11`, `requirements-in-jd-needs-2026-11`, `role-intake-critical-requirements-extraction-2026-05`.

#### jd-splitter-one-job-2026-11
The extraction agent now does one job, splitting each unit of `jd_sentences.md` into parts, and is renamed `jd-splitter` (user, 2026-11-18). The principle: one objective per agent or skill, so a change to one kind of rule cannot disturb another.

- **Demand moved to a script** (`scripts/jd_demand.py`). Tested on nine extractor runs (APP-024, APP-028, APP-029): four rules (optional word in the part, preferred heading, a "with" part inherits from a preferred part of the same unit, else required) matched the agent on 530 of 533 parts; the three misses were bare "bonus" in a pay sentence, fixed in config. Assemble fills each part's text and heading, then sets Demand.
- **Word lists in `config.yaml`, prose rules in `rules/`** (user). Demand is word lists only (`requirement_optional_words`, `requirement_preferred_headings`). Switch condition: a Demand miss that no added or tightened pattern can fix, which would mean Demand needs judgment again.
- **Prose rules for JD steps live in `rules/jd-processing.md`**, one `## <KEY>: <name>` section per step, read through `scripts/jd_rules_slice.py` (on `_shared_slicer.py`, like the CV and profile slicers). `dispatch_prompt.py` writes an agent's slice to scratch and passes it as `Rules file:`. The split rules moved there word for word as `SPLIT`; the kind rules (formerly `rules/jd-requirement-kinds.md`, deleted) moved word for word as three `KINDS` sections (Kinds of row, Tests, Words that go with what they describe), read by the kind labeler, the ranker and qc-role-extract as a slice, and parsed by `requirement_kinds.load_kinds` for the kind list.
- **RANK sections** (user, 2026-11-18): the ranker's criteria moved word for word into four `RANK` sections (Describing the job, Grouping rows into needs, Ranking the needs, Naming and quoting needs); the ranker and qc-role-extract get the KINDS and RANK slice, so QC no longer reads the ranker's own file. The user's line for what goes where: the agent holds procedure (what to do, in order); the rules file holds definitions and criteria (how to judge). The move took some procedure into the rules file too; moving it back and making the wording readable is open work.
- **Kind labeling is its own phase** (user, 2026-11-18): role-extract Phase 3 dispatches a `jd-kind-labeler` agent; the ranker (Phase 4) describes the job, groups and ranks rows that already carry their kinds. Kind and bar are judgments about one row; describing, grouping and ranking are judgments about the whole job.
- **Company and role no longer passed to the splitter.** They served the retired `contextual` source category (inferring requirements from company context); the splitter uses only the units' words.
- **The splitter stays a subagent.** Reason: a blank-start read gives the run-to-run stability measured (1 of 105 units split differently); in the main session, the conversation could anchor splits.
- **A tail part stays with its head** (user, 2026-11-18). Rules 6 and 7 cut an "including" tail or a "while" clause into its own part, which cannot be read alone (APP-029 S-050: "including workflow simplification, governance and role clarification..."). The rules stay: copying the head onto the tail would duplicate the head part, and merging them would stop either being checked alone. Constraint for assemble and the ranker: a part opening with "including" or "while" stays attached to the part before it from the same unit; assemble marks it mechanically, and the ranker never puts it in a different need.
- **Bar is set by script, two levels** (user, 2026-11-18). `scripts/jd_bar.py` writes a Bar column in `jd_needs.md`: `exposure` (indirect or partial evidence can meet it) or `working` (needs direct evidence), blank when no bar word. A working word sets working; else an exposure word sets exposure, raised to working by a raise word ("thorough knowledge of"); else a praise word alone sets working. Word lists in `config.yaml` (`bar_*_words`). From a scan of 26 JDs: the bar is usually a base plus a strengthener ("strong understanding of"); "advanced" and bare "expert" mostly name things, not levels. A third level, expert, was dropped as a subjective call that separates little ("proven" and "demonstrated" appear in most JDs). Tested on APP-024, APP-028, APP-029. Gap analysis and the CV do not read Bar yet.
- **jd_needs.md columns** (user, 2026-11-18): `| Part ID | Unit ID | Line | Section | Requirement | Demand | Bar | Kind |`, read left to right as which row, where from, what it says, the judgments. Part ID replaces Req (still cited CR-NNN); `Unit ID` is the same name in `jd_sentences.md` and the splitter's output. Five-column files from before 2026-11-18 are still read.
- **One working file, jd_assemble.md** (user, 2026-11-19). Units are sentences; parts are pieces of a sentence. `jd_sentences.md`: `| Unit ID | Line | From | Hints | Unit |`. Splitter output `jd_split.md`: `| Unit ID | Part |` (`whole` kept). Phase 2 joins the parts to `jd_sentences.md` (never re-derives from `jd.md`) into `scratch/jd_assemble.md`: `| Unit ID | Part ID | Section | Line | From | Hints | Part | Demand | Bar |`; Part ID numbered by script; a part's trailing comma dropped by script. Phase 5 adds a Kind column to the same file in place. Phase 7 output keeps the name `jd_needs.md` (rename rejected: 46 referencing files and six applications for little gain). Phase 7's space count still reads `jd.md`, which is fine since it runs after grouping.
- **jd_assemble.md is an outline; the kinds step is removed** (user, 2026-11-23). `scratch/jd_assemble.md` is written as one `### <Unit ID>` block per unit with `- Line:` and `- Section:`, then `- Part ID <n>: <part>` per part, read back by `jd_extraction_tables.read_assemble`. The table layout and its readers are gone. The kinds step (`role_extract_assemble.py kinds` and the `jd-kind-labeler` agent) wrote a Kind column into that table and had not been run by the skill since its labeling phase was dropped, so it was removed rather than rebuilt for the outline. This supersedes "Kind labeling is its own phase" above. `jd_sentences.md` and the splitter's `jd_split.md` stay tables. The KINDS rules stay: the ranker and qc-role-extract read them.

Refs: `role-extract-split-2026-11`, `requirement-kinds-2026-11`.

#### requirement-kinds-2026-11
The ranker labels every requirement row by kind before grouping, so grouping follows from what each row is instead of shared words. Kinds, their wording lists and the tests that separate them live in `rules/jd-requirement-kinds.md`, built from 741 rows across 23 applications. The wording lists show typical wording and never limit a kind; the definitions decide.

- Nine kinds. Ranked needs: Function (each is a need), Means and Working style (under the function they serve), Setting (its own need). Qualification: one group, not ranked. Not ranked: Role shape (sets the job description's lead-or-do answer), Administrative detail (seniority and reach only), Boilerplate or attitude, Employment condition.
- Employment condition split out of Qualification (user, 2026-11-11, Medtronic "This position is remote" and "10% travel"): a Qualification is what the candidate holds, shown by a credential or career record. Travel, location, authorization and similar terms are checked once, by gap analysis Phase 2 against the eligibility details; as Qualification rows they were checked twice, counted toward go / no-go as core rows, and claimed a CV slot no entry could fill.
- role-classify writes its own file, `jd_needs.md`, laid out for reading: the job, each need with its requirements' exact text (copied from `research.md` by the script) and kinds, then Qualifications and Not ranked. `research.md` stays role-intake's. A markdown table of full sentences was unreadable at review, and a second numbered list inside `research.md` was mistaken for the ranking.
- Not ranked rows never reach retrieval or gap analysis: `requirement_kinds.py` removes them from the scoring and detector context and from gap QC's expected set, in code, so no agent has to remember to ignore them. A needs file whose requirement text no longer matches `research.md` (re-extraction) is refused, since its row numbers may name other requirements.
- Ranking signals: the JD's statement of what the role is, repetition across sections, then space as a tie-breaker. Importance words ("key," "critical") are not signals: they stress something within their own topic. Hard minimums left ranking for the Qualifications group.
- Describing words (seniority, amount, "recognized," exclusions, person labels) go with what they describe and never form a need.
- Means or Function is judged by meaning, never word order or wording (user, 2026-11-12): a row with a verb for work the role does is Function, and a tool or method named for that work goes with it, not split off; Means is a row asking only to have a tool, method, skill or knowledge, and "experience with" a thing stays Means even when the thing names an area of work (Summit row 40, "experience with ... platforms and reporting"; every "experience with" row across the open applications was already Means). Summit APP-023 row 28 ("Apply Lean, Six Sigma ... to optimize ... processes") was flagged as a missed split while four rows of the same shape (Summit 9, Medtronic 10 to 12) passed. Kind only decides placement and the needs' signals count every row regardless of kind, so the change moves no ranking; it stops the inconsistent labels and findings.
- Only the ranker judges boilerplate (2026-11-10). The extractor's older filter for generic professional skills was removed: it dropped Acadia APP-025's "Balances competing priorities and deadlines," which the kinds file ranks as Working style, before the ranker could see it.

Refs: `role-classify-split-2026-11`, GitHub #89.

(Amended by `requirements-in-jd-needs-2026-11`: the requirements now live only in `jd_needs.md`, so the copy from `research.md` and the mismatch refusal are gone.)

#### requirements-in-jd-needs-2026-11
Requirement extraction moved from role-intake into role-classify, and the requirements from `research.md` into `jd_needs.md`, so their text exists once. Extraction is the same kind of work as labeling and ranking (reading the JD for what the job asks), and two copies of the text needed a check that they still matched.

- role-classify Phase 1: 1a extract (`role_classify_assemble.py requirements` writes the rows under `## Requirements`, each with text, Type and Source; re-extracting replaces the file, so no ranking built on old rows survives); 1b check the extraction before ranking (`role_classify_qc.py requirements`: C7 numbering 1..N, allowed Type, Source present; C8 the modifier guard, formerly `role_intake_qc.py` I7); 1c rank (`needs` rewrites the file, carrying each row's text, Type and Source over).
- A row the ranker places nowhere stays under `## Requirements` and C6 fails it. Ranking rewrites the only copy, so a dropped row must stay on file rather than vanish.
- `requirement_kinds.requirements_table()` is the one reader for retrieval and gap analysis: it builds the same `| # | Text | Type | Source |` table from `jd_needs.md`, without the Not ranked rows, so the scorer and gap-detector instructions did not change. The CV agents (cv-architect, hiring-manager) read `jd_needs.md` directly.
- role-intake keeps only the company, role and industry research; `research.md` has no requirements section. Existing applications were converted by a one-off script, not handled by a fallback reader.
- Layout, 2026-11-11: requirements are tables (`| Req | Requirement | Kind | Type | JD line |`) for the user's review. Every JD reference is `L<n>`, the jd.md line, the one scheme: the scripts write it from the quote (`requirement_kinds.jd_ref`), so agents never write locations, and C6 checks each one. A row keeps its quote only when the text was cut from it; an equal quote is dropped, since every later reader would load the text twice (23% of Jazz). The extractor's "also" pointers to other sections are dropped: they could not be traced, and repetition across sections is the ranker's Signals.
- C8 holds a modifier across the rows split from one JD clause, as it already did year counts: it must survive on at least one row. Whether it carries onto each part is a reading judgment ('familiarity with Python and SQL' carries; Otsuka APP-026 'understanding of data ... to be able to be effectively build AI solutions' does not), so `qc-role-classify` check 3 judges it. A list of phrases that end a thought was rejected: one example, endless equal phrasings. Cost: a dropped modifier on a split clause is caught after ranking, not before.

Refs: `requirement-kinds-2026-11`, `role-intake-critical-requirements-extraction-2026-05`, GitHub #89.

#### ranked-needs-downstream-2026-11
Retrieval and gap analysis ran on the extractor's Type, a record of which JD section a row came from, so the ranking reached only the CV agents and the job's top need was scored as weak evidence and given no guaranteed CV slot (Jazz N-01). Decided 2026-11-11 in the ranker audit; plan and build order in `design/jd_needs_downstream_plan.md`.

- **Demand replaces Type:** `required` or `preferred`, preferred only when the JD marks a row optional; C7 forces `preferred` on a row whose own text carries an optional word (config `requirement_optional_words`). How much a row matters comes from its need's rank.
- **Splitting:** "or" / "and/or" alternatives are one row, met by any one; "e.g." / "such as" examples are never a judged part. An "and" list splits only into separate skills, standards, systems or credentials; areas or activities under one duty stay one row. A row never repeats another row's whole text; C8 fails such a pair from one JD sentence.
  - Why the line falls there (recorded 2026-11-11): a row is the unit downstream treats as must-meet. An unresolved required core row moves the go / no-go label (`gap_assemble.py` `count_unmet_core`), and each required core row is guaranteed a cited CV entry (`cv-structure.md` rule 1). A standard or skill is a screen a hiring manager checks on its own, so a missing one should count; activities under a duty describe the range of the work, where covering some is normal and should read as partial. The gap detector still judges each activity as its own part, with no cap on parts, so the verdict names which activities are shown and which are open.
- **Ranker:** finds the role statement sentences by what they say, never by position, and lists their key items in a few words of the JD's terms, each with its line; C6 checks every `role-statement` quote sits on one of those lines. Short items replaced copied sentences and the separate "Delivers or owns" line (user, 2026-11-12, Summit APP-023: the section copied two JD paragraphs that the hiring-manager also reads in `jd.md`; its purpose is to bring out the key items). Key items come clause by clause: every role and verb the statement gives the role (means included, e.g. "leverages AI"), each opening with that role or verb, a restatement merged citing both lines; a purpose stated for the role or several functions as its own item ("supports portfolio growth"), a purpose tied to one function dropped; what the role uses kept as one item however many tools it names; any other item over several objects (role, verb or purpose) split by distinct area, facets of one area kept together; how-clauses, partners, scope and examples are not items. An item no row carries makes no need (user, 2026-11-11, Summit APP-023: runs 3 to 5 each tuned one rule and drifted from his target list; he supplied the 14-item target and asked for the rule that produces it. Superseded the one-function keep-a-word rule, which dropped L24's Veeva sub-items, the means and the purpose items; cv-persuasion 11a has the CV writer start from each item as a core function). The lead-or-do line is an answer plus what is led (`leads | does | both[, mainly leading|doing]; what:`), checked by C6. What is led is the JD's own object (a team, initiatives, change, a rollout); leading work is not managing people, and the answer never lifts a need, so leading people ranks by its signals like any other (user, 2026-11-12: "whom" and step 5's "leading people should be near the top" read every lead as people management; Medtronic recorded "whom: none" for a role leading a platform evaluation). The script places Qualifications and Not ranked rows by kind. The ranker reads only research.md's Company section (`dispatch_prompt.py` slices it). The ranker judges `role-statement` only; `role_classify_assemble.py needs` writes `repetition N` (distinct JD sections of the need's rows) and `space N` (words in the distinct JD clauses holding them, so rows split from one clause count it once), and sorts needs by role-statement, repetition, space, the ranker's order breaking a full tie. 2026-11-11, Medtronic: the ranker counted 4 sections for a need whose rows sat in 3, and judged space on a need whose lead came from one CDISC clause split into three rows.
- **Leadership needs split by activity, never by label** (user, 2026-11-12, Acadia APP-025: rows 43 and 45 merged under "leading people is one need, however worded"). Leading people is directing the work of the role's own team, employees or in-house FSP staff alike; line, operational, functional and matrix labels are one need. Oversight of a vendor, partner or staff the role does not lead is its own need, naming who is overseen. Training and mentoring are their own need unless tied to the role's own team. Rules in `rules/jd-requirement-kinds.md`.
- **Role statement: role-wide purposes and what a deliverable supports** (user, 2026-11-12, Jazz APP-028 target list). A role-wide purpose at the end of a how-clause is an item and the how-clause drops ("drives data-informed decision-making"). What a deliverable supports names what it is: it stays in the item and splits by area (interactive tools for medical monitoring, safety, patient profiling vs study surveillance and operational oversight). What one deliverable achieves ("that enable ...", "to improve ...") is an outcome, not a role statement item, because each item becomes a top need (Summit run 10 split "develops scalable analytics capabilities and operational systems" by its outcomes).
- **Outcomes line in jd_needs.md** (user, 2026-11-12). The ranker lists outcomes on their own `- Outcomes:` job line (each with its line, or `none`), never as items or needs. A separate list, not nested under its function: nesting reads as "find this outcome in this function's work", and a similar outcome from other work beats listing nothing. The line number keeps the soft link. The CV writer treats each outcome as a theme met by evidence from any function. Before this, outcomes reached no CV writer: only the hiring-manager gets `jd.md`.
- **Role research is outside calibration only** (user, 2026-11-12, replacement audit). Role research keeps what the JD cannot give (sector meaning of the title, sibling postings, pay bands, title inflation) and no longer restates or judges the JD's scope. The axis classifier reads `jd_needs.md` and weighs that calibration against the Role statement and lead-or-do line. Order unchanged: moving role research after the ranker would split role-intake's parallel research for one line; the ranker reads only the Company section (to spot mission and values boilerplate).
- **Downstream steps take what the job needs from `jd_needs.md`** (user, 2026-11-12, replacement audit of 21 overlaps). Priority, the summary thesis, scope bars, what the seat owns, lead-or-do and what to lead with now come from the role statement, lead-or-do line and need rank: hiring-manager (raw JD only for extraction misses), career-strategist (reads `jd_needs.md`), cv-architect thesis, `cv-structure.md` summary and arc trigger, gap-analysis partial weighting and Phase 2 Employment condition rows, gap-detector role context (`gap_context.py` adds the job section), both prep skills and `templates/interview_prep.md` (audience rule files adjust the lead). Kept as is: Core Competencies zoning by orientation, presence gates on optional CV sections, the detector's per-row contributor bar, gap themes (grouped by cause, not function). Subheadings by need: `cv_persuasion_plan.md` 7a. Career brief: noted for when it is built.
- **Retrieval:** the scorer judges evidence strength only, never sees Demand, and names the rows each entry matches; `retrieval_apply.py` maps them to needs in a Needs column.
- **Gap analysis:** per-row verdicts, reported in need rank order with a coverage row per need. A role verb below leading ("support", "assist", "contribute to", "participate in") sets a contributor bar: taking part in the activity is direct evidence (user, 2026-11-11, on Medtronic row 17; the JD used "Knowledge of" where it meant knowledge, so "support" means doing the work, not knowing about it). The row keeps its full weight; only the evidence bar changes. A **core** row is a required row in a need with the `role-statement` signal, or a Qualification; only unmet core rows count toward the label (Unmet Core Requirements) and must be named in a condition (G14). Other open rows are listed under their need.
- **CV selection (interim, cv-structure.md):** required core rows each keep one cited entry before any row gets a second; other needs follow by rank. The CV rebuild (`design/cv_persuasion_plan.md`) revisits selection whole.

Refs: `requirements-in-jd-needs-2026-11`, `requirement-kinds-2026-11`, GitHub #89, #88.

#### jd-headings-marked-2026-11
Which lines of `jd.md` are headings is decided once, by the user, in role-intake Phase 5, and carried forward as a `## ` mark that `jd_headings.py --write` puts on each confirmed heading. `jd_sentences.py` takes only marked lines as headings; every other line is JD text (user, 2026-11-24).
- Why: `jd_sentences.py` re-guessed headings from line shape (8 words or fewer, no full stop), so short unbulleted requirement lines ("PMP certification preferred") were taken as headings and silently dropped. Heading detection needs judgment the plain text cannot carry (the posting's bold or size); the confirmation already existed but was discarded after the line breaks were placed.
- Mark in `jd.md`, not a separate list file: a list file is a second place holding the decision, and the two can disagree.
- The level is confirmed too: `## ` for a section, `### ` for a subheading (user, 2026-11-24). `jd_sentences.py` had nested every heading ending in ':' under the one above, and many postings put a colon on top-level headings, so "Requirements:" or "DIMENSIONS AND ASPECTS:" filed whole sections under an unrelated parent.
- Added headings (user, 2026-11-24): text with no heading of its own (pay, EEO statement, company intro, contact details) falls under the unrelated heading above it, which marking cannot fix. Phase 5 suggests a generic heading and the user accepts or declines; it goes in as its own line `## [added] <heading>`, the one change that adds words, tagged so it is visibly not from the posting and the word check skips it. New applications only: it shifts later line numbers, which later steps cite, so `jd_headings.py` refuses it once the session log exists.
- Hard-wrapped JDs (user, 2026-11-24): `assemble.py ingest` rejoins a sentence broken across lines when the next line opens in lower case (`ingest/jd_unwrap.py`, line breaks only), so every reader of `jd.md` sees whole sentences, and it runs before anything cites a line number. Not in `jd_sentences.py`: that fixes only role-extract's units, while the research and hiring-manager agents read raw `jd.md`. A continuation opening in upper case is left for Phase 5 to point out.
- Headings are confirmed after ingest, on `jd.md` itself, and before the session log (user, 2026-11-24): new applications and fixes follow one procedure, and a run stopped before the headings has no session log, so the resume check reruns them; re-marking changes nothing. Cost: `jd.md` is no longer word for word; `jd_headings.py` checks words unchanged with marks removed. A `jd.md` saved before 2026-11-24 has no marks and reads as having no headings until re-marked (role-intake *Fixes*).

#### jd-marking-pass-2026-11
Before any parse, role-extract marks each unit of `jd_sentences.md` keep, condition (employment condition) or boilerplate, and marked units move to an appendix of that file, so the parse and later steps see only units that feed retrieval, gap analysis and CV writing (user, 2026-11-26). Nothing is deleted.
- Why: boilerplate and employment conditions sent through the spaCy probe came out as activities (probe error group 4, 2026-11-25).
- One agent per JD (`jd-marker`), judging one sentence at a time by its purpose; the steps live only in the agent file. Employment condition is asked before boilerplate, so a pay sentence that mentions the law is a condition. Unsure means keep. The Company section of `research.md` is its only other input, to recognize the company's mission and values wording.
- Definitions written so they include only what they mean, not lists of what they exclude (user, 2026-11-26): a condition, and boilerplate, is "not an attribute indicating the candidate's ability to succeed in the role" (added to boilerplate after a role's own leadership requirement, a diversity and inclusion mindset, was marked boilerplate, APP-016 S-045; organizational competencies are asked first, so the qualifier never reaches them); boilerplate feelings or beliefs are those "that reflect an attribute or aspect of the company", not those the role asks of a candidate.
- Boilerplate asks about "the company as a whole", not "the company itself" (user, 2026-11-26): the agent marked the role's own team description boilerplate (APP-013 "About The Team"), which carries Scope and Setting.
- Application and contact details (recruiter names and contact details, how to apply, links) are boilerplate (user, 2026-11-26): no category covered them, so the agent guessed (APP-012 recruiter lines kept, APP-028 internal-apply line kept). Names and titles of people listed in the posting are boilerplate too (APP-012 "The Team"): the JD does not say the role reports to them, so any Scope reading is inferred, and the appendix keeps them available. Job title lines stay kept.
- The company's employment practices (how promotions or performance reviews work) are a boilerplate example (user, 2026-11-26; APP-022 S-047, S-048, marked with the invented reason "company policy"). Not worded "company policy": a compliance duty ("Ensure compliance with company policies") would match it. Narrowed to practices "for its current employees" after "employment practices" took in an equivalency statement (APP-014 S-031), which tells gap analysis equivalent experience can meet a stated requirement.
- "Other duties as assigned" is boilerplate (user, 2026-11-26, replacing the 2026-11-25 decision to keep it): it reserves the employer's right to assign work and describes none, so nothing downstream can use it.
- Reason column and no shortcuts (user, 2026-11-26): every answer other than keep carries the step that decided it and the sentence words relied on, and `apply` refuses one without. Why: APP-016 S-045 (a role leadership behaviour) was marked boilerplate twice, on one shared word with a company value; asked to walk the steps, the agent found it had skipped the qualifier and "unsure means keep" and reversed itself. Writing the reason forces the walk; the agent file also forbids deciding by matching words to an example or the Company section. Extended (user, 2026-11-26) to four parts checked by `apply`: about role or company, the purpose, the deciding step with its words, and "sure", written only without doubt. Why: APP-018 S-038 ("Support departmental objectives and strategic initiatives as assigned") was marked twice; asked to walk the steps, the agent said "I had that doubt and still answered boilerplate", the same skipped "unsure means keep" as S-045. Fallback if this does not hold: a second pass re-checking only non-keep answers with the walkthrough questions.
- Neighbouring context (user, 2026-11-26): the heading and the sentences immediately before and after are used only to find the purpose of a sentence with none of its own (a fragment, a number, a name: APP-023 "$190,000 - $237,000 USD" after "This is the pay for this position", APP-013 "Office" under "Environmental Conditions"); never to decide a sentence whose own words state its purpose, so a requirement beside company promotion is not swept up with it.
- Step 2 opens by deciding whether the sentence is about the role or the company as a whole (user, 2026-11-26): a role's opening line ("This is an opportunity to help a world-class specialty CRO bring its deep scientific expertise to new customers and new markets", APP-022 S-001) flipped to boilerplate in three of four runs on its promotional words, though it states what the role exists to achieve.
- A sentence mixing a company-cause feeling with candidate attributes is keep (user, 2026-11-26; BeOne "we look for ... highly motivated, collaborative, and most importantly, share our passionate interest in fighting cancer", split boilerplate/keep across runs). The qualifier and "unsure means keep" decide it; a rule for "what the company looks for in all candidates" would sweep in real requirements.
- `jd_marks.py prefill` writes every Unit ID with a blank answer, so the agent cannot drop, repeat or mistype one; `apply` refuses blanks, unknown answers and changed IDs, then rewrites `jd_sentences.md` from `jd.md`. Keep rows are kept as proof every unit was judged.
- Appendix, not inline tags: the main body is free of noise for every reader, and no tag needs parsing. Marked units keep ID and line, not their heading; the line points back to `jd.md` and nothing downstream reads the heading. Two groups, since employment conditions still reach gap analysis's eligibility check.
- `jd_sentences.md` became an outline (`- <Unit ID> (L<line>) <text>` under `##`/`###` headings) at the same time; the layout may change once the split and tagging steps are designed.
- Organizational competencies (user, 2026-11-26): a competency list the JD states applies to all employees (BeOne's twelve global competencies, APP-009 and APP-019) is its own mark, `organizational`, asked after condition and before boilerplate. It is not boilerplate (competencies are required of the candidate, not values wording) and not worth parsing (not specific to the role); its own appendix group keeps it available to CV writing as thematic material. The agent reads the section heading and the list's lead-in for this question only, since a bare list item reads like a role requirement. A section counts only when its heading names the list as company-wide ("Global Competencies"), not a plain "Competencies" (user, 2026-11-26: the agent read "labeled as such" as "labeled as competencies" and marked Otsuka's block, APP-026). "A catch-all line that assigns unspecified other duties" is now an example in the boilerplate step (first worded "other duties or responsibilities as assigned", which matched a named duty ending "as assigned", APP-018 S-038); recorded as decided but left out of the agent file, it came back kept in 2 of 3 applications. The lead-in sentence goes with the list (user, 2026-11-26): it was organizational in one BeOne run and boilerplate in two; it is the evidence the list is organization-level, and the values it names are CV theme material. Bullet runs are not joined into one unit: joining would merge real requirement lists and bring back shape guessing.

(Amended by `jd-marker-decision-tree-2026-11`: the steps are now a decision tree; the BeOne "we look for" line and APP-022 S-001 are boilerplate; context is read for any question a sentence's own words cannot answer.)

#### jd-marker-decision-tree-2026-11
The jd-marker's prose steps are replaced by a yes/no decision tree (N1 to N7, N3a, N4b, N5b) in `.claude/agents/jd-marker.md`. The agent walks it for each unit and writes the deciding question and the quoted words it relied on as the Reason; `jd_marks.py apply` checks both. Final as v9 (user, 2026-11-30).
- Why: the prose steps drifted run to run (v7 averaged 9 training and 11 unseen errors per run). A tree fixes the order of the questions, so a sentence takes the same path each run.
- Test: answer keys for the 26 applications (`temp/jd_marker_test/eval/key.txt`) and for 10 JDs not used for tuning before v8 (`key_ut.txt`, JDs in `temp/jd_marker_test/`). Target 99% on each set separately, over three runs, since about 3 errors per run are run-to-run noise. v9: training 3, 8 and 5 wrong of 1,194; unseen 2, 2 and 2 of 521. The unseen errors shaped the v9 fixes, so the unseen rate overstates new JDs.
- User rules carried into the tree: pay or benefits text is always condition, including pay philosophy, benefit links and a line that refers back to pay text; a LinkedIn tag is read by what its code means (#LI-Remote is a location condition); the legal right to work in the country is condition; label lines ("Preferred:", "Responsibilities will include:") stay keep; a line that only points elsewhere ("Please see below for the required qualifications...") is boilerplate; there is no "unsure" answer, an unsure walk ends at keep.
- Company culture and recruiting lines (user, 2026-11-30): a line describing the company, its people, its values or its culture, or inviting people to join, is not a requirement of the job (N3); it ends at boilerplate unless a heading or an earlier line names a company-wide list (N4b, N5b). "We look for / recruit people who..." lines are boilerplate: company-wide, not about this role (BeOne APP-009/019/027 "When considering candidates, we look for...", Faro APP-020 S-005, Gilead APP-011 S-006, Disc UT-09 S-042). Supersedes the 2026-11-26 rule that kept the BeOne line.
- APP-022 S-001 ("This is an opportunity to help a world-class specialty Contract Research Organization...") is boilerplate (user, 2026-11-30), superseding the 2026-11-26 decision to keep it.
- Neighbouring context widened: the heading and the lines just before and after are read for N4b, N5b, a fragment, or any question the sentence's own words cannot answer. A Reason decided by context names the line (`context:`).
- Organizational stays narrow: a list whose heading or an earlier line says it applies to all employees. Widening it to every quality, value or way of working of the company's people, so the CV writer finds them in one place, was tried and rejected (v10a, 2026-11-30: 27 errors in one run against v9's 5 to 10). Two lines proved fuzzy: people versus workplace (organizational versus boilerplate), and company-wide versus role lists in qualification sections (organizational versus keep, e.g. Otsuka APP-026 "Competencies"). The CV writer's need to find company values stays open.
- Accepted residual errors: N3a ("Does it assign work without saying what the work is?") catches vague but named duties (APP-018 S-038, UT-08 S-019); the BeOne "we look for" line is mostly kept.
- The tree does not use the Company section of `research.md`, so the agent no longer receives it (2026-11-30); its dispatch passes only `jd_sentences.md` and `jd_marks.md`.

Refs: `jd-marking-pass-2026-11`.

### gap-analysis

(The skill formerly referenced as `role_evaluation` in pre-build design notes is named `gap-analysis` as built. The old slug `gap-analysis-cluster-derivation` is retained below as a deferred presentation enhancement; v1 of the built skill renders requirements in CR-NNN order rather than cluster-grouped.)

#### gap-analysis-work-state-coverage-2026-11
`gap_analysis.md` carries a `## Work-State Coverage` section (between Partial-Match Cases and CV Notes): per work-state value the role is classified with, the inventory entries tagged with it exactly, or "no entry matches exactly" plus the adjacent work-states carrying it and a flag that the interview will probe it. Computed deterministically by `gap_assemble.py` through retrieval's own inventory parser and adjacency lookup, so the counts match what retrieval scores. Work-state only for now, the axis with a demonstrated silent case (GitHub #53; three pivot roles never surfaced the axis). Built only after the #52 re-tag, because the old tags would have reported a false "none" (EX-042 vs Fortrea's post-merger-integration). Gap analyses written before 2026-11-05 lack the section and fail `gap_qc.py`'s section check if re-checked.

#### gap-analysis-architecture-2026-05
Built artifact-producing skill running after retrieval; stopping point for the user's pursue / don't-pursue decision; handoff for downstream CV creation, interview prep, and career brief.

**Pipeline position.** role-intake -> retrieval -> **gap-analysis** -> [cv_targeted | interview_prep | career-brief]. Gap analysis reads `research.md` (critical requirements + role/company/industry context), `retrieval.md` (per-entry scored signals), the session log's axis classification, and the user-info eligibility sections. It writes `gap_analysis.md` to the application folder, appends a `## Gap Analysis` section to the session log, and appends per-closure entries to a cross-application staging file at `personal/profile/profile_updates_pending.md`.

**Unit.** One record per critical requirement (CR-NNN assigned in the order requirements appear in role-intake's list). Each carries a status from the locked taxonomy: `covered`, `closed`, `language-shift`, `partial-match`, `interview-deferred`, `unresolved`. Status `closed` applies when the user provided clarifying information during the Phase 4 loop that resolved an initial gap; the new information is queued for the staging file. Status `partial-match` applies when genuine transferable experience exists but a real gap remains underneath; the CV cites the transferable experience without overclaiming.

**Phases (high level).** 0 intro; 1 load context; 2 eligibility / fit-signal check (work auth, geographic prefs, exclusions; flags surface for user override / stop, no automatic short-circuit); 3 gap detection via `gap-detector` sub-agent (arc-first per `arc-composition-for-high-impact-roles`, then entry-level); 4 interactive closure loop (categorize-first walk-evidence-items shape; new info captured to staging buffer); 5 gap themes + recommendation (de-emphasize identification removed by `de-emphasize-step-removed-2026-10`); 6 assemble outputs (gap_analysis.md via `scripts/gap_assemble.py`, staging entries via `scripts/staging_append.py`, session log section via `scripts/session_log.py`); 7 QC via `qc-gap-analysis` sub-agent (loop cap 3); 8 user decision + handoff (on yes, prompt to run the separate profile-update skill now or defer; on no, record the `not-pursued` outcome on the session log via the `## Closed` section and wipe scratch).

**Coverage picture replaces the fit score (2026-11-05, GitHub #59).** The percentage and its weights and credits are removed. It read optimistic because `language-shift` earned the same credit as `covered` (APP-020: 89.2% at 1.0 credit, 62.2% at 0.0), and no constant can fix that, because whether a translation lands depends on who reads it. It also answered the wrong question: the value of the analysis is how the role maps to the candidate's experience. The artifact now leads with a script-computed table of requirement counts by type and status, then per-run gap themes. Keeping a demoted score was rejected: it would keep constants with no defensible value. Graded language shift was rejected: the theme kind carries the reader question without a new status. Separately tracked: count of unmet must-haves (must-haves with status interview-deferred or unresolved).

**Gap themes.** Per-run judgment in the main skill. Every language-shift, partial-match, interview-deferred, and unresolved requirement sits in exactly one theme, with one kind: `reader-dependent`, `reader-independent`, `structural`, or `strong-ground`. The split tells the user what to prepare unconditionally and what the company's reading decides.

**Recommendation.** LLM judgment in main skill from the coverage picture, gap themes, unmet must-haves count, and eligibility flag outcomes. Three labels: `Proceed`, `Proceed with caution`, `Do not pursue` + a 1-2 sentence rationale + at least one `Depends on` condition specific enough to confirm or rule out at a screen (GitHub #59). Every must-have left partial, deferred, or unresolved is named by its CR-NNN in a condition, enforced by `gap_qc.py` G14 (APP-028: conditions covered one of two partial must-haves and QC passed). Eligibility lines take one of four fixed endings, enforced by `gap_assemble.py` and G15: `confirmed`, `open` (the JD does not state it, so ask at the screen), `override`, `stop`. Before this an open question could only read as "Confirmed, no conflict." The scripts prove a must-have is named and an ending is on the list, not that the condition is good or the ending is true; the judgment agent keeps that. A user `stop` on an eligibility flag exits the skill before this point.

**Outputs.** `gap_analysis.md` (current-state, re-runs overwrite) carries header + sections (Coverage Picture, Gap Themes, Recommendation, Eligibility Flags, Requirements, Language-Shift Cases, Partial-Match Cases, Work-State Coverage, CV Notes; optional sections — Eligibility Flags, Language-Shift Cases, Partial-Match Cases, CV Notes — render `_(none)_` when empty). The De-emphasize section was removed by `de-emphasize-step-removed-2026-10`. Session log `## Gap Analysis` section is a pointer + headline: run date, gap_analysis.md path, recommendation, QC verdict. Detail lives in the artifact; the session log does not mirror it. Staging file accumulates `PU-NNN` entries cross-application; processing into inventory / narratives / positioning is the job of a separate profile-update skill (TBD name; out of scope for the gap-analysis build).

**Staging-file discipline.** New information captured to the staging file is concise structured context for correct downstream insertion, not copy-paste content. The profile-update skill adapts captured material to each target doc's conventions; gap-analysis does not write directly into inventory / narratives / positioning. Per the `respect-profile-doc-conventions` feedback memory.

**QC.** Split per the standard mechanical-script + judgment-agent pattern (2026-07-14; the original agent-only QC predated the pattern and did all checks via LLM full-reads of the profile corpus per iteration). `scripts/gap_qc.py` owns the mechanical checks G1-G11 (structure, header/session-log fields, requirement coverage, status taxonomy, Notes presence, closure linkage, ID existence, fit math, mirroring, label set); `qc-gap-analysis` slims to judgment only (Notes substance, case-section usability) and reads just the artifact. Loops up to 3 iterations with per-finding route-back; on bounded-loop failure the artifact ships provisional with findings surfaced in Phase 8 per `artifact-skill-qc-internal`. Closure-ref presence anchors on the skill-passed `--appended-pu` list because eligibility-attestation closures legitimately stage nothing.

**Interface amendments (2026-06-02):**
- *Gap-detector compact output:* `gap-detector` returns a compact shape for `covered` requirements (`requirement_id` + `verdict` + flat evidence ID list; no text, type, or reasoning) and a full shape only for `gap` and `language-shift`. Reduces sub-agent output volume proportionally to the covered/total ratio (15/19 covered on APP-006 = ~80% payload reduction).
- *Assembler reads research.md:* `scripts/gap_assemble.py` accepts `--research-file` and reads requirement text and type directly from `research.md`'s `## Critical Requirements` table. The requirements JSON the dispatching skill passes carries only per-run decisions (`status`, `evidence`, `notes`, `language_shift`, `closure_ref`); static fields are not echoed through the LLM.

**Interface amendments (2026-06-04):**
- *CV Notes section + capture:* Phase 4 gains Step 4f, which asks the user for general, cross-CV framing guidance not tied to any single requirement (empty if none). It is written to `gap_analysis.md`'s `## CV Notes` section via `--cv-notes-file` and consumed by the cv-architect as a standing constraint before drafting.
- *Phase 6 reorder for closure refs:* staging append (PU-NNN assignment) now runs before artifact assembly. The assigned `PU-NNN` is injected as `closure_ref` into the requirements records before rendering, so the `Closure ref: PU-NNN` pointer resolves to a real id rather than being written before the id exists.
- *Dual-format requirements parser:* `gap_assemble.py` reads `## Critical Requirements` as either the `| # | Text | Type | Source |` table (current `critical-requirements-extractor` output) or the legacy `- Text:/Type:/Source:` bullet list (older research.md files).

Refs: `role-evaluation-and-cv-targeted-separate` (gap analysis as stopping point and handoff artifact), `arc-composition-for-high-impact-roles` (arc-first rule in Phase 3), `retrieval-architecture-2026-05` (gap analysis as downstream consumer of the manifest; raw signals not pre-tiered), `role-intake-critical-requirements-extraction-2026-05` (Type drives severity / coverage credit), `gap-analysis-schema` (deferral resolved here), `respect-profile-doc-conventions` (staging-file discipline).

#### gap-analysis-cluster-derivation
Gap analysis clusters are distinct competency domains, where a domain is a coherent area of professional capability the JD is independently evaluating. Two JD requirements belong in the same cluster when a hiring panel would assess them as part of the same underlying skill set. Cluster count emerges from this grouping; no target range is prescribed.

Prior rule specified "identify the main 3-5 clusters." That was an arbitrary constraint that under-served packed JDs where the competency landscape genuinely spans more domains. A JD with 8 distinct competency domains requires 8 clusters; forcing consolidation to 5 either loses a domain or creates artificially bundled clusters that obscure gaps.

Practical guard: if the analysis produces more than 9-10 clusters, some are likely too granular and should be consolidated. Fewer than 3 clusters suggests the JD has not been read with sufficient granularity.

Derivation process: read the JD; identify distinct competency domains; group related requirements under each domain. The grouping should reflect how a hiring panel thinks about the role's requirements, not the JD's section headings.

**Status (2026-05-27):** Not used in `gap-analysis-architecture-2026-05` v1. The built skill renders requirements in CR-NNN order rather than cluster-grouped; clusters remain a deferred presentation enhancement that the Requirements section's rendering could adopt later without changing the underlying unit (per-requirement record).

Refs: `role-evaluation-and-cv-targeted-separate`, `arc-composition-for-high-impact-roles`, `gap-analysis-architecture-2026-05`.

#### gap-verdicts-from-checked-claims-2026-11
The gap-detector answers each part of a requirement with proof and sets no verdict; `gap_verdicts.py` checks each quote and absence claim, then derives the verdict (GitHub #72). Silence is its own answer and never a gap. One weak part must not sink a requirement, because job descriptions list far more than any one candidate holds, so `partial` is a normal outcome: it names what is shown and open, and the recommendation weighs whether the open part matters to the role, never how many there are. Evidence: on APP-023 the old format repeated the 'eTMF only' claim and read silence as a gap, and the new one did neither. The cut-offs come from one run and are provisional. Running the detector twice was not adopted: two old-format runs differed on 2 of 45.

#### gap-evidence-profile-order-2026-11
The gap-detector's evidence files lay entries out in profile order: inventory entries under their `## ` section, `### RL-NNN` role and `--- <label>` topic-group lines (restated at the top of any file that starts mid-group), then narratives. Replaces retrieval-score order with no labels (in place since the 2026-10-27 switch to evidence files).

- **Why.** Gap analysis needs one experience that meets a requirement, seen whole. The atomic inventory (`ex-topic-groups-2026-10`) splits one experience across neighbouring entries in a topic group; score order scattered them. On APP-027 the detector called CR-023 a gap while an independent audit found its pieces (EX-233, EX-217, EX-245, EX-276) unread as a set.
- **Not requirement-grouped.** Pulling evidence per requirement across roles is breadth, which the CV needs and gap analysis does not; that is issue #81, which should reuse this grouping inside each requirement.
- **Caveat.** Detector verdicts already vary between runs on identical inputs (#72), so a before/after comparison on one run cannot attribute every verdict change to the layout.

Refs: `ex-topic-groups-2026-10`, `gap-analysis-architecture-2026-05`, issues #72, #81.

### cv-content

(Skill name locked 2026-05-29 as **cv-targeted** (siblings: cv-general, cv-render); see `cv-targeted-name-and-structure-2026-05`. The `### cv-content` slugs below retain that prefix pending the step-c reference sweep. Pipeline: role-intake -> retrieval -> gap-analysis -> **cv-targeted**. Produces `cv_content.md` (text only); .docx rendering is the separate cv-render skill, out of scope.)

#### cv-content-structure-decisions-2026-05
Structural decisions for the CV-content skill, set 2026-05 from a literature review (`temp/cv_research.md`) reconciled against the legacy archetypes. Design-only; build-time content (exact line caps, Core Competencies counts, full writing rules) deferred to the structure rule file and skill.

**Structural-layer home.** The cross-cutting CV skeleton lives in a new content-structure rule file (working name `rules/cv/cv-structure.md`), consumed by the skill like the axis files. It owns section order, per-section content rules, Core Competencies counts/zoning, summary structure, the CCAR bullet structure, impact-type preference order, acronym-expansion rule, and calibration examples. Rejected: embedding in SKILL.md (bloats the skill, not reusable, breaks rules-as-data vs skills-as-procedure); a format/content hybrid (section order is expressed by the content skill, not the visual spec). `format_spec.md` stays scoped to .docx rendering; its dangling "section order set by archetype" pointer is corrected at build. Reversibility: two-way door.

**Section structure - two bands.** Evidence band (top): Professional Summary -> Core Competencies -> Professional Experience -> relevance-gated work-output sections. Credentials tail: Education -> Certifications & Training -> Technical Proficiencies (last). Work-output section class = Selected Projects, Publications, Research (extensible to Patents, Presentations): one relevance-gated class sharing the purpose of demonstrated output beyond the job history, placed in the evidence band (deliberate deviation from the academic-CV convention of tailing publications, justified because on a targeted industry CV these read as work product, not credentials). Section order is "two bands with relevance-gated members," not one frozen list, absorbing the literature point that some sections move or drop by profile.

**Selected Projects gating.** Relevance-gated, not existence-gated (supersedes the legacy archetype "include whenever project entries exist"). Include when relevant project entries add signal for the target role (judged by the retrieval / gap-analysis signal). Pure leadership roles default to omit unless a project demonstrably evidences a role requirement.

**Page-length targets.** Senior IC: target 2 pp, up to 3 for deep histories. Leadership: target 2-3 pp, hard ceiling 3 pp. 4+ pp: flagged exception only (genuine academic CV, federal/SES, publication-heavy scientist). Governing principle: length follows relevance-prioritized content within the ceiling - never pad to fill, never drop genuinely high-relevance content to hit a lower count. Recalibrated down from the legacy 2-3 IC / 4-5 leadership targets, which the literature placed in academic-CV territory.

**Professional summary length.** Guideline, not a hard rule (supersedes legacy "3-4 sentences only"): default 3-4 sentences; IC 2-4; leadership up to ~6 when scope genuinely requires; no-pad.

**Line-economy principle.** The binding constraint on every section is vertical real estate (lines); sentence and item counts are proxies that fail when a unit runs long (a 5-sentence summary at 3-4 lines each consumes ~half a page). Section real-estate budgets enforce the page ceiling; the summary carries a line cap alongside its sentence guideline, same discipline as the bullet line-limits (2 lines target, 3 max). Exact line caps are build-time writing-rule detail.

**Experience density.** The within-threshold / >10-year treatment of roles (Professional Experience vs Earlier Professional Roles; full-bullets vs summary-bullet vs Company|Title|Dates) is governed by `cv-section-structure-professional-vs-earlier-roles`, extended there with the relevance-source binding. Not duplicated here.

Refs: `cv-section-structure-professional-vs-earlier-roles`, `cv-format-spec-from-axes`, `cv-targeted-content-rules-from-axes`, `format-spec-cv-boundary`, `role-evaluation-and-cv-targeted-separate`, `retrieval-architecture-2026-05`, `dont-anchor-on-stale-specs`. Source: `temp/cv_research.md`.

#### cv-content-agent-architecture-2026-05
Engine for the CV-content skill. Single-writer, file-anchored, subagent-based to protect the main context window across multi-round revision (the project's founding failure mode: a near-full context produced unusable CV output in prior sessions).

**Roster.**
- **Drafter** (subagent; renamed from the working "axes agent" because it does more than apply axes). The sole writer. Composes the CV content by applying the axes + the structure file to the inventory / retrieval manifest / gap-analysis / role-intake critical-requirements. Owns adjacency translation (transferable-experience content). Applies all fixes across rounds. Fresh invocation per round, anchored by on-disk state (below), so it never re-derives cold and never holds the whole inventory.
- **Career-development expert** (subagent; reviewer). Reviews writing craft and best practice (impact-first quantified bullets, CCAR, summary quality, ATS/screening soundness, line economy). Owns gap framing (employment-history gaps via tenure-as-years / career-break labeling; phrasing of partial requirement coverage). Returns structured findings, not rewrites.
- **Hiring manager** (subagent; reviewer). Reviews from the employer's seat: are the JD's critical requirements visibly addressed, would this earn an interview. Owns experience-to-requirement shortfall review and transferable-experience clarity judgment. Returns structured findings, not rewrites.
- **QC** (subagent). Verifies the draft including traceability (each citation supports its text, no fabrication) and structural / length compliance. Scope detailed at the step-5 decision.
- **Orchestrator** = the main skill, kept thin: holds only file paths, compact structured findings lists, and loop state; passes the draft by path; never carries the heavy content.

**Single-writer rule.** Only the Drafter edits text. Reviewers and QC return findings; the Drafter applies them. Primary drift control.

**Traceability.** First-class Drafter responsibility via per-unit source citation: every bullet, summary claim, and competency carries the inventory entry ID (EX/PR/RL) it derives from, attached at write time. Drafter self-verifies; QC verifies independently. Fallback if the Drafter is overloaded: move verification (not citation) to the hiring manager, whose employer lens naturally checks that claims are real and defensible; verification returns findings, the Drafter still applies fixes.

**On-disk state (what makes stateless-per-round drafting safe).**
- Cited draft (working file): CV content with per-unit source citations.
- Drafting plan: chosen orientation/level framing, page-budget allocation per section, and the entries held back for a bad signal (per `de-emphasize-step-removed-2026-10`). Persisted so a fresh Drafter invocation maintains global coherence (does not blow the page ceiling or reintroduce held-back content) without a long-lived context.

State lives in files, not in any context window, so the orchestrator's footprint stays roughly constant regardless of round count.

Rejected: Drafter as the main skill loop (Option 1). Its only distinctive property was a persistent writing context, but the anti-drift anchor is the per-unit citation (which works identically for a fresh subagent reading the cited draft), and a main loop accumulating inputs + successive drafts + findings across QC-fail rounds reproduces the near-full-window failure that yields unusable output.

Refs: `cv-content-structure-decisions-2026-05`, `cv-section-structure-professional-vs-earlier-roles` (traceability constraint), `gap-analysis-architecture-2026-05` (de-emphasize list + critical requirements as inputs), `retrieval-architecture-2026-05` (manifest pre-narrows the inventory). QC scope at the step-5 decision.

#### cv-content-collaboration-mechanism-2026-05
Loop and conflict-arbitration for the CV-content engine (`cv-content-agent-architecture-2026-05`).

**Loop topology.** (1) Drafter produces v1 (cited draft + drafting plan on disk). (2) Review round: career-dev expert + hiring manager review the current draft in parallel, returning structured findings tagged material vs nit. (3) Drafter reconciles and revises in place. (4) Repeat 2-3 until both reviewers return no material findings (converged) or a review-round cap of 3 is hit. (5) QC gate runs last; on QC fail the Drafter fixes and QC re-checks, capped at 3; on bounded-loop failure the artifact ships provisional with findings surfaced (per `artifact-skill-qc-internal`). Reviewers never communicate directly; the Drafter is the single reconciliation point (preserves single-writer drift control). Context-safe: the reviewers run in their own bounded contexts and the Drafter revises from on-disk state, so the orchestrator accumulates only compact findings + a loop counter, and round count does not clog the window. **Amended 2026-07-15 (persistent advisors):** reviewers originally spawned fresh each round, forcing every reviewer to re-read its full source set every round (~576KB across the three per round on APP-015; the dominant token cost of the skill). Evidence from APP-015/APP-016: rounds 2-3 contributions were derivable from the draft alone, so the re-reads bought nothing after round 1. Now the three advisors spawn once on round 1 and are continued (SendMessage) on later rounds, re-reading only the revised cv_content.md; a cross-session resume re-spawns fresh. Reviewer isolation (no direct communication; Drafter as single reconciliation point) is unchanged.

**Conflict arbitration.** The Drafter arbitrates (it is the single writer and holds the structure rules + drafting plan). Most apparent conflicts are layer conflicts, not true conflicts: the hiring manager owns *what* (content included/emphasized for coverage and relevance), the career-dev expert owns *how* it is expressed (impact-first, quantification, line economy, ATS-readability); these compose. Precedence for genuine conflicts, in order: (1) hard constraints (traceability/no-fabrication, page ceiling, structure-file invariants) beat both reviewers; (2) apply the what/how layer split; (3) same-lever conflicts (typically coverage-vs-length at the ceiling) resolve by the relevance-prioritized / no-pad principle from `cv-content-structure-decisions-2026-05`; (4) residual irreducible substance conflict: coverage / employer-relevance (hiring manager) outranks craft preference (career-dev), since an unaddressed requirement is a harder failure than a less-polished CV. The Drafter logs each non-trivial arbitration call in the drafting plan (auditable; later rounds do not re-litigate). No mid-loop user escalation; a high-stakes judgment call is noted in the output rationale instead.

Refs: `cv-content-agent-architecture-2026-05`, `cv-content-structure-decisions-2026-05`, `gap-analysis-architecture-2026-05` (capped-QC-loop + provisional-ship precedent), `artifact-skill-qc-internal` (memory).

#### cv-content-qc-scope-2026-05
QC for the CV-content skill is the correctness / integrity gate, not a third opinion on quality (the reviewers own judgment: career-dev = craft, hiring manager = fit/coverage). Split per the repo's deterministic-script / judgment-agent principle.

**Mechanical check (deterministic script, no LLM).** Citation presence on every content unit (bullet, summary claim, competency); format rules (no em dashes in product text, acronym-expansion-on-first-use where determinable, bullet line-count limits, summary line cap); structure (section order + two-band placement valid, relevance-gated sections present/absent per rules, required sections present); internal consistency (dates / tenure coherent, no duplicate entries).

**QC agent (judgment, narrow).** The one check a script cannot do: does each cited inventory entry actually support its claim text (semantic traceability; no fabrication, no overstatement beyond source). Reads the draft + only the cited slices, so it stays context-bounded.

Both feed the QC gate; failures route to the Drafter (single writer); capped at 3; bounded-loop failure ships provisional with findings surfaced. The Drafter self-verifies traceability at write and the QC agent verifies it independently: deliberate defense-in-depth on the hard constraint, given a prior session ended over drift.

Out of QC scope (owned elsewhere, not re-checked): craft quality (career-dev reviewer), requirement coverage / fit (hiring-manager reviewer), true page count (docx render skill; QC checks only the line-economy proxies the structure file defines, since markdown has no pagination).

Refs: `cv-content-collaboration-mechanism-2026-05`, `cv-content-agent-architecture-2026-05`, `qc-h2-mechanical-script-check-2026-05` (mechanical-script + judgment-agent split precedent), `artifact-skill-qc-internal` (provisional-ship).

#### cv-content-output-and-length-2026-05
Output artifacts, length verification, and the docx boundary for the CV-content skill.

**Artifacts (application folder).** `cv_content.md` is the sole deliverable handed to the separate docx skill: content organized by section and entry, with each content unit carrying its source inventory ID as a render-invisible HTML-comment marker (e.g. `<!-- src: EX-123 -->`). One file is therefore both the clean handoff (markers invisible in any render) and the durable traceability audit trail; the docx skill ignores the markers. The drafting plan is an internal working file (not handed downstream), retained for audit and resume: chosen orientation/level framing, page-budget allocation, entries held back for a bad signal (per `de-emphasize-step-removed-2026-10`), arbitration log.

**Length verification (Option A).** This skill cannot authoritatively verify rendered length, because markdown has no geometry and even python-docx does not compute wrapping or pagination (only a layout engine does). The skill enforces a conservative geometry-informed estimate as a guard, and the authoritative check happens at the render stage, which measures actual lines/pages and routes violations back to the Drafter to trim (single-writer preserved) before re-rendering, capped.

**Calibration guard constants** (derived 2026-05 from two of the user's real rendered CVs at `temp/CV_padding_spec_estimates*.pdf`, both verified at the documented geometry: US Letter, 1-inch margins, 0.5-inch header/footer, Calibri 11pt body):
- Usable lines per page: ~45 (page 1, with the 18pt name + 10pt contact block) / ~48 (later). Lower bound of observed (48 and 51); lines/page varies with section-header and divider density, not font.
- Characters per line at wrap: ~95 full-width; experience bullets ~85 (nested under within-role sub-headers) to ~95 (flat), so bullet capacity is indent-depth dependent.
- Estimate each unit as ceil(chars / capacity) and sum against the page budget. These are a guard only; exact recalibration happens against a rendered sample once the docx layout is fixed. User accepted residual imprecision and will revisit the estimation method if it underperforms.

**docx boundary.** `cv_content.md` is the only handoff. Visual styling, authoritative pagination / page-count, and reconciling the Earlier Professional Roles styling (the user's actual CVs render those as plain lines, not the blue Calibri-Light / all-caps `SectionHeading` and `Subsection` styles `format_spec.md` documents) belong to the docx stage.

**Success criterion.** The skill produces a `cv_content.md` that is fully traceable (every unit cites a supporting inventory entry, QC-verified), within the page ceiling by the calibrated estimate and render-confirmed, role-tailored per the axes and structure file, and passes QC (or ships provisional with surfaced findings).

Refs: `cv-content-structure-decisions-2026-05`, `cv-content-agent-architecture-2026-05`, `cv-content-collaboration-mechanism-2026-05`, `cv-content-qc-scope-2026-05`, `cv-content-within-entry-layout` (deferral), `format-spec-cv-boundary`.

#### cv-targeted-name-and-structure-2026-05
Skill name locked: **cv-targeted** (provisional was cv-content). Siblings: cv-general (non-targeted), cv-render (docx output); "content vs output" is carried by cv-render's name, not by cv-targeted's.

Step a authored `rules/cv/cv-structure.md` (the structure file from `cv-content-structure-decisions-2026-05` plus the homed deferrals). Resolutions made while authoring:
- **Within-entry layout (resolves `cv-content-within-entry-layout`):** flat by default; thematic subheadings only on recent, accomplishment-heavy senior/leadership roles, labels sourced from critical requirements (CR-NNN, capped 3-6); IC always flat. Bullet capacity ~90-95 chars/line (flat).
- **Arc composition reconciled to flat layout:** synthesis into one higher-level bullet (not nested sub-bullets), only via a backing narrative (ST-NNN); ad-hoc re-assembly of atomic entries disallowed (fabrication risk).
- **New hard rules:** one sentence per bullet; no em dashes (supersedes the legacy header-separator allowance); no AI-tell phrasing, reproduced inline from Wikipedia "Signs of AI writing" rather than via an external rewrite skill (a rewrite pass would break single-writer traceability).
- **Affiliations:** conditional, relevance-gated credentials-tail member (added to the section order).

Post-step-b task logged: reviewer-autonomy reconciliation (deferral `cv-targeted-reviewer-autonomy-reconciliation`).

Refs: `cv-content-structure-decisions-2026-05`, `arc-composition-for-high-impact-roles`, `cv-content-agent-architecture-2026-05`, `cv-targeted-content-rules-from-axes`, `cv-format-spec-from-axes`.

#### cv-section-order-single-source-2026-11
CV section order and the required-section set live once, in the fenced block under `## Section order` in `rules/cv/cv-structure.md`; `cv_qc.py` S1/S2 parse it (`parse_section_order`) instead of holding their own lists. The rule file was chosen over `config.yaml` because the cv-architect already reads it, the same structure-authority pattern as `templates/inventory.md`. Why (GitHub #21): the script copy had drifted (it placed Earlier Professional Roles, which the rule's list omitted, and required sections the rule never named). The block now names Earlier Professional Roles and marks the required sections. Test: `test_cv_section_order_comes_from_the_rule_file`.

#### cv-structure-and-writing-split-2026-11
`rules/cv/cv-structure.md` holds only sections, order, when each appears, line layouts and length (limits, Word measurement, order of cuts). `rules/cv/cv-writing.md` holds how content is chosen and written: claims and citation, selection, summary and Core Competencies content, bullet rules and the writing rules. Voice, verbs and vocabulary stay in the axis files (so "led" lives in `rules/levels/leadership.md`), research stays in `cv-best-practices.md`, and agent files carry role, inputs, steps and return format without restating rules. Why (user, 2026-11-13): the structure file had filled with writing rules, so a failure could not be traced to one owner, and agent files restated rules in their own words and drifted (CCAR and the impact-type order survived in them after the rules changed). Both files keep keyed sections so each step pulls only what it needs. Supersedes the "owns ... the CCAR bullet structure, impact-type preference order" ownership in `cv-content-structure-decisions-2026-05`.

#### cv-tenure-as-years-not-adopted-2026-11
Role headers keep date ranges; no tenure-as-years option (GitHub #20). The evidence (Kristal et al. 2022, recorded in `rules/cv/cv-best-practices.md`) is one UK field study, and it tested replacing date ranges, which the same brief notes can read as evasive and can break ATS date parsing; adding a length next to the dates was never tested. For a senior US candidate whose history has no gap (2026 independent work covers the time since the last employer), the risk outweighs an unproven gain. career-strategist no longer proposes it. Revisit only if a CV must frame a real employment gap.

#### cv-length-measured-in-word-2026-11
cv-targeted measures the CV's real length in Word (`scripts/cv_measure.py`: throwaway .docx built with the cv-render builder, page count and lines past the ceiling read through Word automation) and trims only on that measurement. The character-count estimate (`cv_qc.py` L1) is advisory and never triggers a cut. Trim levers in order: compress by elevation, then drop as a last resort. Word unavailable means "unmeasured" and no cut. Why (GitHub #17): L1 passed CVs that rendered 4 to 9 lines over (APP-014, APP-023, APP-027; the user trimmed each by hand) and once cut a vetted bullet for an estimated 2-line overage (APP-007); and `cv-structure.md` claimed the render stage measured pages, which it never did. Chose measuring over recalibrating the estimate: only Word knows the wrap and pagination, so a recalibrated estimate stays a guess. Verified 2026-11-05: APP-027 measures 7 lines over, the overage the user trimmed by hand. Test: `test_cv_length_is_measured_not_estimated`. Requires pywin32 in the career env. **Writer's side (2026-11-05, GitHub #61):** the writer keeps no page estimate of its own, so L1 is the only estimator and handoff quotes it when Word is unavailable. Citation comments cost no length, so the writer can add a real source id to fix a traceability finding. A measured overage also carries `trim_candidates`, the bullets where the fewest characters save a whole line, tried before elevation. Passing the writer the full line model, as #61 first proposed, was rejected: it would reinstate the self-estimating that #17 removed. A test holds the numbers in `cv-structure.md` to the `cv_qc.py` constants.

#### cv-summary-no-figures-2026-11
The Professional Summary carries no figures except the career span ("25+ years"); impact is rolled up into words ("millions in savings across programs", "eliminated interim-analysis rework") and every figure stays in its owning bullet. Supersedes the summary-headline-metric option in Achievement single-home and the "one to two quantified signature achievements" Summary content rule (GitHub #12). Why, in the user's words: a summary should summarize and not regurgitate details; the rest of the CV holds them, and the model over-supplies numbers. Evidence: his APP-008 hand edit removed the result figures (~60% to 0%, 200+ transfers) and he judged the size figures he kept (30+ team, ~10 studies) should also have gone. Deliberately departs from the practitioner advice recorded in `rules/cv/cv-best-practices.md`. Enforced by `cv_qc.py` S4 (names such as Phase 3, 21 CFR Part 11 and version ids are not figures); test `test_cv_summary_carries_no_figures`. On first run S4 flagged the summaries of the four most recent CVs (APP-024 to APP-027). **Superseded 2026-11-13 (user, CV rebuild):** the summary may carry at most 2 figures besides a span, each directly showing a job requirement or a level-file scale signal ("30-person global study team"); the problem was figures irrelevant to the job, not figures as such. A span of years appears only when a job requirement asks for years, matching its field and threshold, because a long total span signals age (research in `cv-best-practices.md` section 4). S4 and its test change in rebuild step 3.

#### cv-multi-role-never-stacked-2026-11
In Professional Experience, every role at a multi-role employer gets its own title, dates, bullets and qualifiers, however few bullets it carries; the generator never stacks titles over a shared bullet list. Replaces the bullet-volume choice in `cv-structure.md` "Multiple roles at one company". Why: a stacked block hides which accomplishment belongs to which role (the APP-008 BioMarin block), and the user stacks by hand when wanted, which is easy, while unstacking is not. Chose "every multi-role employer" over "current employer only" or a years cutoff (decided 2026-06-08 in principle, boundary settled 2026-11-05, GitHub #11). Earlier Professional Roles are one plain line per role, so stacking never arises there. `cv_qc.py` C5 and `cv_to_docx.py` still accept a stacked block, so a hand-stacked CV renders and checks.

With roles separate, the likely error became a bullet under the wrong role, so C5 now matches each bullet's cited entry (its Role tag) against the RL Title of the line it sits under, and fails a title that matches no RL record. The old C5 only counted titles against roles, and counted the bold company line as a title. On first run (2026-11-05) it caught a real misplacement in APP-026 (EX-147 under the wrong BioMarin role). It checks against the current inventory, so a CV written before an entry moved roles can flag on re-check (APP-025, EX-097, moved in the 2026-10-30 cleanup). Test: `test_cv_bullets_sit_under_their_own_role`.

#### cv-targeted-candidate-advocate-2026-05
Representation asymmetry found 2026-05-29 during the b5 reconciliation: the cv-targeted system dedicates a seat to the employer (the hiring-manager stakeholder) and is job-centric throughout (retrieval scores against the JD; gap-analysis assesses coverage and emits a de-emphasize list), but no stakeholder represents the **applicant's** interest. The career-strategist is craft-only (how the experience is expressed), not the candidate's advocate; QC and no-fabrication actively constrain the candidate. So nothing in the system fights undersell or maximizes the candidate's truthful positioning.

**Decision (option A): add a dedicated `candidate-advocate` stakeholder**, symmetric to the hiring-manager. Mandate: surface and lead with the candidate's strongest relevant assets; catch undersell (a real strength buried, compressed, or dropped); push genuinely differentiating achievements even beyond the literal JD requirements; maximize the candidate's truthful positioning. Counterweights that keep it honest and relevant: QC / no-fabrication (no overstatement) and the hiring-manager (employer relevance). It joins the Phase 3 collaboration as a **third advisor** in the DACI loop (architect = decision-maker), with the same disposition / good-faith-compromise mechanics as the other advisors.

Rejected: option B (expanding career-strategist into advocate + craft) - blurs "how it is written" with "fighting for the candidate"; a dedicated voice is harder to dilute.

**Resolved at build (2026-06-01).** Agent `candidate-advocate.md` written; wired as the third parallel advisor in `SKILL.md` Phase 3 (dispatch, inputs, convergence now requires all three `satisfied`); cv-architect updated (collaboration model, revision inputs, disposition stakeholder enum). Design calls made at build:
- **No rename.** `career-strategist` (craft / how) and `candidate-advocate` (the applicant's interest / which strengths to fight for) are distinct enough; the cheaper, lower-risk fix is sharper "not your domain" fences, not a rename with cross-file blast radius.
- **Three-way domain fence (no overlap):** hiring-manager = *what* the employer needs (coverage, relevance) + credibility; career-strategist = *how* it is written (craft); candidate-advocate = *which* of the candidate's strengths get surfaced and how prominently (anti-undersell, differentiators beyond the JD). The advocate is not requirement-bound. Reciprocal fences added to all three agent files.
- **Arbitration treatment:** the advocate and hiring-manager are deliberate counterweights the architect balances **case by case, not by fixed rank** (precedence item 4, scarce prominence at the ceiling). The one bound is **credibility**: an advocate push the hiring-manager flags as overstated yields to the credible truthful version (precedence item 3), since inflated advocacy hurts the candidate.

**Paired hiring-manager strengthening (bundle with this build).** The advocate actively pushes to maximize the applicant's positioning, which creates overstatement pressure. The counterweight is an explicit **overreach / credibility** function in the hiring-manager, distinct from QC: QC verifies a claim against its cited source; the hiring-manager judges, from the skeptical employer's seat, whether a claim reads as inflated and would be distrusted or exposed in an interview or reference check (which hurts the applicant). Add it as a new hiring-manager domain plus a what-to-do step when building the advocate, completing the honesty triangle: advocate maximizes (truthfully), hiring-manager checks employer-credibility, QC verifies source. Today the hiring-manager only touches this tangentially via its `transferable-experience clarity` domain.

Refs: `cv-targeted-name-and-structure-2026-05`, `cv-content-agent-architecture-2026-05`, `cv-content-collaboration-mechanism-2026-05`, `cv-targeted-reviewer-autonomy-reconciliation`.

#### cv-render-build-2026-06
The render skill (`cv-render`): converts `cv_content.md` (the cv-targeted handoff) to a formatted `.docx`. Thin SKILL.md orchestrator over a rewritten `scripts/cv_to_docx.py`. **Overwrite guard (2026-11-05, GitHub #69):** the script refuses to replace a `.docx` whose bytes differ from its last render, or that it has no record of. A byte hash was chosen over comparing text so formatting edits count too.

**Source of truth for formatting:** the three `temp/CV_example_for_specs{1,2,3}.docx` (the user's real CVs), confirmed 2026-06-02 ("examples win"). Where `format_spec.md` conflicts with the examples, the examples govern and the spec is corrected to match.

**Source of truth for formatting:** the three `temp/CV_example_for_specs{1,2,3}.docx` (the user's real CVs), confirmed 2026-06-02 ("examples win"). The examples govern over the prior spec; deliberate, user-confirmed deviations from them are noted below.

**Decisions (all confirmed with the user 2026-06-02):**
- **Bullets render as a native Word list** (numbering definition referenced by `numPr`), not a literal bullet-character run. Glyph: round bullet, Symbol font (U+F0B7), 10pt (text stays 11pt). Indent left=360 / hanging=360 (0.25-inch gap between glyph and text). One indent for all bulleted lists.
- **Bulleted sections:** Professional Experience, Core Competencies (one bullet per zone), Earlier Professional Roles, Education, Certifications & Training, Professional Affiliations, Technical Proficiencies, and Selected Projects description lines. Professional Summary is prose; company/role and project-name lines are headers, not bullets. Implemented as a renderer force-bullet rule (self-contained in cv-render; no dependence on what the architect emits).
- **Margins 0.75-inch all sides** (deliberate deviation from the examples' 1-inch; within the 0.5-1-inch resume norm) to widen lines and add vertical room. The `cv_qc.py` length-guard constants and `cv-structure.md` calibration constants were recalibrated to this geometry (chars/line ~100 full / ~95 bullet; usable lines ~47 page 1 / ~50 later).
- **Centered "Page X of Y" footer** (live PAGE/NUMPAGES fields, 10pt) on every page.
- **Within-role subheadings:** bold 11pt, no indent, 6pt before. **Education and other `**bold**` labels render faithfully** (degree/company/zone/project labels bold), per markdown.
- **Earlier Professional Roles render as plain 11pt black lines** (`Company | Title | Dates`), not the blue Calibri-Light `SectionHeading` / 9pt all-caps `Subsection` styles the prior spec documented (they appear in zero examples; resolves the conflict at design_decisions:1188).
- **Input grammar** is the `cv_qc.py` + `cv-architect` contract: `# Name` + contact above the first `##`; `## Section`; `### subheading` + `<!-- cr: CR-NNN -->`; `- bullet <!-- src: ... -->`; zoned competencies; plain-text header lines. **The renderer strips all HTML comments** so citations never reach the page.
- **Build approach:** rewrote the parser and bullet logic against the `cv_qc` grammar; salvaged the existing script's low-level docx helpers. Args `--cv-file` / `--out`; no hardcoded paths.

**Reversibility:** two-way (git-tracked). **Verified** against a hand-authored fixture: geometry/font/size/bullet match the examples on probe, no citation comments visible. Next validation is on a real `cv_content.md` (deferred to actual CV creation by the user).

Refs: `format_spec.md`, `rules/cv/cv-structure.md`, `scripts/cv_qc.py`, `.claude/agents/cv-architect.md`, `cv-format-spec-from-axes`.

#### cv-clarity-rule-2026-11
APP-028 shipped sentences such as "Delivered dashboards that study teams used to decide in meetings" with all QC passing and all three stakeholders satisfied. No rule required a clear sentence, the hiring-manager and candidate-advocate were barred from phrasing, the career-strategist's only related duty was concision, and QC fixes reached the page unread. `cv-structure.md` now holds a hard rule that each sentence reads clearly on one read and shows why the work mattered, outranking coverage and keywords. The career-strategist owns it and cannot return satisfied while a sentence fails; the hiring-manager may raise comprehension only; Step 4f has both re-read QC fixes. A script cannot judge this, so it stays with those agents.

#### cv-targeted-render-refinements-2026-06
First real-CV run of the full pipeline (APP-006 Takeda) drove a batch of user-confirmed refinements across cv-targeted, cv-render, and their QC. Rules live in the cited files; this logs the decisions.

**cv-targeted skill / cv-architect:**
- Phase 3 converges early: the stakeholder loop exits the moment all three return `satisfied` (it does not force 3 rounds); no integration dispatch when zero nits remain.
- On a length finding the skill hands the architect the measured page count + the longest lines; the architect does not self-measure geometry or create scratch/helper files (it has no execution tool).
- QC-regression disclosure: the architect flags any QC fix that reverses a prior stakeholder contribution (`qc_regressions` return field), surfaced at handoff as "QC reversals".
- Selection-under-scarcity tie-break (`cv-structure.md`): coverage-before-duplication, then semantic > axis-exact > axis-adj > recency, with a protected differentiator. Coverage overrides raw relevance score. 2026-06-09 amendment: made the coverage floor importance-aware (rule renamed "Weighted coverage before duplication"). The guaranteed floor now applies to must-have + preferred only; contextual + duty-derived are ride-along (covered only when an entry chosen for a must-have/preferred or a protected differentiator already speaks to them, never a dedicated slot). Requirement type is read from the gap-analysis requirement headers. Driven by APP-009 (BeOne): the flat floor forced low-weight requirements onto dedicated real estate, pushing a deep profile over the 3-page leadership ceiling.

**Employer attribution (prevention + detection):**
- `retrieval.md` gains an **Employer** column (resolved from each entry's Role tag via Section 7 role records) so the architect places bullets under the right company (`retrieval_payload.py`, `retrieval_apply.py`, `qc-retrieval.md` check 4).
- New `cv_qc.py` **C5**: a role block may not cite entries from more employers than it has role titles (deterministically catches the employer misattribution that slipped through this run); routed to the Phase 4 fix loop.

**Render / format (`cv-structure.md`, `format_spec.md`, `cv_to_docx.py`):**
- Header: two centered lines; profile links as bare domain (no scheme/`www.`/trailing slash, no platform label), kept off the location/email/phone line.
- Section headers: 14pt before (~one blank line), 0pt after (first content binds to the header); stacked-title spacing 0.
- Company name bold (name segment only; location/dates regular).
- Role qualifiers: company line `Company | Location | dates` (span = total for multi-role, role dates for single-role); role line `Title (dates) | Style | Type | Allocation`, each qualifier conditional (defaults Direct / On-site / non-concurrent / 100% hidden); `(dates)` only for multi-role; stacked groups hoist shared qualifiers to the company line. Supersedes the `(via Agency)` tag (now `Contract: <Agency>`).
- Within-role subheadings are short theme labels (a few words), not the full requirement sentence; the `cr` marker carries traceability.
- Output filename: `[LastName]_CV_[Company]_[AbbreviatedRole]_[YYYY-MM].docx`.

**QC tooling (`cv_qc.py`):**
- F2 AI-tell output enumerates the matched terms (not just a count); a domain-term allowlist exempts `pivotal <study/trial/Phase/program>` (clinical sense, not buzzword).
- S3 competency count splits on pipe only (commas are within-item; parentheticals/tool lists no longer inflate); bare tool enumerations belong in Technical Proficiencies.

**Other:** `session_log.py append-section` accepts a content-only body (prepends the heading from `--heading`); the CV best-practices staleness check is narrated in plain English.

**Parked:** uppercase section headers (deferral GitHub #19).

Refs: `rules/cv/cv-structure.md`, `design/format_spec.md`, `scripts/cv_qc.py`, `scripts/cv_to_docx.py`, `scripts/retrieval_payload.py`, `scripts/retrieval_apply.py`, `scripts/session_log.py`, `.claude/skills/cv-targeted/SKILL.md`, `.claude/skills/cv-render/SKILL.md`, `.claude/agents/cv-architect.md`, `.claude/agents/qc-retrieval.md`, `cv-render-build-2026-06`.

#### cv-render-refinements-2026-06-08
APP-008 (Medable) render pass drove two render-format fixes and re-confirmed the CV length ceiling against fresh research. All user-confirmed 2026-06-08.

**Render format (`scripts/cv_to_docx.py`, `design/format_spec.md`):**
- **Within-role thematic subheadings: non-bold italic** (was bold). Bold made them hard to distinguish from the bold job-title lines above them given the lack of indentation; italic separates the two without indenting, which was held off deliberately to preserve bullet line-width on a page-tight CV. Supersedes the "Within-role subheadings: bold 11pt" decision in `cv-render-build-2026-06`. `format_spec.md` typography table gained an Italic column to express it.
- **Company-name bold made idempotent.** `cv_to_docx.py`'s company-line branch strips any existing `**` from the name segment before re-bolding, so the name renders bold (location/dates regular) whether `cv_content.md` sends the name plain (older files, e.g. APP-006) or already `**`-wrapped (current cv-targeted output, e.g. APP-007/APP-008). Before the fix, an already-bold name double-wrapped to `****...****`, which the inline parser mis-tokenized, leaving literal `**` in the `.docx`. Extends the "Company name bold (name segment only)" decision in `cv-targeted-render-refinements-2026-06`.

**Length ceiling re-confirmed (research 2026-06-08); no rule change.** `cv-structure.md:480` already sets a 3-page hard ceiling for leadership (4+ a flagged exception). Research confirmed this holds for all target levels including Senior/Executive Director: executive-resume norm is 2 pages, 3 only with justification and rigorous editing, and >3 pages is penalized (ATS pass-rate drop; reads as inability to prioritize). Two alternatives the user raised were rejected:
- **CV appendix to exclude sections from the page count: rejected.** Readers and ATS count total pages regardless of an "appendix" label; the exemption exists only in the candidate's head. Relocating Certifications / Technical Proficiencies past page 3 also risks ATS parse-truncation of keyword-rich content. The appendix/addendum convention is for academic/federal CVs and supplementary material (publications, portfolios), not core sections.
- **4-page tier for senior roles: rejected.** No evidence supports it for corporate leadership hiring CVs.
- **Regulatory pharma CV is a separate artifact.** The 15-20 page CVs in clinical research are qualification dossiers for the TMF / Form FDA 1572, driven by ICH GCP duty-delegation and training-verification requirements that attach to people performing delegated trial tasks (a task basis, not a seniority basis). That convention does not govern a leadership hiring CV and does not relax the 3-page rule. If a sponsor ever explicitly requests a full qualification CV, treat it as a different document with no page limit.

Refs: `scripts/cv_to_docx.py`, `design/format_spec.md`, `rules/cv/cv-structure.md`, `cv-render-build-2026-06`, `cv-targeted-render-refinements-2026-06`, GitHub #17, #12, memory `feedback_cv_length_handling`.

#### session-log-in-application-folder-2026-06-08
Moved the session log out of its own `personal/sessions/` folder and into the application folder it belongs to: `personal/applications/<SLUG>_APP-NNN_YYYY-MM/session_log.md`. One folder now holds every artifact for a job (jd, comms, research, retrieval, gap analysis, cv, session log), so close-out and review touch a single location; the now-empty `sessions/` folder is removed. User-confirmed 2026-06-08.

- Fixed filename `session_log.md` (config `filenames.session_log_file`), consistent with `research.md` / `gap_analysis.md`. Retired `naming.session_log_filename` and `paths.sessions`; this drops the stem-based filename and its latent slug-casing mismatch (the old files used `BeOne`/`IQVIA`/`PFM` against lowercase folders).
- `scripts/session_log.py append-section` now takes `--folder <app_folder>` instead of `--slug`/`--app-id`/`--ym`, resolving `session_log.md` inside that folder. `assemble.py init` writes the log into the app folder it already creates.
- The 8 existing logs were `git mv`'d into their app folders (history preserved).
- Supersedes the location clauses in `session-log-location-and-creation` and `session-log-frontmatter-schema`.

Refs: `config.yaml`, `scripts/assemble.py`, `scripts/session_log.py`, `templates/session_log.md`, `.claude/skills/role-intake/SKILL.md`, `.claude/skills/retrieval/SKILL.md`, `.claude/skills/gap-analysis/SKILL.md`, `.claude/skills/cv-targeted/SKILL.md`, `.claude/skills/close-application/SKILL.md`.

## Career Workflow Stage

career-brief, cv_general, positioning skill designed at their build time.

#### staging-queue-with-migrated-record-2026-08-26

**Superseded by `staging-without-tracking-2026-10`.** Kept for the reasoning.

`personal/profile/profile_updates_pending.md` carries two sections. `## Entries` is a queue of PU entries waiting to be promoted; `## Migrated` is a permanent, append-only record of every PU entry that has left it, one line each:

```
PU-005: EX-229; EX-230; EX-231; EX-049
PU-008: dropped
PU-009: duplicate
```

Left side is the `PU-NNN`. Right side is what became of it: the targets its content landed in (entry IDs or list addresses, several separated by `; ` because a list address can contain a comma), `dropped` for a user retraction, or `duplicate` when the profile already carried the substance. Every departure is recorded, including the two that write nothing, so the invariant is that
**every PU-NNN ever issued appears exactly once across the two sections**.

Why the record is not optional. A PU entry's body is disposable once the inventory holds the content, but its *number* has two consumers that outlive it:

- `staging_append.py` takes the next `PU-NNN` from the highest number in the file. Reading the queue alone makes the counter non-monotonic: promoting the highest-numbered entry lowers the max, and the next entry is issued a number already in use. Inline-mode profile-update promotes exactly the newest entries, so this fires on the very next gap-analysis run.
- A `Closure ref: PU-NNN` written into a `gap_analysis.md` is permanent. With no record of the promoted entry, `gap_qc.py` could not tell a promoted reference from a fabricated one, and G7 and G8 had to stop checking `PU-NNN` at all.

Both are restored by the record: the counter spans both sections, and G7/G8 resolve a reference against either. `profile_update_qc.py` P12 checks the record's form and that its targets resolve; P9 checks that an entry reported as finished both left the queue and gained its line. `close` and `drop` perform the removal and the recording in one write, so an entry cannot lose its body without leaving its number behind.

Supersedes the pure-queue model, under which a promoted entry was deleted outright. `duplicate` replaces the `no change` disposition label; one state, one word.

Refs: `templates/profile_updates_pending.md` (schema authority), `scripts/profile_update.py`, `scripts/staging_append.py`, `scripts/gap_qc.py`, `scripts/profile_update_qc.py`, `.claude/skills/profile-update/SKILL.md`, `.claude/agents/qc-profile-update.md`.

#### close-reports-recorded-writes-2026-08-26

**Superseded by `staging-without-tracking-2026-10`.** Kept for the reasoning.

`insert`, `set`, and `list-add` each take `--pu PU-NNN` and append a `- **Written:** <target>` bullet to that PU entry as they run. `close` builds the migrated line from those bullets and takes no target list at all. A write made by hand, which is only ever an enrichment of `narratives.md` or `positioning.md`, uses `record` to leave the same bullet.

The reason is that verifying a target exists proves a write happened for exactly one of the three write paths. A newly inserted entry proves its own write, because the ID would not exist otherwise. An enriched entry and a list category both existed before the run, so resolving them says nothing. Under the old `--targets` interface a `set` that failed on an empty value file or an off-roster field name could still be closed against the entry it was meant to change, and the resulting migrated line would then pass P12 forever, because the entry it names is real.

Consequences:

- `close` refuses a PU entry that recorded no writes, which is what surfaces a write that failed or was skipped.
- `--duplicate` replaces `--targets duplicate`, and is refused on a PU entry that recorded writes, since "nothing needed writing" and "these writes happened" cannot both hold.
- The bullets live on the PU entry and are deleted with it. Nothing is retained past the migrated line, so the queue does not drift back into an archive.

Also retires the coined noun "capture" for a `PU-NNN` block, across the skill, scripts, template, agent, and this file. It was undefined vocabulary that made every one of these documents harder to read cold; "PU entry" needs no gloss.

Refs: `scripts/profile_update.py`, `.claude/skills/profile-update/SKILL.md` (Step 3e/3f), `scripts/profile_update_qc.py`, `staging-queue-with-migrated-record-2026-08-26` (the section these lines feed).

#### staging-without-tracking-2026-10

The staging file is a queue and nothing else (#70). No `PU-NNN` numbers, no `## Migrated` record, no Written bullets, no `--pu` on the write commands, no `close`, `drop`, or `record`. An item is found by its label, which `staging_append.py` keeps unique, and `profile_update.py remove` deletes it.

- **Removal waits for review.** The skill removes an item only after its entry passes Phase 4. Removing first is what made every review fix fail with "not in the staging queue" (2026-10-05 run).
- **The profile is the source.** A history of how a fact reached it was read by nothing a user needs; CV claims cite inventory IDs.
- **A fact not yet in the inventory is cited as `GAP CR-NNN`.** `cv_qc.py` C9 requires the requirement to be `closed` or `partial-match` in that application's gap analysis; `qc-cv-targeted` judges the claim against its Notes. `gap_qc.py` G7 now checks that each waiting item an application staged names a requirement its gap analysis carries; closure refs are gone.
- **Captures have required fields.** Work role, Did, Others did, Outcome, Limits, read from the template schema and refused when missing or blank (the 2026-08-25 run needed every entry's attribution corrected).

Refs: `templates/profile_updates_pending.md`, `rules/profile/staging-writing.md`, `scripts/staging_append.py`, `scripts/profile_update.py`, `scripts/gap_qc.py`, `scripts/cv_qc.py`, `profile-writing-rules-2026-10`.

#### profile-writing-rules-2026-10

Writing rules for the profile live in `rules/profile/`, one file per job: `routing.md` (where a staged fact goes), `staging-writing.md` (how a fact is captured), `inventory-writing.md` (how each entry type is written). Skills and agents read them only through `scripts/rules_slice.py`, which prints the shared rules plus the one entry type being written. The template keeps the schema; skills and the review agent keep no copies of the rules.

Anything a script can settle is a script: required capture fields (`staging_append.py`), the related-entry pull (`profile_slice.py related`), and mechanical wording (`profile_update_qc.py` P15, sharing `_wording.py` with `cv_qc.py`). The model decides routing and wording only. The judgment reviewer gets a context file written by `profile_update_qc.py context`, not a hand-composed prompt.

Narratives and positioning rules come after the next application: 1 of about 43 staged facts ever targeted a narrative, so a narrative-bound item waits in the queue until then, as positioning already does.

Refs: `design/profile_rules_plan.md`, `staging-without-tracking-2026-10`.

#### ex-hands-on-tools-2026-10

EX entries carry an optional `Hands-on Tools:` field, after Description: the software and languages the candidate used hands-on, pipe-separated. A tool that was the object of the work (one being evaluated) stays in Description; tools a directed team used go in Context.

- **Why a field, not Description.** Naming every tool in Description made it long, and CVs carried tool lists too granular for high-level roles. Description now uses an umbrella term, and the CV writer picks the granularity.
- **Why not Context.** Retrieval does not score Context (`cv-targeted-retrieval-architecture-2026-05`). Adding it would raise scoring cost and score before-state text, so an entry could match on a process the candidate replaced.
- **Hands-on only.** Retrieval surfaces only tool matches the candidate can defend; a leadership entry never reads as hands-on skill.
- `retrieval_payload.py` appends the field to the payload. `profile_update_qc.py` P2 reads it from the template roster.

Refs: `templates/inventory.md`, `rules/profile/inventory-writing.md`, `scripts/retrieval_payload.py`, `scripts/profile_slice.py`.

#### ex-topic-groups-2026-10

Within each `### RL-NNN` role group, EX entries sit in topic groups the user defines, each opened by a `--- <label>` line (three dashes, a space, the label). Replaces the within-role sort (primary Orientation, then Specialty, then ID) from `inventory-section-8-rl-grouping-2026-05`; the role grouping itself stands.

- **Why groups, not the sort.** The user reorganized the inventory by body of work (105 groups by 2026-10-26). The axis sort put unrelated work side by side and could not be kept by hand; the topical headings that decision removed lacked a naming rule, which the writing rules now supply.
- **Why markers, not ID'd parent entries** (the alternative left open in `design/profile_rules_plan.md`). Parents would need IDs, retrieval items, and a renumbering migration; markers were already in place across every role.
- **Rules.** Every EX entry sits in a group; a group holds at least one entry; labels are unique within a role. Order of groups and of entries is the user's. `profile_update.py insert` takes `--group` (the entry closes that group) or `--new-group` (opened at the end of the role). `profile_update_qc.py` P4 checks membership, marker shape, empty groups, and repeated labels, not order or wording. Label wording is a writing rule (`verb phrase: qualifier`; a label with no qualifier stays valid).
- **A marker ends an entry block.** Before this, an entry ran to the next `ID:` line, so a group's last entry carried the next group's label into every slice, and `set` on its last field deleted the label or wrote below it.
- `profile_slice.py related` prints the role's entries under their labels, so routing can name the group.

Refs: `inventory-section-8-rl-grouping-2026-05`, `templates/inventory.md`, `rules/profile/inventory-writing.md`, `rules/profile/routing.md`, `scripts/inventory_model/ex.py`.

#### test-corpus-and-invariant-checks-2026-08-26

`tests/fixture/` holds a complete invented candidate (profile documents plus one application) that the scripts run against instead of the real profile. `tests/run_tests.py` drives the real command-line entry points against a throwaway copy of it and asserts the invariants.

Redirection is by environment variable: `CAREER_FIXTURE` names a repo-root relative folder, and `_config.load()` rebases every path that lives under the `personal` root onto it. Rebasing is by prefix rather than by naming the keys, so a new personal-rooted path in `config.yaml` is redirected without a code change. A value naming a folder that does not exist raises rather than silently falling back to the real profile.

Why it exists. Until this, the only way to test a change to the profile machinery was to run it against the candidate's own documents, or to copy them out, run, and copy them back. That put the real profile in the blast radius of every test, and it meant any situation his data does not contain (an empty profile, a first-ever staged entry, a drained queue) went untested until it hit him. The corpus is chosen for shapes rather than realism; `tests/README.md` tabulates which shape each part covers.

Two rules the check set is built on:

- **Each check corresponds to a defect that actually shipped.** The set is a record of what has broken, not a guess at what might. Each docstring names what it caught.
- **A check is only finished once it has been seen to fail.** Reintroduce the bug, watch it go red, restore. Both headline checks were validated that way at the time of writing.

Two checks target the checkers rather than the documents: they break the fixture nine ways and require a complaint each time. The worst failure this repo has had was not a missing check but a check written to tolerate two shapes (`role-intake` axis drift, four months undetected), and that failure mode is invisible from the passing side.

Refs: `tests/README.md`, `tests/run_tests.py`, `scripts/_config.py` (`FIXTURE_ENV`), `.gitignore` (`tests/.run/`).

#### positioning-content-is-hand-driven-2026-08-26

`positioning.md` is never written by a skill run. Not a new entry, not an enrichment. The profile-update skill's write scope is `inventory.md` plus enrichments of `narratives.md`, and that is the whole of it.

**Clarified 2026-11-05 by the user:** the rule forbids autonomous generation (a skill that reads the inventory and other documents and writes positioning on its own, or a pipeline skill writing it as a side effect). It does not forbid a skill the user drives section by section to revise, add, draft, retire and holistically review positioning, writing only what he approves, from a general template (GitHub #29, with the writing rules in #79).

The reason is the nature of the content rather than a missing template.
Positioning is abstract framing: how the candidate is presented, what he leads with, what he declines to say. It is not the kind of fact a gap-analysis or prep run surfaces and hands off, and it does not feed a CV the way an inventory entry does. Where something abstract does surface that genuinely belongs in positioning, it is staged like anything else, but deciding where it goes, whether it is accurate, and how to say it concisely is a judgment the user drives with the model assisting. So such a `PU-NNN` stays in the queue and waits for him; the skill names it, says plainly that it needs him, and moves on.

This is the second time the rule has been decided and the first time it is written down. It was absent from the design record when profile-update was built, so the skill was given a positioning write path by default, and `verify_targets` waved through any ID whose prefix the inventory template did not define - which meant a made-up `ST-999` or a positioning target resolved clean and could reach a permanent migrated line.

Consequences:

- Step 3e drops `positioning.md` from its write paths and gains an explicit never-write clause.
- `verify_targets` now requires every ID target to exist in `inventory.md` or `narratives.md`. Neither needs a structure-authority template for that: narratives carries real `ID:` lines, and existence is the only question asked. An ID in neither is rejected.
- `record` verifies at record time as well as at close, so a bad target is caught while the edit is fresh.
- `positioning.md` is neither read nor written by the skill or its QC.

The narratives out-of-scope boundary is unchanged and still template-pending: creating a NEW narrative entry waits on a narratives builder. Positioning is not waiting on anything.

Refs: `.claude/skills/profile-update/SKILL.md` (Step 3e), `scripts/profile_update.py` (`verify_targets`, `_narratives_path`), `scripts/profile_update_qc.py` (P12), `.claude/agents/qc-profile-update.md`, `COMPONENTS.md`, `positioning-schema`, `knowledge-doc-update-mechanism` (2026-05 hand-edit stance this is consistent with).
