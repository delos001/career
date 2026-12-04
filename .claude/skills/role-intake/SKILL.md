---
name: role-intake
description: Starts a new job application by ingesting a job description and relevant communication and creating a folder to hold application related documents and artifacts including the session log. This is the first skill run for a new role; role-research runs next.
---

# role-intake - start a new application

## Operating rules

- Read `rules/global-rules.md` first; operate under it throughout.
- Start each phase by saying "The next step is to" followed by the phase title after the dash, in lower case.

## Resume check - run before Phase 0

Ask: "Is this a new role, or are you resuming one?"

- **New:** go to Phase 0.
- **Resuming:** ask for the APP-NNN and find its folder with `python scripts/paths.py app <APP-NNN>`; use it as `<app_folder>` and never run Phase 4. Then check the folder against the cases below, in order, and follow the first one that is true. For cases 2 to 4, first tell the user in plain words which application this is (the folder name), what is already saved, and the step being picked up; then go there without asking.
  1. **There is no folder** (the lookup fails): the APP-NNN is probably wrong. Tell the user and ask for it again.
  2. **There is no session log:** only the folder was made. Go to Phase 1, skip Phase 4, and run Phase 5. If the company confirmed in Phase 2 is not the one the folder was made for, correct it per *Fixes* after Phase 5.
  3. **There is no `jd.md`:** take the title, company and sources from the session log. If the session log names messages and `comms.md` is missing, run Phase 3. If `<app_folder>/jd_raw.txt` exists, it is the JD: pass it to Phase 6 as `--jd-text-file`; otherwise run Phase 1 first. Then go to Phase 6.
  4. **Otherwise:** take the title and company from the session log, then pick up where the run stopped:
     - `<app_folder>/research.md` exists, or `<app_folder>/scratch/jd_normalize_report.md` starts `# jd_normalize after-headings`: go to Phase 12.
     - `jd.md` has a line marked `## `: go to Phase 11.
     - `<app_folder>/scratch/jd_normalize_report.md` exists: go to Phase 9.
     - `<app_folder>/scratch/jd_leftover.md` exists: the deleted lines were already checked; go to Phase 8's second step, running `show` without dispatching the agent again. It shows only the lines not yet deleted.
     - Otherwise: ask whether the user has finished deleting what is not the posting; go to Phase 8 if so, else Phase 7.

## Phase 0 - Show the intro

- Run `python scripts/display/introduce.py role-intake` and show the output.

## Phase 1 - Read the JD

- Put the JD in `temp/intake/<YYYYMMDD-HHMMSS>_jd.txt`. For a file path or URL, run `python scripts/ingest/jd_extract.py <source> --out <that file>`. For pasted text, write the paste to that file unchanged.
- Read the files to work from the text. Never echo the text back to the user.

## Phase 2 - Confirm title and company

- Take the title and company from the JD; ask the user for either one it does not name.
- Present for confirmation and re-present on corrections until confirmed:

  ```
  Confirm role metadata:
    Title:    <value>
    Company:  <value>
  Reply with corrections or "confirmed".
  ```

## Phase 3 - Solicit other role communications

- Ask the user for any role communications (e.g. a recruiter email). Put each message in its own `temp/intake/<YYYYMMDD-HHMMSS>_comms<n>.txt`, the same way as the JD in Phase 1.
- Output: the JD file path and each message file path, each with its source (URL, original file path, or `"pasted"`), held in context.

## Phase 4 - Create the application folder

- Run `python scripts/app_folder.py --company "<confirmed company>"`. It prints `app_folder`, the APP-NNN and the slug; tell the user the APP-NNN (needed to resume) and the slug. If it stops because the company has no slug, suggest a 2-5 letter lowercase slug drawn from the company name and ask the user to accept it or give their own; re-run with `--slug`. Once it succeeds, never run it again: each success claims a new APP-NNN. A later slug or company change goes through `relabel` (see *Fixes*).

## Phase 5 - Start the session log

- Run `python scripts/role_intake_assemble.py init --folder <app_folder> --company "<confirmed company>" --role "<confirmed title>" --start-date <today>` with `--jd-source` set to the JD's source from Phase 1 and, if there are messages, `--comms-source` set to their sources from Phase 3 joined by `; `.

## Phase 6 - Save the JD

