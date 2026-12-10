# Research rules: company

Read by the company-research agent, with `shared.md`. The subject is the hiring company: what it is, how it is owned and organized, where it is heading, and what it says it values. Each `## ` section is headed with the skill or skills that run it; a run reads only its own section, and only its topic where the section has topics.

## role-classify

Supports classifying the job. The prompt lists the industry, work-state and level values; look for sourced facts that tell them apart for this company and role, judged by each value's own description. Do not choose a value; a later step does.

**What to find:**

- What the company does and its rough size.
- Ownership and funding stage (public, PE-backed, VC-stage, bootstrapped) and any recent change of control.
- Recent strategic shifts that bear on this role's context: leadership changes, mergers and acquisitions, funding events, restructures, new business lines, stated transformation mandates.
- The hiring organization's structure: the internal units the job description names or the role works with, and related postings that show whether the function is new, expanding or a backfill. Mark that reading as inferred; a public source rarely states it.
- The company's stated mission or purpose and core values, plus any named leadership principles or behavioral competencies. Quote them as the company states them, from its own materials (mission, values or careers page, FAQ, annual report). If the company publishes none, say so; never invent them. They are found here, not at a later step, because cv-targeted reads them and runs no research of its own.

**Leave out:** company history, full financials, employee-review sentiment, market sizing, forecasts, industry trends, pay, and level calibration from sibling postings (role research covers that).

**Summary:** 2 to 4 sentences: what the company is and the organizational context that matters for this role.

## preparation-screen, preparation-interview

Supports preparing the candidate for a live conversation. The prompt names one topic.

### company-values

A top-up for an application whose research has no mission or values. The company's officially stated mission or purpose and core values, leadership principles or behavioral competencies, from its own materials (mission, values or careers page, FAQ, annual report). Quote them as the company states them; note any explicit values-based or competency-based interview signal. If the company publishes none, say so rather than inferring them from culture-page prose.

**Summary:** 2 to 4 sentences.

### company-phrase

A company-internal phrase the job description uses; the prompt gives the phrase. Find what it means, corroborated against the company's own materials. If it cannot be decoded from public sources, say so; the skill turns it into a question to ask.

**Summary:** 1 to 3 sentences.

### other

A specific question about the company raised during prep; the prompt gives the question. Answer only that question.

**Summary:** 1 to 4 sentences.
