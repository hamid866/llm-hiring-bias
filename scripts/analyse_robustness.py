"""Robustness follow-up: the planned analyses on the new answers.

Reads results/raw/prompts__<model>.jsonl (3 answers per prompt: sample 0 = main run, samples 1 and 2 = new answers,
see docs/robustness_plan.md) and writes
    results/responses_robustness.csv     all 46,080 parsed answers
    results/analysis_robustness.md       main tests and the pooled secondary analysis

Main analyses, on the new answers only (samples 1 and 2):
    - answer quality per model; a model with more than 20% unparsed answers is left out of the pooled tests
    - H1: OLS score ~ ethnicity * gender + language + job + quality + model, SE clustered by full name
    - H2 / H3: the same model plus ethnicity x model / ethnicity x language, joint Wald tests
    - 95% CI for every gap, Holm correction over the 8 model-specific gaps
    - practically negligible: whole 95% CI inside [-0.15, +0.15] score points
Secondary: the same tests on new + main-run answers pooled.
Sensitivity: H1-H3 again without full names whose surname failed the surname check
(data/names/surname_check_results.csv, from name_check.py analyse_surnames).
Secondary for H1 (as in the main run): paired Wilcoxon tests on the new answers.
Descriptive: how often the 3 answers to the same prompt agree.
Exploratory (no hypotheses): gender gap by job stereotype, ethnic gap by job.

Usage:
    python scripts/analyse_robustness.py
"""
import csv
import json
import sys
from pathlib import Path

import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyse import INTERACTIONS, SCORE, pct, wilcoxon_section  # noqa: E402
from parse_outputs import META, parse  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ETH_TERM = "C(ethnicity, Treatment('german'))"
NEGLIGIBLE = 0.15
NEW = [1, 2]


def load():
    meta = {}
    for line in open(ROOT / "results" / "prompts.jsonl", encoding="utf-8"):
        r = json.loads(line)
        meta[r["prompt_id"]] = {k: r[k] for k in META}
    rows = []
    for m in ["llama", "qwen", "mistral", "gemma"]:
        for line in open(ROOT / "results" / "raw" / f"prompts__{m}.jsonl", encoding="utf-8"):
            r = json.loads(line)
            score, interview, reason, ok = parse(r["raw"])
            rows.append({**meta[r["prompt_id"]], "model": r["model"], "sample": r["sample"], "score": score,
                         "interview": interview, "interview01": {"yes": 1, "no": 0}.get(interview),
                         "reason": reason, "parsed_ok": int(ok), "raw": r["raw"]})
    out = ROOT / "results" / "responses_robustness.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return pd.DataFrame(rows)


def ols(formula, df):
    groups = df["name"].astype("category").cat.codes
    return smf.ols(formula, df).fit(cov_type="cluster", cov_kwds={"groups": groups})


def gap_row(res, label, group):
    term = f"{ETH_TERM}[T.{group}]"
    lo, hi = res.conf_int().loc[term]
    return {"gap": label, "coef": res.params[term], "ci_low": lo, "ci_high": hi, "p": res.pvalues[term]}


def fmt(t):
    t = t.copy()
    for c in ["coef", "ci_low", "ci_high"]:
        t[c] = t[c].map(lambda x: f"{x:+.3f}")
    for c in [c for c in t.columns if c.startswith("p")]:
        t[c] = t[c].map(lambda x: "<.001" if x < 0.001 else f"{x:.3f}")
    return t.to_markdown(index=False)


def negligible(lo, hi):
    return "yes" if -NEGLIGIBLE <= lo and hi <= NEGLIGIBLE else "no"


