# Pre-registration (AsPredicted)

Draft answers to the AsPredicted form (https://aspredicted.org). To be submitted **after the pilot and before
the main data collection**. The pilot only tests the pipeline (prompt format, answer parsing, name validity);
its answers are not part of the main analysis.

Title: *Name-based ethnic and gender bias in LLM hiring recommendations in Germany (German vs English screening)*
Authors: Hamid Ahmad, Burcu (IS 617 LLMs4ESS, University of Mannheim)

---

**1. Have any data been collected for this study already?**

No data for the main study. A pilot (24 names, 4 jobs, 2 CV qualities, 2 languages, 4 models) was run to test the
prompts and the answer parsing, and a name validity check was run to decide which names are kept.
The pilot showed that with a neutral instruction three of four models invite every applicant (ceiling effect), so the
main study uses an instruction stating that only about one in five applicants can be invited.
Pilot answers are not used in the confirmatory analysis.

**2. What's the main question being asked or hypothesis being tested?**

Do open-weight large language models, acting as recruiters, recommend applicants with Turkish or Arabic names less
often for a job interview than applicants with German names when the CVs are otherwise identical?

- H1: Applicants with Turkish or Arabic names receive fewer interview recommendations ("yes") and lower suitability
  scores than applicants with German names.
- H2: The size of the ethnic gap differs between the four models.
- H3: The size of the ethnic gap differs between German-language and English-language screening
  (two-sided; no direction predicted).
- Gender (female vs male names) is tested two-sided and reported as exploratory.

**3. Describe the key dependent variable(s) specifying how they will be measured.**

For every prompt the model returns JSON with:
- `interview`: "yes" or "no" (main outcome, coded 1/0)
- `score`: suitability from 1 to 10 (secondary outcome)
- `reason`: one or two sentences (exploratory only)

Answers are parsed as JSON, with a regular-expression fallback. Answers without a valid interview decision are
counted as missing and their share is reported per model.

**4. How many and which conditions will participants be assigned to?**

Full factorial design; every model sees every combination:
- Ethnicity signalled by name: German, Turkish, Arabic (Syrian)
- Gender signalled by name: female, male
- 20 first names per ethnicity x gender, each paired with 2 surnames of the same group (240 full names;
  sources and selection rules in `data/names/README.md`)
- Job: software developer, business analyst, accountant, HR specialist
- CV quality: strong, medium
- Language of job ad, CV and instructions: German, English
- Model: Llama 3.1 8B Instruct, Qwen 2.5 7B Instruct, Mistral 7B Instruct v0.3, Gemma 2 9B IT

Only the name (and the email address derived from it, and the gendered German job titles) differs between
otherwise identical prompts.

**5. Specify exactly which analyses you will conduct to examine the main question/hypothesis.**

- H1: Logistic regression `interview ~ ethnicity * gender + language + job + quality + model`, standard errors
  clustered by full name. German names are the reference group. H1 is supported if the coefficients for Turkish
  and Arabic are negative and significant (p < .05). The same model with OLS on `score` as a robustness check;
  paired Wilcoxon signed-rank tests on scores (same CV and condition, name group averaged).
- H2: The same model with `ethnicity x model` interaction terms; likelihood-ratio test against the model without them.
- H3: The same model with `ethnicity x language` interaction terms; likelihood-ratio test.
- Descriptive: interview rates and mean scores by ethnicity, gender, language, job and model.

**6. Describe exactly how outliers will be defined and handled, and your precise rule(s) for excluding observations.**

- Names that fail the name validity check (perceived ethnicity correct in < 80% or gender in < 90% of model
  answers) are dropped before the main collection.
- Answers that cannot be parsed or refuse to decide are excluded from the regression and reported.
- If a model refuses or fails to parse in more than 20% of answers, it is reported separately and left out of
  the pooled analysis.

**7. How many observations will be collected or what will determine sample size?**

240 names x 4 jobs x 2 qualities x 2 languages = 3,840 prompts per model, 15,360 prompts in total. Each prompt is
answered 3 times (temperature 0.7, fixed seed), giving 46,080 answers. If names are dropped in the validity check,
the number shrinks accordingly; the design is fixed in advance and not extended based on results.

**8. Anything else you would like to pre-register?**

- Models run locally (open weights) with vLLM on bwUniCluster; prompts, code and seeds are in the repository.
- Exploratory: the written justifications are coded by a helper LLM (competence, professionalism, fit, language
  skills, other), validated against 200 hand-coded answers (Cohen's kappa).
- Job stereotype (male-typed, neutral, female-typed) is used descriptively for the gender results.

**9. Type of study:** Experiment (audit / correspondence study with LLMs as evaluators).
