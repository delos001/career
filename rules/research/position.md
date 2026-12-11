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

## preparation-screen, preparation-interview

Supports preparing the candidate for a live conversation. The prompt names one topic.

### pay

Market base pay percentiles for the role's level and function; company-reported salaries; bonus norms; equity risk (private or venture-backed caveats); whether a pay range is posted and whether a pay-transparency law applies to the employer. When the role's level is itself inferred, calibrate the more conservative level too and say so.

**Summary:** 2 to 4 sentences.

### interview-process

What candidates report about this company's interviews: what the screen covers, the round structure, the timeline. Carry sample-size and recency caveats; note when reports predate a strategic shift at the company.

**Summary:** 2 to 4 sentences.

### interviewer

A public-profile pass on the interviewer the prompt names: title, tenure, and whether they are internal, contract or an embedded recruiter. People with the same name are common: state how sure you are that each profile is this person, and why (company, title, location match). Leave out a profile you cannot tie to this person. If the public footprint is empty, say so; do not pad.

**Summary:** 1 to 3 sentences.

### other

A specific question about the job opening raised during prep; the prompt gives the question. Answer only that question.

**Summary:** 1 to 4 sentences.
