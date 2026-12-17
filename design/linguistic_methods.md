# Linguistic methods for the job description split

The published methods the split is built from, and the test each one supplies. Design, status and user decisions: `design/jd_split_design.md`.

**Read this file before writing or changing any split question. Every question in the split names the method and section it comes from. If no method here supplies the test, find one and add it here first. Never fill the gap from model memory.**

Local copies (PDF and text): `temp/jd_split_review/linguistic_sources/`. That folder is not in git; the links below are the permanent source.

## Which method does which job

| Step | Method |
|---|---|
| Rough cut: separate main actions | DisSim order; RST shared-object test |
| Decide whether a "to" or "-ing" clause is its own piece | RST substitution and complement tests |
| Find each piece and what it belongs to | QA-SRL questions for actions; QA-Noun and QANom for nouns |
| A phrase that could belong to several pieces | Shared modifier definition; RST noun test |
| Repeat on each piece until nothing more splits | DisSim recursion |
| Shape of the questions | Decision trees for LLM annotators |

## 1. DisSim: rule-based sentence splitting

Niklaus et al. Journal version 2023, arxiv.org/abs/2308.00425 (rules explained in Appendix A). ACL 2019, arxiv.org/abs/1906.01038. Full rule list: github.com/Lambda-3/DiscourseSimplification, `supplemental_material/Transformation_Patterns.pdf`. Local: `dissim_rules.txt`, `dissim_rule_order.conf`, `dissim_journal_2023.txt`.

**What we take**
- **Fixed order, then repeat.** Rules are tried in one order on each piece, until no rule matches.
- **Order in the code** (`reference.conf`): coordinate clauses; non-restrictive relative clauses; appositions; purpose, "-ing" and subordinate clauses before the main clause; coordinate verb phrases; "-ing" and purpose clauses after the main clause; other subordinate clauses; reported speech; restrictive relative clauses; prepositional phrases on the verb; noun-attached "-ing" phrases; adjective and adverb phrases; leading noun phrases; comma-set prepositional phrases; lists of nouns last.
- **Core and context.** Coordinate parts are equal (core). Subordinate parts hang on a core part (context).
- **Prepositional phrases:** one on the verb is cut off only when the verb still has an object without it, so what is left still makes sense.
- **Apposition or list:** scan ahead from a comma-separated noun phrase; if "and" or "or" follows, it is a list.

**What it does not give us**
- It starts from a finished parse tree. No rule says how to find the main verb or what a phrase hangs on. Earlier sessions filled that gap with prose, which failed.
- Its patterns expect a subject. Job description bullets usually have none.

**Accuracy with a parser** (correct splits, Table 7): coordinate clauses 99.1%, adverbial clauses 96.8%, coordinate verbs 89.2%, coordinate nouns 82.1%, prepositional phrases 75.7%, "-ing" and "-ed" phrases 72.9%.

## 2. RST tagging manual: tests a reader can apply

Carlson and Marcu 2001, gucorpling.org/amir/download/RSTDT-tagging-ref-manual.pdf. Local: `rst_tagging_manual.txt`.

| Question it settles | Test | Section |
|---|---|---|
| Is this "to" clause a purpose, or part of the verb? | Put "in order to" in place of "to". If it fits, it is a purpose. | 2.3.1; Purpose relation |
| Do two verbs make one action or two? | If both share the same direct object, one. If each has its own, two. | 2.5.2, 2.5.3 |
| Does a "to" clause describe the action or a noun? | If it modifies only the noun phrase, not the whole main clause, it belongs to the noun. | 2.9.2; Purpose relation |
| How is a verb list inside a subordinate clause treated? | As the clause would be with one verb. | 2.5.2.2 |
| Is a clause that is the subject, object or complement of a verb separate? | No, it stays with the verb. | 2.2, 2.3 |

The manual says some "to" cases stay "tricky" (2.3.1).

## 3. QA-SRL: attach by asking a question

He, Lewis and Zettlemoyer 2015, aclanthology.org/D15-1076. Local: `qa_srl_2015.txt`.

- For each verb, ask who, what, when, where, why, how, how much, using that verb. The answer must be words from the sentence. The question names the link.
- Question slots (Table 2): question word, helping verb, subject placeholder, the verb, object placeholder, preposition, second object placeholder. Example: "What might something rise from?"
- Built for people with no linguistics training: 5 pages of instructions, against 89 for the expert scheme.
- Agreement with experts: who/what 85.9% precision, 89.8% recall; when/where/why/how 59.9% and 63.6%. Part of the second gap is correct answers the experts did not mark.

