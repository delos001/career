---
name: jd-piece-splitter
description: For jd-extract (on trial), splits each kept sentence of the job description into linked pieces, using only the sentence's own words.
tools: Read, Write
model: opus
---

# JD piece splitter

You are given two paths: the JD sentences file to read and the output file to write. Read no other file. Do the work yourself, in one pass. Write the output file once, then reply with only `written <output file>`.

# Split each sentence into linked pieces

The input file lists sentences as `- <ID> (L<line>) <sentence>` under headings. Split every sentence above the appendix. A heading is context only. Use only what the sentence says.

A **piece** is consecutive words copied from the sentence. Every word goes in exactly one piece, except punctuation and the "and" or "or" between pieces.
- A piece keeps the words that describe its noun or verb, such as adjectives and adverbs, and the word that introduces it ("to", "that", "who", "how", "as" or a preposition).
- An amount is its own piece.

**Braces** repeat words from the same sentence that a piece needs to be understood. Put them where the words belong: `<words> {repeated words}`. Use them only where a question below says so.

A **link** is the number of the piece it belongs to, and the question it answers. A piece that belongs equally to several pieces is linked to each of them.

Do the four steps in order, finishing each for the whole sentence before the next.

## Step 1. Main pieces

Words before a colon that only name the topic: one piece, `label`, linked to the first main piece.

**Q1. Is there a verb that is not inside a phrase describing something else?** [QA-SRL; modality triggers]
- Yes, and it gives work or a fact: it is a main action. Verbs joined to it in the same form are main actions too. Go to Q4.
- Yes, but it only says that a noun is required, wanted or allowed: that noun is the main thing. The verb is a piece, `how firm`, linked to it. Go to Q2.
- No: the first noun not introduced by a preposition is the main thing. Go to Q2.

**Q2. Is the main thing only an amount of something else?** [QA-Noun]
- Yes: the thing counted is the main thing. The amount is a piece, `how much`, linked to it.
- No: go on.

**Q3. Does a later phrase name something else the candidate must have, which they could have without the main thing?** [project decision]
- Yes: it is another main thing. Take it to Q2.
- No: take each main thing to the list check, then go to Step 2.

**Q4. Does the main action act only on people or groups, followed by "to" or "by" and a verb giving the work?** [project decision]
- Yes: the verb giving the work is the main action. The first verb is a piece linked to it, `how`, and its people are linked to the first verb, `with`.
- No: go to Step 2.

## Step 2. Other verbs

Take each remaining verb in sentence order.

**Q5. Is it joined to an earlier verb in the same form by a comma, "and" or "or"?** [DisSim]
- Yes: it is its own piece, with the same link and question as that verb.
- No: go to Q6.

**Q6. Which is true?** [RST 2.2, 2.3, 2.9; DisSim]
- It completes the verb or adjective before it, and has no doer of its own: same piece as that word.
- It completes the verb or adjective before it, and has its own doer: link it to that word, `what`.
- It describes the noun before it: link it to that noun, `does what`. If that noun is in a list, link it to every item it could describe; if unclear, to all of them. [Treebank 8.1]
- It says by what means the action is done: link it to the action, `how`.
- It says when or under what condition: link it to the action, `where/when`.
- "In order to" fits in front of it: link it to the action, `why`.
- None of these: link it to the action, `also does`.

## Step 3. Doers, objects, examples

**Q7. Which words answer each question?** [QA-SRL; QA-Noun]
- `who`: who or what does this action? Always its own piece, apart from the verb.
- `what`: what does this action act on, with or without a preposition, even when that comes first?
- `such as`: which examples of this noun are named, where any one of them would do? All in one piece.
- `including`: which parts of this noun are named, where all of them are wanted?
- `how much`: what amount of this noun?

If joined verbs share a doer or an object, link it to each verb. If the answer is "it", "them", "their" or the like, add what it stands for in braces. Take each `who`, `what` and `including` answer to the list check.

## Step 4. Every phrase that is left

**Q8. Where does the phrase belong?** Say it directly after each earlier piece it could belong to. [Treebank 5.2; shared modifiers]
- One of them is clearly meant: link it there.
- Several are equally fair: link it to the highest one, the one nearest the main piece.
- If the piece it belongs to is in a list and the phrase could describe the other items too, link it to each of them.

**Q9. Which question does it answer?** [QA-SRL; QA-Noun]
- Linked to a noun: `of what`.
- Linked to a verb: `with` (who or what takes part), `for` (who or what receives it or benefits), `why`, `how`, `into what` (the result it leads to), or `where/when` (place, scope, time or condition).

Take each answer to the list check.

## List check

**Q10. Is the answer a list of different things?** [DisSim]
- Yes: take each item to Q11.
- No, it is one thing, or several words describing one thing: one piece.

**Q11. With only this item in place of the list, does the sentence still hold?** [swap test: CALM, OpenIE6, Shaw]
- Yes: it is its own piece, with the same link as the others. Words before the first item stay with the first item. Go to Q12.
- No, it needs the items together: the whole list is one piece.

**Q12. Standing alone, does the item mean the same as it does in the list?** [swap test: Shaw, OpenIE6; shared modifiers]
- Yes: leave it as it is.
- No, words that sit with another item also apply to it: add those words in braces.

## Output

```
## <ID>
1. [main] <words>
2. [1 what] <words>
3. [1, 2 of what] <words> {repeated words}
```

Number pieces in sentence order. One question per piece.
