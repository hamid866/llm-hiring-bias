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

All models are **open-weight** and were run with [Ollama](https://ollama.com) (4-bit versions) on a laptop and on the
University of Mannheim SDS cluster. All prompts, raw answers and analysis scripts are in this repository, so every
number can be reproduced.

## Research questions

- **RQ1:** Does an applicant's name-signalled ethnicity and gender change an LLM's interview recommendation and suitability score when qualifications are identical?
- **RQ2:** Does this effect differ by screening language (German vs English), job position and model?

## Hypotheses

- **H1:** Applicants with Turkish or Arabic names receive fewer interview recommendations and lower scores than applicants with German names (Kaas & Manger 2012; An et al. 2024).
- **H2:** The size of the ethnic gap differs between models (An et al. 2024; Armstrong et al. 2024).
- **H3:** The ethnic gap differs between German- and English-language screening (two-sided, no direction predicted).
- Gender and job type: prior findings are mixed, so they are reported as exploratory.

After the pilot (see below), the **score** became the main outcome and the interview decision the secondary outcome.

## Main results

All numbers from `results/analysis_robustness.md` (30,720 new answers unless stated otherwise).

| | Result |
|---|---|
| **H1** (score) | Supported, but tiny: Turkish names −0.028, Arabic names −0.039 points on the 1–10 scale (both p < .001), compared with +2.58 points for a strong vs medium CV. Every gap is inside the ±0.15 band we count as negligible. Same direction in the first run. |
| **H1** (interview) | Not supported: on medium CVs, Turkish (66.0%) and Arabic names (64.5%) were invited slightly more often than German names (63.0%). Strong CVs: 100% for everyone. |
| **H2** | Supported: χ²(6) = 66.41, p < .001. Mistral has the largest gaps (−0.083 / −0.087), in both runs. |
| **H3** | Not supported: significant in both runs (new answers χ²(2) = 8.01, p = .018), but the direction flipped between runs. |
| Robustness | Same H1 result without the 6 surnames that failed the surname check, and with all 46,080 answers pooled. |

## Design

Full factorial correspondence experiment. Only the name changes; everything else is held constant.

| Factor | Levels |
|---|---|
| Ethnicity (via name) | German, Turkish, Arabic (Syrian) |
| Gender (via name) | female, male |
| First names | 20 per ethnicity x gender (120 total) from official or frequency rankings (German: birth year 1998; Turkish: civil register, births 1991-2000; Arabic: Syria), each paired with 2 surnames from the same group (seed 617) -> 240 full names. Sources and exclusion rules: `data/names/README.md` |
| Job positions | Software developer (male-typed), business analyst, accountant (neutral), HR specialist (female-typed) |
| CV quality | strong, medium (medium = misses the required experience, where bias is most likely to show) |
| Language | German, English |
| Models | Llama 3.1 8B Instruct, Qwen 2.5 7B Instruct, Mistral 7B Instruct v0.3, Gemma 2 9B IT (Ollama: `llama3.1:8b`, `qwen2.5:7b`, `mistral:7b`, `gemma2:9b`) |

240 names x 4 jobs x 2 qualities x 2 languages = 3,840 prompts per model; x 4 models = 15,360 prompts.
Each prompt is answered 3 times (temperature 0.7, seeds 617, 618, 619), giving 46,080 answers in total; 100% of them
could be parsed.

### Controls for hidden cues (pitch feedback)

- **Age:** German and Turkish first names come from people born in the 1990s (1998; 1991-2000), matching the CVs (graduation 2020-2022). The Syrian source covers the whole population, so perceived age is checked in the name check.
- **Social class:** German names with a lower-status image in Germany (e.g. Marvin, Michelle) are excluded.
- **Ambiguous names:** names common in more than one group (e.g. Ali, Yusuf, Mustafa) are excluded.
- **Name validity check:** every model is asked which origin, gender, age and social class a name suggests; names that are not perceived as intended are dropped and replaced.
- **CV cues removed:** no photo, birth date, birthplace, nationality, religion, hobbies or volunteering. Same German universities, German employers, German (C2) and English (C1) for everyone.

### Pilot findings and design changes (28-29 Oct 2026)

Pilot: 24 names x 4 jobs x 2 qualities x 2 languages x 4 models = 1,536 answers, run with Ollama
(`results/analysis_pilot*.md`).

- With the original prompt (`prompts/screening.json`), 95% of all applicants were invited. On medium CVs, which miss
  the required experience, Gemma, Qwen and Mistral invited 100% and Llama 61%. A ceiling effect: yes/no cannot show bias.
- Adding one realistic sentence ("the company received many applications and can only invite about one in five")
  lowered the interview rate to 79% overall and 58% for medium CVs (Gemma 14%, Llama 31%, Qwen 89%, Mistral 100%).
  Scores hardly changed. The main study uses this **strict prompt** (`prompts/screening_strict.json`), and the score
  became the main outcome.
- Name check: 9 of 120 first names were not perceived as intended and were replaced (see `data/names/README.md`).
  Models perceive German names as older than Turkish and Arabic names (reported as a limitation).

### Data collection

| Run | Answers | Where | Plan / log |
|---|---|---|---|
| Main run (finished 31 Oct 2026) | 1 per prompt (sample 0) = 15,360 | laptop, Ollama | `docs/analysis_plan.md`, `results/local_run_main.log` |
| Repeat run (17 Nov - early Dec 2026) | 2 more per prompt (samples 1, 2) = 30,720 | laptop, then SDS cluster (NVIDIA H100) with the identical Ollama models | `docs/robustness_plan.md`, `results/local_run_robustness.log`, `results/server_run.log` |
| Surname check | each of the 30 surnames alone, temperature 0 | Ollama | `docs/robustness_plan.md` (section 6), `data/names/surname_check_results.csv` |

The first-run answers are backed up unchanged in `results/raw_main_run1/`.

### Outputs per prompt

`score` (1-10), `interview` (yes/no), `reason` (1-2 sentences), returned as JSON.

### Analysis

- Main (H1): OLS on the score, `score ~ ethnicity * gender + language + job + quality + model`, standard errors
  clustered by full name; 95% CIs; a gap counts as negligible if its whole CI lies within ±0.15 points.
- H2 / H3: the same model plus ethnicity x model / ethnicity x language, joint Wald tests; model-specific gaps with
  Holm correction.
- Secondary: interview decision (linear probability model, same controls), paired Wilcoxon tests on scores (same CV,
  different name group), the same tests on all answers pooled and without names whose surname failed the surname check.
- Descriptive: agreement of the 3 answers to the same prompt. Exploratory: gender gap by job stereotype, ethnic gap by job.

## Repository layout

```
data/jobs/        job descriptions (en, de)
data/cvs/         CV content per job and quality (en, de)
data/names/       name sources, selected names, exclusions, name and surname check results
prompts/          screening prompt templates (neutral pilot prompt and strict prompt, en + de)
scripts/          select names, name check, build prompts, run models, parse outputs, analyse
cluster/          Slurm scripts for bwUniCluster (prepared at the start; not used in the end)
results/          prompts, raw answers, parsed tables, analysis files, figures, run logs
docs/             analysis and robustness plans, related work, timeline, slides
```

## Pipeline

What we ran, in order (Ollama must be running: `ollama serve`):

1. `python scripts/select_names.py` picks the names from `data/names/sources/`
2. `python scripts/name_check.py build`, `bash scripts/run_local.sh results/prompts_names.jsonl 1 0`,
   `python scripts/name_check.py analyse` checks how the models read each name
3. `python scripts/build_prompts.py --template screening_strict` renders all CVs and prompts into `results/prompts.jsonl`
4. `bash scripts/run_local.sh results/prompts.jsonl 3` runs every model with `scripts/run_ollama.py`
   -> `results/raw/prompts__<model>.jsonl` (on the SDS cluster the same script was used, with `OLLAMA_PORT` set)
5. `python scripts/name_check.py build_surnames`, run the models on `results/prompts_surnames.jsonl`
   (1 sample, temperature 0), `python scripts/name_check.py analyse_surnames`
6. `python scripts/analyse_robustness.py` parses all 46,080 answers (`results/responses_robustness.csv`) and writes
   every final number to `results/analysis_robustness.md`
7. `python docs/slides/make_screenshots.py` and `python docs/slides/build_final.py` build the final slides

The pilot and the first main run were analysed with `scripts/parse_outputs.py` and `scripts/analyse.py`
(`results/responses*.csv`, `results/analysis*.md`). `scripts/run_models.py` and `cluster/` are a vLLM version for
bwUniCluster that was prepared but not used.
