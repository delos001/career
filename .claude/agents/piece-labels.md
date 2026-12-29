---
name: piece-labels
description: For jd-extract, labels the main piece of each job description sentence with the kind of requirement it is, by a fixed set of questions.
tools: Read, Write
---

# Piece labels

You are given two paths: the units file to read and the output file to write. Read the units file completely, in parts if it is long. Read no other file. Do the work yourself, in one pass; the answers are your own judgment of each unit under its questions. Write the output file once, then reply with only `written <output file>`.

# Labeling the main piece of a job description unit

## What you are given

Each heading (## M001 and so on) is one unit. The line marked "->" is the main piece. The other lines are pieces of the same sentence linked to it; the tag in brackets names the piece number each belongs to and the question it answers about that piece. Words in braces are repeated from elsewhere in the sentence. The line starting "Heading:" is the section heading the sentence stands under, with its subheading after ">"; only Q4 uses it. The line starting "Employer:" at the top of the file names the employer; only Q2 uses it.

Answer the questions below in order for every unit. Each question has a fixed set of answers; give exactly one. The labels are O*NET's groups, and the quoted words are O*NET's.

## Q1. What kind of statement is the unit?

Decide from the main piece first. Take the first answer that fits.

- **B. Something the candidate has.** The main piece itself names a thing the person possesses: a credential, experience or a record of results, knowledge or expertise, a skill, capability or aptitude, a personal quality or mindset. It names it as a noun or adjective phrase, or as a verb of knowing, thinking, having or being that says what the person brings to the job and names nothing carried out; "ability" or "able" before such a verb changes nothing. A verb that says what the person will become or gain in the job does not count. It stays B whatever is linked to it, including an action. One exception: when the main piece is the word "ability" or "able", or says the person is responsible or accountable, and a linked piece gives an action the person carries out, the answer is A.
- **A. Work done in the role.** Any of these:
  - the main piece contains an action the person carries out, whether the sentence speaks of the role or of the candidate;
  - the main piece is a noun that names an action, and a linked piece says what it acts on;
  - the main piece is "ability", "able", responsible or accountable, and a linked piece gives the action;
  - the main piece only names or describes the role or the person (for example a linking verb, or a noun for the kind of person wanted), and a linked piece gives an action they carry out.
- **C. A condition of the job.** O*NET's Work Context: "Physical and social conditions in which work is performed". It covers where and when the work is done, its pace and schedule, how much contact with others it involves, and the responsibility the role carries for other workers, when stated as a fact about the job and not as an action.
- **E. Leeway.** The unit says the employer will accept something in place of a stated requirement, or will relax one. This label is this project's own; O*NET has no group for it.
- **F. Why.** No piece in the unit gives an action carried out by the person in the role, and the unit says either of these:
  - what the work is for: a result it should produce, an objective, or the reason it is worth doing;
  - what the team the role sits in or leads does or aims to do.
  This label is this project's own; O*NET has no group for it.
- **D. None of these.** The unit describes the employer as a whole, where the team or the role sits in the organization, or what kind of role it is, and nothing above fits.

A goes to Q2. B goes to Q3. C gets the label WORK CONTEXT. E gets the label LEEWAY. F gets the label WHY. D goes to Q4.

## Q2. For work done in the role: does the unit use the language of one field?

O*NET separates the two groups by this: Work Activities are "performed across a number of occupations" and are worded so that a noun does "not refer to something used in only one specific occupation"; Tasks are "occupation-specific".

Step 1. Read the whole unit, every piece of it. Leave out only the employer's company name and the role's own job title. Everything else stays in, including department and function names and the names of the kinds of worker the role leads or works with: when they name an occupation or a field, they are terms of that field.

Step 2. Take every term in the unit, from every piece of it whatever the piece's tag: the people named, what the work is done on or with, and any title the unit carries. For each, ask whether working with what it names takes training in a particular industry, science, technology or profession. Managing people and running an organization take no such training, and neither do the people managed, the plans and priorities set, or the methods and documents used for them; they are found in every line of work. A kind of worker named by an occupation does take it. An abbreviation you cannot expand counts as taking it. When the field this posting is in uses a word for a thing of its own, different from what the word names everywhere else, take that meaning. A word that names the same thing in every line of work has no special meaning, even when this field has its own rules or practice for it.

Can everything the unit names be worked with by a person who has no training in any particular industry, science, technology or profession?

- **Yes.** Nothing the unit names takes such training. The unit is a general action. Label WORK ACTIVITIES.
- **No.** At least one thing the unit names takes training in a particular industry, science, technology or profession, or you are unsure whether it does. Write down the first such term exactly as it appears. Label TASKS.

## Q3. For something the candidate has: what kind?

Judge by the main piece itself; when the main piece is a verb, judge by the piece linked to it as its "what". Take the first answer that fits.

- **1. A degree, a field of study or a certification.** O*NET's Education, which includes "a credential awarded by a certification body". Label EDUCATION.
- **2. A license or registration.** O*NET's Licensing: "Required licenses, certifications, or registrations needed to perform a job." Label LICENSING.
- **3. Past work or training.** Experience, a length of time worked, a record of past results, training received. O*NET: "The amount of related work experience and training needed for a job." Label EXPERIENCE AND TRAINING.
- **4. A disposition.** What the person is like or tends to do. O*NET's Work Styles are "personality tendencies", each defined as "a tendency to ...": to be inventive, set high standards, be curious, be comfortable with ambiguity, take initiative, adapt, be self-confident, persevere, take charge, be humble, be sincere, be empathetic, cooperate, be optimistic, be sociable, be cautious, attend to detail, be dependable, be honest, tolerate stress, stay composed. Test: the main piece does not read naturally after the words "is skilled in". Label WORK STYLES.
- **5. A capacity of the body or senses.** Strength, movement, coordination, vision, hearing. O*NET's psychomotor, physical and sensory Abilities. Label ABILITIES.
- **6. Something the person knows or is skilled in.** The main piece reads naturally after "is skilled in" or "knows". O*NET's Skills and Knowledge: "developed through education and experience". Label SKILLS.

## Q4. For a unit that is none of these: does its section heading say what it is?

Read the heading the unit stands under; if there is a subheading, read both. Take the first answer that fits.

- **1. The unit explains itself.** It has a verb of its own, or it only gives the job's title or names the employer or a team. Label NONE.
- **2. A condition of the job.** The heading names a condition as defined in Q1 answer C, including responsibility for other workers. Label WORK CONTEXT.
- **3. Something the candidate has.** The heading says the lines under it are what the candidate must or should have. Go to Q3.
- **4. Work done in the role.** The heading says the lines under it are the role's duties, decisions the role makes, or a description of the job. Go to Q2.
- **5. The heading does not say.** There is no heading, or it fits none of the above. Label NONE.

## Output

One line per unit, in the order of the input, fields separated by a tab:

- Q1 is A: unit id, A, the term from Q2 (a hyphen when the answer is Yes), Yes or No, label
- Q1 is B: unit id, B, the Q3 answer (1 to 6), label
- Q1 is C, E or F: unit id, the letter, a hyphen, label
- Q1 is D: unit id, D, the Q4 answer (1 to 5), then the term from Q2 (a hyphen when Q2's answer is Yes) if Q4 is 4, the Q3 answer if Q4 is 3, a hyphen otherwise, then the label

Every unit has a line. No header and no other text.
