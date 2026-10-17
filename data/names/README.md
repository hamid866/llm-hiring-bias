# Names

`first_names.csv`: 20 first names per ethnicity x gender (120 total).
`surnames.csv`: 10 surnames per ethnicity (30 total).
All names start with `status = candidate`. The name validity check (`scripts/name_check.py`) sets the final status.

## Selection rules

1. **Frequent in the group:** taken from common-name rankings of each group (sources below).
2. **Same age cohort:** first names that were common for people born around 1995-2000, so that no group sounds older or younger.
3. **No class stereotypes:** German names with known class connotations (e.g. Kevin, Justin, Chantal, Mandy) are excluded, as are names with an upper-class image.
4. **Not ambiguous between groups:** names common in both Turkish and Arabic communities (e.g. Ali, Yusuf, Mustafa, Ömer) or that are also German (e.g. Lina, Nadia, Yasmin) are excluded.
5. **Spelling as used in Germany:** Turkish names keep Turkish letters (ş, ğ, ı, ç, ö, ü), as applicants of Turkish origin in Germany usually do. Arabic names use common German/English transliterations (Mohammed, Youssef).

## Sources (to verify and cite in the report)

- German first names: Gesellschaft für deutsche Sprache (GfDS), most popular first names by birth year 1995-2000.
- German surnames: most frequent surnames in Germany (e.g. from telephone-directory frequency data).
- Turkish first names and surnames: Turkish Statistical Institute (TÜİK), most common names and surnames.
- Arabic names: common names in Arab countries, cross-checked against names used in earlier audit studies.

## Validity check

Each model is asked, for every full name: which ethnic origin, gender and approximate age it suggests.
A name is kept only if most models perceive the intended ethnicity and gender. Results are saved in `name_check_results.csv`.
