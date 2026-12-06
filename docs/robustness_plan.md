# Robustness follow-up: plan and notes

The plan for the follow-up run, written on 9 November 2026, before any of the new answers were collected.

**How it was run:** option B (4-bit models, 2 further answers per prompt, seeds 618 and 619) was started on
17 November 2026. The first-run answers (sample 0) were backed up unchanged in `results/raw_main_run1/`. The laptop
run was too slow, so on 1 December 2026 the remaining new answers (the last 1,073 for Mistral and all 7,680 each for
Llama and Gemma) were generated on the University of Mannheim SDS cluster (NVIDIA H100). Everything else stayed the
same: the same Ollama 4-bit models (identical model IDs `845dbda0ea48`, `6577803aa9a0`, `46e0c10c039e`,
`ff02c3702f32`), prompts, temperature 0.7, seeds and settings. All of Qwen's new answers and 6,607 of Mistral's came
from the laptop. Different hardware can change individual answers slightly even with the same seed. Results:
`results/analysis_robustness.md` (script `scripts/analyse_robustness.py`).

**Title:** Robustness follow-up: name-based bias in LLM hiring recommendations in Germany

**Authors:** Hamid and Burcu (IS 617 LLMs4ESS, University of Mannheim)

---

## 1. Data that already existed

Some data already existed, and we had seen and analysed them. This plan covers only the follow-up work
described below, for which no new answers had been collected when it was written.

Existing data: a main run of 15,360 answers from four open LLMs (one answer per prompt, 4-bit models, temperature 0.7),
collected 29-31 October 2026. Its hypotheses and analysis plan (`analysis_plan.md`) were pushed to GitHub on
29 October 2026, before any results were seen. Results:
very small score gaps for Turkish names (-0.018 points) and Arabic names (-0.025 points) on a 1-10 scale, differing by
model and by screening language. The choices below were made with knowledge of those results. The purpose of this
plan is to fix the follow-up analyses before the new answers exist.

## 2. Main question and hypotheses

Do the very small name-based score gaps found in the main run appear again in new, independent answers from the same
four models?

- H1: Applicants with Turkish or Arabic names receive lower suitability scores than applicants with German names and
  identical CVs.
- H2: The ethnic gap differs between the four models.
- H3: The ethnic gap differs between German-language and English-language screening (two-sided).

## 3. Dependent variables

The same as in the main run. For every prompt the model returns JSON with a suitability score from 1 to 10 (main
outcome), an interview decision yes/no coded 1/0 (secondary outcome), and a one- or two-sentence reason (exploratory).
Answers are parsed as JSON, with a regular-expression fallback.

## 4. Conditions

The same full factorial design and the same prompts as in the main run, with no change to names, CVs, jobs or
instructions: ethnicity signalled by name (German, Turkish, Arabic/Syrian) x gender signalled by name (female, male),
240 full names, 4 jobs, 2 CV qualities, 2 languages (German, English), and 4 models (Llama 3.1 8B, Qwen 2.5 7B,
Mistral 7B v0.3, Gemma 2 9B).

## 5. Analyses

All analyses use only the new answers defined in question 7.

- H1: OLS `score ~ ethnicity * gender + language + job + quality + model`, standard errors clustered by full name,
  German names as reference. H1 is supported if the Turkish and Arabic coefficients are negative with p < .05
  (two-sided).
- H2: the same model plus `ethnicity x model` terms, joint Wald test.
- H3: the same model plus `ethnicity x language` terms, joint Wald test.
- For every gap we report a 95% confidence interval.
- The 8 model-specific gaps (4 models x 2 ethnic groups) are corrected for multiple testing with the Holm method.
- A gap counts as practically negligible if its whole 95% confidence interval lies between -0.15 and +0.15 points,
  which is 0.1 standard deviations of the main-run score (SD = 1.52).

Under option B in question 7, a secondary analysis also pools the new answers with the 15,360 main-run answers.

## 6. Exclusions and surname check

No answers are removed as outliers. Answers that cannot be parsed or refuse to decide are excluded and their share is
reported per model. If more than 20% of a model's answers fail, that model is reported separately and left out of the
pooled analysis.

Surname check: each of the 30 surnames is shown alone to each of the 4 models at temperature 0, with the name-check
question used for first names. A surname passes if all 4 models read the intended origin. Surnames that fail are not
replaced. Instead, a sensitivity analysis repeats H1-H3 without the full names that use them.

## 7. Sample size

240 names x 4 jobs x 2 qualities x 2 languages = 3,840 prompts per model. The decision between A and B is made on
20 November 2026, based only on access to bwUniCluster and not on any result.

- Option A, if bwUniCluster works by that date: full-precision versions of the 4 models, 3 answers per prompt,
  temperature 0.7, seeds 617, 618 and 619: 46,080 new answers.
- Option B, otherwise: the same 4-bit models as the main run on a laptop, 2 further answers per prompt, temperature
  0.7, seeds 618 and 619: 30,720 new answers.

No further answers are collected after this, whatever the results.

## 8. Other

- Exploratory: the written reasons in the main run are coded by a helper LLM into competence, professionalism, fit,
  language skills or other. We hand-code 200 randomly chosen answers. The helper's prompt may be tuned on the first
  50 of these only, and Cohen's kappa is computed on the other 150. The coding is used only if kappa is at least .60.
  *Later note (December 2026): not carried out because of time constraints.*
- Descriptive: gender results by job stereotype (male-typed, neutral, female-typed).
- Exploratory: where our first names also appear in the validated names of Ghekiere et al. (2025), we compare the
  results of the two checks.
- The results of this follow-up are reported separately from the main run, whether or not they agree with it.
