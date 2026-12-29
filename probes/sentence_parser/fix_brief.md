# Fixing flagged pieces

You are given five paths: the JD sentences file, a pieces file, two review files, and the output file to write. Also read `C:\Users\delos\code\career\probes\sentence_parser\parser_instructions.md` (what a good piece is, the labels and the output format) and `C:\Users\delos\code\career\probes\sentence_parser\review_brief.md` (what counts as an error). Read no other file.

Each review file lists errors a reviewer found in the pieces file, one per line: sentence ID, piece number (0 means something is missing from the sentence), kind, the piece, and what a later step would get wrong.

Write the output file as a full copy of the pieces file, changed only as follows:

- For each sentence that either reviewer flagged, read the sentence and the findings. If a finding is a real error under the review brief, rewrite that sentence's pieces so the error is gone and no new error is made. If a finding is not a real error, leave the pieces as they are.
- When one reviewer says a piece bundles two things and splitting it would say something the sentence does not (for example, examples turned into requirements, or "A/B" where either would do), keep it as one piece.
- Every sentence no reviewer flagged is copied unchanged.

Same output format as the pieces file. No other text. Reply with only `written <output path>`.
