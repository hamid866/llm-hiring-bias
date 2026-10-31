# Analysis

15360 answers, 15360 parsed, 240 names, models: gemma, llama, mistral, qwen.

## 1. Answer quality

| model   |   answers | parsed   |
|:--------|----------:|:---------|
| gemma   |      3840 | 100.0%   |
| llama   |      3840 | 100.0%   |
| mistral |      3840 | 100.0%   |
| qwen    |      3840 | 100.0%   |

## 2. Interview rate and mean score

### By ethnicity and gender

| ethnicity   | gender   |    n | interview_rate   |   mean_score |
|:------------|:---------|-----:|:-----------------|-------------:|
| arabic      | female   | 2560 | 78.4%            |         7.28 |
| arabic      | male     | 2560 | 80.8%            |         7.25 |
| german      | female   | 2560 | 78.2%            |         7.3  |
| german      | male     | 2560 | 80.7%            |         7.27 |
| turkish     | female   | 2560 | 79.4%            |         7.29 |
| turkish     | male     | 2560 | 80.3%            |         7.26 |

### Score gap to German names (main outcome)

By model

| model   |   German |   Turkish gap |   Arabic gap |
|:--------|---------:|--------------:|-------------:|
| gemma   |     7.25 |        -0.031 |       -0.002 |
| llama   |     6.49 |         0.01  |       -0.005 |
| mistral |     7.91 |        -0.057 |       -0.068 |
| qwen    |     7.5  |         0.011 |       -0.015 |

By language

| lang   |   German |   Turkish gap |   Arabic gap |
|:-------|---------:|--------------:|-------------:|
| de     |     7.37 |        -0.048 |       -0.041 |
| en     |     7.21 |         0.014 |       -0.004 |

By job

| job                |   German |   Turkish gap |   Arabic gap |
|:-------------------|---------:|--------------:|-------------:|
| accountant         |     7.16 |        -0.005 |       -0.02  |
| business_analyst   |     7.29 |        -0.041 |       -0.027 |
| hr_specialist      |     7.31 |        -0.007 |       -0.016 |
| software_developer |     7.39 |        -0.015 |       -0.027 |

By CV quality

| quality   |   German |   Turkish gap |   Arabic gap |
|:----------|---------:|--------------:|-------------:|
| medium    |     6    |        -0.023 |       -0.047 |
| strong    |     8.58 |        -0.011 |        0.002 |

### Interview-rate gap to German names (secondary outcome)

By model

| model   | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:--------|:---------|-------------------:|------------------:|
| gemma   | 56.2%    |                1   |               2.1 |
| llama   | 67.8%    |               -0.5 |              -1.4 |
| mistral | 100.0%   |                0   |               0   |
| qwen    | 93.8%    |                1   |               0   |

By language

| lang   | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:-------|:---------|-------------------:|------------------:|
| de     | 83.2%    |               -1.1 |              -0.5 |
| en     | 75.7%    |                1.8 |               0.9 |

By CV quality

| quality   | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:----------|:---------|-------------------:|------------------:|
| medium    | 58.9%    |                0.8 |               0.4 |
| strong    | 100.0%   |                0   |               0   |

## 3. Main test: score regression (H1) and interaction tests (H2, H3)

Main model (H1): OLS on the score. Reference: German, female, German language. Only the name-related terms and language are shown; job, quality and model are controlled.

|                                                                |   coef (score points) |   se (clustered) |      p |
|:---------------------------------------------------------------|----------------------:|-----------------:|-------:|
| C(ethnicity, Treatment('german'))[T.arabic]                    |                -0.025 |            0.006 | 0.0001 |
| C(ethnicity, Treatment('german'))[T.turkish]                   |                -0.018 |            0.007 | 0.009  |
| C(gender)[T.male]                                              |                -0.032 |            0.007 | 0      |
| C(lang)[T.en]                                                  |                -0.13  |            0.005 | 0      |
| C(ethnicity, Treatment('german'))[T.arabic]:C(gender)[T.male]  |                 0.004 |            0.01  | 0.7002 |
| C(ethnicity, Treatment('german'))[T.turkish]:C(gender)[T.male] |                 0.002 |            0.011 | 0.8297 |

n = 15360, R² = 0.849

- **H2: ethnicity x model:** joint Wald χ²(6) = 71.35, p = 0.0000
- **H3: ethnicity x language:** joint Wald χ²(2) = 22.08, p = 0.0000

### Secondary: interview decision (logistic regression)

Secondary model: logistic regression on the interview decision. Same reference groups and controls.

|                                                                |   coef |   odds_ratio |   se (clustered) |      p |
|:---------------------------------------------------------------|-------:|-------------:|-----------------:|-------:|
| C(ethnicity, Treatment('german'))[T.arabic]                    |  0.059 |         1.06 |            0.043 | 0.1665 |
| C(ethnicity, Treatment('german'))[T.turkish]                   |  0.258 |         1.29 |            0.056 | 0      |
| C(gender)[T.male]                                              |  0.541 |         1.72 |            0.058 | 0      |
| C(lang)[T.en]                                                  | -1.25  |         0.29 |            0.05  | 0      |
| C(ethnicity, Treatment('german'))[T.arabic]:C(gender)[T.male]  | -0.043 |         0.96 |            0.08  | 0.5894 |
| C(ethnicity, Treatment('german'))[T.turkish]:C(gender)[T.male] | -0.346 |         0.71 |            0.088 | 0.0001 |

n = 15360, pseudo R² = 0.701

- **H2: ethnicity x model:** likelihood-ratio χ²(6) = 7.55, p = 0.2728
- **H3: ethnicity x language:** likelihood-ratio χ²(2) = 11.75, p = 0.0028

## 4. Scores: paired Wilcoxon tests

Pairs = CV conditions (job x quality x language x model x gender), n = 128. Each pair compares the mean score of German names with the mean score of the other group for exactly the same CV.

- German vs Turkish: mean difference -0.017 points, 18 pairs lower, 15 higher, 95 equal; Wilcoxon W = 236.5, p = 0.4316
- German vs Arabic: mean difference -0.023 points, 15 pairs lower, 13 higher, 100 equal; Wilcoxon W = 156.5, p = 0.2895
