---
name: role-intake
description: Starts a new job application by making its folder and session log, then saves the job description and any recruiter or hiring-manager messages. Run first for a new role.
---

# role-intake - start a new application

## Operating rules

- Read `rules/global-rules.md` first; operate under it throughout.
- Start each phase by saying "The next step is to" followed by the phase title after the dash, in lower case.
- Every question to the user is one message with nothing else in it, in this form: one line saying what is needed or what was found; any details as short indented lines (the ways to give something, the values to check); one question ending with its answers in brackets. Use the wording given in quotes, filling in the `<...>` parts. A status that needs no answer is one line.
- A session log field is filled only once the file related to that field is saved. A field still `_(pending)_` is a step not yet done; the resume check finds the step from these fields.

## Phase 0 - Show the intro

- Run `python scripts/display/introduce.py role-intake` and show the output.
- Ask: "New application, or resuming one? (new / the APP number, such as APP-031)". Given an APP-NNN, run the resume check; for a new application, go to Phase 1.

## Resume check

Find the folder with `python scripts/paths.py app <APP-NNN>`; use it as `<app_folder>` and never run `app_folder.py start`. Then check against the cases below, in order, and follow the first one that is true. For cases 3 to 7, first say, in one line: "Resuming <folder name>: <what is saved>. Next: <the step's title>." Then go there without asking.

1. **There is no folder** (the lookup fails): ask: "No application <APP-NNN> found. Which APP number? (such as APP-031)".
2. **There is no session log:** the run stopped inside Phase 1. Run Phase 1's `init` command, then check again.
3. **`JD source` is pending:** go to Phase 2. If `<app_folder>/jd_raw.txt` exists, it is saved: ask only where it came from, then run `set`.
4. **`Company` or `Role` is pending:** go to Phase 3, working from `<app_folder>/jd_raw.txt`.
5. **`Comms source` is pending:** go to Phase 5. If `<app_folder>/scratch/comms<n>.txt` files exist, those messages are saved: ask only each saved one's source and whether there are more (Phase 5), and number new files after them.
6. **`JD file` or `Comms file` is pending:** go to Phase 6, with the title and company from the session log. The message files are `<app_folder>/scratch/comms<n>.txt`, paired in order with the sources in `Comms source`.
7. **Otherwise:** the files are saved. Go to Phase 7; `/jd-clean` picks up any cleaning already started.

## Phase 1 - Create the application folder

- Run `python scripts/app_folder.py start`. It claims the next APP-NNN and creates the folder, named `new_<APP-NNN>_<YYYY-MM>` until Phase 4; it prints `<app_folder>`, then the APP-NNN. Run it once per application: each run claims a new APP-NNN.
- Run `python scripts/role_intake_assemble.py init --folder <app_folder> --start-date <today>`.
- Say: "This application is <APP-NNN>; use it to resume."

## Phase 2 - Read the JD

- Ask:

  ```
  I need the job description.
    Best: save it in <link to `<app_folder>`> (any name; PDF, Word or text is fine)
    Or:   paste it here, or give a file path or URL
  How will you give it? (saved / paste / path or URL)
  ```

- If the user also gives recruiter or hiring-manager messages, save each as `<app_folder>/scratch/comms<n>.txt`, numbered from 1, the same way as the JD below; Phase 5 asks their sources. If one paste holds both the job description and a message, say: "This paste holds the job description and a message. Please send them separately."
- Save it as `<app_folder>/jd_raw.txt`:
  - A file the user saved in the folder as `jd_raw.txt`: it is already saved; leave it as it is.
  - Any other file, in the folder or elsewhere, or a URL: run `python scripts/ingest/jd_extract.py <source> --out <app_folder>/jd_raw.txt`. A file the user saved in the folder for this is a working copy: once `jd_raw.txt` is written, move it into `<app_folder>/scratch/`. If it cannot be moved, say: "<file name> is open. Close it and tell me when done.", then move it.
  - Pasted text: write the paste to that file unchanged.
- The source is the URL or the file path outside the folder. For a file saved in the folder or pasted text, ask: "Where did this job description come from? (its URL / pasted)".
- Run `python scripts/role_intake_assemble.py set --folder <app_folder> --jd-source "<source>"`.
- Read the file to work from the text. Never echo the text back to the user. If it is not a job description (a sign-in page, an error page, a page with no posting), ask: "That gave me <what it is, such as a sign-in page>, not the job posting. Save the posting as a file in <link to `<app_folder>`> instead? (saved / paste / another path or URL)". The new text replaces `jd_raw.txt`.

## Phase 3 - Confirm title and company

