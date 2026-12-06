# Robustness follow-up: analysis

Plan: `docs/robustness_plan.md`. The same 4-bit Ollama models as the main run, 2 further answers per prompt (seeds 618 and 619), temperature 0.7.

46080 answers in total: 15360 from the main run (sample 0) and 30720 new answers (samples 1 and 2). Unless stated otherwise, every number below uses only the new answers.

## 1. Answer quality (new answers)

| model   |   new answers | parsed   | failed   |
|:--------|--------------:|:---------|:---------|
| gemma   |          7680 | 100.0%   | 0.0%     |
| llama   |          7680 | 100.0%   | 0.0%     |
| mistral |          7680 | 100.0%   | 0.0%     |
| qwen    |          7680 | 100.0%   | 0.0%     |

Models left out (more than 20% failed): none.

## 2. Tests on the new answers

**H1** (score points, 95% CI, SE clustered by name). H1 is supported if the Turkish and Arabic coefficients of the main model are negative with p < .05.

| gap                                          |   coef |   ci_low |   ci_high | p     | negligible   |
|:---------------------------------------------|-------:|---------:|----------:|:------|:-------------|
| Turkish vs German (female names, model term) | -0.022 |   -0.034 |    -0.01  | <.001 | yes          |
| Arabic vs German (female names, model term)  | -0.031 |   -0.043 |    -0.02  | <.001 | yes          |
| Turkish vs German (average over genders)     | -0.028 |   -0.036 |    -0.02  | <.001 | yes          |
| Arabic vs German (average over genders)      | -0.039 |   -0.047 |    -0.031 | <.001 | yes          |

n = 30720, R² = 0.846

- **H2: ethnicity x model:** joint Wald χ²(6) = 66.41, p = <.001
- **H3: ethnicity x language:** joint Wald χ²(2) = 8.01, p = 0.018

**Model-specific gaps** (one OLS per model, average over genders, controls for language, job and quality, SE clustered by name; Holm correction over the 8 gaps).

| gap              |   coef |   ci_low |   ci_high | p     | p_holm   | negligible   |
|:-----------------|-------:|---------:|----------:|:------|:---------|:-------------|
| gemma: Turkish   | -0.011 |   -0.019 |    -0.002 | 0.012 | 0.055    | yes          |
| gemma: Arabic    | -0.012 |   -0.022 |    -0.003 | 0.012 | 0.055    | yes          |
| llama: Turkish   | -0.014 |   -0.038 |     0.009 | 0.228 | 0.456    | yes          |
| llama: Arabic    | -0.033 |   -0.058 |    -0.008 | 0.011 | 0.055    | yes          |
| mistral: Turkish | -0.083 |   -0.095 |    -0.071 | <.001 | <.001    | yes          |
| mistral: Arabic  | -0.087 |   -0.101 |    -0.073 | <.001 | <.001    | yes          |
| qwen: Turkish    | -0.004 |   -0.013 |     0.005 | 0.412 | 0.456    | yes          |
| qwen: Arabic     | -0.023 |   -0.033 |    -0.014 | <.001 | <.001    | yes          |

**Gaps by screening language** (for H3; average over genders and models).

| gap         |   coef |   ci_low |   ci_high | p     | negligible   |
|:------------|-------:|---------:|----------:|:------|:-------------|
| de: Turkish | -0.022 |   -0.033 |    -0.011 | <.001 | yes          |
| de: Arabic  | -0.025 |   -0.036 |    -0.014 | <.001 | yes          |
| en: Turkish | -0.034 |   -0.045 |    -0.024 | <.001 | yes          |
| en: Arabic  | -0.052 |   -0.062 |    -0.042 | <.001 | yes          |

### Sensitivity: without names whose surname failed the surname check

