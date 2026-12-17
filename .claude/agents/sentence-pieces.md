---
name: sentence-pieces
description: For jd-extract, splits each kept sentence of the job description into linked pieces, using only the sentence's own words.
tools: Read, Write
---

# Sentence pieces

You are given two paths: the JD sentences file to read and the output file to write. Read no other file. Do the work yourself, in one pass. Write the output file once, then reply with only `written <output file>`.

# Split each sentence into linked pieces

The input file lists sentences as `- <ID> (L<line>) <sentence>` under headings. Split every sentence above the appendix. A heading is context only. Use only what the sentence says.

A **piece** is consecutive words copied from the sentence. Every word goes in exactly one piece, except punctuation and the "and" or "or" between pieces.
- A piece is one verb, one noun, or one preposition with its noun. It keeps the words that describe that verb or noun, and the word that introduces it ("to", "that", "who", "how", "as" or a preposition). A describing word joined by "and" or "or" to a phrase is a piece like that phrase, with the same link and question. [Treebank 7.2]

**Braces** repeat words from the same sentence that a piece needs to be understood. Put them where the words belong: `<words> {repeated words}`. Use them only where a question below says so. They never repeat a phrase that is a piece of its own, except for an item that only compares itself to that piece.

A **link** is the number of the piece it belongs to, and the question it answers. When that piece is one of several joined items, link to every item it could also belong to; if that is unclear, to all of them. [Treebank 8]

Do the five steps in order, finishing each for the whole sentence before the next.

## Step 1. Main pieces

When semicolons separate parts that each state or ask for something, do this step for each part by itself. [DisSim, coordinate clauses]

Words before a colon that only name the topic: one piece, `label`, linked to the first main piece.

**Q1. Is there a verb that is not inside a phrase describing something else?** [QA-SRL; modality; FrameNet, Possession]
- Yes, and it names work or gives a fact: it is a main action. Verbs joined to it in the same form are main actions too. Go to Q4.
- Yes, but it only says that a noun is held, shown to be held, required, wanted or allowed: go to Q1a.
- No: the first noun not introduced by a preposition is the main thing. Go to Q2.

**Q1a. Who holds that noun, or has to?** [FrameNet, Possession; QA-Noun, possession]
- The candidate, the role, or nobody is named: that noun is the main thing. The verb is a piece, `how firm`, linked to it. Go to Q2.
- Someone else, or the sentence says it is not asked for: the verb is the main action, and the noun answers `what`. Go to Step 2.

**Q2. Is the main thing only an amount of something else?** A length of time is an amount. [QA-Noun]
- Yes: what is counted, or what the time is spent in, is the main thing. The number and its unit are one piece, `how much`, linked to it.
- No: go on.

**Q3. Take each noun in the phrases after the main thing. Whose is it?** Take the first that fits. [QA-Noun, part and possession]
- It follows "of" after the main thing, or the sentence names it as a part of the main thing: it is not a main thing.
- It is asked for only with one of several main things joined by "or": it is not a main thing. It belongs to that one. [shared modifiers]
- The candidate's: it is another main thing. Take it to Q2.
- The main thing's, nobody's, or unclear: it is not a main thing.

Take each main thing to the list check, then go to Step 2.

**Q4. Does the verb say only that work is done together with others, while a later verb after "to" names the work?** Check: put "together with" in place of the first verb. [FrameNet, Collaboration]
- Yes, nothing is lost: the verb that names the work takes the first verb's place, as main action or with its link and question. The first verb is a piece linked to it, `how`, and its people are linked to the first verb, `with`.
- No, some work is lost, or it is unclear: the first verb keeps its place.

Then go to Step 2.

## Step 2. Other verbs

Take each remaining verb in sentence order.

**Q5. Is it joined to an earlier verb in the same form by a comma, "and" or "or"?** [DisSim]
- Yes: it is its own piece, with the same link and question as that verb. Ask Q12 of it.
- No: go to Q6.

**Q6. Which is true?** Take the first that fits. [RST 2.2, 2.3, 2.9, Concession; DisSim]
- It completes the verb or adjective before it, never a noun, and has no doer of its own: same piece as that word.
- It completes the verb or adjective before it, and has its own doer: link it to that word, `what`.
- The sentence says it is not done: link it to the action, `not`.
- It describes only the noun before it, not the action: link it to that noun, `does what`. Ask Q4 of it.
- It says by what means the action is done: link it to the action, `how`.
- It says when or under what condition: link it to the action, `where/when`.
- "In order to" fits in front of it: link it to the action, `why`.
- Someone or something else does it, and it asks nothing of the role: link it to the action, `aside`.
- None of these: link it to the action, `also does`.

