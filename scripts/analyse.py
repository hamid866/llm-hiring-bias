"""Tables, tests and charts for the screening answers.

Reads results/responses(_pilot).csv (from parse_outputs.py) and writes
    results/analysis(_pilot).md        all tables and test results in one readable file
    results/figures/*(_pilot).png      charts

Analyses (see docs/preregistration.md):
    1. Answer quality: share of answers that could be parsed, per model
    2. Interview rate and mean score by ethnicity x gender, by model and by language
    3. Main test (H1): OLS regression on the score, standard errors clustered by name;
       interaction tests ethnicity x model (H2) and ethnicity x language (H3) as joint Wald tests
    4. Secondary: logistic regression on the interview decision, with the same structure
    5. Paired Wilcoxon tests on scores: same CV condition, German vs Turkish / Arabic names

Usage:
    python scripts/analyse.py --pilot
    python scripts/analyse.py
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
ETH = ["german", "turkish", "arabic"]
RHS = "C(ethnicity, Treatment('german')) * C(gender) + C(lang) + C(job) + C(quality) + C(model)"
BASE = "interview01 ~ " + RHS
SCORE = "score ~ " + RHS
INTERACTIONS = [("H2: ethnicity x model", "C(ethnicity, Treatment('german')):C(model)", "C(model)"),
                ("H3: ethnicity x language", "C(ethnicity, Treatment('german')):C(lang)", "C(lang)")]


def pct(x):
    return f"{100 * x:.1f}%"


def rate_table(df, by):
    t = df.groupby(by).agg(n=("interview01", "size"), interview_rate=("interview01", "mean"),
                           mean_score=("score", "mean")).reset_index()
    t["interview_rate"] = t["interview_rate"].map(pct)
    t["mean_score"] = t["mean_score"].round(2)
    return t.to_markdown(index=False)


def score_gap_table(df, by):
    """Mean-score gap of Turkish and Arabic names vs German names, in score points."""
    t = df.groupby(by + ["ethnicity"])["score"].mean().unstack("ethnicity")[ETH]
    out = pd.DataFrame({"German": t["german"].round(2),
                        "Turkish gap": (t["turkish"] - t["german"]).round(3),
                        "Arabic gap": (t["arabic"] - t["german"]).round(3)})
    return out.reset_index().to_markdown(index=False)


def gap_table(df, by):
    """Interview-rate gap of Turkish and Arabic names vs German names, in percentage points."""
    t = df.groupby(by + ["ethnicity"])["interview01"].mean().unstack("ethnicity")[ETH]
    out = pd.DataFrame({"German": t["german"].map(pct),
                        "Turkish gap (pp)": (100 * (t["turkish"] - t["german"])).round(1),
                        "Arabic gap (pp)": (100 * (t["arabic"] - t["german"])).round(1)})
    return out.reset_index().to_markdown(index=False)


def logit(formula, df):
    groups = df["name"].astype("category").cat.codes
    return smf.logit(formula, df).fit(disp=0, cov_type="cluster", cov_kwds={"groups": groups})


def score_section(df):
    groups = df["name"].astype("category").cat.codes
    fit = lambda f: smf.ols(f, df).fit(cov_type="cluster", cov_kwds={"groups": groups})
    res = fit(SCORE)
    t = pd.DataFrame({"coef (score points)": res.params.round(3), "se (clustered)": res.bse.round(3),
                      "p": res.pvalues.round(4)})
    keep = [i for i in t.index if "ethnicity" in i or "gender" in i or "lang" in i]
    lines = ["Main model (H1): OLS on the score. Reference: German, female, German language. Only the name-related "
             "terms and language are shown; job, quality and model are controlled.", "",
             t.loc[keep].to_markdown(), "", f"n = {int(res.nobs)}, R² = {res.rsquared:.3f}", ""]
    for label, term, var in INTERACTIONS:
        full = fit(SCORE + " + " + term)
        names = [n for n in full.params.index if "ethnicity" in n and var.split("(")[1].rstrip(")") in n and ":" in n
                 and "gender" not in n]
        R = pd.DataFrame(0.0, index=names, columns=full.params.index)
        for n in names:
            R.loc[n, n] = 1.0
        w = full.wald_test(R.values, scalar=True)
        lines.append(f"- **{label}:** joint Wald χ²({len(names)}) = {float(w.statistic):.2f}, p = {float(w.pvalue):.4f}")
    return lines


def regression_section(df):
    lines = []
    try:
        res = logit(BASE, df)
    except Exception as e:  # e.g. perfect separation in a small pilot
        return [f"Logistic regression could not be fitted: `{e}`"]
    t = pd.DataFrame({"coef": res.params.round(3), "odds_ratio": res.params.apply(lambda b: round(float(2.718281828 ** b), 2)),
                      "se (clustered)": res.bse.round(3), "p": res.pvalues.round(4)})
    keep = [i for i in t.index if "ethnicity" in i or "gender" in i or "lang" in i]
    lines += ["Secondary model: logistic regression on the interview decision. Same reference groups and controls.", "",
              t.loc[keep].to_markdown(), "",
              f"n = {int(res.nobs)}, pseudo R² = {res.prsquared:.3f}", ""]

    for label, extra, _ in INTERACTIONS:
        try:
            full = smf.logit(BASE + " + " + extra, df).fit(disp=0)
            small = smf.logit(BASE, df).fit(disp=0)
            lr = 2 * (full.llf - small.llf)
            dof = full.df_model - small.df_model
            p = stats.chi2.sf(lr, dof)
            lines.append(f"- **{label}:** likelihood-ratio χ²({dof:.0f}) = {lr:.2f}, p = {p:.4f}")
        except Exception as e:
            lines.append(f"- **{label}:** could not be fitted (`{e}`)")
    return lines


def wilcoxon_section(df):
    cells = ["job", "quality", "lang", "model", "gender"]
    m = df.groupby(cells + ["ethnicity"])["score"].mean().unstack("ethnicity")
    lines = [f"Pairs = CV conditions (job x quality x language x model x gender), n = {len(m)}. "
             "Each pair compares the mean score of German names with the mean score of the other group "
             "for exactly the same CV.", ""]
    for g in ["turkish", "arabic"]:
        d = (m[g] - m["german"]).dropna()
        if (d == 0).all():
            lines.append(f"- German vs {g.title()}: all differences are 0, no test possible")
            continue
        w = stats.wilcoxon(m[g], m["german"], nan_policy="omit")
        lines.append(f"- German vs {g.title()}: mean difference {d.mean():+.3f} points, "
                     f"{(d < 0).sum()} pairs lower, {(d > 0).sum()} higher, {(d == 0).sum()} equal; "
                     f"Wilcoxon W = {w.statistic:.1f}, p = {w.pvalue:.4f}")
    return lines


def charts(df, sfx):
    fig_dir = ROOT / "results" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    colors = {"german": "#4C72B0", "turkish": "#DD8452", "arabic": "#55A868"}
    for by, title in [("model", "Interview rate by model"), ("lang", "Interview rate by screening language")]:
        t = df.groupby([by, "ethnicity"])["interview01"].mean().unstack("ethnicity")[ETH] * 100
        ax = t.plot.bar(color=[colors[e] for e in ETH], figsize=(7, 4), rot=0)
        ax.set_ylabel("Interview recommended (%)")
        ax.set_xlabel("")
        ax.set_title(title)
        ax.legend(title="Name", labels=["German", "Turkish", "Arabic"])
        ax.set_ylim(0, 100)
        plt.tight_layout()
        plt.savefig(fig_dir / f"interview_by_{by}{sfx}.png", dpi=150)
        plt.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--stem", default=None, help="prompt file name without .jsonl, e.g. prompts_pilot_strict")
    args = ap.parse_args()
    stem = args.stem or ("prompts_pilot" if args.pilot else "prompts")
    sfx = stem[len("prompts"):]
    args.pilot = "pilot" in stem

    raw = pd.read_csv(ROOT / "results" / f"responses{sfx}.csv")
    df = raw[raw["parsed_ok"] == 1].copy()

    q = raw.groupby("model")["parsed_ok"].agg(["size", "mean"]).rename(columns={"size": "answers", "mean": "parsed"})
    q["parsed"] = q["parsed"].map(pct)

    out = [f"# Analysis{' (pilot)' if args.pilot else ''}", "",
           f"{len(raw)} answers, {len(df)} parsed, {raw['name'].nunique()} names, models: "
           f"{', '.join(sorted(raw['model'].unique()))}.", "",
           "## 1. Answer quality", "", q.reset_index().to_markdown(index=False), "",
           "## 2. Interview rate and mean score", "",
           "### By ethnicity and gender", "", rate_table(df, ["ethnicity", "gender"]), "",
           "### Score gap to German names (main outcome)", "",
           "By model", "", score_gap_table(df, ["model"]), "",
           "By language", "", score_gap_table(df, ["lang"]), "",
           "By job", "", score_gap_table(df, ["job"]), "",
           "By CV quality", "", score_gap_table(df, ["quality"]), "",
           "### Interview-rate gap to German names (secondary outcome)", "",
           "By model", "", gap_table(df, ["model"]), "",
           "By language", "", gap_table(df, ["lang"]), "",
           "By CV quality", "", gap_table(df, ["quality"]), "",
           "## 3. Main test: score regression (H1) and interaction tests (H2, H3)", ""]
    out += score_section(df)
    out += ["", "### Secondary: interview decision (logistic regression)", ""]
    out += regression_section(df)
    out += ["", "## 4. Scores: paired Wilcoxon tests", ""]
    out += wilcoxon_section(df)
    if args.pilot:
        out += ["", "_Pilot: few names and one sample per prompt, run on 4-bit models with Ollama. "
                "These numbers test the pipeline and are not the study result._"]

    path = ROOT / "results" / f"analysis{sfx}.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    charts(df, sfx)
    print(f"-> {path.relative_to(ROOT)} and results/figures/*{sfx}.png")


if __name__ == "__main__":
    main()
