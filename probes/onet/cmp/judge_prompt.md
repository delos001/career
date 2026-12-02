# Judge O*NET matches

Each statement comes from a job description. Under it is a lettered list of O*NET items, each written as `<O*NET category>: <item text>`. The list is in random order.

For each statement answer two things.

1. **Fits O*NET:** `yes` if the statement says something the job does or requires that O*NET could name: an activity, a body of knowledge, a skill, an ability, a work style, a tool or software, or an education or experience requirement. `no` if it only says who the work is for or with, where it reaches, why it is done, or how big it is.
2. **Correct:** the letters of every listed item that correctly names what the statement says. An item is correct when a hiring manager would accept it as a fair general name for that statement, even if it is broader. It is not correct when it only shares words ("knowledge of deploying models" is not "Maintain current knowledge"), names a different activity, or names a specific job's task that does not fit. Leave empty if none is correct.

Judge by meaning, not by shared words. Judge each item on its own.

Write the output file you are given as one table, one row per statement, in order:

```
| Statement | Fits O*NET | Correct |
|-----------|------------|---------|
| 1 | yes | B, E |
| 2 | no |  |
```

Then reply with only `written <output file>`.