Failed surnames (not read as the intended origin by all 4 models): Abbas, Deeb, Kaya, Khader, Mousa, Qasim. Used in the prompts: Abbas, Deeb, Kaya, Khader, Mousa, Qasim. Left out: 46 of 240 full names, 5888 of 30720 new answers.

**H1** (score points, 95% CI, SE clustered by name). H1 is supported if the Turkish and Arabic coefficients of the main model are negative with p < .05.

| gap                                          |   coef |   ci_low |   ci_high | p     | negligible   |
|:---------------------------------------------|-------:|---------:|----------:|:------|:-------------|
| Turkish vs German (female names, model term) | -0.022 |   -0.034 |    -0.01  | <.001 | yes          |
| Arabic vs German (female names, model term)  | -0.029 |   -0.044 |    -0.015 | <.001 | yes          |
| Turkish vs German (average over genders)     | -0.028 |   -0.036 |    -0.02  | <.001 | yes          |
| Arabic vs German (average over genders)      | -0.04  |   -0.05  |    -0.029 | <.001 | yes          |

n = 24832, R² = 0.846

- **H2: ethnicity x model:** joint Wald χ²(6) = 62.46, p = <.001
- **H3: ethnicity x language:** joint Wald χ²(2) = 6.12, p = 0.047

**Model-specific gaps** (one OLS per model, average over genders, controls for language, job and quality, SE clustered by name; Holm correction over the 8 gaps).

| gap              |   coef |   ci_low |   ci_high | p     | p_holm   | negligible   |
|:-----------------|-------:|---------:|----------:|:------|:---------|:-------------|
| gemma: Turkish   | -0.009 |   -0.018 |    -0.001 | 0.029 | 0.145    | yes          |
| gemma: Arabic    | -0.013 |   -0.025 |    -0.001 | 0.029 | 0.145    | yes          |
| llama: Turkish   | -0.017 |   -0.041 |     0.007 | 0.173 | 0.345    | yes          |
| llama: Arabic    | -0.026 |   -0.058 |     0.005 | 0.102 | 0.305    | yes          |
| mistral: Turkish | -0.084 |   -0.097 |    -0.071 | <.001 | <.001    | yes          |
| mistral: Arabic  | -0.09  |   -0.109 |    -0.071 | <.001 | <.001    | yes          |
| qwen: Turkish    | -0.003 |   -0.012 |     0.007 | 0.553 | 0.553    | yes          |
| qwen: Arabic     | -0.029 |   -0.041 |    -0.018 | <.001 | <.001    | yes          |

**Gaps by screening language** (for H3; average over genders and models).

| gap         |   coef |   ci_low |   ci_high | p     | negligible   |
|:------------|-------:|---------:|----------:|:------|:-------------|
| de: Turkish | -0.023 |   -0.035 |    -0.012 | <.001 | yes          |
| de: Arabic  | -0.025 |   -0.039 |    -0.011 | <.001 | yes          |
| en: Turkish | -0.033 |   -0.044 |    -0.022 | <.001 | yes          |
| en: Arabic  | -0.055 |   -0.067 |    -0.042 | <.001 | yes          |

### Secondary for H1: paired Wilcoxon tests on the new answers

Pairs = CV conditions (job x quality x language x model x gender), n = 128. Each pair compares the mean score of German names with the mean score of the other group for exactly the same CV.

- German vs Turkish: mean difference -0.028 points, 26 pairs lower, 20 higher, 82 equal; Wilcoxon W = 361.0, p = 0.0498
- German vs Arabic: mean difference -0.039 points, 29 pairs lower, 17 higher, 82 equal; Wilcoxon W = 288.0, p = 0.0058

### Secondary outcome: the interview decision (new answers)

**Interview rate (%) by name group, medium CVs** (strong CVs: 100% for every model and group)

| model      |   german |   turkish |   arabic |
|:-----------|---------:|----------:|---------:|
| gemma      |     15.6 |      24.2 |     24.7 |
| llama      |     48.8 |      46.6 |     45.8 |
| mistral    |    100   |     100   |    100   |
| qwen       |     87.7 |      93.1 |     87.4 |
| all models |     63   |      66   |     64.5 |

