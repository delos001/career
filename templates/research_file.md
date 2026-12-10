# Research File - template

**Used by:** `scripts/research_file.py` (creates it on the first research added, and adds every later run). No skill writes it by hand.

One per evaluated job, written to `research.md` in the application folder (`python scripts/paths.py app <APP-NNN>`).

Research is run by three agents, one per subject (`company-research`, `industry-research`, `position-research`), for whichever skill needs it; `rules/research/` says what each skill asks of each subject. Each run writes a draft in the scratch folder, and once the draft passes its checks, `research_file.py add` adds it here. Later steps read only this file.

**Layout.** Subjects in reading order, widest first: Industry, Company, Position (the job opening as a whole; not Role, which means the candidate's own roles), then one `## Sources` list. Under each subject, one `### ` entry per research run:

- The heading names the skill the research was run for, then `: <topic>` where the rules section has topics, then `(<label>)` where one topic runs more than once (an interviewer's name).
- The first line is `**Added:** YYYY-MM-DD by <agent>`.
- Then `#### Summary` and `#### Key facts`.

A rerun for the same heading replaces its entry. A fact a newer dated fact supersedes stays, marked `(replaced <date> by <entry>)`.

**Sources.** Each subject numbers its sources across its entries in first-citation order: Industry `[i1]`, Company `[c1]`, Position `[j1]`. `[JD]` cites the job description, `[user]` a fact the user supplied.

**Older files.** Files before 2026-12-10 carry Industry, Company and Title (or Role) blocks with their own Summary and Key facts, and prep research under `## Interview prep` or as their own sections. Later steps still read them; `research_file.py convert` rewrites the 2026-11-17 layout into this one before anything is added.

The research-completed date lives in the session log only (`Research Completed Date`): the date the user approved role-classify's research.

## Skeleton

```
# Research: {{company}} | {{role}}

**APP-NNN:** {{app_id}}

## Industry

No industry research yet.

## Company

No company research yet.

## Position

No position research yet.

## Sources
```
