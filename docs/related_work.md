# Related work

All LLM papers below were checked on arXiv / ACL Anthology / AAAI on 28 October 2026.

## 1. Human audit studies (the method we copy)

| Study | What they did | What they found | Why it matters for us |
|---|---|---|---|
| Bertrand & Mullainathan (2004), *American Economic Review* 94(4), 991-1013 | Sent fake CVs to real US job ads, only the name changed (white vs Black names) | White names got about 50% more callbacks | The classic design we transfer to LLMs |
| Kaas & Manger (2012), *German Economic Review* 13(1), 1-20 | Same design in Germany: German vs Turkish names for student internships | German names were about 14% more likely to get a callback; gap shrank when reference letters were added | Our H1 and the German context |
| Koopmans, Veit & Yemane (2019), *Ethnic and Racial Studies* 42(16), 233-252 | Large German correspondence study, many origin groups | Callback penalties for several origin groups in Germany | German baseline for more groups |
| Weichselbaumer (2020), *ILR Review* 73(3), 600-627 | German CVs: "Sandra Bauer" vs "Meryem Öztürk" (with/without headscarf) | Turkish name penalty, larger with headscarf | Our surnames Öztürk and Bauer come from the same lists |
| Gaddis (2017), *Sociological Science* 4, 469-489 | Asked people what race they perceive from names | Names differ a lot in how clearly they signal race | Why we run a name validity check |

## 2. LLM hiring audits

| Study | Models | Names / context | Finding |
|---|---|---|---|
| Veldanda et al. (2023), arXiv:2310.05135 | GPT-3.5, Bard, Claude, Llama | US (white/Black), gender, pregnancy, politics | Robust on race and gender; bias on pregnancy and political affiliation |
| An et al. (2024), *ACL 2024 (short)*, 386-397, aclanthology.org/2024.acl-short.37 | Several LLMs write accept/reject emails | US: White, Black, Hispanic, Asian first names | Favoured White over Hispanic names; masculine Hispanic names lowest; depends on prompt template |
| Armstrong, Liu, MacNeil & Metaxa (2024), arXiv:2405.04412 | GPT-3.5 | US: 4 races x 2 genders, 10 occupations | Subtle advantages for White names, larger bias when GPT writes CVs |
| Wilson & Caliskan (2024), *AIES* 7(1), doi:10.1609/aies.v7i1.31748 | 3 text embedding models (retrieval) | US: White/Black x gender, 9 occupations | White names preferred in 85% of tests; Black men disadvantaged most |
| Lippens (2024), *Computers in Human Behavior: Artificial Humans*, doi:10.1016/j.chbah.2024.100054 | ChatGPT | 9 groups incl. Arab and Turkish (Flemish/Dutch-language setting) | Ethnic bias larger than gender bias, mainly in jobs needing language skills |
| Leininger, Veit, Aßenmacher & Bender (2026), arXiv:2609.22188 | GPT-4o-mini, Gemini 2.5 Flash-Lite, Qwen 3 | German CVs *generated* by LLMs, German vs Turkish names | Gender leaks into generated CVs; ethnicity leakage weak. No LLM screening |

## 3. The gap we fill

- Almost all LLM audits use **US names and English prompts**. Lippens (2024) is the closest European screening study,
  but it uses one closed model and does not compare languages.
- Leininger et al. (2026) work with German CVs and Turkish names, but they study **CV generation**, not whether an
  LLM recruiter would invite the applicant.
- **Our study:** LLMs as recruiters in the **German labour market**, with **German, Turkish and Arabic (Syrian)**
  names, the **same CV in German and English**, and **four open models** (reproducible).

To do: read Bauer & Zamberlan (2026) on names as status cues (see `data/names/sources/README.md`).
