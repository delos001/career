
# Research rules: shared

Every research run reads this file and one section of one subject file: `company.md` (the hiring company), `industry.md` (the company's industry) or `position.md` (the position: the job opening as a whole). Each subject file has one `## ` section per skill that runs research on it, headed with the skill's name. A section with topics has one `### ` per topic, and a run covers one topic. `scripts/research_rules.py` prints this file plus the section and topic a run needs; agents never read a subject file whole.

## Inputs

The dispatching skill's prompt gives you: the company name, the role title, today's date, the path to the job description, the research file (when one exists), the rules file printed for this run, a draft file, an evidence file and your citation letter. A section may name more inputs; the prompt carries them.

## Before you search

- Read the rules file whole, then the job description whole. If the job description is missing, empty or looks cut off, write nothing and reply with what is wrong.
- Read the research file if the prompt names one. Look up only what your section needs that the file does not already say. Do not repeat a fact already there.
- Read only the files the prompt names; everything else comes from the web.
- Write only the draft file and the evidence file.

## Searching

- Send searches that do not depend on each other together, several in one turn, and open the pages you will read together; one tool call per turn costs a full re-read of everything so far.
- When you open a page, ask for the sentences that bear on what you need, quoted word for word.
- Stop once your section's needs are met. Do not chase what the section does not ask for.
- Plan your searches before the first one. Use at most 6 searches and read at most 10 pages (a page that will not open does not count); a need still unmet then is "no source found".

## Citing

- Cite every claim with your citation letter plus the source's number, in brackets: `[c1]`, `[c2]`. Number sources from 1; a source cited again keeps its number. Your numbers are your own: the script renumbers them when it adds your draft, so a clash with the research file's numbers needs no comment. A fact resting on several sources carries each marker (`[c1][c4]`). A fact from the job description carries `[JD]`. An inferred fact cites the sources it is drawn from.
- Cite only pages you opened and read, and only what the page says; background you know but did not read there is left out. A claim seen only in a search result, or on a page that would not open, is left out. Never place it under another source's marker.
- List each source once under Sources as `- [c1] <URL>`, in number order. URLs appear only there, never in Key facts.
- Corroborate each claim where you can; mark a claim resting on one source as low confidence.

## Writing

- Do not fabricate: state nothing your sources do not support, and mark any inference as inferred. If a fact cannot be verified, say so.
- If you find nothing usable, write "No source found for <topic>" as the Key fact and the Summary; do not pad.
- Write the Key facts first, then the Summary from them, then place the Summary above the facts in the file. The Summary adds nothing: each claim restates Key facts and ends with their numbers, counting the Key facts from 1: `(facts 2, 5)`. A claim keeps every qualifier its facts carry, and says no more than they do: same scope, same certainty (a hope stays a hope; one of two drivers stays one of two). A script checks the qualifiers and fails a claim that names no fact.
- Qualifiers: low confidence, single source, inferred, unverified, secondary source, sources conflict, scope limit.
- Dates stay as precise as the facts: postings "over the same period" are not "posted at the same time". A fact from a job posting carries the date you read it ("posting read <date>"), since postings expire.
- Absence is not a fact. Write "no source found for X", never "X does not exist".
- Do not restate the job description's own content (reporting line, scope, duties); later steps read it directly. Use `[JD]` only to tie a web finding to the role. Keep the job description's verbs: "develop a roadmap" is not "owns the roadmap".
- No em dashes.

## Conflicting facts

Two facts conflict when they give different values for the same thing (two headcounts, two salary ranges). "Date" below means the date the source gives for the fact, not the date you read it.

- **Both facts have a date:** keep the newer one. When the older one is already in the research file, add it under `### Replaces`, copied exactly as the file writes it, markers included.
- **Either date is unknown:** keep both, each with its source, and say "sources conflict; neither gives a date" (or which one lacks a date). When one of them is already in the research file, write the new one as its own Key fact with that note; do not list the old one under Replaces.
- The same rules apply when two of your own sources disagree.
- When you find what a line in the research file says no source was found for, treat that line as the older fact.
- Replaces lists facts from your own subject's section only. When the older fact sits in another subject's section, keep it there and say in your new fact which fact it updates.

## Output

Write the draft, then the evidence for it, then reply with only `written <draft file>`: no notes. Anything a reader needs belongs in the draft; a script checks every quote, so do not flag quotes that may not match.

**Draft file.** Exactly this structure. Leave out `### Replaces` when nothing is replaced:

```
### Summary
<the length your section gives; each claim ends with its facts' numbers, such as (facts 1, 2)>

### Key facts
- <fact> [c1]
- <fact> [c2][c3]

### Replaces
- <a fact from the research file, exactly as written there>

### Sources
- [c1] <URL>
- [c2] <URL>
```

**Evidence file.** For each Key fact, one `- Fact:` line with the fact copied exactly as written in the draft, then one row for each marker it cites, holding the exact words from that source that support it. The quotes must hold every detail the fact states (names, titles, dates, places, numbers, and what a page calls itself); a detail no quote holds is cut from the fact. A script checks each quote word for word on the page, so copy only words the page or the job description gives, never your own; join words that are not next to each other with ` ... `.

```
- Fact: <the Key fact, exactly as in the draft>
  - [c1] <URL> (read <today's date>): <the page's exact words>
  - [JD]: <the job description's exact words>
```

# Research rules: position

Read by the position-research agent, with `shared.md`. The subject is the position: the job opening as a whole, not only its title: what the title means in the market, where it sits in seniority, what it pays, how this company hires for it, and the people involved in hiring. Each `## ` section is headed with the skill or skills that run it; a run reads only its own section, and only its topic where the section has topics.

## role-classify

Supports confirming the role's level and its orientation and specialty. The prompt lists the work-state and level values; look for sourced facts that tell them apart for this role, judged by each value's own description. Do not choose a value; a later step does.

**What to find:**

- What this title typically means in this sector: scope of responsibility, who it typically reports to in the market (not the job description's own reporting line), what it owns. Each gets a fact or a "no source found" line.
- Seniority calibration: where this title sits (individual contributor or leadership; junior, mid, senior, director, executive) and how the title drifts by company and sector.
- Common variants of the title and what tells them apart.
- Outside evidence the job description cannot give: the company's sibling postings, read only for title and level, and title inflation in the sector.

Read the job description to identify the role and find comparable postings, and use `[JD]` only to compare it with them; do not judge its own content.

**When the exact title is not found.** Titles are often made up by the company. If no source describes this exact title, find comparable postings by the work the job description describes (its main duties and scope), not by the title's words, and say in the Summary that the comparators were chosen by the work.

**Leave out:** the company's internal units and structure (company research covers them), its industry (industry research), pay and industry trends. Stop once you have enough; do not chase every variant of the posting online.

**Summary:** 2 to 4 sentences: what this title means in the market and where it calibrates; never a restatement of the job description.
