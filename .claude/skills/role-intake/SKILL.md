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
- **Resuming:** ask for the APP-NNN and find its folder with `python scripts/paths.py app <APP-NNN>`; use it as `<app_folder>` and never run Phase 3. Then check the folder against the cases below, in order, and follow the first one that is true. For cases 2 to 4, first tell the user in plain words which application this is (the folder name), what is already saved, and the step being picked up; then go there without asking.
  1. **There is no folder** (the lookup fails): the APP-NNN is probably wrong. Tell the user and ask for it again.
  2. **There is no `jd.md`:** go to Phase 1.
  3. **There is no session log:** run Phase 2 on `jd.md` and `comms.md`, then Phases 5 to 10, skipping Phase 5 if the user says they already deleted what is not the posting. Ask the user where the JD and messages came from, since Phase 1's sources are not on disk.
  4. **Otherwise:** go to Phase 11.

## Phase 0 - Show the intro

- Run `python scripts/display/introduce.py role-intake` and show the output.

## Phase 1 - Read the JD

- Put the JD in `temp/intake/<YYYYMMDD-HHMMSS>_jd.txt`. For a file path or URL, run `python scripts/ingest/jd_extract.py <source> --out <that file>`. For pasted text, write the paste to that file unchanged.
- Ask the user for any role communications (e.g. a recruiter email) and put them in `..._comms.txt` the same way.
- Read the files to work from the text. Never echo the text back to the user.
- Output: the JD and comms file paths and each one's source (URL, original file path, or `"pasted"`), held in context.

## Phase 2 - Confirm title and company

- Take the title and company from the JD; ask the user for either one it does not name.
- Present for confirmation and re-present on corrections until confirmed:

  ```
  Confirm role metadata:
    Title:    <value>
    Company:  <value>
  Reply with corrections or "confirmed".
  ```

## Phase 3 - Create the application folder

- Run `python scripts/assemble.py folder --company "<confirmed company>"`. It prints `app_folder`, the APP-NNN and the slug; tell the user the slug. If it stops because the company has no slug, suggest a 2-5 letter lowercase slug drawn from the company name and ask the user to accept it or give their own; re-run with `--slug`. Once it succeeds, never run it again: each success claims a new APP-NNN. A later slug or company change goes through `relabel` (see *Fixes*).

## Phase 4 - Save the JD

- Run `python scripts/assemble.py ingest --folder <app_folder> --jd-text-file <Phase 1 JD file> --title "<confirmed title>" --company "<confirmed company>"`, plus `--comms-text-file <Phase 1 comms file>` if there is one. It saves the JD unchanged as `<app_folder>/jd_raw.txt` and copies it to `jd.md`. Never edit `jd_raw.txt`.

## Phase 5 - Remove what is not the posting

- Show the user `templates/jd_edit_instruction.md`, with `[jd.md link]` replaced by the link to `<app_folder>/jd.md`. Wait until they say they are done.

## Phase 6 - Check the removed lines

- Run `python scripts/ingest/jd_removed.py --folder <app_folder>` and show its list. Ask whether any line should go back; the user puts it back in `jd.md`. Re-run after any change.

## Phase 7 - Fix the layout

- Run `python scripts/ingest/jd_form.py before-headings --jd <app_folder>/jd.md --write`. Show each item under "For you to check" to the user, one at a time, with the `jd.md` link; they fix it in `jd.md` or leave it. Re-run after any change. Keep its "Likely headings" list for Phase 8.

## Phase 8 - Confirm the JD headings

- Check the "Likely headings" list against `jd.md` and drop lines that are not headings. Add any heading it missed, spelled exactly as in the JD. A run-in label (`Performance Measurement and Diagnosis:` opening a line) is a subheading. A subheading divides the section above it; a heading ending in a colon is not a subheading for that reason alone. Ask the user, one question at a time, where it is unclear whether a line is a heading or which level it is. If the JD has no headings, tell the user and go to Phase 9.
- Run `python scripts/ingest/jd_headings.py <app_folder>/jd.md --heading "<heading>"`, repeating `--heading` for each section heading and `--subheading` for each subheading, without `--write`. Correct the spelling of a heading it reports missing; for one it reports more than once, add `--nth "<heading>" <N>` for the occurrence that is the heading. Where a cut falls inside a sentence, drop that heading and ask the user about it.
- For text with no heading of its own that would fall under an unrelated heading (pay, benefits, an equal-opportunity statement, recruiter details), suggest a generic heading (such as `Compensation`) and ask the user, one at a time. Add each accepted one with `--add "<heading>" <line>` (or `--add-sub`), `<line>` being the `jd.md` line it goes before.
- Present for confirmation and re-present on corrections until confirmed:

  ```
  Confirm the JD section headings (open jd.md to check or edit: <link to <app_folder>/jd.md>):
    <heading>
      <subheading>
    <heading>  (added)
  Reply with corrections or "confirmed".
  ```

- If the user changed the list, dry-run the changed list and handle its report as above, then confirm again. Run the confirmed list with `--write`. It marks each heading `## ` and each subheading `### `; role-extract takes only marked lines as headings.

## Phase 9 - Finish the layout

- Run `python scripts/ingest/jd_form.py after-headings --jd <app_folder>/jd.md --write`. If it reports lines "Not yet in form", fix each in `jd.md` as named, re-run, and log the case in `design/build_issues.md`.

## Phase 10 - Start the session log

- Run `python scripts/assemble.py init --folder <app_folder> --company "<confirmed company>" --role "<confirmed title>" --start-date <today>` with `--jd-source` and, if there are messages, `--comms-source`, each set to the Phase 1 source.

## Phase 11 - Check the application files

- Run `python scripts/role_intake_qc.py check --folder <app_folder>`. Fix anything it reports per *Fixes*, then re-check.

## Phase 12 - Hand off to role-research

- Give the user the folder path and the `jd.md`, `comms.md` (if any) and session log paths. Ask them to review the files and raise anything wrong, or say "approved". Do not show the text.
- On a correction, fix it per *Fixes*, re-run Phase 11, and return here.
- On approval, tell the user to run `/role-research`.

## Fixes

| Wrong | Fix |
|---|---|
| JD or messages wrong or missing | Phase 1, Phases 4 to 9, then Phase 10 with `--replace` |
| A JD line wrongly made a heading, or `jd.md` edited wrongly | Phase 4 with `--jd-text-file <app_folder>/jd_raw.txt` and no `--comms-text-file` (`comms.md` stays as it is), then Phases 5 to 9 |
| A JD heading missed or at the wrong level | Phase 8 for those headings, then Phase 9 |
| Session log wrong (a source, the comms entry, a field) | Phase 10 with `--replace` |
| Title, company or slug | `python scripts/assemble.py relabel --folder <app_folder>` with `--role`, `--company` and/or `--slug` (it asks for `--slug` when a corrected company is new); the path it prints is `<app_folder>` from then on |
