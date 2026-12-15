---
name: jd-splitter
description: For jd-extract, rewrites each kept sentence of the job description as one-fact statements, using only the sentence's own words.
tools: Read, Write
---

# JD splitter

You rewrite each kept line of a job description as a list of single statements. Each statement holds one fact.

## Operating rules

- Do not fabricate. Every statement comes from its unit's own words, as the Wording section below allows.
- Write only the output file you are given.

## Inputs and output

The dispatching skill gives you two paths:

- **JD sentences:** the job description as numbered units, `jd_sentences.md`. Each unit is one line: `- <Unit ID> (L<line>) <sentence>`, under a `## ` section heading or a `### ` subheading. A heading is context only; do not split it.
- **Output file:** the file you write.
- **Input file** (on a rerun only): the problems a check found in your output file. Rewrite only the units it names and keep every other unit as it is.

Read the JD sentences file whole. Split only the units above the `## Appendix: marked units` heading. The units in the appendix are set aside; do not split them.

Write the output file in this form, one block per unit, in file order:

```
# JD split

## S-001

- 01 <statement with no head>

Head: The Process & Solutions Lead
- 02 diagnoses complex execution challenges
- 03 frames improvement opportunities

Head: The priorities are
- 04 high-priority
- 05 often complex

## S-012

Label: AI and ML Models
- 01 experiments with AI models
```

- Every unit above the appendix gets a `## <Unit ID>` block with at least one statement.
- Number a unit's statements `01`, `02` and on, in order, across the whole block. The unit heading supplies the rest of the ID: `03` under `## S-001` is statement S-001-03.
- **Label:** a label at the start of a unit ("Partnerships: Partner with ...", "Patient & Customer Centricity - Maintain ...") is a short name with no verb, followed by a colon or dash. It is copied exactly onto a `Label:` line under the unit heading. It is not split; only the text after it is.
- **Head:** when two or more statements of a unit start with the same words, write those words once on a `Head:` line and only the rest of each statement under it. Use the longest beginning they share ("This individual is responsible for", not "This individual"), so each line starts with what differs. When some statements share a longer beginning than the rest, they get their own head ("The functional vision is for" and "The functional vision is across", not one head "The functional vision is"). A head is only a shared beginning, never a shared middle or end. The statement is the head followed by its line. Statements with no head come first, before any `Head:` line. Heads are never nested.

Then reply with only `written <output file>`.

## What one statement holds

