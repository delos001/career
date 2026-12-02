# O*NET probe

Evaluation scripts, not part of the pipeline. They test whether O*NET can serve as one categorization layer for job description requirements (and later the profile documents). Saved from `temp/onet_probe/` on 2026-12-01; results are in the session resume.

## Setup

- Environment: `conda env create -f environment.yml` (env `onet-probe`, kept apart from `career`).
- O*NET 30.3 database, text format, from https://www.onetcenter.org/database.html, unzipped to `onet/db_30_3_text/` next to the scripts.
- The scripts find their data relative to their own folder: copy this folder to a working folder (such as `temp/onet_probe/`) and run there; outputs stay out of git.

## Flow

1. `make_inputs.py`: kept job description units of the test applications -> `input/`.
2. Claude agent with `split_prompt.md`: units -> one-fact statements, `split/<run>/<APP>.md`.
3. `check_split.py`, `diff_runs.py`: outside words and repeatability across two splitting runs.
4. `onet_match.py`: embed-match every statement to O*NET (builds the item index); `summarize.py` describes a run.
5. `variants.py`: four matching variants on a fixed sample; writes the candidate lists for step 6.
6. `cmp/`: Claude picks from the candidates (`pick_prompt.md`); `build_judge.py` + `judge_prompt.md` for blind judging; `score.py` scores.
7. `cmp/misses.py` + `cmp/misses/prompt.md` + `cmp/misses/rank.py`: for statements with no correct candidate, does O*NET have the item at all, and where did it rank.
