---
name: jd-extract
description: Pulls the job's requirements out of the job description. Run after jd-clean.
---

# jd-extract - break the job description into labeled pieces

## Operating rules

- Read `rules/global-rules.md` first; operate under it throughout.
- Start each phase by saying "The next step is to" followed by the phase title after the dash, in lower case.

## Resume check - run before Phase 0

Ask for the APP-NNN and find its folder with `python scripts/paths.py app <APP-NNN>`; use it as `<app_folder>`. Then check the folder against the cases below, in order, and follow the first one that is true:

- **There is no folder or no session log:** role-intake has not finished for this APP-NNN. Tell the user role intake must be completed first and stop.
- **`JD Cleaned Date` in the session log is pending** (a jd-clean rerun has not finished): tell the user to finish or cancel the rerun with `/jd-clean` first and stop.
- **There is no `<scratch>/jd_marks.md`:** go to Phase 0.
- **Otherwise:** go to Phase 3.

## Phase 0 - Show the intro

- Run `python scripts/display/introduce.py jd-extract` and show the output.

## Phase 1 - Split the job description into sentences (units)

- Run `python scripts/jd_splitter.py --folder <app_folder>`. It writes `<scratch>/jd_sentences.md`, the job description as numbered sentences. On a failure, stop and tell the user what is wrong with the job description.

## Phase 2 - Mark employment conditions, organizational competencies and boilerplate

- Run `python scripts/jd_marks.py prefill --folder <app_folder>`. It writes `<scratch>/jd_marks.md`, every unit with a blank answer.
- Run `python scripts/dispatch_prompt.py jd-marker --folder <app_folder>` and dispatch the jd-marker agent with the printed prompt.

## Phase 3 - Move the marked sentences to the appendix

- Run `python scripts/jd_marks.py apply --folder <app_folder>`. It moves the sentences marked as employment conditions, organizational competencies or boilerplate into the appendix of `<scratch>/jd_sentences.md`.
- On a failure, run Phase 2 again, then this phase once more. If it fails a second time, stop and tell the user which sentences the marking could not be applied to.

## Phase 4 - Break the kept sentences into labeled pieces

- Run `python scripts/dispatch_prompt.py sentence-parser --folder <app_folder>` and dispatch the sentence-parser agent with the printed prompt. It writes `<scratch>/sentence_parse.md`.
- Run `python scripts/sentence_parse.py --folder <app_folder>`. It checks that no kept sentence was skipped and every piece has a label the agent may use, then writes `<scratch>/jd_pieces.md`, the pieces with each sentence's section heading.
- On a failure, run both steps above once more. If the script fails a second time, run `python scripts/sentence_parse.py --folder <app_folder> --provisional`. It saves the sentences that passed and logs the rest in `design/build_issues.md`. Tell the user how many sentences have no pieces, and go on.