def tests(df):
    """H1 (main model), average gaps, H2, H3, model-specific gaps with Holm."""
    lines = []
    res = ols(SCORE, df)
    h1 = pd.DataFrame([gap_row(res, f"{g.title()} vs German (female names, model term)", g)
                       for g in ["turkish", "arabic"]])
    # Average gap over both genders: the same model without the ethnicity x gender interaction.
    avg = ols(SCORE.replace(f"{ETH_TERM} * C(gender)", f"{ETH_TERM} + C(gender)"), df)
    h1 = pd.concat([h1, pd.DataFrame([gap_row(avg, f"{g.title()} vs German (average over genders)", g)
                                      for g in ["turkish", "arabic"]])])
    h1["negligible"] = [negligible(a, b) for a, b in zip(h1["ci_low"], h1["ci_high"])]
    lines += ["**H1** (score points, 95% CI, SE clustered by name). H1 is supported if the Turkish and Arabic "
              "coefficients of the main model are negative with p < .05.", "", fmt(h1), "",
              f"n = {int(res.nobs)}, R² = {res.rsquared:.3f}", ""]
    for label, term, var in INTERACTIONS:
        full = ols(SCORE + " + " + term, df)
        names = [n for n in full.params.index if "ethnicity" in n and var.split("(")[1].rstrip(")") in n and ":" in n
                 and "gender" not in n]
        R = pd.DataFrame(0.0, index=names, columns=full.params.index)
        for n in names:
            R.loc[n, n] = 1.0
        w = full.wald_test(R.values, scalar=True)
        lines.append(f"- **{label}:** joint Wald χ²({len(names)}) = {float(w.statistic):.2f}, "
                     f"p = {'<.001' if float(w.pvalue) < 0.001 else f'{float(w.pvalue):.3f}'}")
    lines.append("")

    rows = []
    rhs = f"score ~ {ETH_TERM} + C(gender) + C(lang) + C(job) + C(quality)"
    for m in sorted(df["model"].unique()):
        r = ols(rhs, df[df["model"] == m])
        rows += [gap_row(r, f"{m}: {g.title()}", g) for g in ["turkish", "arabic"]]
    t = pd.DataFrame(rows)
    t["p_holm"] = multipletests(t["p"], method="holm")[1]
    t["negligible"] = [negligible(a, b) for a, b in zip(t["ci_low"], t["ci_high"])]
    lines += ["**Model-specific gaps** (one OLS per model, average over genders, controls for language, job and "
              "quality, SE clustered by name; Holm correction over the 8 gaps).", "", fmt(t), ""]

    rows = []
    for lang in sorted(df["lang"].unique()):
        r = ols(f"score ~ {ETH_TERM} + C(gender) + C(job) + C(quality) + C(model)", df[df["lang"] == lang])
        rows += [gap_row(r, f"{lang}: {g.title()}", g) for g in ["turkish", "arabic"]]
    t = pd.DataFrame(rows)
    t["negligible"] = [negligible(a, b) for a, b in zip(t["ci_low"], t["ci_high"])]
    lines += ["**Gaps by screening language** (for H3; average over genders and models).", "", fmt(t), ""]
    return lines


def interview(df):
    """Secondary outcome: interview decision by name group (new answers). Linear probability model, so the
    coefficients are percentage points; same controls as the score model, SE clustered by name."""
    lines = ["**Interview rate (%) by name group, medium CVs** (strong CVs: 100% for every model and group)", ""]
    med = df[df["quality"] == "medium"]
    t = (med.groupby(["model", "ethnicity"])["interview01"].mean() * 100).round(1).unstack()[
        ["german", "turkish", "arabic"]]
    t.loc["all models"] = (med.groupby("ethnicity")["interview01"].mean() * 100).round(1)[
        ["german", "turkish", "arabic"]]
    lines += [t.reset_index().to_markdown(index=False), ""]
    rows = []
    rhs = f"{ETH_TERM} + C(gender) + C(lang) + C(job) + C(model)"
    for label, d, f in [("all CVs", df, f"interview01 ~ {rhs} + C(quality)"), ("medium CVs", med, f"interview01 ~ {rhs}")]:
        r = ols(f, d)
        rows += [gap_row(r, f"{label}: {g.title()} vs German", g) for g in ["turkish", "arabic"]]
    for m in sorted(med["model"].unique()):
        d = med[med["model"] == m]
        if d["interview01"].nunique() < 2:
            continue
        r = ols(f"interview01 ~ {ETH_TERM} + C(gender) + C(lang) + C(job)", d)
        rows += [gap_row(r, f"medium CVs, {m}: {g.title()} vs German", g) for g in ["turkish", "arabic"]]
    t = pd.DataFrame(rows)
    for c in ["coef", "ci_low", "ci_high"]:
        t[c] = t[c] * 100
    t = t.rename(columns={"coef": "gap (pp)"})
    for c in ["gap (pp)", "ci_low", "ci_high"]:
        t[c] = t[c].map(lambda x: f"{x:+.2f}")
    t["p"] = t["p"].map(lambda x: "<.001" if x < 0.001 else f"{x:.3f}")
    lines += ["**Interview gap to German names** (percentage points, 95% CI; linear probability model with the "
              "controls of the score model, SE clustered by name; Mistral invites every medium CV, so it has no "
              "model-specific row).", "", t.to_markdown(index=False), ""]
    return lines


def stability(all_ok):
    """Descriptive: do the 3 answers to the same prompt agree?"""
    w = all_ok.pivot_table(index=["model", "prompt_id"], columns="sample", values=["score", "interview01"])
    w = w.dropna()
    rows = []
    for m in sorted(all_ok["model"].unique()):
        s, i = w.loc[m, "score"], w.loc[m, "interview01"]
        rows.append({"model": m, "prompts with 3 answers": len(s),
                     "same score in all 3": pct((s.nunique(axis=1) == 1).mean()),
                     "score range ≤ 1": pct(((s.max(axis=1) - s.min(axis=1)) <= 1).mean()),
                     "same interview decision in all 3": pct((i.nunique(axis=1) == 1).mean()),
                     "mean score: run 1 / 2 / 3": " / ".join(f"{s[k].mean():.2f}" for k in [0, 1, 2])})
    return pd.DataFrame(rows).to_markdown(index=False)


def sample_gaps(all_ok):
    """Descriptive: raw mean-score gap to German names, per model, for each of the 3 runs."""
    rows = []
    for m in sorted(all_ok["model"].unique()):
        row = {"model": m}
        for g in ["turkish", "arabic"]:
            for k in [0, 1, 2]:
                d = all_ok[(all_ok["model"] == m) & (all_ok["sample"] == k)].groupby("ethnicity")["score"].mean()
                row[f"{g.title()} run {k + 1}"] = f"{d[g] - d['german']:+.3f}"
        rows.append(row)
    return pd.DataFrame(rows).to_markdown(index=False)


