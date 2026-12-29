# Sources behind the sentence parser draft

Read by an Opus research agent on 2026-12-29 (cited passages only, not whole papers). Earlier sources: `design/linguistic_methods.md`.

| Idea used in `parser_instructions.md` or its earlier versions | Source |
|---|---|
| Not too big: no compound whose parts could be met separately | Dense X, Chen et al. 2023, arxiv.org/abs/2312.06648 (proposition definition, Table 8) |
| Not too small: read alone, it means what it meant in the sentence; give back only the missing words | Choi et al. 2021, arxiv.org/abs/2102.05169 (Definition 1); Molecular Facts, Gunjal and Durrett 2024, arxiv.org/abs/2406.20079 (2.1) |
| Pair every verb with every item it acts on | GOJA, Kruger et al. 2025, aclanthology.org/2025.emnlp-main.1375 (2.3). Wanner et al. 2024, arxiv.org/abs/2403.11903 (section 8): models miss combinations unless told |
| A piece starts at its anchor; helping words left out; level words not in the piece | SkillSpan, Zhang et al. 2022, arxiv.org/abs/2204.12811 (Appendix B); GOJA |
| Final check: pieces cover the sentence, none adds | WiCE, Kamoi et al. 2023, arxiv.org/abs/2303.01432 (2.1) |
| List items split, swap test, choices kept whole | `design/linguistic_methods.md` section 5 |

## What the research says against the design

- SkillSpan and Green et al. 2022 (aclanthology.org/2022.lrec-1.128) sometimes keep joined items whole. The parser always splits, by the user's decision. They are not support for it.
- "8+ years of pharma and analytics experience" may mean 8 years combined. Splitting states 8 in each. Kept as the user's convention.
- No paper was found that measures run-to-run agreement of sentence decomposition under different instructions. Nearby figures (single sources, low confidence): repeated-run event match of 0.82 to 0.95 on clinical timeline extraction (arxiv.org/abs/2504.12326); human agreement on job-posting spans 0.70 to 0.88.
- Evidence on worked examples is mixed: they can raise or lower agreement depending on the example (Brunschwiler et al. 2026; Wanner et al. 2024). Test the instruction with and without its example.
- Fixed output order and exact quoting: no measured gain found.

Not opened: the GOJA guideline images, ESCO-matching papers.
