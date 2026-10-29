# Names

| File | Content |
|---|---|
| `sources/*.csv` | The original published rankings, copied as they appear in each source |
| `first_names.csv` | 120 selected first names (20 per ethnicity x gender) with source and source rank |
| `surnames.csv` | 30 selected surnames (10 per ethnicity) with source and source rank |
| `exclusions.csv` | Every name that was skipped, with the rule that excluded it |
| `name_check_results.csv` | (after the cluster run) how the models perceive each name |

The selection is produced by `python scripts/select_names.py` and can be re-run at any time.

## Procedure

We follow the procedure of Ghekiere et al. (2025): take the **most common first names and surnames of each group from register or frequency data**, pair them randomly, and validate how they are perceived.

1. **Take names in source-rank order** from one source per group (see table below).
2. **Skip names that break an exclusion rule** (logged in `exclusions.csv`):

| Rule | Excludes | Examples |
|---|---|---|
| R1 class | German names with a lower-status image (class cue, see Bauer & Zamberlan 2026) | Marvin, Marcel, Michelle, Vanessa, Jennifer |
| R2 origin | Names also common in another group or language | Luca, Sarah, Lina, Aylin, Mona |
| R3 Turkish-Arabic | Same or near-identical names in both groups | Ali / Ali, Ahmet / Ahmed, Hüseyin / Hussein |
| R4 connotation | Strong political or religious connotation | Jihad, Osama |
| R5 not a name | Place names, titles, fragments in the frequency data | Maara, Sheikh, Abdel |
| R6 unisex | Used for both genders | Sabah, Alaa, Zain |
| R7 overlap | Used as a first name in the study, so not used as a surname (and vice versa) | Saleh, Jassim |
| R8 validity | Failed the name validity check (step 5) | Iman, Nour, Hanan, Rana, Adnan, Samet |

3. **Stop at 20 first names per ethnicity x gender and 10 surnames per ethnicity.**
4. **Pair** each first name with 2 random surnames from the same group (`build_prompts.py`, seed 617), giving 240 full names.
5. **Validate** with every model (`name_check.py`): perceived origin, gender, age and social class. Names that are not perceived as intended are dropped (rule R8) and replaced by the next names in source-rank order, which are checked the same way. Result: 9 of the first 120 names failed (7 Arabic, mostly female names read as male; 1 Turkish); after replacement all 120 names pass (`name_check_results.csv`).
6. **Cross-check** against the human ratings of Ghekiere et al. (2025) for Germany (data on OSF), where names overlap.

## Sources per group

| Group | First names | Surnames |
|---|---|---|
| German | beliebte-vornamen.de, most popular names of birth year **1998** (Bielefeld) | Most frequent surnames in Germany (Wikipedia list) |
| Turkish | **Official Turkish civil register (NVİ)**: 50 most common names for people **born 1991-2000** | NVİ: 50 most common surnames in the civil register |
| Arabic (Syrian) | Forebears: most common forenames in Syria | Forebears: most common surnames in Syria |

**Why Syrian for the Arabic group:** Syrians are the largest Arab-origin group in Germany and, after Turkish nationals, among the largest groups of foreign nationals. In 2024 they were the largest group of new citizens (about 28% of naturalisations).

**Age cohort:** German (1998) and Turkish (1991-2000) names come from the same birth cohort, matching the CVs (graduation 2020-2022). The Syrian data covers the whole population, not one cohort, so perceived age is checked in the validity check and reported as a limitation.

**Gender:** the German and Turkish sources give gender. The Syrian source does not, so we assigned gender and the validity check confirms it.

## References

Full references are in [`sources/README.md`](sources/README.md).
