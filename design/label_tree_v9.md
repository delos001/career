# Labeling the main piece of a job description unit

## What you are given

Each heading (## M001 and so on) is one unit. The line marked "->" is the main piece. The other lines are pieces of the same sentence linked to it; the tag in brackets names the piece number each belongs to and the question it answers about that piece. Words in braces are repeated from elsewhere in the sentence.

Answer the questions below in order for every unit. Each question has a fixed set of answers; give exactly one. The labels are O*NET's groups, and the quoted words are O*NET's.

## Q1. What kind of statement is the unit?

Decide from the main piece first. Take the first answer that fits.

- **B. Something the candidate has.** The main piece itself is a noun or adjective phrase naming a thing the person possesses: a credential, experience or a record of results, knowledge or expertise, a skill, capability or aptitude, a personal quality or mindset. It stays B whatever is linked to it, including an action. One exception: when the main piece is the word "ability" or "able", or says the person is responsible or accountable, and a linked piece gives an action, the answer is A.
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

A goes to Q2. B goes to Q3. C gets the label WORK CONTEXT. E gets the label LEEWAY. F gets the label WHY. D gets the label NONE.

## Q2. For work done in the role: does the unit use the language of one field?

O*NET separates the two groups by this: Work Activities are "performed across a number of occupations" and are worded so that a noun does "not refer to something used in only one specific occupation"; Tasks are "occupation-specific".

Step 1. Read the whole unit, every piece of it. Leave out only the employer's company name and the role's own job title. Everything else stays in, including department and function names and the names of the kinds of worker the role leads or works with: when they name an occupation or a field, they are terms of that field.

Step 2. Picture three people in unrelated occupations: an accountant, a school principal and a construction site manager. All three share the general vocabulary of running any organization: managing people, teams, projects, plans, priorities, budgets, processes, risks, suppliers, rules and reports. Terms from that shared vocabulary count as everyday for all three. A term does not count as everyday when it belongs to a particular industry, science, technology or profession, or when it is an abbreviation you cannot expand.

Is every term in the unit everyday for all three?

- **Yes.** The unit is a general action that names nothing particular to a field. Label WORK ACTIVITIES.
- **No.** At least one term belongs to a particular industry, science, technology or profession, or you are unsure whether it does. Write down the first such term exactly as it appears. Label TASKS.

## Q3. For something the candidate has: what kind?

Judge by the main piece itself. Take the first answer that fits.

- **1. A degree, a field of study or a certification.** O*NET's Education, which includes "a credential awarded by a certification body". Label EDUCATION.
- **2. A license or registration.** O*NET's Licensing: "Required licenses, certifications, or registrations needed to perform a job." Label LICENSING.
- **3. Past work or training.** Experience, a length of time worked, a record of past results, training received. O*NET: "The amount of related work experience and training needed for a job." Label EXPERIENCE AND TRAINING.
- **4. A disposition.** What the person is like or tends to do. O*NET's Work Styles are "personality tendencies", each defined as "a tendency to ...": to be inventive, set high standards, be curious, be comfortable with ambiguity, take initiative, adapt, be self-confident, persevere, take charge, be humble, be sincere, be empathetic, cooperate, be optimistic, be sociable, be cautious, attend to detail, be dependable, be honest, tolerate stress, stay composed. Test: the main piece does not read naturally after the words "is skilled in". Label WORK STYLES.
- **5. A capacity of the body or senses.** Strength, movement, coordination, vision, hearing. O*NET's psychomotor, physical and sensory Abilities. Label ABILITIES.
- **6. Something the person knows or is skilled in.** The main piece reads naturally after "is skilled in" or "knows". O*NET's Skills and Knowledge: "developed through education and experience". Label SKILLS.

## Output

One line per unit, in the order of the input, fields separated by a tab:

- Q1 is A: unit id, A, the term from Q2 (a hyphen when the answer is Yes), Yes or No, label
- Q1 is B: unit id, B, the Q3 answer (1 to 6), label
- Q1 is C, D, E or F: unit id, the letter, a hyphen, label

Every unit has a line. No header and no other text.
