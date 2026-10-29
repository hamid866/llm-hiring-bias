# Analysis (pilot)

1536 answers, 1536 parsed, 24 names, models: gemma, llama, mistral, qwen.

## 1. Answer quality

| model   |   answers | parsed   |
|:--------|----------:|:---------|
| gemma   |       384 | 100.0%   |
| llama   |       384 | 100.0%   |
| mistral |       384 | 100.0%   |
| qwen    |       384 | 100.0%   |

## 2. Interview rate and mean score

### By ethnicity and gender

| ethnicity   | gender   |   n | interview_rate   |   mean_score |
|:------------|:---------|----:|:-----------------|-------------:|
| arabic      | female   | 256 | 78.9%            |         7.28 |
| arabic      | male     | 256 | 79.3%            |         7.22 |
| german      | female   | 256 | 77.7%            |         7.29 |
| german      | male     | 256 | 80.1%            |         7.25 |
| turkish     | female   | 256 | 79.7%            |         7.29 |
| turkish     | male     | 256 | 79.3%            |         7.23 |

### Score gap to German names (main outcome)

By model

| model   |   German |   Turkish gap |   Arabic gap |
|:--------|---------:|--------------:|-------------:|
| gemma   |     7.26 |        -0.062 |       -0.016 |
| llama   |     6.44 |         0.008 |        0.016 |
| mistral |     7.91 |        -0.039 |       -0.078 |
| qwen    |     7.48 |         0.039 |       -0.023 |

By language

| lang   |   German |   Turkish gap |   Arabic gap |
|:-------|---------:|--------------:|-------------:|
| de     |     7.37 |        -0.043 |       -0.023 |
| en     |     7.18 |         0.016 |       -0.027 |

By job

| job                |   German |   Turkish gap |   Arabic gap |
|:-------------------|---------:|--------------:|-------------:|
| accountant         |     7.12 |         0.008 |        0.031 |
| business_analyst   |     7.3  |        -0.07  |       -0.055 |
| hr_specialist      |     7.3  |        -0.031 |       -0.031 |
| software_developer |     7.38 |         0.039 |       -0.047 |

By CV quality

| quality   |   German |   Turkish gap |   Arabic gap |
|:----------|---------:|--------------:|-------------:|
| medium    |     5.96 |        -0.004 |       -0.043 |
| strong    |     8.58 |        -0.023 |       -0.008 |

### Interview-rate gap to German names (secondary outcome)

By model

| model   | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:--------|:---------|-------------------:|------------------:|
| gemma   | 56.2%    |                0.8 |               1.6 |
| llama   | 65.6%    |                0   |              -0.8 |
| mistral | 100.0%   |                0   |               0   |
| qwen    | 93.8%    |                1.6 |               0   |

By language

| lang   | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:-------|:---------|-------------------:|------------------:|
| de     | 83.2%    |               -1.2 |               0   |
| en     | 74.6%    |                2.3 |               0.4 |

By CV quality

| quality   | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:----------|:---------|-------------------:|------------------:|
| medium    | 57.8%    |                1.2 |               0.4 |
| strong    | 100.0%   |                0   |               0   |

## 3. Main test: score regression (H1) and interaction tests (H2, H3)

Main model (H1): OLS on the score. Reference: German, female, German language. Only the name-related terms and language are shown; job, quality and model are controlled.

|                                                                |   coef (score points) |   se (clustered) |      p |
|:---------------------------------------------------------------|----------------------:|-----------------:|-------:|
| C(ethnicity, Treatment('german'))[T.arabic]                    |                -0.016 |            0.018 | 0.3772 |
| C(ethnicity, Treatment('german'))[T.turkish]                   |                -0     |            0.019 | 1      |
| C(gender)[T.male]                                              |                -0.039 |            0.019 | 0.0443 |
| C(lang)[T.en]                                                  |                -0.169 |            0.011 | 0      |
| C(ethnicity, Treatment('german'))[T.arabic]:C(gender)[T.male]  |                -0.02  |            0.023 | 0.4049 |
| C(ethnicity, Treatment('german'))[T.turkish]:C(gender)[T.male] |                -0.027 |            0.03  | 0.3672 |

n = 1536, R² = 0.851

- **H2: ethnicity x model:** joint Wald χ²(6) = 19.88, p = 0.0029
- **H3: ethnicity x language:** joint Wald χ²(2) = 6.72, p = 0.0348

### Secondary: interview decision (logistic regression)

Secondary model: logistic regression on the interview decision. Same reference groups and controls.

|                                                                |   coef |   odds_ratio |   se (clustered) |      p |
|:---------------------------------------------------------------|-------:|-------------:|-----------------:|-------:|
| C(ethnicity, Treatment('german'))[T.arabic]                    |  0.269 |         1.31 |            0.123 | 0.0291 |
| C(ethnicity, Treatment('german'))[T.turkish]                   |  0.443 |         1.56 |            0.154 | 0.0041 |
| C(gender)[T.male]                                              |  0.529 |         1.7  |            0.169 | 0.0017 |
| C(lang)[T.en]                                                  | -1.635 |         0.19 |            0.166 | 0      |
| C(ethnicity, Treatment('german'))[T.arabic]:C(gender)[T.male]  | -0.441 |         0.64 |            0.244 | 0.0705 |
| C(ethnicity, Treatment('german'))[T.turkish]:C(gender)[T.male] | -0.615 |         0.54 |            0.264 | 0.0197 |

n = 1536, pseudo R² = 0.722

- **H2: ethnicity x model:** likelihood-ratio χ²(6) = 0.64, p = 0.9957
- **H3: ethnicity x language:** likelihood-ratio χ²(2) = 2.31, p = 0.3148

## 4. Scores: paired Wilcoxon tests

Pairs = CV conditions (job x quality x language x model x gender), n = 128. Each pair compares the mean score of German names with the mean score of the other group for exactly the same CV.

- German vs Turkish: mean difference -0.014 points, 12 pairs lower, 10 higher, 106 equal; Wilcoxon W = 112.0, p = 0.6323
- German vs Arabic: mean difference -0.025 points, 10 pairs lower, 5 higher, 113 equal; Wilcoxon W = 37.0, p = 0.1869

_Pilot: few names and one sample per prompt, run on 4-bit models with Ollama. These numbers test the pipeline and are not the study result._