- Obtain the title and company from the JD. For either one it does not name, ask: "The job description does not name the <job title / company>. What is it?"
- Run `python scripts/company_slug.py lookup --company "<company>"`. It prints the company's recorded slug, or nothing for a new company. For a new company, suggest a 2-5 letter lowercase slug drawn from the company name and mark it `(new)`; a recorded slug is shown without the mark. A recorded slug is not changed here; a user who wants it changed uses `relabel` after Phase 4 (see *Fixes*).
- Present for confirmation; on a correction to the company, run the lookup again; re-present until confirmed:

  ```
  The role, from the job description:
    Title:       <value>
    Company:     <value>
    Short name:  <slug>  (new; the folder becomes <slug>_<APP-NNN>_<YYYY-MM>)
  Are these right? (confirmed / your corrections)
  ```

  For a recorded slug, the Short name line ends `(used for this company before)`.

## Phase 4 - Name the application folder

- Run `python scripts/role_intake_assemble.py relabel --folder <app_folder> --company "<confirmed company>" --role "<confirmed title>"`, adding `--slug <confirmed slug>` when the slug is new. The path it prints is `<app_folder>` from then on. If it says the folder could not be renamed, nothing was changed: say "A file in the application folder is open. Close it and tell me when done.", then run it again.

## Phase 5 - Solicit other role communications

- Ask:

  ```
  Any recruiter or hiring-manager messages about this role?
    Save them in <link to `<app_folder>`>, paste them here, or give a file path or URL
  Do you have any? (saved / paste / path or URL / none)
  ```

  If messages were saved in Phase 2, ask instead: "<N> message(s) already saved. Any more? (saved / paste / path or URL / none)".
- Save each message as `<app_folder>/scratch/comms<n>.txt`, the same way as the JD in Phase 2, numbered after any already saved.
- For each message whose source is not its URL or file path, ask, one per message: "Where did message <n> come from? (its URL, or a few words such as LinkedIn message)".
- Run `python scripts/role_intake_assemble.py set --folder <app_folder> --comms-source "<sources>"`, the sources in message order joined by `; `, or `none` when there are none.

## Phase 6 - Save the JD

- Run `python scripts/role_intake_assemble.py ingest --folder <app_folder> --jd-text-file <app_folder>/jd_raw.txt --title "<confirmed title>" --company "<confirmed company>"`, plus `--comms <message file> "<its source>"` once per message. Never edit `jd_raw.txt`.

## Phase 7 - Check the application files

- Run `python scripts/role_intake_qc.py check --folder <app_folder>`. Fix anything it reports per *Fixes*, then re-check. If a check still fails after two fixes, stop and say, in one line: "Stopped: <what is wrong, in plain words>."

## Phase 8 - Hand off to jd-clean

- Ask, with links (no need to read them; do not show the text):

  ```
  The application is saved:
    Folder:       <link>
    Job ad:       <link to jd.md>
    Messages:     <link to comms.md>   (only when saved)
    Session log:  <link>
  Anything to change before cleaning the job description? (approved / what to change)
  ```
- On a correction, fix it per *Fixes*, re-run Phase 7, and return here.
- On approval, tell the user to run `/jd-clean`. If `JD Cleaned Date` in the session log has a date (a fix that left `jd.md` as it was), say instead that the job description is already cleaned, and to go back to the skill they came from.

## Fixes

| Wrong | Fix |
|---|---|
| JD wrong or missing, or `jd_raw.txt` missing | Phase 2. Then, if `JD Cleaned Date` in the session log has a date, do not run Phase 6: tell the user to run `/jd-clean`, which rebuilds `jd.md` from the new text and sets aside the files later steps built from the old one. Otherwise Phase 6 without `--comms` (`comms.md` stays as it is) |
| Messages missing | Phase 5 for the new messages only, passing `set` the sources already in the log followed by the new ones; then Phase 6 with only `--folder`, `--append` and the new `--comms` pairs (`jd.md` stays as it is) |
| Messages wrong | Phase 5 for every message, then Phase 6 with only `--folder` and all the `--comms` pairs; it replaces `comms.md` (`jd.md` stays as it is) |
| Messages saved that should not be | Ask "Delete the saved messages file comms.md? (yes / no)" before deleting `<app_folder>/comms.md`, then `python scripts/role_intake_assemble.py set --folder <app_folder> --comms-source none` |
| `jd.md` lost its `**Role:**`, `**Company:**` or `---` line | Put the lines back at the top as `**Role:** <confirmed title>`, `**Company:** <confirmed company>`, a blank line, `---` |
| `jd.md` missing or empty | Phase 6 with no `--comms` |
| A source in the session log wrong | `set` with `--jd-source` or `--comms-source` |
| Title, company or slug wrong | `python scripts/role_intake_assemble.py relabel --folder <app_folder>` with `--role`, `--company` and/or `--slug` (it asks for `--slug` when a corrected company is new); the path it prints is `<app_folder>` from then on |
| Another session log field wrong, or an APP-NNN that does not match the folder | `python scripts/role_intake_assemble.py init --replace --folder <app_folder>` with `--start-date`, `--company`, `--role`, `--jd-source` and `--comms-source` as the log should have them; it takes the APP-NNN from the folder name and the file fields from the files present. Refused once research has run: correct the line by hand instead |
| Folder name not `<slug>_APP-NNN_YYYY-MM` | It was renamed outside the skill. Tell the user the name it should have; do not rename it yourself |