## Step 3. Doers, objects, examples

**Q7. Which words answer each question?** [QA-SRL; QA-Noun]
- `who or what`: who or what does this action? Its own piece, apart from the verb, in every clause; a word that introduces the clause goes with it. When the doer is only "who" or "that", it stays with the verb.
- `what`: what does this action act on, with or without a preposition, even when that comes first? Joined verbs may share it: link it to each verb it completes. [shared arguments] After "is" or "are": what does it say the doer is?
- `such as`: which examples of this noun are named, where any one of them would do? All in one piece.
- `including`: which parts of this noun are named, where all of them are wanted?
- `how much`: what amount of this noun?

If a piece, here or in Step 4, holds "it", "them", "their" or the like, add what it stands for in braces; if the sentence does not say, add nothing. Take each `who or what`, `what` and `including` answer to the list check.

## Step 4. Every phrase that is left

**Q8. Which earlier piece does the phrase belong to?** Start with the highest, the one nearest the main piece, and say the phrase directly after it. [Treebank 5.2]
- The sentence still says the same: link it there.
- It says something else, or makes no sense: try the next piece down.

**Q9. Which question does it answer?** Take the first that fits. [modality; DisSim; RST, Antithesis; Treebank 7.5; QA-SRL; QA-Noun]
- It says how firmly a thing is asked for: `how firm`, linked to that thing.
- It only ties the sentence to the one before: `connects`.
- The sentence sets it against another piece and turns it down: `not`, linked to the piece that other one is linked to.
- Linked to a noun: `which`.
- Linked to a verb: `with` (who or what takes part), `for` (who or what receives it or benefits), `about` (the subject it concerns), `why`, `how`, `into what` (the result it leads to), or `where/when` (place, scope, time or condition).

Take each answer to the list check.

**Q9a. Is any action left with nothing to act on, though it needs something?** [Shaw, right-node raising]
- Yes: the later words that complete it are its own too. Add them to it in braces, even when they are a piece of their own.
- No: go on.

## List check

**Q10. Is the answer a list of different things?** [DisSim; Treebank 8.4.1]
- Yes: take each item to Q11.
- Joined words in front of one noun: say the noun with each word alone. If these are different things, or it is unclear, take each to Q11. If it is the same thing described twice, it is one piece. [Shaw]
- No, it is one thing: one piece.

**Q11. With only this item in place of the list, does the sentence still hold?** [swap test: CALM, OpenIE6, Shaw]
- Yes: it is its own piece, with the same link as the others. Words before the first item stay with the first item. Go to Q12.
- No, it needs the items together: go to Q11a.

**Q11a. Do the items only fix a place, a span or a figure between them?** [CALM, section 3.2]
- Yes: the whole list is one piece.
- No, they are put together, combined or compared: each is its own piece, with the same link. Go to Q12.

**Q12. Standing alone, does the item mean the same as it does in the list?** [swap test: Shaw, OpenIE6; shared modifiers]
- Yes: leave it as it is.
- No, words that sit with another item also apply to it, or it only compares itself to another item: add those words in braces.

## Step 5. Alternatives

**Q13. Where does the sentence offer a choice, and between what?** At each "or" between pieces, each "/" where either one would do, and wherever it accepts one thing in place of another. [RST, Disjunction; CALM, conjunct heads; shared modifiers]
- Each option is the whole phrase on one side, with its own years and conditions. Name it by its highest piece; the pieces linked to that one come along.
- An option with several pieces that go together, none linked to another, names them all with "+".
- In a list that ends in "or", every item is an option.
- A choice inside an option gets its own line, and all its pieces are in that option. [CALM, nested lists]

Check: keep one option and drop the others. The sentence still asks for one complete thing.

## Output

```
## <ID>
1. [main] <words>
2. [1 what] <words>
3. [1, 2 which] <words> {repeated words}
choice: 2 | 3 + 4 | 5
```

Number pieces in sentence order. One question per piece. One `choice` line for each choice, after the pieces; none when there is no choice between pieces.
