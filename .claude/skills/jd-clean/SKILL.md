---
name: jd-clean
description: Clean the job description that role-intake saved into jd.md - the user deletes what is not the posting, the layout is fixed, the headings are confirmed - and record the date it was cleaned in the session log. Run after role-intake; role-research runs next. Run again on any application to rebuild jd.md from the original text, reusing or redoing the earlier deletions and headings.
---

# jd-clean - clean the job description

## Operating rules

- Read `rules/global-rules.md` first; operate under it throughout.
- Start each phase by saying "The next step is to" followed by the phase title after the dash, in lower case.

## Resume check - run before Phase 0

Ask for the APP-NNN and find its folder with `python scripts/paths.py app <APP-NNN>`; use it as `<app_folder>`. Then check the folder against the cases below, in order, and follow the first one that is true. For cases 3 and 4, take the title and company from the session log, and first tell the user in plain words which application this is (the folder name); for case 4, also the step being picked up.

1. **There is no folder** (the lookup fails): the APP-NNN is probably wrong. Tell the user and ask for it again.
2. **Any of `jd.md`, `jd_raw.txt` or the session log is missing:** role-intake has not finished. Tell the user to run `/role-intake` and give it this APP-NNN, and stop.
3. **`JD Cleaned Date` in the session log has a date, or the line is missing (an older application):** the job description was cleaned before. Ask whether to rebuild it from the original text; if `<app_folder>/jd_needs.md` or `<app_folder>/scratch/jd_sentences.md` exists, say in the same question that role-extract and every later step will then have to run again. If so, go to Phase 0 and then Phase 1, else stop.
4. **Otherwise** (the date is pending), pick up where the run stopped:
   - `<app_folder>/scratch/jd_normalize_report.md` starts `# jd_normalize after-headings` and does not list lines `Not yet in form`: go to Phase 8.
   - That report starts `# jd_normalize after-headings`, or it exists and `jd.md` has a line marked `## `: go to Phase 7. If `jd.md` has no line marked `## `, first ask the user to confirm the posting has no headings, with the `jd.md` link; if it has, go to Phase 6 instead.
   - `<app_folder>/scratch/jd_normalize_report.md` exists: go to Phase 5.
   - `<app_folder>/scratch/jd_leftover.md` exists: go to Phase 4, running `show` without dispatching the agent again. It shows only the lines not yet deleted.
   - `<app_folder>/scratch/jd_removed_done.txt` exists: the deleted lines were already checked; go to Phase 4.
   - Otherwise: go to Phase 0. Then, on a rerun (see Phase 1), go to Phase 1's question; else go to Phase 2. This is a first run, or one stopped while the user was deleting or answering the deletion check; showing the instruction again does no harm.

## Phase 0 - Show the intro

- Run `python scripts/display/introduce.py jd-clean` and show the output.

## Phase 1 - Rebuild from the original text

Only on a rerun (resume case 3). `save` below creates `<app_folder>/scratch/jd_before_rerun.md`; while it exists the run is a rerun. Phase 9 removes it when it writes the cleaned date.

- Run `python scripts/ingest/jd_rerun.py save --folder <app_folder>`. It keeps the cleaned `jd.md` in scratch, and moves role-extract's files for the old `jd.md` into `<app_folder>/scratch/before_rerun/`, so role-extract starts over.
- Run `python scripts/role_intake_assemble.py ingest --folder <app_folder> --jd-text-file <app_folder>/jd_raw.txt --title "<title>" --company "<company>"`. It rebuilds `jd.md` from the original text and sets the JD cleaned date back to pending.
- Ask: "Reuse your earlier deletions, or make them again?"
  - **Reuse:** run `python scripts/ingest/jd_rerun.py deletions --folder <app_folder>`. If it lists lines back in full that the earlier cleaning cut part of, show each to the user, one at a time, with the `jd.md` link; they shorten it again or leave it. Then go to Phase 3, which shows the replayed deletions. If it reports an error, nothing was deleted: go to Phase 2.
  - **Again:** go to Phase 2.

## Phase 2 - Remove what is not the posting

- Show the user `templates/jd_edit_instruction.md`, with `[jd.md link]` replaced by the link to `<app_folder>/jd.md`. Wait until they say they are done.

## Phase 3 - Check the deletions

