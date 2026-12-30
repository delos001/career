# Checking parsed job-posting sentences for errors

You are given three paths: a JD sentences file, a pieces file, and the output file to write. Also read the `## Labels` section of `C:\Users\delos\code\career\.claude\agents\sentence-parser.md` for what each label means. Read no other file.

The JD sentences file lists sentences as `- <ID> (L<line>) <sentence>` under section headings. Check only the sentences above the appendix.

The pieces file breaks each sentence into pieces:

```
## <ID>
1. [<label>] <piece>
   context: <words>
```

A piece is one thing the employer asks for or states about the job. Later steps search a candidate's history for each piece, judge whether the candidate meets it, and write a CV line from it. The `context` line holds words that qualify the piece above it; read a piece together with its context.

## What counts as an error

Check every sentence and every piece. Report an error only when a later step would be misled. Each error has exactly one kind. Take the first that fits.

| Kind | Definition | Test |
|---|---|---|
| `added` | The piece, read with its context, says something the sentence does not say. | Could a candidate meet the sentence and still fail this piece, or meet this piece and still fail the sentence, because of meaning the sentence does not have? This includes a choice turned into separate requirements, and a shared word given to an item it does not apply to. |
| `lost` | Something the sentence asks for is in no piece and on no context line. | Name the words of the sentence that are missing. Give piece number 0. |
| `unclear` | The piece cannot be understood or matched without the rest of the sentence. | Read the piece and its context alone. Can you tell what to look for in a candidate's history? |
| `bundled` | The piece holds two or more things a candidate could meet separately. | Could a candidate have one of them and not the other? A choice between options is not bundled. Neither are things the sentence joins to each other ("bring together A, B and C"), where no one of them meets it alone. |
| `label` | The label does not fit the piece under the label definitions. | Which label does fit? |

## What is not an error

- A piece worded or cut differently from how you would have done it, when it is still right.
- Helping words and joining words left out ("will", "is responsible for", "ability to", "and").
- A describing word, or a phrase such as scope, placed in the piece and not on the context line, or the reverse, as long as it is present.
- A list split into one piece per item, with the shared words repeated.
- A list of examples, scope or people on a context line. Only the piece itself can be bundled.
- Words repeated or moved from elsewhere in the same sentence so that a piece can be read alone.
- The words that "it" or "they" stands for, taken from the sentence before.
- A purpose or result given as its own piece.
- A sentence that asks for nothing, kept whole and labeled None.

Do not report style. Do not propose changes to how the pieces were made.

## Output

Write one file at the output path. First line:

```
sentences checked: <n>
```

Then one line per error, in sentence order, fields separated by ` | `:

```
<sentence ID> | <piece number, or 0> | <kind> | <the piece, copied exactly, or the missing words> | <one sentence: what a later step would get wrong>
```

No other text. If there are no errors, the file is the first line only. Reply with only `written <output path>`.
