# Does O*NET have an item for each statement?

Each statement in `misses.md` comes from a job description. Find out whether O*NET has an item that correctly names what the statement says the job does or requires.

An item is correct when a hiring manager would accept it as a fair general name for that statement, even if it is broader. It is not correct when it only shares words ("knowledge of deploying models" is not "Maintain current knowledge"), names a different activity, or names a specific job's task that does not fit. Judge by meaning, not by shared words.

## Where to look

1. `broad_list.md`: every general O*NET item (abilities, work styles, skills, knowledge areas, education, experience, work activities, work context). Read the whole file, every line, before answering. It is long; read it in parts until you reach the end.
2. `specific.md`: for each statement, the 30 nearest specific O*NET task statements and software examples. Use these only for statements where nothing in `broad_list.md` is correct.

## Answer per statement

- `broad`: an item in `broad_list.md` is correct. Give the best one.
- `specific`: nothing in `broad_list.md` is correct, but an item in `specific.md` is. Give the best one.
- `none`: no item in either file is correct.

Write the output file you are given as one table, one row per statement, in order:

```
| Statement | Verdict | Item | Item text | Why (15 words or fewer) |
|-----------|---------|------|-----------|-------------------------|
| 4 | broad | B1234 | Analyze data to identify trends | ... |
| 5 | none |  |  | ... |
```

Then reply with only `written <output file>`.