- Run `python scripts/ingest/jd_removed.py --folder <app_folder>`. A removed line looks needed when it is a kind `templates/jd_edit_instruction.md` says to keep, or a duty, requirement or other fact about the job. Show each such line one at a time and ask whether it should go back; then show the rest in one list to scan, and ask whether any of those should go back. Once every line is answered, run it again with `--done`, adding `--restore` and the line numbers of any that should go back (e.g. `--restore L12 L15 --done`); it puts each line back in its place in `jd.md` and records the check as finished.

## Phase 4 - Check for lines the job site added

- Run `python scripts/dispatch_prompt.py jd-leftover-reviewer --folder <app_folder>` and dispatch the jd-leftover-reviewer agent with the printed prompt. Run `python scripts/ingest/jd_leftover.py show --folder <app_folder>`. If it says the list cannot be used, write the problems it lists to `<app_folder>/scratch/jd_leftover_problems.md`, run the dispatch command again with `--input-file <app_folder>/scratch/jd_leftover_problems.md`, dispatch the agent with that prompt, and run `show` again; if it still cannot be used, follow Failure Handling.
- Show the user each line it found, one at a time: the line and the reason, with the `jd.md` link. They answer delete or keep. Then run `python scripts/ingest/jd_leftover.py delete --folder <app_folder> --lines <each line to delete>`. Skip it if they keep every line.

## Phase 5 - Normalize the job description

