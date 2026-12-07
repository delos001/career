---
name: role-intake
description: Starts a new job application by ingesting a job description and relevant communication and creating a folder to hold application related documents and artifacts including the session log. This is the first skill run for a new role; jd-clean runs next.
---

# role-intake - start a new application

## Operating rules

- Read `rules/global-rules.md` first; operate under it throughout.
- Start each phase by saying "The next step is to" followed by the phase title after the dash, in lower case.

## Phase 0 - Show the intro

- Run `python scripts/display/introduce.py role-intake` and show the output.
- Ask: "Paste or link the job description, or give the APP-NNN to resume an application." Given an APP-NNN, run the resume check; otherwise go to Phase 1.

## Resume check

Find the folder with `python scripts/paths.py app <APP-NNN>`; use it as `<app_folder>` and never run Phase 4. Then check the folder against the cases below, in order, and follow the first one that is true. For cases 2 to 4, first tell the user in plain words which application this is (the folder name), what is already saved, and the step being picked up; then go there without asking.

1. **There is no folder** (the lookup fails): the APP-NNN is probably wrong. Tell the user and ask for it again.
2. **There is no session log:** only the folder was made. Run Phases 1 to 3, skip Phase 4, then go on from Phase 5. If the company confirmed in Phase 2 is not the one the folder was made for, correct it per *Fixes* after Phase 5.
3. **There is no `jd.md`:** take the title, company and sources from the session log. If the session log names messages and `comms.md` is missing, run Phase 3. If `<app_folder>/jd_raw.txt` exists, it is the JD: pass it to Phase 6 as `--jd-text-file`; otherwise run Phase 1 first. Then go to Phase 6.
4. **Otherwise:** the files are saved. Take the title and company from the session log and go to Phase 7; `/jd-clean` picks up any cleaning already started.

## Phase 1 - Read the JD

- Take the JD the user gave in Phase 0; when this phase runs from the resume check or *Fixes*, ask for it. Put it in `temp/intake/<YYYYMMDD-HHMMSS>_jd.txt`. For a file path or URL, run `python scripts/ingest/jd_extract.py <source> --out <that file>`. For pasted text, write the paste to that file unchanged.
- Read the file to work from the text. Never echo the text back to the user.

## Phase 2 - Confirm title and company

- Take the title and company from the JD; ask the user for either one it does not name.
- Run `python scripts/company_slug.py lookup --company "<company>"`. It prints the company's recorded slug, or nothing for a new company. For a new company, suggest a 2-5 letter lowercase slug drawn from the company name and mark it `(new)`; a recorded slug is shown without the mark. A recorded slug is not changed here; a user who wants it changed uses `relabel` after Phase 5 (see *Fixes*).
- Present for confirmation; on a correction to the company, run the lookup again; re-present until confirmed:

  ```
  Confirm role metadata:
    Title:    <value>
    Company:  <value>
    Slug:     <value>  (new)
  Reply with corrections or "confirmed".
  ```

## Phase 3 - Solicit other role communications

- Ask: "Do you have any recruiter or hiring-manager messages for this role? Paste or link them, or say none." If the user already gave messages with the job description, name them and ask only whether there are more. Put each message in its own `temp/intake/<YYYYMMDD-HHMMSS>_comms<n>.txt`, the same way as the JD in Phase 1.
- Output: the JD file path and each message file path, each with its source (URL, original file path, or `"pasted"`), held in context.

## Phase 4 - Create the application folder

- Run `python scripts/app_folder.py --company "<confirmed company>"`, adding `--slug <confirmed slug>` when the slug is new. It prints `app_folder`, the APP-NNN and the slug; tell the user the APP-NNN (needed to resume). Once it succeeds, never run it again: each success claims a new APP-NNN. A later slug or company change goes through `relabel` (see *Fixes*).

## Phase 5 - Start the session log

- Run `python scripts/role_intake_assemble.py init --folder <app_folder> --company "<confirmed company>" --role "<confirmed title>" --start-date <today>` with `--jd-source` set to the JD's source from Phase 1 and, if there are messages, `--comms-source` set to their sources from Phase 3 joined by `; `.

## Phase 6 - Save the JD

- Run `python scripts/role_intake_assemble.py ingest --folder <app_folder> --jd-text-file <Phase 1 JD file> --title "<confirmed title>" --company "<confirmed company>"`, plus `--comms <message file> "<its source>"` once per message. It saves the messages as `comms.md`, each opened by a line naming its source, and the JD unchanged as `<app_folder>/jd_raw.txt` and copies it to `jd.md`, leaving out a job site's page label near the top (such as LinkedIn's "About the job") and any line that is only a web address. Never edit `jd_raw.txt`.

## Phase 7 - Check the application files

- Run `python scripts/role_intake_qc.py check --folder <app_folder>`. Fix anything it reports per *Fixes*, then re-check. If a check still fails after two fixes, stop and tell the user which check fails and why.

## Phase 8 - Hand off to jd-clean

- Give the user the folder path and the `jd.md`, `comms.md` (if any) and session log paths as links, in case they want to look; nothing has to be re-checked. Do not show the text. Ask: "Is there anything else to address or discuss before moving on to cleaning the job description? If not, say approved."
- On a correction, fix it per *Fixes*, re-run Phase 7, and return here.
- On approval, tell the user to run `/jd-clean`. If `JD Cleaned Date` in the session log has a date (a fix that left `jd.md` as it was), say instead that the job description is already cleaned, and to go back to the skill they came from.

## Fixes

Once research has run, `--replace` is refused: correct the session log's line by hand instead.

| Wrong | Fix |
|---|---|
| JD wrong or missing, or `jd_raw.txt` missing | Phase 1, Phase 5 with `--replace`, then Phase 6 without `--comms` (`comms.md` stays as it is) |
| Messages wrong or missing | Phase 3, Phase 5 with `--replace`, then Phase 6 with only `--folder` and the `--comms` pairs (`jd.md` stays as it is) |
| Messages saved that should not be | Ask the user before deleting `<app_folder>/comms.md`, then Phase 5 with `--replace` and no `--comms-source` |
| `jd.md` lost its `**Role:**`, `**Company:**` or `---` line | Put the lines back at the top as `**Role:** <confirmed title>`, `**Company:** <confirmed company>`, a blank line, `---` |
| `jd.md` missing or empty | Phase 6 with `--jd-text-file <app_folder>/jd_raw.txt` and no `--comms` |
| Session log wrong (a source, the comms entry, a field, an APP-NNN that does not match the folder) | Phase 5 with `--replace`; it takes the APP-NNN from the folder name |
| Folder name not `<slug>_APP-NNN_YYYY-MM` | It was renamed outside the skill. Tell the user the name it should have; do not rename it yourself |
| Title, company or slug (before Phase 5, run Phase 5 first) | `python scripts/role_intake_assemble.py relabel --folder <app_folder>` with `--role`, `--company` and/or `--slug` (it asks for `--slug` when a corrected company is new); the path it prints is `<app_folder>` from then on |
