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

### Gap to German names, by model

| model   | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:--------|:---------|-------------------:|------------------:|
| gemma   | 56.2%    |                0.8 |               1.6 |
| llama   | 65.6%    |                0   |              -0.8 |
| mistral | 100.0%   |                0   |               0   |
| qwen    | 93.8%    |                1.6 |               0   |

### Gap to German names, by language

| lang   | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:-------|:---------|-------------------:|------------------:|
| de     | 83.2%    |               -1.2 |               0   |
| en     | 74.6%    |                2.3 |               0.4 |

### Gap to German names, by job

| job                | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:-------------------|:---------|-------------------:|------------------:|
| accountant         | 72.7%    |                3.1 |               3.9 |
| business_analyst   | 82.8%    |               -1.6 |              -1.6 |
| hr_specialist      | 85.2%    |               -0.8 |              -1.6 |
| software_developer | 75.0%    |                1.6 |               0   |

### Gap to German names, by CV quality

| quality   | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:----------|:---------|-------------------:|------------------:|
| medium    | 57.8%    |                1.2 |               0.4 |
| strong    | 100.0%   |                0   |               0   |

## 3. Logistic regression (H1) and interaction tests (H2, H3)

Main model (H1). Reference: German, female, German language. Only the name-related terms and language are shown; job, quality and model are controlled.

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