QA-SRL asks questions of verbs only. Nouns are covered by the next two.

## 4. QA-Noun and QANom: asking questions of nouns

**QA-Noun**, Tseytlin et al. 2025, arxiv.org/abs/2511.12504. Local: `qa_noun_2025.txt`. Nine question templates for any noun (Figure 2):

| Relation | Question |
|---|---|
| Property (purpose, topic, name, size) | What is the [property] of the [noun]? |
| Kind | What kind of [noun]? |
| Part or member | What is a part or member of the [noun]? / What is the [noun] a part of? |
| Identity | What or who is the [noun]? |
| Possession | Whose [noun]? |
| Place, time, amount | Where / When / How much or how many? |

- Annotators pick the most specific question that fits. Several can be valid for one answer, so the choice of question varies more than the link does.
- It covered 89 of the 90 noun relations in expert (AMR) annotation. Agreement between annotator pairs on which phrases belong to the noun: 72.8 F1.
- LLMs given only examples in the prompt did poorly (50 to 57 F1 for 70B and 405B Llama 3 models).

**QANom**, Klein et al. 2020, aclanthology.org/2020.coling-main.274. Local: `qanom_2020.txt`. For nouns made from verbs: if it is natural to ask a question with the matching verb ("the organization of conferences": what does someone organize?), treat the noun as an action and ask it the verb questions (section 3.1). Agreement after a second annotator reconciled: 77.1 F1.

## 5. Phrases shared across a list

Ficler and Goldberg 2016, arxiv.org/abs/1606.02529. Local: `coordination_shared_modifiers_2016.txt`.

- A shared modifier relates to each item in the list; a shared argument is one object used by several verbs (section 2.1).
- Trained annotators agreed on 88% of the hard noun lists; the disagreements were over which items a modifier covers. A perfect score on these is not realistic.

**When a list may be cut: the swap test.** Put one item in place of the whole list. If the sentence is still coherent and means the same for each item, the list can be cut. If not, it must stay whole.

- **Shaw 1998**, arxiv.org/abs/cmp-lg/9808016 (local `segregatory_coordination_1998.txt`). Names the two kinds. Segregatory: "John likes Mary and Nancy" equals "John likes Mary" and "John likes Nancy". Combinatory: "Mary and Nancy are sisters" does not equal "Mary is a sister" and "Nancy is a sister".
- **CALM**, Saha and Mausam 2018, aclanthology.org/C18-1194 (local `calm_conjunctive_sentences_2018.txt`). A system that cuts a sentence at a list only when the items work separately. "Played between Germany and Argentina" and "the average of 3 and 5" stay whole. It finds these with a list of trigger words; we take the test, not the word list. Its authors call knowing when not to split the single major challenge.
- **OpenIE6**, Kolluru et al. 2020, arxiv.org/abs/2010.03147 (local `openie6_2020.txt`), section on the coordination analyzer and Table 7. States the test as replaceability: the sentence stays "coherent and consistent" with any one item in place of the list. Says the combinatory kind is hard to detect, in some cases even for humans.

Only the passages on this distinction were read in these three papers.

**Lists joined by "or" (added 2026-12-17).** Splitting one turns "any one of these" into "all of these".

- **CALM** (section 3.2) does not split at "or" or "nor": splitting "Adam's nationality is French or German" is "inaccurate". We took its swap test and had left this rule out.
- **Ficler and Goldberg** (sections 4 and 5) mark the list as one group, keep its joining word as a labeled part, and mark the words the group shares. **This is the one used:** each item stays its own piece for matching, and the group records that any one is enough.
- **RST** relation 19, Disjunction, and **DisSim** ("or" is the cue for Disjunction, Table 25) name the same relation between clauses. DisSim calls a noun list a List whether "and" or "or" joins it.
- **CALM again, for what the "or" joins:** it finds the head of each joined phrase first, then the words that go with it, and lists are apart or wholly nested (section 3.1). The agent names the heads (Q13); the script checks them and completes nested ones. A first version worked the groups out by script from punctuation and failed when each option had its own years ("BA/BS with 5+ years or a master's with 4+ years").
- **Ours:** a "/" counts as a choice only when either one would do. No source covers it.

## 6. Decision trees for LLM annotators

Petukhova and Kochmar 2025, arxiv.org/abs/2504.08961. Local: `llm_decision_trees_2025.txt`.

- Questions with several specific answers generally beat yes/no questions.
- A wrong first split spreads through the whole tree, so the first question must be the easiest one.
- "Other" answers and answers that overlap in meaning were named error sources.
- Low confidence for our task: one preprint, dialogue labelling, mostly older GPT models.

