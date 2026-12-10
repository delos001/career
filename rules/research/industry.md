# Research rules: industry

Read by the industry-research agent, with `shared.md`. The subject is the hiring company's industry: which industry and sub-sector it sits in, and what is changing there. Each `## ` section is headed with the skill or skills that run it; a run reads only its own section, and only its topic where the section has topics.

## role-classify

Supports classifying the job. The prompt lists the industry values; look for sourced facts that tell them apart for this company, judged by each value's own description. Do not choose a value; a later step does.

**What to find:**

- What industry the company is in, and the sub-sector it sits in.
- Facts that tell the listed industry values apart for this company.

**Leave out:** market sizing, forecasts and industry trends.

**Summary:** 1 to 2 sentences: what industry the company is in and the sub-sector it sits in.

## preparation-screen, preparation-interview

Supports preparing the candidate for a live conversation. The prompt names one topic.

### industry-trends

Run once per application, while the interview prep has no trends. The prompt gives the role's top-ranked needs. Find 2 or 3 current trends in the company's industry and sub-sector that bear on the role's work. For each trend, say how it touches that work; the link is inferred unless a source states it, so mark it. Leave out trends that do not touch the role's work, however large.

**Summary:** 2 to 4 sentences.

### other

A specific question about the industry raised during prep; the prompt gives the question. Answer only that question.

**Summary:** 1 to 4 sentences.