- Run `python scripts/role_intake_assemble.py ingest --folder <app_folder> --jd-text-file <Phase 1 JD file> --title "<confirmed title>" --company "<confirmed company>"`, plus `--comms <message file> "<its source>"` once per message. It saves the messages as `comms.md`, each opened by a line naming its source, and the JD unchanged as `<app_folder>/jd_raw.txt` and copies it to `jd.md`, leaving out a job site's page label near the top (such as LinkedIn's "About the job") and any line that is only a web address. Never edit `jd_raw.txt`.

## Phase 7 - Remove what is not the posting

- Show the user `templates/jd_edit_instruction.md`, with `[jd.md link]` replaced by the link to `<app_folder>/jd.md`. Wait until they say they are done.

## Phase 8 - Check the deletions

- Run `python scripts/ingest/jd_removed.py --folder <app_folder>`. A removed line looks needed when it is a kind `templates/jd_edit_instruction.md` says to keep, or a duty, requirement or other fact about the job. Show each such line one at a time and ask whether it should go back; then show the rest in one list to scan, and ask whether any of those should go back. Once every line is answered, if any should go back, run it again with `--restore` and their line numbers (e.g. `--restore L12 L15`); it puts each line back in its place in `jd.md`.
- Then check for what was missed. Run `python scripts/dispatch_prompt.py jd-leftover-reviewer --folder <app_folder>` and dispatch the jd-leftover-reviewer agent with the printed prompt. Run `python scripts/ingest/jd_leftover.py show --folder <app_folder>`. If it says the list cannot be used, write the problems it lists to `<scratch>/jd_leftover_problems.md`, run the dispatch command again with `--input-file <scratch>/jd_leftover_problems.md`, dispatch the agent with that prompt, and run `show` again; if it still cannot be used, follow Failure Handling.
- Show the user each line it found, one at a time: the line and the reason, with the `jd.md` link. They answer delete or keep. Then run `python scripts/ingest/jd_leftover.py delete --folder <app_folder> --lines <each line to delete>`. Skip it if they keep every line.

## Phase 9 - Normalize the job description

