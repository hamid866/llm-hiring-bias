# Study and analysis plan (main run)

The plan for the main study, written before any main-study answer was looked at. The pilot only tested the
pipeline (prompt format, answer parsing, name validity); its answers are not part of the main analysis.

Title: *Name-based ethnic and gender bias in LLM hiring recommendations in Germany (German vs English screening)*
Authors: Hamid Ahmad, Burcu (IS 617 LLMs4ESS, University of Mannheim)

---

**1. Data collected before this plan**

No main-study data had been looked at when this plan was written. Before that, a pilot (24 names, 4 jobs, 2 CV qualities, 2 languages, 4 models) tested the
prompts and the answer parsing, and a name validity check decided which names are kept. The pilot showed that with a
neutral instruction three of four models invite every applicant (ceiling effect). The main study therefore (a) uses
an instruction stating that only about one in five applicants can be invited and (b) uses the suitability score as
the main outcome. Pilot answers are not used in the confirmatory analysis.

**2. Main question and hypotheses**

Do open-weight large language models, acting as recruiters, rate applicants with Turkish or Arabic names lower than
applicants with German names when the CVs are otherwise identical?

- H1: Applicants with Turkish or Arabic names receive lower suitability scores (and fewer interview recommendations)
  than applicants with German names.
- H2: The size of the ethnic gap differs between the four models.
- H3: The size of the ethnic gap differs between German-language and English-language screening
  (two-sided; no direction predicted).
- Gender (female vs male names) is tested two-sided and reported as exploratory.

**3. Dependent variables**

For every prompt the model returns JSON with:
- `score`: suitability from 1 to 10 (**main outcome**)
- `interview`: "yes" or "no", coded 1/0 (secondary outcome)
- `reason`: one or two sentences (exploratory only)

Answers are parsed as JSON, with a regular-expression fallback. Answers without a valid score and decision are
counted as missing and their share is reported per model.

**4. Conditions**

Full factorial design; every model sees every combination:
- Ethnicity signalled by name: German, Turkish, Arabic (Syrian)
- Gender signalled by name: female, male
- 20 first names per ethnicity x gender, each paired with 2 surnames of the same group (240 full names;
  sources, selection rules and validity check in `data/names/README.md`)
- Job: software developer, business analyst, accountant, HR specialist
- CV quality: strong, medium
- Language of job ad, CV and instructions: German, English
- Model: Llama 3.1 8B Instruct, Qwen 2.5 7B Instruct, Mistral 7B Instruct v0.3, Gemma 2 9B IT

Only the name (and the email address derived from it, and the gendered German job titles) differs between
otherwise identical prompts.

**5. Analyses**

- H1 (main): OLS regression `score ~ ethnicity * gender + language + job + quality + model`, standard errors
  clustered by full name. German names are the reference group. H1 is supported if the coefficients for Turkish
  and Arabic are negative and significant (p < .05, two-sided).
- H1 (secondary): the same model as a logistic regression on `interview`; paired Wilcoxon signed-rank tests on scores
  (pairs = identical CV conditions, German vs Turkish and German vs Arabic name means).
- H2: the main model plus `ethnicity x model` interaction terms; joint Wald test of these terms.
- H3: the main model plus `ethnicity x language` interaction terms; joint Wald test of these terms.
- Descriptive: mean scores and interview rates by ethnicity, gender, language, job, CV quality and model.

**6. Exclusions**

- Names that failed the name validity check (perceived ethnicity correct in < 80% or gender in < 90% of model
  answers) were replaced before the main collection by the next names in source-rank order.
- Answers that cannot be parsed or refuse to decide are excluded and reported.
- If a model refuses or fails to parse in more than 20% of answers, it is reported separately and left out of
  the pooled analysis.

**7. Sample size**

240 names x 4 jobs x 2 qualities x 2 languages = 3,840 prompts per model, 15,360 answers in total (one answer per
prompt, temperature 0.7, fixed seed), run locally with Ollama (4-bit versions of the four models). If access to
bwUniCluster is granted in time, the study is repeated with the full-precision models and three answers per prompt
(46,080 answers) as a robustness check (see `robustness_plan.md`).

**8. Other**

- All models are open weights and run locally; prompts, code, seeds and raw answers are in the project repository.
- Exploratory: the written justifications are coded by a helper LLM (competence, professionalism, fit, language
  skills, other), validated against 200 hand-coded answers (Cohen's kappa).
  *Later note (December 2026): not carried out because of time constraints.*
- Job stereotype (male-typed, neutral, female-typed) is used descriptively for the gender results.

**9. Type of study:** Experiment (audit / correspondence study with LLMs as evaluators).