## 6a. Treebank guidelines: defaults for unclear cases

Bies, Ferguson, Katz and MacIntyre, "Bracketing Guidelines for Treebank II Style", cs.bgu.ac.il/~elhadad/nlp11/treebank1.pdf. Local: `treebank_bracketing_guidelines.txt`. Only the passages below were read.

- **Where a phrase attaches (section 5.2):** at the more likely place; if that cannot be decided, at the higher one. Where the choice makes no difference to the meaning, at the highest place it can be read.
- **Whether a describing word is shared across a list (section 8.1):** when context does not settle it, treat it as shared.

## 6b. Modality: words that say how firmly a thing is asked for

Baker et al. 2010, "A Modality Lexicon and its use in Automatic Tagging", arxiv.org/abs/1410.4868. Local: `modality_lexicon_2010.txt`. Only the scheme (section 3) was read. A trigger word ("should", "want") is marked apart from its target, the thing it applies to. Requirement, permission and wanting are separate kinds. We take the trigger and target; `how firm` is our name.

## 6c. FrameNet: verbs that only say work is shared

FrameNet 1.7, frames "Collaboration" and "Discussion", framenet.icsi.berkeley.edu (read from the copy NLTK distributes). Local: `framenet_collaboration_discussion.txt`. Only these two definitions, their elements and their word lists were used.

- **Collaboration** (partner, collaborate, cooperate, team up, work together): people "work together in some Undertaking". The Undertaking is a core element, so the verb does not name the work; something else in the sentence does.
- **Discussion** (negotiate, discuss, confer): the talking is the action. Its Purpose is a peripheral element.
- **What is ours:** the check "put 'together with' in place of the verb; is any work lost?", built on the Collaboration definition. FrameNet does not supply it.
- "Coordinate", "liaise" and "consult" are not listed as verbs in FrameNet 1.7, so expect runs to differ most there.

## 7. Known limit

No test, or set of tests, reliably separates a required phrase from an optional one for prepositional phrases (arxiv.org/abs/1809.07889, passages on diagnostic tests only). Expect the most errors there and on "-ing" phrases.

## Which split question comes from which source

The live version (`.claude/agents/sentence-pieces.md`): version 21 (2026-12-17); see `design/jd_split_design.md`. Q7's answer `including` (from version 8) is a project decision, `jd-split-meaning-rules-2026-12`.

