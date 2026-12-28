# Plan: put the split pieces back into whole lines, then count the errors

**Dropped (user, 2026-12-28): do not build this.** Putting the pieces back into lines would undo the split. Kept only as a record.

Written 2026-12-16. **Split testing is finished, but this plan needs changing before it is used (user, 2026-12-16):** later steps get parts (main action, impact, means, or whatever tags are set), not whole sentences. Background and order of work: `design/jd_split_design.md`, "Next", item 3.

**Goal:** a script turns linked pieces into lines that can be read alone. The count of wrong lines decides whether an agent review is needed.

Items marked (user) are the user's. The rest is proposed and can change.

## 1. Write the script

- New file: `temp/jd_split_review/linguistic_split/assemble.py`. It moves to `scripts/` only if it works.
- Input: the splitter's own output, which links by number only (`3. [1, 2 what] structured prompt libraries`), after `tidy.py`. Not `review_input.md`, which repeats the linked words for reviewers.
- One line per main piece, with its parts listed under it. Only the sentence's own words, in sentence order.
- Every line keeps its sentence number.
- Two outputs: a review copy with the full sentence above its lines, and a clean copy without it for the later steps. The user wants the full sentence gone from what later steps read, to save tokens.

## 2. Repeat words where actions share them (user)

- It is common: in 146 saved version 8 sentences, 43 have several main pieces and 54 have a piece linked to more than one other piece.
- Example, 020-S-026: "Define" and "scale" share one object. Result: "Define the Implementation operating model" and "Scale the Implementation operating model", each with its named parts.
- **Wins:** each action can be matched to the candidate's experience separately.
- **Fails:** repeating every shared piece multiplies lines. 020-S-022 has three things overseen, each "of" two things: six lines from one duty.
- **Proposed rule:** repeat across main actions only. Other lists stay as parts under their line.
- Also print a joined form ("Define, scale the Implementation operating model") to compare line count and size.

## 3. Run it on saved splits

- Input: saved splits from the final version of the tree. If they are gone (`temp/` is not in git), split again.
- Fix script faults using half of the job descriptions. Keep the other half unseen for the count.
- Check by script that no piece is lost and no word is added.

## 4. Count the errors

- One independent Opus reviewer compares each line with its full sentence: right, awkward but clear, or wrong.
- Trace each wrong line to its cause: the split's link or the script.

## 5. Decide from the count

- Very few wrong: no agent review.
- Wrong in a repeating way: fix the script or the split.
- Wrong in scattered ways: add an agent that checks each line against the full sentence (user's idea). It writes corrections only, for wrong meaning and not for awkward wording, and a script applies them. The script refuses a correction with words the sentence does not have, apart from small joining words. Estimated 50,000 to 60,000 tokens per job description, not measured.

## 6. Record it

- Put the repeat rule and the result in `design/jd_split_design.md`, then delete this file.
- Later steps then read these lines. The gap-detector should judge lines, not about 300 separate pieces (GitHub #107).
