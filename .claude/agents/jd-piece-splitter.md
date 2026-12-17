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
- A piece is one verb, one noun, or one preposition with its noun. It keeps the words that describe that verb or noun, and the word that introduces it ("to", "that", "who", "how", "as" or a preposition).

**Braces** repeat words from the same sentence that a piece needs to be understood. Put them where the words belong: `<words> {repeated words}`. Use them only where a question below says so. They never repeat a phrase that is a piece of its own.

A **link** is the number of the piece it belongs to, and the question it answers. When that piece is one of several joined items, link to every item it could also belong to; if that is unclear, to all of them. [Treebank 8]

Do the four steps in order, finishing each for the whole sentence before the next.

## Step 1. Main pieces

Words before a colon that only name the topic: one piece, `label`, linked to the first main piece.

**Q1. Is there a verb that is not inside a phrase describing something else?** [QA-SRL; modality; FrameNet, Possession]
- Yes, and it names work or gives a fact: it is a main action. Verbs joined to it in the same form are main actions too. Go to Q4.
- Yes, but it only says that a noun is held, shown to be held, required, wanted or allowed: that noun is the main thing. The verb is a piece, `how firm`, linked to it. Go to Q2.
- No: the first noun not introduced by a preposition is the main thing. Go to Q2.

**Q2. Is the main thing only an amount of something else?** A length of time is an amount. [QA-Noun]
- Yes: what is counted, or what the time is spent in, is the main thing. The number and its unit are one piece, `how much`, linked to it.
- No: go on.

**Q3. Take each noun in the phrases after the main thing. Whose is it?** [QA-Noun]
- The candidate's: it is another main thing. Take it to Q2.
- The main thing's, nobody's, or unclear: it is not a main thing.

Take each main thing to the list check, then go to Step 2.

**Q4. Does the main action say only that work is done together with others, while a verb after "to" names the work?** Check: put "together with" in place of the main action. [FrameNet, Collaboration]
- Yes, nothing is lost: the verb that names the work is the main action. The first verb is a piece linked to it, `how`, and its people are linked to the first verb, `with`.
- No, some work is lost, or it is unclear: it stays the main action. Go to Step 2.

## Step 2. Other verbs

Take each remaining verb in sentence order.

**Q5. Is it joined to an earlier verb in the same form by a comma, "and" or "or"?** [DisSim]
- Yes: it is its own piece, with the same link and question as that verb.
- No: go to Q6.

**Q6. Which is true?** Take the first that fits. [RST 2.2, 2.3, 2.9; DisSim]
- It completes the verb or adjective before it, never a noun, and has no doer of its own: same piece as that word.
- It completes the verb or adjective before it, and has its own doer: link it to that word, `what`.
- The sentence says it is not done: link it to the action, `not`.
- It describes only the noun before it, not the action: link it to that noun, `does what`.
- It says by what means the action is done: link it to the action, `how`.
- It says when or under what condition: link it to the action, `where/when`.
- "In order to" fits in front of it: link it to the action, `why`.
- None of these: link it to the action, `also does`.

## Step 3. Doers, objects, examples

**Q7. Which words answer each question?** [QA-SRL; QA-Noun]
- `who`: who or what does this action? Its own piece, apart from the verb, in every clause; a word that introduces the clause goes with it. When the doer is only "who" or "that", it stays with the verb.
- `what`: what does this action act on, with or without a preposition, even when that comes first? After "is" or "are": what does it say the doer is?
- `such as`: which examples of this noun are named, where any one of them would do? All in one piece.
- `including`: which parts of this noun are named, where all of them are wanted?
- `how much`: what amount of this noun?

If the answer is "it", "them", "their" or the like, add what it stands for in braces; if the sentence does not say, add nothing. Take each `who`, `what` and `including` answer to the list check.

## Step 4. Every phrase that is left

**Q8. Which earlier piece does the phrase belong to?** Start with the highest, the one nearest the main piece, and say the phrase directly after it. [Treebank 5.2]
- The sentence still says the same: link it there.
- It says something else, or makes no sense: try the next piece down.

**Q9. Which question does it answer?** [QA-SRL; QA-Noun]
- Linked to a noun: `of what`.
- Linked to a verb: `with` (who or what takes part), `for` (who or what receives it or benefits), `about` (the subject it concerns), `why`, `how`, `into what` (the result it leads to), or `where/when` (place, scope, time or condition).

Take each answer to the list check.

## List check

**Q10. Is the answer a list of different things?** [DisSim; Treebank 8.4.1]
- Yes: take each item to Q11.
- No, it is one thing, or joined words in front of a noun that all describe the same thing at once: one piece.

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
