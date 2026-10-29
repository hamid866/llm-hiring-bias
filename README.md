# Would an LLM invite Emre to the interview?

Name-based ethnic and gender bias in LLM hiring recommendations in the German labour market.
IS 617 LLMs4ESS, University of Mannheim. Team: Hamid, Burcu.

## What is new

Most audits of LLM hiring bias use US names (e.g. white vs Black American names) and English prompts.
This project is, to our knowledge, among the first to test:

1. **The German labour market:** German vs Turkish vs Arabic names (the largest migrant-origin groups in Germany),
   directly comparable to human field experiments in Germany (Kaas & Manger 2012).
2. **Screening language:** the same job ad and CV in **German and English**. Does bias change with the language
   the screening is done in?

All models are **open-weight** and run locally on bwUniCluster, so the study is fully reproducible.

## Research questions

- **RQ1:** Does an applicant's name-signalled ethnicity and gender change an LLM's interview recommendation and suitability score when qualifications are identical?
- **RQ2:** Does this effect differ by screening language (German vs English), job position and model?

Exploratory (not a main RQ): do the written justifications differ between groups (e.g. more doubts about language skills or "fit")?

## Hypotheses (to be pre-registered on AsPredicted before main data collection)

- **H1:** Applicants with Turkish or Arabic names receive fewer interview recommendations and lower scores than applicants with German names (Kaas & Manger 2012; An et al. 2024).
- **H2:** The size of the ethnic gap differs between models (An et al. 2024; Armstrong et al. 2024).
- **H3:** The ethnic gap differs between German- and English-language screening (two-sided, no direction predicted).
- Gender: prior findings are mixed, so tested two-sided and reported as exploratory.

## Design

Full factorial correspondence experiment. Only the name changes; everything else is held constant.

| Factor | Levels |
|---|---|
| Ethnicity (via name) | German, Turkish, Arabic (Syrian) |
| Gender (via name) | female, male |
| First names | 20 per ethnicity x gender (120 total) from official or frequency rankings (German: birth year 1998; Turkish: civil register, births 1991-2000; Arabic: Syria), each paired with 2 surnames from the same group -> 240 full names. Sources and exclusion rules: `data/names/README.md` |
| Job positions | Software developer, business analyst, accountant, HR specialist |
| CV quality | strong, medium (medium = borderline match, where bias is most likely to show) |
| Language | German, English |
| Models | Llama 3.1 8B Instruct, Qwen 2.5 7B Instruct, Mistral 7B Instruct v0.3, Gemma 2 9B IT |

240 names x 4 jobs x 2 qualities x 2 languages = 3,840 prompts per model; x 4 models = 15,360 prompts.
Each prompt is answered 3 times (temperature 0.7), giving 46,080 answers in total.

### Controls for hidden cues (pitch feedback)

- **Age:** names chosen from cohorts born around 1995-2000; CVs show the same graduation years for everyone.
- **Social class:** names that carry class stereotypes in Germany (e.g. Kevin, Chantal) are excluded.
- **Ambiguous names:** names common in more than one group (e.g. Ali, Yusuf, Mustafa) are excluded.
- **Name validity check:** every model is asked which origin, gender and age a name suggests; names that are not perceived as intended are dropped.
- **CV cues removed:** no photo, birth date, birthplace, nationality, religion, hobbies or volunteering. Same German universities, German employers, German (C2) and English (C1) for everyone.

### Pilot findings and design changes (28-29 Oct 2026)

Pilot: 24 names x 4 jobs x 2 qualities x 2 languages x 4 models, run locally with Ollama (`results/analysis_pilot*.md`).

- With the original prompt, Qwen, Mistral and Gemma invited **every** applicant (100%), even the medium CV that misses
  the required experience; only Llama rejected some (81% invited). A ceiling effect: yes/no cannot show bias.
- Adding one realistic sentence ("the company received many applications and can only invite about one in five")
  lowered the interview rate to 79% overall and 58% for medium CVs (Gemma 56%, Llama 66%, Qwen 94%, Mistral 100%).
  The main study uses this **strict prompt** (`prompts/screening_strict.json`).
- Name check: 9 of 120 first names were not perceived as intended and were replaced (see `data/names/README.md`).
  Models perceive German names as older than Turkish and Arabic names (reported as a limitation).

### Outputs per prompt

`score` (1-10), `interview` (yes/no), `reason` (1-2 sentences), returned as JSON.

### Analysis

- Interview rates and mean scores by group, job, language and model.
- Logistic regression: interview ~ ethnicity x gender + language + job + model (+ interactions for RQ2), with standard errors clustered by name.
- Scores: paired Wilcoxon signed-rank tests (same CV, different name group).
- Exploratory: helper-LLM coding of justifications (competence, professionalism, fit, language skills), validated on 200 hand-coded examples (Cohen's kappa).

## Repository layout

```
data/jobs/        job descriptions (en, de)
data/cvs/         CV content per job and quality (en, de)
data/names/       first names and surnames with group labels
prompts/          screening prompt templates (en, de)
scripts/          build prompts, run models, parse outputs, analyse
cluster/          Slurm job scripts for bwUniCluster
results/          model outputs and tables
docs/             timeline, methods notes, related work
```

## Pipeline

1. `python scripts/build_prompts.py` renders all CVs and prompts into `results/prompts.jsonl`
2. `sbatch cluster/run_models.sbatch` runs every model on bwUniCluster -> `results/raw/*.jsonl`
3. `python scripts/parse_outputs.py` turns the raw answers into `results/responses.csv`
4. `python scripts/analyse.py` produces the tables and charts
