---
name: role-classify
description: Researches the industry, company and position, then classifies the job by orientation, industry, specialty, level and work-state. Run after role-extract.
---

# role-classify - research and classify the job

## Operating rules

- Read `rules/global-rules.md` first; operate under it throughout.
- Start each phase by saying "The next step is to" followed by the phase title after the dash, in lower case.
- `<subject>` below is `industry`, `company` or `position` (the job opening as a whole). Every research script call for a subject passes `--subject <subject> --skill role-classify`.

## Resume check - run before Phase 0

Ask for the APP-NNN and find its folder with `python scripts/paths.py app <APP-NNN>`; use it as `<app_folder>`. Then check the folder against the cases below, in order, and follow the first one that is true:

- **There is no folder or no session log:** role-intake has not finished for this APP-NNN. Tell the user role intake must be completed first and stop.
- **Otherwise:** run `python scripts/research_file.py status --folder <app_folder> --skill role-classify` and follow what it prints:
  - **`old-layout`:** tell the user the research file is in an older layout and will be rewritten into the current one without changing its content, then run `python scripts/research_file.py convert --folder <app_folder>` and run the status again. If convert refuses, stop and tell the user the research file needs converting by hand.
  - **Any subject `missing`:** go to Phase 0, then run Phase 1 for the missing subjects only.
  - **Any subject `drafted`:** its research finished but was never added. Go to Phase 2 for those subjects only.
  - **`approval: _(pending)_`:** go to Phase 3.
  - **`## Axis Classification` in the session log is still `_(pending)_`:** go to Phase 4.
  - **Otherwise:** tell the user the job is already researched and classified, and ask: keep it, redo the research for one or more subjects, or re-check the classification. Redo: Phase 1 for those subjects. Re-check: Phase 5.

## Phase 0 - Show the intro

- Run `python scripts/display/introduce.py role-classify` and show the output.

## Phase 1 - Research the industry, company and position

- For each subject to research, run `python scripts/dispatch_prompt.py <subject>-research --folder <app_folder> --skill role-classify` and dispatch `<subject>-research` with the prompt between `=== PROMPT ===` and `=== END ===` exactly as printed. Dispatch them in parallel.
- Each agent writes its own draft and evidence files; never write or edit them yourself. Printing a prompt deletes that subject's old draft, so an agent that replies anything but `written` and its draft file has left none: tell the user and dispatch it again.

## Phase 2 - Check each draft and add it

For each drafted subject:

- **Step 2a:** run `python scripts/research_draft_qc.py check --folder <app_folder> --subject <subject> --skill role-classify`. When it passes, run `python scripts/research_evidence.py check --folder <app_folder> --subject <subject> --skill role-classify`; it confirms each saved quote on its page for 2b.
- **Step 2b:** after 2a passes, run `python scripts/dispatch_prompt.py qc-research --folder <app_folder> --subject <subject> --skill role-classify` and dispatch `qc-research` with the printed prompt exactly as printed. Then run `python scripts/research_draft_qc.py log --folder <app_folder> --subject <subject> --skill role-classify --round <n> --checks <the check number of each finding, comma-separated, or none> --date <today>`.
- On a failure or finding, tell the user what is wrong, fix it per *Routing on failure*, and re-run from Step 2a.
- Stop after 3 rounds. If anything is left, log it to `design/build_issues.md` and tell the user the research is provisional and why; carry it to Phase 3.
- Once the draft passes, or after 3 rounds, run `python scripts/research_file.py add --folder <app_folder> --subject <subject> --skill role-classify --date <today>`.

## Phase 3 - Get the research approved

- Present each finding QC left open as its own decision, one per response: what is wrong, the recommended fix, the before/after text.
- List any source QC could not open and the claims resting on it.
- Give the user the `research.md` path and ask for corrections or "approved". On a correction that needs new research, rerun that subject from Phase 1 with the correction added after the printed prompt. On one the user supplies as a fact, edit that entry in `research.md` in the user's words, cited `[user]`, showing the before/after first, then run `python scripts/research_file.py layout --folder <app_folder>`.
- On approval, run `python scripts/research_file.py complete --folder <app_folder> --date <today>`.

## Phase 4 - Classify the job against the five axes

- If there is no `jd_needs.md`, or it has no `## Needs` section, tell the user role extraction must be completed before the job can be classified, and stop. The approved research stays; a later run resumes here.
- Run `python scripts/dispatch_prompt.py axis-classifier --folder <app_folder>` and dispatch `axis-classifier` with the prompt between `=== PROMPT ===` and `=== END ===` exactly as printed. It classifies all five axes from scratch and is the authority on each.
- Every axis needs a confirmed value whose rule file exists, or a `Registry-only` value. If the classifier flags an axis gap, stop, explain each gap, and resolve it before going on:
  - **Value confirmed, file `File deferred`:** run the matching builder skill (`orientation-builder`, `industry-builder`, `specialty-builder`, `level-builder` or `work-state-builder`), then rerun this phase.
  - **No registry value confirms:** show the closest registry values. The user maps the role to one (rerun the classifier with that steer) or runs the builder to add a value, then this phase reruns.
  - A gap is never carried past this phase.
- Once every axis resolves, save the output to `<scratch>/axes.md` and run `python scripts/role_classify_assemble.py finalize --folder <app_folder> --axis-file <scratch>/axes.md`.

## Phase 5 - Check the classification

- **Step 5a:** run `python scripts/role_classify_qc.py check --folder <app_folder>`.
- **Step 5b:** after 5a passes, run `python scripts/dispatch_prompt.py qc-role-classify --folder <app_folder>` and dispatch `qc-role-classify` with the printed prompt exactly as printed.
- On a failure or finding, tell the user what is wrong, fix it per *Routing on failure*, and re-run from Step 5a. Before any fix that changes wording or substance, show the before/after.
- Stop after 3 rounds and carry anything left to Phase 6.

## Phase 6 - Get approval and hand off to retrieval

- Present each finding QC left open as its own decision, one per response: what is wrong, the recommended fix, the before/after text.
- Run `python scripts/role_classify_assemble.py approval --folder <app_folder>` and show its output. On a correction, fix it per *Routing on failure* and re-run Phase 5.
- On approval, tell the user to run `/retrieval`.

## Routing on failure

| Finding | Fix |
|---|---|
| A draft check says to add a qualifier to a Summary claim | Add that qualifier to that claim in the draft directly, then re-run from Step 2a |
| Any other draft check fails | Rerun that subject from Phase 1 with the failed check's detail added after the printed prompt |
| QC says "rerun": the draft is wrong as a whole | Rerun that subject from Phase 1 |
| QC says "passage edit", and the fix only deletes the claim, deletes the unsupported part, or adds the qualifier the finding names | Edit that passage in the draft directly, showing the before/after first, then re-run from Step 2a |
| QC says "passage edit", and the fix needs new wording or a new fact | Rerun that subject from Phase 1 with every finding on it so far added after the printed prompt. Never write new wording yourself: you have not read the source. |
| Classification wrong, or an axis gap got past Phase 4 | Phase 4 |
| Requirements or ranked needs wrong | Stop; the user reruns `/role-extract`, then this skill from Phase 4 |
| Research wrong after approval | Rerun that subject from Phase 1, then Phases 2 to 4 |
| Title or company wrong | Stop and tell the user. The correction cannot be made here: role-extract's files carry the old labels too. |