- Run `python scripts/ingest/jd_normalize.py before-headings --jd <app_folder>/jd.md --write`, then `python scripts/ingest/jd_review.py items --folder <app_folder>`. If it prints "Nothing to review.", go to Phase 6.
- If `items` warns that a flagged line was not found, show the user that line and ask whether it needs a fix; they fix `jd.md` or leave it.
- Run `python scripts/dispatch_prompt.py jd-form-reviewer --folder <app_folder>` and dispatch the jd-form-reviewer agent with the printed prompt. Run `python scripts/ingest/jd_review.py show --folder <app_folder>`. If it says the verdicts cannot be used, write the problems it lists to `<app_folder>/scratch/jd_review_problems.md`, run the dispatch command again with `--input-file <app_folder>/scratch/jd_review_problems.md`, dispatch the agent with that prompt, and run `show` again; if they still cannot be used, follow Failure Handling.
- Show the user each proposed fix, one at a time: one plain sentence saying what is wrong, then the line as it is now and as it would be, with the `jd.md` and `jd_raw.txt` links. Nothing else. They approve it, reject it, or say they will make their own change. Never show the items the agent dismissed.
- Then show each question, one at a time: the question, then each option as the line is now and as it would be, with the `jd.md` link. The user picks an option, leaves the line as it is, or says they will make their own change.
- Run `python scripts/ingest/jd_review.py apply --folder <app_folder>` naming every proposed fix in `--approve`, `--reject` or `--own`, and every question in `--choose <id>:<letter>` (e.g. `--choose R-004:A`), `--reject` (left as it is) or `--own`. Then the user makes each own change it lists, at the line number it gives.
- If `jd.md` changed (an approved fix or the user's own change), run this phase again from the start; items already answered are not reviewed again, so it ends at "Nothing to review." Phase 6 uses the "Likely headings" list from that last run.

## Phase 6 - Confirm the JD headings

On a rerun, first ask: "Reuse your earlier headings, or confirm them again?" On **reuse**, run `python scripts/ingest/jd_rerun.py headings --folder <app_folder>`:

- If it reports an error, nothing was written: confirm the headings again (steps 1 to 9).
- If it says the earlier cleaning marked no headings, go to Phase 7 with `--no-headings`.
- Otherwise run step 3 over the whole JD: a line put back this time but left out last time, or misplaced by the replay, can sit under an unrelated heading. An added heading it could not place goes through step 3 too.
- Make a list of the headings it could not place and those accepted in step 3, then run steps 2 and 5 to 9 on it (skip steps 1 and 4). If the list is empty, go to Phase 7.

Definitions:

- Heading: a line that names a section of the posting (`Responsibilities`). A section name glued inside a line (`...business needs. What You Will Do In this role, ...`) is a heading too, however much text follows it: whether a line is a heading is a question of form, not of what the section says.
- Subheading: a line that divides the section above it into parts. A label opening a line (`Performance Measurement and Diagnosis:`) is a subheading only when the text after it is more than one sentence and the line of text above or below does not also open with a label. A label opening a one-sentence line (`Partnerships: Partner with ...`), or one of a run of labeled lines (`Pay: ...` above `Location: ...`), stays in its line, so a list of labeled items is not split.
- A colon at the end does not by itself make a line a subheading.

Steps:

1. Take the "Likely headings" list that Phase 5 printed. Remove from the list any entry that is not a heading (this changes the list, not `jd.md`). Add to the list any heading it missed, spelled exactly as in the JD.
2. Where it is unclear whether a line is a heading, or which heading level it belongs to, ask the user, one question at a time.
3. Find text with no heading of its own that would fall under an unrelated heading (pay, benefits, an equal-opportunity statement, a company description after the last part of a section). For each, suggest a generic heading (such as `Compensation`) and ask the user, one at a time.
4. If the list is now empty, ask the user to confirm the posting has no headings, with the `jd.md` link. Once confirmed, go to Phase 7, which then runs with `--no-headings`.
5. Test the list: run `python scripts/ingest/jd_headings.py <app_folder>/jd.md` with `--heading "<heading>"` for each heading, `--subheading "<subheading>"` for each subheading, and `--add "<heading>" <line>` (or `--add-sub`) for each heading accepted in step 3, `<line>` being the `jd.md` line it goes before. Do not add `--write`.
6. Fix what the test reports, and read each before/after it prints:
   - "does not appear": correct the heading's spelling;
   - "appears N times": add `--nth "<heading>" <N>` for the one that is the heading;
   - a before/after where the cut falls inside a sentence: drop that heading from the list and ask the user about it.
7. Show the list for confirmation:

   ```
   Confirm the JD section headings (open jd.md to check or edit: <link to <app_folder>/jd.md>):
     <heading>
       <subheading>
     <heading>  (added)
   Reply with corrections or "confirmed".
   ```

8. On corrections, repeat steps 5 to 7.
9. Once confirmed, run the same command with `--write`. It marks each heading `## ` and each subheading `### `. Later steps treat only marked lines as headings.

## Phase 7 - Finish the layout

- Run `python scripts/ingest/jd_normalize.py after-headings --jd <app_folder>/jd.md --write`, adding `--no-headings` if the user confirmed the posting has no headings (Phase 6, or the resume check).
- If it reports lines "Not yet in form", the script missed a case. Fix each line in `jd.md` yourself as named (layout only, never words) and re-run, at most twice. Log each case in `design/build_issues.md` so the script gets fixed. If lines are still not in form after the second re-run, follow Failure Handling: tell the user which lines, and offer to go on with them as they are or stop.

## Phase 8 - Check the job description

- Run `python scripts/role_intake_qc.py check --folder <app_folder>`. Fix anything it reports per *Fixes*, then re-check. If a check still fails after two fixes, stop and tell the user which check fails and why.

## Phase 9 - Hand off

- Give the user the `jd.md` path as a link, in case they want to look; nothing has to be re-checked. Do not show the text. Ask: "Is there anything else to address or discuss before moving on? If not, say approved."
- On a correction, fix it per *Fixes*, re-run Phase 8, and return here.
- On approval, run `python scripts/role_intake_assemble.py cleaned --folder <app_folder> --date <today>`. Then tell the user to run `/role-extract` if `research.md` exists, else `/role-research`.

## Fixes

| Wrong | Fix |
|---|---|
| `jd.md` lost its `**Role:**`, `**Company:**` or `---` line | Put the lines back at the top as `**Role:** <title>`, `**Company:** <company>`, a blank line, `---` |
| `jd.md` missing, empty or edited wrongly | Run Phase 1's `ingest` command (without `save`), then Phases 2 to 7 |
| A JD line wrongly made a heading | Run `python scripts/ingest/jd_headings.py <app_folder>/jd.md --unmark "<heading>"` (the heading as it reads, without its mark) and show the user the before/after it prints; once they confirm, run it again with `--write`, then Phase 7 |
| A JD heading missed or at the wrong level | Phase 6 for those headings, then Phase 7 |
| The user wants to cancel a rerun under way | Run `python scripts/ingest/jd_rerun.py restore --folder <app_folder>`. It puts back the cleaned `jd.md`, role-extract's files and the JD cleaned date from before the rerun. Then stop |
| The original text (`jd_raw.txt`) wrong or missing; title, company, messages, folder name or session log wrong | Fixed by role-intake: tell the user to run `/role-intake` with this APP-NNN |