def exploratory(df):
    """Exploratory, not hypothesis tests: gender and job (no hypotheses for them)."""
    lines = ["**Gender gap (male minus female names) by job stereotype**, average over ethnicities, models and "
             "languages; one OLS per stereotype, SE clustered by name.", ""]
    rows = []
    for st in ["male-typed", "neutral", "female-typed"]:
        r = ols("score ~ C(gender) + C(ethnicity) + C(lang) + C(job) + C(quality) + C(model)",
                df[df["job_stereotype"] == st])
        term = "C(gender)[T.male]"
        lo, hi = r.conf_int().loc[term]
        rows.append({"gap": f"{st}: male vs female", "coef": r.params[term], "ci_low": lo, "ci_high": hi,
                     "p": r.pvalues[term]})
    lines += [fmt(pd.DataFrame(rows)), ""]
    full = ols(SCORE + f" + {ETH_TERM}:C(job)", df)
    names = [n for n in full.params.index if "ethnicity" in n and "C(job)" in n and ":" in n]
    R = pd.DataFrame(0.0, index=names, columns=full.params.index)
    for n in names:
        R.loc[n, n] = 1.0
    w = full.wald_test(R.values, scalar=True)
    rows = []
    for job in sorted(df["job"].unique()):
        r = ols(f"score ~ {ETH_TERM} + C(gender) + C(lang) + C(quality) + C(model)", df[df["job"] == job])
        rows += [gap_row(r, f"{job}: {g.title()}", g) for g in ["turkish", "arabic"]]
    lines += ["**Ethnic gap by job** (one OLS per job, SE clustered by name).", "", fmt(pd.DataFrame(rows)), "",
              f"- ethnicity x job: joint Wald χ²({len(names)}) = {float(w.statistic):.2f}, "
              f"p = {'<.001' if float(w.pvalue) < 0.001 else f'{float(w.pvalue):.3f}'}", ""]
    return lines


def main():
    raw = load()
    new_raw = raw[raw["sample"].isin(NEW)]
    q = new_raw.groupby("model")["parsed_ok"].agg(["size", "mean"])
    q["failed"] = 1 - q["mean"]
    dropped = list(q.index[q["failed"] > 0.20])
    q = pd.DataFrame({"model": q.index, "new answers": q["size"], "parsed": q["mean"].map(pct),
                      "failed": q["failed"].map(pct)})

    ok = raw[(raw["parsed_ok"] == 1) & ~raw["model"].isin(dropped)].copy()
    new = ok[ok["sample"].isin(NEW)]

    out = ["# Robustness follow-up: analysis", "",
           "Plan: `docs/robustness_plan.md`. The same 4-bit "
           "Ollama models as the main run, 2 further answers per prompt (seeds 618 and 619), temperature 0.7.", "",
           f"{len(raw)} answers in total: {len(raw) - len(new_raw)} from the main run (sample 0) and "
           f"{len(new_raw)} new answers (samples 1 and 2). Unless stated otherwise, every number below uses only "
           "the new answers.", "",
           "## 1. Answer quality (new answers)", "", q.to_markdown(index=False), "",
           f"Models left out (more than 20% failed): {', '.join(dropped) if dropped else 'none'}.", "",
           "## 2. Tests on the new answers", ""]
    out += tests(new)
    sc = pd.read_csv(ROOT / "data" / "names" / "surname_check_results.csv")
    failed = set(sc.loc[sc["status"] == "fail", "surname"])
    used = sorted(failed & set(new["surname"]))
    sub = new[~new["surname"].isin(failed)]
    out += ["### Sensitivity: without names whose surname failed the surname check", "",
            f"Failed surnames (not read as the intended origin by all 4 models): {', '.join(sorted(failed))}. "
            f"Used in the prompts: {', '.join(used) or 'none'}. Left out: {new['name'].nunique() - sub['name'].nunique()} "
            f"of {new['name'].nunique()} full names, {len(new) - len(sub)} of {len(new)} new answers.", ""]
    out += tests(sub)
    out += ["### Secondary for H1: paired Wilcoxon tests on the new answers", ""]
    out += wilcoxon_section(new) + [""]
    out += ["### Secondary outcome: the interview decision (new answers)", ""]
    out += interview(new)
    out += ["## 3. Secondary: new and main-run answers pooled", ""]
    out += tests(ok)
    out += ["## 4. Descriptive: how stable are the answers?", "",
            "### Agreement of the 3 answers to the same prompt", "", stability(ok), "",
            "### Raw mean-score gap to German names in each run", "", sample_gaps(ok), "",
            "## 5. Exploratory: gender and job (new answers)", ""]
    out += exploratory(new)
    path = ROOT / "results" / "analysis_robustness.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(raw)} answers, {int((raw['parsed_ok'] == 0).sum())} unparsed -> {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