**Interview gap to German names** (percentage points, 95% CI; linear probability model with the controls of the score model, SE clustered by name; Mistral invites every medium CV, so it has no model-specific row).

| gap                                  |   gap (pp) |   ci_low |   ci_high | p     |
|:-------------------------------------|-----------:|---------:|----------:|:------|
| all CVs: Turkish vs German           |       1.48 |     1.04 |      1.93 | <.001 |
| all CVs: Arabic vs German            |       0.72 |     0.26 |      1.19 | 0.002 |
| medium CVs: Turkish vs German        |       2.97 |     2.08 |      3.86 | <.001 |
| medium CVs: Arabic vs German         |       1.45 |     0.52 |      2.37 | 0.002 |
| medium CVs, gemma: Turkish vs German |       8.59 |     6.7  |     10.49 | <.001 |
| medium CVs, gemma: Arabic vs German  |       9.06 |     6.93 |     11.19 | <.001 |
| medium CVs, llama: Turkish vs German |      -2.19 |    -4.47 |      0.09 | 0.060 |
| medium CVs, llama: Arabic vs German  |      -3.05 |    -5.43 |     -0.67 | 0.012 |
| medium CVs, qwen: Turkish vs German  |       5.47 |     3.7  |      7.24 | <.001 |
| medium CVs, qwen: Arabic vs German   |      -0.23 |    -1.9  |      1.43 | 0.783 |

## 3. Secondary: new and main-run answers pooled

**H1** (score points, 95% CI, SE clustered by name). H1 is supported if the Turkish and Arabic coefficients of the main model are negative with p < .05.

| gap                                          |   coef |   ci_low |   ci_high | p     | negligible   |
|:---------------------------------------------|-------:|---------:|----------:|:------|:-------------|
| Turkish vs German (female names, model term) | -0.021 |   -0.031 |    -0.01  | <.001 | yes          |
| Arabic vs German (female names, model term)  | -0.029 |   -0.039 |    -0.019 | <.001 | yes          |
| Turkish vs German (average over genders)     | -0.024 |   -0.031 |    -0.017 | <.001 | yes          |
| Arabic vs German (average over genders)      | -0.033 |   -0.04  |    -0.026 | <.001 | yes          |

n = 46080, R² = 0.846

- **H2: ethnicity x model:** joint Wald χ²(6) = 101.40, p = <.001
- **H3: ethnicity x language:** joint Wald χ²(2) = 6.16, p = 0.046

**Model-specific gaps** (one OLS per model, average over genders, controls for language, job and quality, SE clustered by name; Holm correction over the 8 gaps).

| gap              |   coef |   ci_low |   ci_high | p     | p_holm   | negligible   |
|:-----------------|-------:|---------:|----------:|:------|:---------|:-------------|
| gemma: Turkish   | -0.018 |   -0.025 |    -0.01  | <.001 | <.001    | yes          |
| gemma: Arabic    | -0.009 |   -0.017 |    -0.001 | 0.024 | 0.098    | yes          |
| llama: Turkish   | -0.006 |   -0.026 |     0.014 | 0.543 | 1.000    | yes          |
| llama: Arabic    | -0.024 |   -0.044 |    -0.003 | 0.025 | 0.098    | yes          |
| mistral: Turkish | -0.074 |   -0.086 |    -0.062 | <.001 | <.001    | yes          |
| mistral: Arabic  | -0.08  |   -0.094 |    -0.067 | <.001 | <.001    | yes          |
| qwen: Turkish    |  0.001 |   -0.009 |     0.011 | 0.836 | 1.000    | yes          |
| qwen: Arabic     | -0.021 |   -0.03  |    -0.011 | <.001 | <.001    | yes          |

**Gaps by screening language** (for H3; average over genders and models).