- Run `python scripts/ingest/jd_normalize.py before-headings --jd <app_folder>/jd.md --write`, then `python scripts/ingest/jd_review.py items --folder <app_folder>`. If it prints "Nothing to review.", go to Phase 10.
- If `items` warns that a flagged line was not found, show the user that line and ask whether it needs a fix; they fix `jd.md` or leave it.
- Run `python scripts/dispatch_prompt.py jd-form-reviewer --folder <app_folder>` and dispatch the jd-form-reviewer agent with the printed prompt. Run `python scripts/ingest/jd_review.py show --folder <app_folder>`. If it says the verdicts cannot be used, write the problems it lists to `<scratch>/jd_review_problems.md`, run the dispatch command again with `--input-file <scratch>/jd_review_problems.md`, dispatch the agent with that prompt, and run `show` again; if they still cannot be used, follow Failure Handling.
- Show the user each proposed fix, one at a time: one plain sentence saying what is wrong, then the line as it is now and as it would be, with the `jd.md` and `jd_raw.txt` links. Nothing else. They approve it, reject it, or say they will make their own change. Never show the items the agent dismissed. If `show` or `apply` prints that the approval step can be dropped, tell the user and ask whether to drop it.
- Then show each question, one at a time: the question, then each option as the line is now and as it would be, with the `jd.md` link. The user picks an option, leaves the line as it is, or says they will make their own change.
- Run `python scripts/ingest/jd_review.py apply --folder <app_folder>` naming every proposed fix in `--approve`, `--reject` or `--own`, and every question in `--choose <id>:<letter>` (e.g. `--choose R-004:A`), `--reject` (left as it is) or `--own`. Then the user makes each own change it lists, at the line number it gives.
- If `jd.md` changed (an approved fix or the user's own change), run this phase again from the start; items already answered are not reviewed again, so it ends at "Nothing to review." Phase 10 uses the "Likely headings" list from that last run.

## Phase 10 - Confirm the JD headings

Definitions:

- Heading: a line that names a section of the posting (`Responsibilities`). A section name glued inside a line (`...business needs. What You Will Do In this role, ...`) is a heading too, however much text follows it: whether a line is a heading is a question of form, not of what the section says.
- Subheading: a line that divides the section above it into parts. A label opening a line (`Performance Measurement and Diagnosis:`) is a subheading only when the text after it is more than one sentence and the line of text above or below does not also open with a label. A label opening a one-sentence line (`Partnerships: Partner with ...`), or one of a run of labeled lines (`Pay: ...` above `Location: ...`), stays in its line, so a list of labeled items is not split.
- A colon at the end does not by itself make a line a subheading.

Steps:

1. Take the "Likely headings" list that Phase 9 printed. Remove from the list any entry that is not a heading (this changes the list, not `jd.md`). Add to the list any heading it missed, spelled exactly as in the JD.
2. Where it is unclear whether a line is a heading, or which heading level it belongs to, ask the user, one question at a time.
3. Find text with no heading of its own that would fall under an unrelated heading (pay, benefits, an equal-opportunity statement, a company description after the last part of a section). For each, suggest a generic heading (such as `Compensation`) and ask the user, one at a time.
4. If the list is now empty, ask the user to confirm the posting has no headings, with the `jd.md` link. Once confirmed, go to Phase 11, which then runs with `--no-headings`.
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

## Phase 11 - Finish the layout

- Run `python scripts/ingest/jd_normalize.py after-headings --jd <app_folder>/jd.md --write`, adding `--no-headings` if Phase 10 found the JD has none.
- If it reports lines "Not yet in form", the script missed a case. Fix each line in `jd.md` yourself as named (layout only, never words) and re-run, at most twice. Log each case in `design/build_issues.md` so the script gets fixed. If lines are still not in form after the second re-run, follow Failure Handling: tell the user which lines, and offer to go on with them as they are or stop.

## Phase 12 - Check the application files

- Run `python scripts/role_intake_qc.py check --folder <app_folder>`. Fix anything it reports per *Fixes*, then re-check. If a check still fails after two fixes, stop and tell the user which check fails and why.

## Phase 13 - Hand off to role-research

- Give the user the folder path and the `jd.md`, `comms.md` (if any) and session log paths. Ask them to review the files and raise anything wrong, or say "approved". Do not show the text.
- On a correction, fix it per *Fixes*, re-run Phase 12, and return here.
- On approval, tell the user to run `/role-research`.

## Fixes

| Wrong | Fix |
|---|---|
| JD wrong or missing, or `jd_raw.txt` missing | Phase 1, Phase 5 with `--replace`, then Phases 6 to 11 (Phase 6 without `--comms`; `comms.md` stays as it is) |
| Messages wrong or missing | Phase 3, Phase 5 with `--replace`, then Phase 6 with only `--folder` and the `--comms` pairs (`jd.md` stays as it is) |
| `jd.md` lost its `**Role:**`, `**Company:**` or `---` line | Put the lines back at the top as `**Role:** <confirmed title>`, `**Company:** <confirmed company>`, a blank line, `---` |
| Messages saved that should not be | Ask the user before deleting `<app_folder>/comms.md`, then Phase 5 with `--replace` and no `--comms-source` |
| `jd.md` missing or empty | Phase 6 with `--jd-text-file <app_folder>/jd_raw.txt` and no `--comms`, then Phases 7 to 11 |
| A JD line wrongly made a heading | Run `python scripts/ingest/jd_headings.py <app_folder>/jd.md --unmark "<heading>"` (the heading as it reads, without its mark) and show the user the before/after it prints; once they confirm, run it again with `--write`, then Phase 11 |
| `jd.md` edited wrongly | Phase 6 with `--jd-text-file <app_folder>/jd_raw.txt` and no `--comms` (`comms.md` stays as it is), then Phases 7 to 11 |
| A JD heading missed or at the wrong level | Phase 10 for those headings, then Phase 11 |
| Session log wrong (a source, the comms entry, a field, an APP-NNN that does not match the folder) | Phase 5 with `--replace`; it takes the APP-NNN from the folder name |
| Folder name not `<slug>_APP-NNN_YYYY-MM` | It was renamed outside the skill. Tell the user the name it should have; do not rename it yourself |
| Title, company or slug (before Phase 5, run Phase 5 first) | `python scripts/role_intake_assemble.py relabel --folder <app_folder>` with `--role`, `--company` and/or `--slug` (it asks for `--slug` when a corrected company is new); the path it prints is `<app_folder>` from then on |
