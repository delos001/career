---
name: role-research
description: Researches the industry, company and job title for an application, and writes the research file. Run after jd-clean.
---

# role-research - research the industry, company and title

## Operating rules

- Read `rules/global-rules.md` first; operate under it throughout.
- Start each phase by saying "The next step is to" followed by the phase title after the dash, in lower case.

## Resume check - run before Phase 0

Ask for the APP-NNN and find its folder with `python scripts/paths.py app <APP-NNN>`; use it as `<app_folder>`. If there is no folder, tell the user role intake must be completed first and stop. Otherwise run `python scripts/role_research_assemble.py status --folder <app_folder>` and follow the line it prints:

- **`no-log`:** tell the user role intake must be completed first and stop.
- **`jd-not-cleaned`:** tell the user to run `/jd-clean` first and stop.
- **`write: <sections>`:** research for those sections finished but was never written in. Go to Phase 2 with only their files.
- **`approved`:** tell the user the research is approved and ask: keep it, redo the company and industry, redo the title, or redo all. To redo, run Phase 1 for those agents only, then Phase 2 with only their files.
- **`check`:** the research is written but not approved. Go to Phase 3.
- **`missing: <sections>`:** some agents finished. Run Phase 1 for the agents that write the missing sections only (company or industry: `company-research`; title: `title-research`), then Phase 2.
- **`start`:** go to Phase 0.

## Phase 0 - Show the intro

- Run `python scripts/display/introduce.py role-research` and show the output.

## Phase 1 - Research the industry, company, and title

- Dispatch `company-research` (it writes the Company and Industry sections) and `title-research` in parallel. For each, run `python scripts/dispatch_prompt.py <agent> --folder <app_folder>` and send the prompt between `=== PROMPT ===` and `=== END ===` exactly as printed. Each agent writes its blocks to the output files the prompt names; never write or edit those files yourself. Printing a prompt deletes that agent's old files, so an agent that replies anything but `written` and its output files has left none: tell the user and dispatch it again.

## Phase 2 - Write the research file

- Run `python scripts/role_research_assemble.py research --folder <app_folder> --company-file <scratch>/research_company.md --role-file <scratch>/research_role.md --industry-file <scratch>/research_industry.md`. After a rerun of one agent, pass only its files (`company-research`: the company and industry files); the other sections keep their edits.

## Phase 3 - Check the research file

- **Step 3a:** run `python scripts/role_research_qc.py check --folder <app_folder>`. When it passes, run `python scripts/research_evidence.py check --folder <app_folder>`; it confirms each saved quote on its page for 3b.
- **Step 3b:** after 3a passes, run `python scripts/dispatch_prompt.py qc-role-research --folder <app_folder>` and dispatch `qc-role-research` with the printed prompt exactly as printed. Then run `python scripts/role_research_assemble.py qc-log --folder <app_folder> --round <n> --checks <the check number of each finding, comma-separated, or none> --date <today>`.
- On a failure or finding, tell the user what is wrong, fix it per *Routing on failure*, and re-run from Step 3a.
- Stop after 3 rounds. If anything is left, log it to `design/build_issues.md`, tell the user the research is provisional and why, and carry it to Phase 4.

## Phase 4 - Get approval and hand off to role-extract

- Present each finding QC left open as its own decision, one per response: what is wrong, the recommended fix, the before/after text.
- List any source QC could not open and the claims resting on it.
- Give the user the `research.md` path and ask for corrections or "approved". On a correction, fix it per *Routing on failure*; a fact the user supplies is written in their words and cited `[user]`. Then re-run Phase 3.
- On approval, run `python scripts/role_research_assemble.py complete --folder <app_folder> --date <today>`, then tell the user to run `/role-extract`.

## Routing on failure

| Finding | Fix |
|---|---|
| QC says "phase 1": a section missing or wrong as a whole | Rerun that section's agent only (Phase 1), then Phase 2 with only its file |
| QC says "passage edit", and the fix only deletes the claim, deletes the unsupported part, or adds the qualifier the finding names | Edit that passage in `research.md` directly, showing the before/after first, then run `python scripts/role_research_assemble.py layout --folder <app_folder>` |
| QC says "passage edit", and the fix needs new wording or a new fact | Rerun that section's agent with every finding on that section so far added after the printed prompt, then Phase 2 with only its file. Never write new wording yourself: you have not read the source. |
| The file check reports source order or numbering | Run `python scripts/role_research_assemble.py layout --folder <app_folder>` |
| The file check reports a company, role or APP-NNN that differs between the two files | Follow the "Title or company wrong" row |
| The file check reports another session log problem | Stop and tell the user role-intake's files changed after its check. |
| Title or company wrong | Run `python scripts/role_intake_assemble.py relabel --folder <app_folder>` with `--role` and/or `--company` (and `--slug` if it asks for one); the path it prints is `<app_folder>` from then on. Then Phase 1. |
