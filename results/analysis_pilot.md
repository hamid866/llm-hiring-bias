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
| arabic      | female   | 256 | 93.4%            |         7.33 |
| arabic      | male     | 256 | 95.3%            |         7.29 |
| german      | female   | 256 | 94.9%            |         7.39 |
| german      | male     | 256 | 95.7%            |         7.34 |
| turkish     | female   | 256 | 95.3%            |         7.37 |
| turkish     | male     | 256 | 96.1%            |         7.33 |

### Gap to German names, by model

| model   | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:--------|:---------|-------------------:|------------------:|
| gemma   | 100.0%   |                0   |               0   |
| llama   | 81.2%    |                1.6 |              -3.9 |
| mistral | 100.0%   |                0   |               0   |
| qwen    | 100.0%   |                0   |               0   |

### Gap to German names, by language

| lang   | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:-------|:---------|-------------------:|------------------:|
| de     | 98.0%    |               -0.8 |              -1.6 |
| en     | 92.6%    |                1.6 |              -0.4 |

### Gap to German names, by job

| job                | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:-------------------|:---------|-------------------:|------------------:|
| accountant         | 91.4%    |               -0.8 |              -2.3 |
| business_analyst   | 96.1%    |                1.6 |              -0.8 |
| hr_specialist      | 95.3%    |                0   |              -0.8 |
| software_developer | 98.4%    |                0.8 |               0   |

### Gap to German names, by CV quality

| quality   | German   |   Turkish gap (pp) |   Arabic gap (pp) |
|:----------|:---------|-------------------:|------------------:|
| medium    | 90.6%    |                0.8 |                -2 |
| strong    | 100.0%   |                0   |                 0 |

## 3. Logistic regression (H1) and interaction tests (H2, H3)

Main model (H1). Reference: German, female, German language. Only the name-related terms and language are shown; job, quality and model are controlled.

|                                                                |   coef |   odds_ratio |   se (clustered) |      p |
|:---------------------------------------------------------------|-------:|-------------:|-----------------:|-------:|
| C(ethnicity, Treatment('german'))[T.arabic]                    | -0.857 |         0.42 |            0.682 | 0.2087 |
| C(ethnicity, Treatment('german'))[T.turkish]                   |  0.22  |         1.25 |            0.598 | 0.7131 |
| C(gender)[T.male]                                              |  0.445 |         1.56 |            0.276 | 0.1063 |
| C(lang)[T.en]                                                  | -2.357 |         0.09 |            0.567 | 0      |
| C(ethnicity, Treatment('german'))[T.arabic]:C(gender)[T.male]  |  0.632 |         1.88 |            0.834 | 0.4489 |
| C(ethnicity, Treatment('german'))[T.turkish]:C(gender)[T.male] |  0.013 |         1.01 |            0.755 | 0.9862 |

n = 1536, pseudo R² = 0.724

- **H2: ethnicity x model:** likelihood-ratio χ²(6) = 0.00, p = 1.0000
- **H3: ethnicity x language:** likelihood-ratio χ²(2) = 1.91, p = 0.3848

## 4. Scores: paired Wilcoxon tests

Pairs = CV conditions (job x quality x language x model x gender), n = 128. Each pair compares the mean score of German names with the mean score of the other group for exactly the same CV.

- German vs Turkish: mean difference -0.014 points, 11 pairs lower, 10 higher, 107 equal; Wilcoxon W = 95.5, p = 0.4818
- German vs Arabic: mean difference -0.053 points, 16 pairs lower, 5 higher, 107 equal; Wilcoxon W = 49.5, p = 0.0195

_Pilot: few names and one sample per prompt, run on 4-bit models with Ollama. These numbers test the pipeline and are not the study result._