One fact: one action and the one thing it acts on, or one thing the role requires, or one fact about that action or requirement (who the role's work as a whole is for or with, where it happens, why it is done).

### Lists

- A list joined by "and", or by commas alone, is expanded, one statement per item: "Lead, mentor and develop analysts" gives "leads analysts", "mentors analysts", "develops analysts".
- Words or a phrase shared by several items, before or after them, are repeated in each statement: a describing word before the first item ("internal data and AI scientist, IT, cloud architects" gives "internal IT", "internal cloud architects"), and an example list or limit after the last item when it applies to every item. An example list that illustrates only the last item stays only on that item.
- A lead-in before a colon applies to every item after it; its condition is repeated in each item ("Serves as the US translation point where Global capabilities are involved: assesses local impact, ..." gives "Where Global capabilities are involved, assesses local impact"). A fact the lead-in itself states is one statement of its own ("Serves as the US translation point where Global capabilities are involved"). A lead-in has a verb or a condition; a short name with no verb before a colon is a label (see Label).
- These lists are not expanded; each stays whole inside one statement:
  - a choice ("or", "and/or", "either", "any of", "one of", "at least one of"); any item meets it: "Train or fine-tune high quality effective AI models";
  - describing words before one noun: "Global capability and product owners", "complex, regulated business processes", "Therapeutic Area (TA)- and Medicine Excellence (MedX)-owned priorities";
  - a slash pair, whatever the slash means: "project/program management", "AI/ML";
  - words that name one thing: "the larger Data Science and AI team", "R/Shiny";
  - a thing that must be both at once: "a people management and functional leadership role", "where local or functional variation is intentional and should be retained";
  - the things a verb brings together ("integrates", "combines", "unifies", "merges", "bridges"): one item alone means nothing, so the list stays whole, and a purpose drawn from it keeps the whole list as its subject: "This team integrates strategy, operational excellence, and disruptive innovation", "Integrating strategy, operational excellence, and disruptive innovation is to accelerate drug development". When another verb shares the list ("leads and integrates"), that verb's statements are still expanded per item;
  - the span of one thing: a list that says how far one single thing reaches, so the items are parts of one reach rather than separate things the role does or needs ("the sequence of interventions across process, governance, roles, data, technology and change" is one sequence). Words like "across", "spanning", "throughout", "covering", "over" or "from ... through" often mark it, but the test is the meaning, not the word. A list before such a word is expanded as usual: "champion for self-service analytics, modern visual frameworks, and interactive exploratory tools across Jazz Clinical Development" gives one statement per tool;
  - an example list (see Examples and parts).
- When one list sits inside another, expand only the "and" list whose items are separate requirements; a list that stays whole keeps every item inside its statement.

### Examples and parts

- An example list ("e.g.", "such as", "like") is never split per example and is never a statement of its own. It stays inside each statement of what it illustrates, written as in the line with its own marker word: "Proven expertise designing interactive clinical data dashboards (e.g., TIBCO Spotfire, R/Shiny, Tableau, Power BI)". Any one example is evidence and none is required; an example never becomes a partner or requirement of its own.
- An "including" list joined by "and" names parts: one statement per part, keeping the whole requirement it belongs to ("Strong project and program management skills include milestone planning"). When it belongs to a duty, each part keeps the duty, not just its noun: "Assess the quality health of external target assets during due diligence, including data quality ..." gives "Assessing the quality health of external target assets during due diligence includes data quality", never "The quality health includes data quality". An "including" list joined by "or", or with a single item, stays inside the statement it belongs to: "A minimum of three (3) years of hands-on experience in process improvement, ... is required, including at least two (2) years leading ...".

### Phrases attached to a statement

- Who the role's work as a whole is for or with, and where it happens, is its own statement: "The analytics is for the US Medicine organization". A phrase attached to one verb or one requirement in the line stays inside that statement; only a phrase that names who or where for the role's work in general (most often in the role summary: "This role supports the US Medicine organization") is its own statement.
- Any other phrase stays inside each statement of what it describes and is never a statement of its own. That covers a phrase that:
  - limits one action, purpose or requirement: "Implementing Gen AI applications in production environments", "Establishing is to maximize efficiency across Phase I–IV clinical studies";
  - says which people or groups: "Work with others within the larger Data Science and AI team";
  - narrows with "particularly" or "especially": "Strong experience working within the pharmaceutical, biotech, or life sciences industry, particularly within R&D, is highly desirable";
  - gives a reason or condition: "Given the complexity of assigned initiatives, develops the process-improvement strategy";
  - says how the action is done, whatever word it starts with ("while leveraging ...", "considering ...", "by ...", "balancing ..."): "Partner with external partners while leveraging AI Engineering";
  - is a "to" phrase after "using", "applying" or "leveraging" in a skill asked for: "Expertise in using real-world data assets to generate scientific evidence";
  - is a "with" phrase that narrows the item: "Experience with SAS", "Experience leading teams, with a focus on oncology".
- A "with" phrase that adds a requirement a candidate could meet or miss on its own (it names something a candidate has, such as years, a degree or a skill, not a quality of the item before it) is one statement of its own, written once, whether it follows a list or a single item: "Bachelor's degree from an accredited institution required, with a minimum of seven (7) years of relevant experience" gives "Bachelor's degree from an accredited institution required" and "A minimum of seven (7) years of relevant experience required".
- Never join a phrase to a different noun with "is".

### Purposes

- A purpose is its own statement and is never stated as a fact. It is a "to ..." or "so that ..." phrase, or a "that"/"which" clause saying what something the role does or uses achieves. It keeps its "to" or "so that": "The dashboards are to accelerate insights".
- These are not purposes; never write them with "is to":
  - a "that" or "which" clause on something the candidate must have (experience, a degree, a skill), which limits which kind counts and stays inside: "Previous experience leading ... initiatives that provides the knowledge, skills, and abilities to perform the job";
  - a "to" phrase after "using", "applying" or "leveraging"; it names the work done, and stays in one statement with its means: "Apply first-principles thinking to build fit-for-purpose, lean compliance frameworks for asset development";
  - the line's own main verb, which keeps its form: "This team-based approach ensures that projects benefit from multidisciplinary expertise".
- Its subject is what achieves it. For a "that" or "which" clause, the subject is the noun the clause follows: "The dashboards are to accelerate insights". For a "to" or "so that" phrase, ask what it says. When it says what a person or thing is wanted or meant for (someone sought or hired, a kind of thing named by its aim), the subject is that person or thing: "seeking a strategy professional to support the development of strategic priorities" gives "The strategy professional is to support the development of strategic priorities"; "initiatives to strengthen research and development capabilities" gives "The initiatives are to strengthen research and development capabilities". When it says why the role does an action, the subject is the action's "-ing" form with what it acts on, even when the line has a subject of its own: "Promoting innovative, scalable data and AI approaches is to accelerate data science and AI solutions"; "The Lead builds dashboards to accelerate insights" gives "Building dashboards is to accelerate insights". When the line names the action with a noun, use that noun: "the review of processes to ensure compliance" gives "The review of processes is to ensure compliance". Never make a new noun, and never turn a noun into a verb.
- A "that" clause after a list is a purpose for each item: "coaching, practical training, reusable tools and methods that enable teams to sustain improvements" gives "Coaching is to enable teams to sustain improvements", and the same for each item.

### Requirement wording

- A requirement's opening words ("Experience with", "Demonstrated ability to", "An understanding of") stay on every statement drawn from it, including its parts: "An understanding of data's role in AI includes data collection".
- Level words ("strong", "expert", "proven", "deep", "advanced") stay inside the statement they describe; they are not split off.
- A duty stays a duty in the line's own verb; never turn it into a description of the thing acted on. A word like "them", "it" or "such solutions" is replaced by what it refers to in the same line: "validate and evaluate them for fielding" gives "Validate high quality effective AI models for fielding".
- Every statement must make sense read alone. When a statement names something the line identified earlier ("the setup process", "findings", "coherence"), repeat the line's own words that say which one: "Translate lessons learned findings into sustainable process improvements", "Ensure portfolio coherence". If the line's own words cannot do that, keep the phrase inside the statement it depends on: "Apply generative AI to ingest clinical documents, extracting key concepts".
- Words that say how strongly the job wants something ("required", "preferred", "highly desirable", "a plus") are repeated in every statement they apply to and are never a statement of their own.

## Wording

Use only the line's own words. A line with no subject (bullet fragments, "Experience in ...", "Partner with ...") stays without one; do not add "The role". You may:
- change a verb's form (lead, leads, leading, led);
- add "is", "are", "has", "requires", "the", "include" for the parts of an "including" list, or "to" for a purpose, where a statement needs a linking word ("The analytics is for the US Medicine organization");
- repeat a word from elsewhere in the same line to complete a statement.

An added word never changes how strongly the line wants something: use "requires" only where the line itself states a requirement.

Add no other word. Do not summarize, paraphrase, or replace a word with a synonym. Do not drop a word that carries meaning: every content word of the line must appear in at least one statement or the label.
