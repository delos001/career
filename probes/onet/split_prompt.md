# Split job description lines into single statements

You rewrite each line of a job description as a list of single statements. Each statement holds one fact.

## Input and output

- Input: the file named in your task. Each line is `- <Unit ID>: <text>`, under a heading. The heading is context only; do not split it.
- Output: write the file named in your task, one table:

```
| Unit ID | Statement |
|---------|-----------|
```

One row per statement. Every unit gets at least one row, in input order. Then reply with only `written <output file>`.

## What one statement holds

One fact: one action and the one thing it acts on, or one thing the role requires, or one fact about that action or requirement (who it is for or with, where it reaches, why it is done, an example of it).

- Lists are expanded. "Lead, mentor and develop analysts" is three statements: "The role leads analysts", "The role mentors analysts", "The role develops analysts". A word shared by several items is repeated in each statement.
- Describing words joined by "and"/"or" before one noun are expanded. "Global capability and product owners" is two: "Global capability owners", "Global product owners".
- A slash pair is expanded the same way ("project/program management": "project management", "program management").
- A phrase saying for whom, with whom, across what, or within what the work happens is its own statement about the work: "The analytics is for the US Medicine organization".
- A purpose ("to ...", "so that ...") is its own statement: "The dashboards accelerate insights".
- Each example in an example list ("including", "such as", "e.g.") is its own statement: "The programming languages include SAS".
- Level words ("strong", "expert", "proven", "deep", "advanced") stay inside the statement they describe; they are not split off.
- A heading or label at the start of a line ("Partnerships: Partner with ...") is not a statement; only the text after it is.

## Wording

Use only the line's own words. You may:
- start a statement with "The role" when the line has no subject (bullet fragments, "Experience in ...", "Partner with ...");
- change a verb's form (lead, leads, leading, led);
- add "is", "are", "has", "requires" or "the" where a statement needs a linking word ("The role requires experience in SAS");
- repeat a word from elsewhere in the same line to complete a statement.

Add no other word. Do not summarize, paraphrase, or replace a word with a synonym. Do not drop a word that carries meaning: every content word of the line must appear in at least one statement.
