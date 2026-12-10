---
name: preparation-screen
description: Prepares the candidate for a recruiter or phone screen that comes before any other interview. Run after gap-analysis, once the screen is scheduled.
---

# preparation-screen

Prepare the candidate for a recruiter or phone-screen interview for one application. The output artifact is `interview_prep.md` in the application folder, created from `templates/interview_prep.md` (the structure authority): the shared, cumulative doc's main body plus a Recruiter Screen Appendix block. Later rounds are the separate preparation-interview skill, which extends the same file.

## Interaction contract (non-negotiable)

- Read `rules/global-rules.md` first; operate under it throughout.
- One item per turn: one research gap, one section draft, one question. Never bundle. State counts up front ("4 gaps; here is the first"), then wait.
- Concise presentation: short bullets and chunked drafts, never long paragraphs. Headings concise.
- Confirm-not-trust: every element pulled from another artifact or a profile default (logistics, comp target/floor, defense-layer language, constraint answers from gap analysis) is SHOWN to the user with an "is this still accurate?" check before it enters the artifact. Never silently reuse.
- Nothing is written to the artifact before the user approves that section's content. Research ledger appends and the session log entry do not need per-write approval once their step is reached.

## Inputs

From the application folder: `research.md`, `gap_analysis.md`, `session_log.md`, `jd.md`, `jd_needs.md` (the job section and ranked needs), `cv_content.md` (the CV the interviewer holds), and the Signature Theme score table in `retrieval.md` (targeted read of that table only, never the whole manifest). From the profile folder (`python scripts/paths.py profile`): `positioning.md` (all sections; the routing rules in Phase 3 say where each lands), `user-info.md` (static facts and dated defaults), `inventory.md` Employment & Role History section (authoritative role records; verify any date/scope/count claim here before writing it). Rule file: `rules/interview-types/recruiter.md`, which sets this round's emphasis, research targets, and Question Bank priorities.

## Phase 0: mode

If `interview_prep.md` already exists and carries an Appendix block for any round other than Recruiter Screen, stop: this recruiter round follows a post-screen round. Tell the user in plain English that the preparation-interview skill handles it, and to run it with the recruiter audience.

If `interview_prep.md` already exists otherwise, this is a re-run before the same screen, so run in UPDATE mode: walk the existing sections with the user, confirm or amend each, refresh research only where the user says something changed, bump `last_updated`, and add a dated line item to the existing session-log section rather than a new section. Otherwise run in CREATE mode (phases 1-5).

## Phase 1: intake

Collect the screen facts conversationally (one question per turn): who is conducting it, when, how long, medium. These go to the session log later, not into the artifact frontmatter. Then read the inputs above.

## Phase 2: research gap pass

Evaluate existing research by PURPOSE-FIT against live-conversation needs, never by artifact age. Enumerate the gaps, state the count, then present one per turn with: what it is, why a screen needs it, expected confidence, and an honest value ranking. The user approves or skips each.

Standard checklist (plus any role-specific gaps): the rule file's Research targets, plus interviewer context.

ALL research goes through the research agents, one topic per run, foreground: `company-research`, `industry-research` or `position-research`, by the subject the topic belongs to. Each subject's topics are under `## preparation-screen, preparation-interview` in `rules/research/<subject>.md`. This includes ad-hoc lookups raised mid-conversation by the user, however small (topic `other` under the subject the question concerns); never answer one with an inline search. Every script call for a run passes the same `--subject <subject> --skill preparation-screen --topic <topic>`, plus `--label <label>` for a topic that can run more than once (interviewer: the interviewer's name; company-phrase: the phrase; other: a few words for the question). For each run:

1. Write what the topic needs (the phrase, the interviewer's name and title, the question) to `<scratch>/research_input.md`; skip this for a topic that needs nothing more.
2. Run `python scripts/dispatch_prompt.py <subject>-research --folder <app_folder> --skill preparation-screen --topic <topic> [--label <label>] [--input-file <scratch>/research_input.md]` and dispatch the agent with the printed prompt exactly as printed.
3. Check the draft: `python scripts/research_draft_qc.py check`, then `python scripts/research_evidence.py check`, then `python scripts/dispatch_prompt.py qc-research` and dispatch `qc-research` with the printed prompt, then `python scripts/research_draft_qc.py log --round <n> --checks <the check number of each finding, comma-separated, or none> --date <today>`, each with `--folder <app_folder>` and the run's flags. Fix findings as role-classify's *Routing on failure* says for a draft; stop after 3 rounds and log what is left to `design/build_issues.md`.
4. Run `python scripts/research_file.py add --folder <app_folder>` with the run's flags and `--date <today>`. If it reports an older layout, run `python scripts/research_file.py convert --folder <app_folder>` and add again; if convert refuses, tell the user the research file needs converting by hand and relay the draft's findings without adding them.
5. Relay the findings with confidence hedges intact.

## Phase 3: draft section by section

Create the artifact by copying `templates/interview_prep.md` and filling the frontmatter (template comments are guidance for drafting; remove them from the artifact copy). Prune `sources` to the files that exist and were actually used this run; at screen-only stage that means dropping `interview_notes.md`, which does not exist until interview-notes runs. Then draft one section per turn, present it, and write it only on approval. The template's comments define each section's content rules.

A template heading tagged `{optional}` is standard vocabulary, not a required section. Draft it, keep it when the screen produced material for it, and DROP the heading when it did not, rather than leaving a bare heading behind. The tag itself never reaches the artifact. Never rename one, never delete one that has content, and never invent a sub-heading outside the template's set; a genuinely homeless topic is a template change, and the template's Conventions comment carries the three tests it has to pass first. Expect most `{optional}` sub-headings to be thin or absent at screen stage.

Across every section, separate substance from coaching. Substance is what the user knows or says; coaching is your interpretive steer on how to weigh or use it. Classification test: would the user ever say this aloud (substance), or are you steering them (coaching)? Mark every coaching aside in square brackets per the template's bracket rule; the named Cue / Avoid / If probed labels are coaching subtypes that keep their labels.

The rules that need judgment emphasis (the template comments carry the rest):

- Company & Industry: interview-usable hooks only. Consume the company's mission/values from research.md's Company entries (top up with a `company-values` run only if no entry has them); add "how to speak to them" hooks tying 1-2 values to the candidate's themes. The deployable "what do you know about us?" answer is an Anticipated Questions entry that curates these headline facts (allowed repetition).
- Positioning & Approach: the screen's posture and any role stance/reframe; shared framing, kept general.
- The Role: SEED lightly at screen stage from `jd_needs.md`'s job section (role statement, lead-or-do line); still to-confirm, since the posting is the only source. Later interviews refine it; do not force depth the screen cannot support.
- Concerns to Resolve: nascent at screen stage; seed only what the screen surfaces. Later interviews refine them.
- Fit and Gaps: the top-scored Signature Themes from the retrieval theme table contribute their core message and proof point, mapped to the requirements they hit, ordered by the rank of the needs those requirements sit in. Gap chunks must jointly cover every non-covered requirement in `gap_analysis.md`. Proof-point STAR stories and Situational may stay light at screen stage (both are required headings, so keep them and leave the body sparse), since the screen rarely goes deep on either.
- Anticipated Questions, positioning routing (compress to cue level, never verbatim prose):
  - "Walk me through your background" opens with the identity thesis (Positioning Statement / What Makes Me Unique / Elevator Statement; Experience Profile selects the 1-2 lead identities); chronology is one compressed sweep beat, land on this role.
  - "Why this company?" draws on Industry Trajectory and Where I Fit, matched to the company's strategic thesis.
  - "What are you looking for" is drafted fresh for THIS role; a generic answer reads as settling.
  - A Core-Philosophy leadership-style entry is a standard optional add; its authority/matrix/hands-on flex line is the defense layer for direct-reports probes.
- Question Bank: the screen's informed questions become shared, reusable entries with stable labels; the rule file says which to flag.
- Compensation / Logistics (one section): content per the rule file's Emphasis.

After the main body, add this screen's **Recruiter Screen Appendix block** (the template's per-interview block): purpose + interviewer(s) + emphasis pointing INTO the main body (which Question Bank items to prioritize, what to lead with: the themes answering the top-ranked needs). Pointers, never copies. The heading is `## Recruiter Screen - <Interviewer(s)>`, with no date and no status: scheduling metadata lives only in `session_log.md`.

## Phase 4: session log, then QC

1. Session log: write the `## Interview: Recruiter Screen` section before QC runs, so the QC pass covers it: `python scripts/session_log.py interview --folder <app_folder> --stage "Recruiter Screen" --set "Prep date=<YYYY-MM-DD>" --set "Prep artifact=interview_prep.md" --set "Interview date=<YYYY-MM-DD>" --set "Time=<HH:MM tz>" ...` with `Status=scheduled` and `Outcome=pending` (in UPDATE mode, pass only the fields that changed). Value formats are in `templates/session_log.md` `## Interview field notes`; `Interview date` is a bare `YYYY-MM-DD`. A screen prepped before it is booked omits `Interview date` and passes `Status=unscheduled`; once booked, pass the date and `Status=scheduled`. This section is the ONE home for the screen's scheduling metadata; the prep doc records none of it.

2. QC, an internal loop; do not stall the user with check-by-check narration. Run: `python <repo>/scripts/prep_qc.py check --folder <absolute application folder>`
3. Run `python <repo>/scripts/dispatch_prompt.py qc-preparation-screen --folder <absolute application folder>` and dispatch `qc-preparation-screen` (judgment checks) with the printed prompt exactly as printed.
4. Fix findings and re-run. Cap at 3 iterations; if findings remain, ship provisional, summarize the residual in plain English, and log it to `design/build_issues.md`.

## Phase 5: close out

1. Staging: if the prep surfaced new GENERAL facts about the candidate (role-independent), list them and ask the user which to stage. Stage each approved one per `rules/profile/staging-writing.md` (run `python scripts/profile_rules_slice.py staging-writing`). Role-specific answers stay in the artifact only.

2. Handoff, in plain English: where the artifact is, what the user should do before the call (read it once, speak the arcs aloud), and any provisional QC residual.