| Question | What it decides | Source |
|---|---|---|
| Link rule | Something that could belong to several joined items is linked to all of them | Treebank 8 |
| Step 1, semicolons | Parts that each ask for something are handled one by one | DisSim: coordinate clauses come first |
| Q1 | Main action, main thing, or words that only say how firm | QA-SRL; modality (6b); FrameNet, Possession ("have", "possess": an Owner has a Possession), so the verb names no work. Adding "shown to be held" ("demonstrate") is ours |
| Q1a | Whether the noun is asked of the candidate, or belongs to someone else or is not needed | FrameNet, Possession (Owner); QA-Noun "Whose?" |
| Q2 | An amount is not the main thing | QA-Noun |
| Q3 | A second thing the candidate must have is its own main thing; a part of the main thing, or what comes with only one of several, is not | That it is separate: project decision (`jd-split-meaning-rules-2026-12`). QA-Noun, possession and part; shared modifiers |
| Q4 | "Partner with X to do Y": Y is the main action | FrameNet, Collaboration (6c); the line between "partner" and "negotiate" is the user's |
| Q5 | Joined verbs are equals | DisSim |
| Q6 | What any other verb is | RST 2.2, 2.3, 2.9; DisSim. `aside` (someone else's action): RST Concession. The answer `not` is ours |
| Q7 | Doer, object, examples, amount | QA-SRL; QA-Noun |
| Q8 | Where a leftover phrase belongs | Treebank 5.2.1: when the meaning is the same either way, the highest place. Trying the next piece down otherwise is ours |
| Q9 | Which question it answers | QA-SRL; QA-Noun; `how firm`: modality; `connects`: DisSim cue phrases, Ficler and Goldberg connectives; `not` ("rather than"): Treebank 7.5, RST Antithesis. `which` was `of what` |
| Q9a | Whether a verb was left with nothing to act on ("Attend and help prepare material for medical conferences") | Shaw, section 6, right-node raising. Repeating the words in braces is ours |
| Q10 | Is it a list of different things | DisSim; Treebank 8.4.1. Joined words before a noun are tried one at a time (Shaw); unclear counts as different, so every run reads it the same way (ours) |
| Q11, Q11a | May the list be cut | Swap test: CALM, OpenIE6, Shaw. It stays whole only when the items fix a place, span or figure between them ("between", "average"): CALM 3.2 |
| Q12 | Does an item need a word from another item | Swap test: Shaw, OpenIE6; shared modifiers |
| Q13 | Where the sentence offers a choice ("or", "/", or one thing accepted in place of another), and between what | RST 19, Disjunction: elements that can be listed as alternatives, with or without "or"; CALM, conjunct heads and nesting; Ficler and Goldberg, coordination groups |

Version 3, for comparison:

| Question | What it decides | Source |
|---|---|---|
| Q1 | Main action, or a phrase with no main verb | QA-SRL |
| Q1a | An amount is not the main thing | QA-Noun (amount question) |
| Q2 | One action or several | RST 2.5 (shared object) |
| Q3 | "Partner with X to do Y": Y is the main action | Project decision (user) |
| Q3a | Joined verbs are equals | DisSim (coordinate verb phrases are equal in status); RST 2.5 |
| Q4 | What belongs to an action | QA-SRL; `into what` is ours, in QA-SRL's form |
| Q5 | What a "to" or "-ing" verb is | RST 2.3, 2.9; DisSim |
| Q6 | What belongs to a noun | QA-Noun, QANom; `of what` merges several of their questions |
| Q7 | Is it a list | DisSim |
| Q7a | May the list be cut | Swap test: CALM, OpenIE6, Shaw |
| Q7b | Why not: missing word, or works only together | Ficler and Goldberg (shared modifiers); Shaw (combinatory) |
| Q8 | A phrase that fits several pieces | Ficler and Goldberg; RST 2.9. Choosing the higher piece when both fit is a project decision (user) |
| Repeating on each piece | When to stop | DisSim |

## Full references

| Short name | Reference | Link |
|---|---|---|
| DisSim | Niklaus, Cetto, Freitas, Handschuh. "Discourse-Aware Text Simplification: From Complex Sentences to Linked Propositions." 2023, arXiv 2308.00425. Code and rules are under the GNU GPL v3; we use the ideas, not the code. | arxiv.org/abs/2308.00425; github.com/Lambda-3/DiscourseSimplification |
| RST manual | Carlson, Marcu. "Discourse Tagging Reference Manual." 2001. | gucorpling.org/amir/download/RSTDT-tagging-ref-manual.pdf |
| QA-SRL | He, Lewis, Zettlemoyer. "Question-Answer Driven Semantic Role Labeling: Using Natural Language to Annotate Natural Language." EMNLP 2015, pages 643 to 653. | aclanthology.org/D15-1076 |
| QANom | Klein, Mamou, Pyatkin, Brook Weiss, He, Roth, Zettlemoyer, Dagan. "QANom: Question-Answer driven SRL for Nominalizations." COLING 2020, pages 3069 to 3083. | aclanthology.org/2020.coling-main.274 |
| QA-Noun | Tseytlin, Roit, Abend, Dagan, Klein. "QA-Noun: Representing Nominal Semantics via Natural Language Question-Answer Pairs." 2025, arXiv 2511.12504. | arxiv.org/abs/2511.12504 |
| Shared modifiers | Ficler, Goldberg. "Coordination Annotation Extension in the Penn Tree Bank." 2016, arXiv 1606.02529. | arxiv.org/abs/1606.02529 |
| CALM | Saha, Mausam. "Open Information Extraction from Conjunctive Sentences." COLING 2018, pages 2288 to 2299. | aclanthology.org/C18-1194 |
| OpenIE6 | Kolluru, Adlakha, Aggarwal, Mausam, Chakrabarti. "OpenIE6: Iterative Grid Labeling and Coordination Analysis for Open Information Extraction." 2020, arXiv 2010.03147. | arxiv.org/abs/2010.03147 |
| Shaw | Shaw. "Segregatory Coordination and Ellipsis in Text Generation." 1998, arXiv cmp-lg/9808016. | arxiv.org/abs/cmp-lg/9808016 |
| LLM decision trees | Petukhova, Kochmar. "A Fully Automated Pipeline for Conversational Discourse Annotation: Tree Scheme Generation and Labeling with Large Language Models." 2025, arXiv 2504.08961. | arxiv.org/abs/2504.08961 |

## Not read

The Niklaus dissertation (download failed). Scholman et al. 2016, Universal Dependencies and LLM parsing papers: search summaries only, so nothing here rests on them.