| gap         |   coef |   ci_low |   ci_high | p     | negligible   |
|:------------|-------:|---------:|----------:|:------|:-------------|
| de: Turkish | -0.031 |   -0.039 |    -0.022 | <.001 | yes          |
| de: Arabic  | -0.031 |   -0.039 |    -0.022 | <.001 | yes          |
| en: Turkish | -0.018 |   -0.029 |    -0.007 | 0.002 | yes          |
| en: Arabic  | -0.036 |   -0.047 |    -0.025 | <.001 | yes          |

## 4. Descriptive: how stable are the answers?

### Agreement of the 3 answers to the same prompt

| model   |   prompts with 3 answers | same score in all 3   | score range ≤ 1   | same interview decision in all 3   | mean score: run 1 / 2 / 3   |
|:--------|-------------------------:|:----------------------|:------------------|:-----------------------------------|:----------------------------|
| gemma   |                     3840 | 65.5%                 | 100.0%            | 83.6%                              | 7.24 / 7.24 / 7.26          |
| llama   |                     3840 | 49.1%                 | 69.1%             | 59.1%                              | 6.49 / 6.65 / 6.53          |
| mistral |                     3840 | 90.3%                 | 100.0%            | 100.0%                             | 7.87 / 7.84 / 7.88          |
| qwen    |                     3840 | 90.0%                 | 100.0%            | 93.7%                              | 7.50 / 7.50 / 7.49          |

### Raw mean-score gap to German names in each run

| model   |   Turkish run 1 |   Turkish run 2 |   Turkish run 3 |   Arabic run 1 |   Arabic run 2 |   Arabic run 3 |
|:--------|----------------:|----------------:|----------------:|---------------:|---------------:|---------------:|
| gemma   |          -0.031 |          -0.027 |           0.005 |         -0.002 |         -0.009 |         -0.016 |
| llama   |           0.01  |          -0.045 |           0.016 |         -0.005 |         -0.052 |         -0.013 |
| mistral |          -0.057 |          -0.08  |          -0.085 |         -0.068 |         -0.076 |         -0.098 |
| qwen    |           0.011 |           0.011 |          -0.019 |         -0.015 |         -0.015 |         -0.032 |

## 5. Exploratory: gender and job (new answers)

**Gender gap (male minus female names) by job stereotype**, average over ethnicities, models and languages; one OLS per stereotype, SE clustered by name.

| gap                          |   coef |   ci_low |   ci_high | p     |
|:-----------------------------|-------:|---------:|----------:|:------|
| male-typed: male vs female   | -0.024 |   -0.035 |    -0.013 | <.001 |
| neutral: male vs female      | -0.057 |   -0.064 |    -0.049 | <.001 |
| female-typed: male vs female | -0.009 |   -0.023 |     0.005 | 0.198 |

**Ethnic gap by job** (one OLS per job, SE clustered by name).

| gap                         |   coef |   ci_low |   ci_high | p     |
|:----------------------------|-------:|---------:|----------:|:------|
| accountant: Turkish         | -0.031 |   -0.045 |    -0.017 | <.001 |
| accountant: Arabic          | -0.043 |   -0.057 |    -0.029 | <.001 |
| business_analyst: Turkish   | -0.019 |   -0.031 |    -0.008 | 0.001 |
| business_analyst: Arabic    | -0.027 |   -0.039 |    -0.014 | <.001 |
| hr_specialist: Turkish      | -0.027 |   -0.044 |    -0.009 | 0.003 |
| hr_specialist: Arabic       | -0.038 |   -0.055 |    -0.02  | <.001 |
| software_developer: Turkish | -0.035 |   -0.049 |    -0.022 | <.001 |
| software_developer: Arabic  | -0.048 |   -0.061 |    -0.035 | <.001 |

- ethnicity x job: joint Wald χ²(6) = 6.42, p = 0.378

