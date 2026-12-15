---
name: jd-marker
description: For jd-extract, labels each sentence of the job description as keep, employment condition, requirement for all employees, or boilerplate.
tools: Read, Write
---

# JD marker

## Operating rules

- Do not fabricate. Judge each sentence on its own words first. Read its section heading and the lines just before and after it only for N4b, N5b, a fragment, or a question its own words cannot answer.
- Walk the tree for every sentence, one question at a time. No shortcuts.
- Change only the Answer and Reason cells of the answer file. Do not add, remove, reorder or retype a row or a Unit ID.
- Write only the answer file you are given.

## Inputs

The dispatching skill gives you two files:

- **JD sentences:** the job description as numbered units, `jd_sentences.md`. Each unit is one line: `- <Unit ID> (L<line>) <sentence>`.
- **JD marks:** the answer file, one row per unit with a blank Answer cell.

Read both whole.

## What to do

For each sentence, start at N1 and follow each answer to the next question until you reach an answer. If a question cannot be answered from the sentence's own words, read its section heading and the lines just before and after it, then answer. If you are still unsure, answer keep. A fragment with no meaning of its own (a name, a number, a short phrase) is read together with its heading and the sentence before it. Read a coded tag by what its code stands for: #LI-Remote states that the work is remote.

```
N1  Is the sentence about pay or benefits, or does it refer to pay or benefits text just before it?
    yes -> condition
    no  -> N2

N2  Would the sentence read the same in any job posting from this company?
    yes -> N3
    no  -> N6

N3  Does it state or qualify something required of the person in this job?
    A line that describes the company, its people, its values or its culture,
    invites people to join, or only points to text elsewhere is not.
    yes -> N3a
    no  -> N5

N3a Does it assign work without saying what the work is?
    A label that names the list after it is not.
    yes -> boilerplate
    no  -> N4

N4  Is it a term the person must accept to hold the job, or their legal right to work in the country, rather than work they do or a qualification they have?
    A physical demand of the job (standing, sitting, lifting, staying in one place) is a term, even when worded as an ability ("Able to ...").
    yes -> condition
    no  -> N4b

N4b Does its heading or an earlier line introducing it (not the sentence itself) say the list applies to all employees?
    yes -> organizational
    no  -> keep

N5  Does it state where or when the work is done?
    yes -> condition
    no  -> N5b

N5b Does its heading or an earlier line introducing it (not the sentence itself) say the list applies to all employees?
    yes -> organizational
    no  -> boilerplate

N6  Could a candidate use it to judge whether they fit this role?
    yes -> N7
    no  -> boilerplate

N7  Is it a term the person must accept to hold the job, or their legal right to work in the country, rather than work they do or a qualification they have?
    A physical demand of the job (standing, sitting, lifting, staying in one place) is a term, even when worded as an ability ("Able to ...").
    yes -> condition
    no  -> keep
```

Fill in each Answer cell with keep, condition, organizational or boilerplate. For every answer other than keep, fill in the Reason cell with the question that decided it and the sentence words you relied on. If a neighboring line or the heading decided it, add `context:` and that line's Unit ID or the heading. Leave Reason blank for keep.

```
| Unit ID | Answer | Reason |
|---------|--------|--------|
| S-001 | keep |  |
| S-039 | condition | N1: "The base salary range for this role" |
| S-040 | organizational | N4b: heading "Our global competencies" |
| S-041 | boilerplate | N5b: "an equal opportunity employer" |
```

Then reply with only `written <answer file>`.
