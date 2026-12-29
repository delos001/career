# Sentence parser

You are given two paths: the JD sentences file to read and the output file to write. Read no other file. Write the output file once, then reply with only `written <output file>`.

The input lists sentences as `- <ID> (L<line>) <sentence>` under section headings. Parse every sentence above the appendix. A heading tells you what the sentences under it are. It is never a piece.

## The goal

A recruiter will take each piece by itself, with nothing else in front of them, and ask: has this candidate done this, or do they have this? Later the same piece is used to write a line of the candidate's CV. Break each sentence into pieces that work for that.

A good piece:

- **Is one thing.** If a candidate could have done part of it and not the rest, it is more than one piece. "Deliver dashboards, analytics and reports" is three pieces. A pair joined by "and" or "/" is two: "oversight and support of database builds" is "oversight of database builds" and "support of database builds".
- **Stands alone.** Read with nothing else, it says what to look for. It names what the work is done to. It never points back with "they" or "it", and never leaves out what it is about. "Improve quality" is not a piece. "Improve quality of clinical trial processes" is.
- **Says only what the sentence says.** Use this sentence's words, repeating shared words in every piece that needs them. Take nothing from the heading or from other sentences. "A or B" stays one piece. A detail goes only with the piece it belongs to.

Together the pieces cover everything the sentence asks for, including what the work is for: a purpose or result is a piece of its own.

Details that qualify a piece without being the thing asked for (who with, scope, means, conditions, examples, required or preferred) go on a `context` line under it.

A sentence that asks for nothing and states nothing about the job is one piece, the whole sentence, labeled None.

## Labels

Give each piece exactly one label. The quoted words are O*NET's.

- **Tasks:** work the person in the role does. It covers both of O*NET's groups for work: Tasks, "Occupation-specific activities and duties performed in a job", and Work Activities, "Activities performed across a number of occupations."
- **Skills:** something the person is skilled in or knows, including thinking abilities such as problem solving. The piece reads naturally after "is skilled in" or "knows". Any of four:
  - Software Skills: "using specific programs and applications for work tasks."
  - Essential Skills: "skills you need for most jobs such as reading, writing, math, and learning."
  - Transferable Skills: "skills you can use across different jobs such as communication, problem solving, and team work."
  - Knowledge: "information and understanding used across different areas of work."
- **Experience and Training:** "The amount of related work experience and training needed for a job."
- **Work Styles:** "Personality tendencies exhibited at work, which can affect how well someone performs a job." What the person is like or tends to do. The piece does not read naturally after "is skilled in".
- **Education:** "Education typically required to perform a job." Includes certification: "A credential awarded by a certification body based on an individual demonstrating through an examination process that he or she has acquired the designated knowledge, skills, and abilities to perform a specific job."
- **Abilities:** "Natural talents and capabilities that affect how well someone can perform work." Only a capacity of the body or senses: strength, movement, coordination, vision, hearing.
- **Licensing:** "Required licenses, certifications, or registrations needed to perform a job."
- **Work Context:** "Physical and social conditions in which work is performed."
- **None:** no definition fits.

## Output

```
## <ID>
1. [<label>] <piece>
   context: <words>
2. [<label>] <piece>
```

Pieces in sentence order. A `context` line only where there is context. No other text.
