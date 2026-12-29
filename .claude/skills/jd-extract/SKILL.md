---
name: jd-extract
description: Pulls the job's requirements out of the job description. Run after jd-clean.
---

# jd-extract - extract the requirements and rank the needs

## Operating rules

- Read `rules/global-rules.md` first; operate under it throughout.
- Start each phase by saying "The next step is to" followed by the phase title after the dash, in lower case.

## Resume check - run before Phase 0

Ask for the APP-NNN and find its folder with `python scripts/paths.py app <APP-NNN>`; use it as `<app_folder>`. Then check the folder against the cases below, in order, and follow the first one that is true:

- **There is no folder or no session log:** role-intake has not finished for this APP-NNN. Tell the user role intake must be completed first and stop.
- **`JD Cleaned Date` in the session log is pending** (a jd-clean rerun has not finished): tell the user to finish or cancel the rerun with `/jd-clean` first and stop.
- **There is no `<scratch>/jd_marks.md`:** go to Phase 0.
- **There is a `<scratch>/sentence_pieces_validated.md` and no `<scratch>/sentence_pieces_labeled.md`:** go to Phase 5.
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

## Phase 4 - Split the kept sentences into linked pieces

- Run `python scripts/dispatch_prompt.py sentence-pieces --folder <app_folder>` and dispatch the sentence-pieces agent with the printed prompt. It writes `<scratch>/sentence_pieces.md`.
- Run `python scripts/sentence_pieces_validate.py --folder <app_folder>`. It checks that no sentence was skipped, no word was lost or added and every link is sound, then tidies the pieces, marks the ones joined by "or" as alternatives, and writes `<scratch>/sentence_pieces_validated.md`.
- On a failure, run both steps above once more. If the script fails a second time, stop and tell the user which sentences could not be split.

## Phase 5 - Label the main pieces

- Run `python scripts/piece_labels.py units --folder <app_folder>`. It writes `<scratch>/piece_units.md`: the employer's name, then every main piece with its linked pieces and its section heading.
- Run `python scripts/dispatch_prompt.py piece-labels --folder <app_folder>` and dispatch the piece-labels agent with the printed prompt. It writes `<scratch>/piece_labels.tsv`.
- Run `python scripts/piece_labels.py save --folder <app_folder>`. It checks that every main piece has one line and that each label is the one its answers lead to, then writes `<scratch>/sentence_pieces_labeled.md`, the pieces with each main piece's label.
- On a failure, run the agent and `save` once more. If `save` fails a second time, run `python scripts/piece_labels.py save --folder <app_folder> --provisional`. It saves the labels that passed and logs the rest in `design/build_issues.md`. Tell the user how many main pieces have no label, and go on.


