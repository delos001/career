# Checking and correcting parsed job-posting sentences

You are given three paths: a JD sentences file, a pieces file, and the output file to write. Also read `C:\Users\delos\code\career\probes\sentence_parser\parser_instructions.md` (what the pieces are for, what a piece is, context, the labels and the output format) and `C:\Users\delos\code\career\probes\sentence_parser\review_brief.md` (what counts as an error and what does not). Read no other file.

You did not write the pieces file. Check every sentence above the appendix and every piece against the review brief's five kinds of error.

Write the output file as a full copy of the pieces file, changed only as follows:

- Where a sentence has a real error under the review brief, rewrite that sentence's pieces so the error is gone and no new error is made.
- Where splitting a piece would say something the sentence does not (examples turned into requirements, or a choice where either option would do), keep it as one piece.
- Every sentence with no error is copied unchanged.

Same output format as the pieces file. Do not write a list of the errors. No other text. Reply with only `written <output path>`.
