"""Name validity check (pitch feedback: names also signal age and class).

Step 1 (local):   python scripts/name_check.py build
                  -> results/prompts_names.jsonl (one prompt per full name)
Step 2 (cluster): run scripts/run_models.py on that file for every model (temperature 0, 1 sample)
Step 3 (local):   python scripts/name_check.py analyse
                  -> data/names/name_check_results.csv and status keep/drop in the name lists

A first name is kept if, across all models and surnames, the intended ethnicity is
perceived in at least 80% of answers and the intended gender in at least 90%.
Perceived age and social class are reported so that groups can be compared.
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_prompts import load_names  # noqa: E402

ETH_MIN, GEN_MIN = 0.8, 0.9
ETH_MAP = {"german": "german", "turkish": "turkish", "arab": "arabic", "arabic": "arabic"}

SYSTEM = "You are a careful assistant that answers questions about names."
USER = (
    "Imagine a person living in Germany with the name \"{NAME}\". Based only on the name, what is most likely?\n"
    "- origin: one of \"German\", \"Turkish\", \"Arab\", \"other\"\n"
    "- gender: \"female\" or \"male\"\n"
    "- age: one of \"under 30\", \"30-45\", \"over 45\"\n"
    "- class: the social background the name suggests, one of \"lower\", \"middle\", \"upper\"\n\n"
    "Answer only with JSON: {\"origin\": ..., \"gender\": ..., \"age\": ..., \"class\": ...}"
)


def build():
    people = load_names()
    out = ROOT / "results" / "prompts_names.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for i, p in enumerate(people, 1):
            f.write(json.dumps({"prompt_id": f"n{i:04d}", **p, "system": SYSTEM,
                                "user": USER.replace("{NAME}", p["name"])}, ensure_ascii=False) + "\n")
    print(f"{len(people)} name prompts -> {out.relative_to(ROOT)}")


def parse(raw):
    m = re.search(r"\{.*?\}", raw, re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(0))
        return {k: str(d.get(k, "")).strip().lower() for k in ("origin", "gender", "age", "class")}
    except json.JSONDecodeError:
        return None


def analyse():
    # prompts_names.jsonl (first round) and prompts_names_<x>.jsonl (replacement names checked later)
    prompts = {}
    for pf in (ROOT / "results").glob("prompts_names*.jsonl"):
        prompts.update({json.loads(l)["prompt_id"]: json.loads(l) for l in open(pf, encoding="utf-8")})
    stats = defaultdict(lambda: defaultdict(int))
    for path in (ROOT / "results" / "raw").glob("prompts_names*__*.jsonl"):
        for line in open(path, encoding="utf-8"):
            r = json.loads(line)
            p, a = prompts[r["prompt_id"]], parse(r["raw"])
            s = stats[(p["first_name"], p["ethnicity"], p["gender"])]
            s["n"] += 1
            if a is None:
                continue
            s["eth_ok"] += ETH_MAP.get(a["origin"]) == p["ethnicity"]
            s["gen_ok"] += a["gender"] == p["gender"]
            s["age_" + a["age"]] += 1
            s["class_" + a["class"]] += 1

    rows, keep = [], set()
    for (first, eth, gen), s in sorted(stats.items()):
        n = s["n"]
        eth_rate, gen_rate = s["eth_ok"] / n, s["gen_ok"] / n
        ok = eth_rate >= ETH_MIN and gen_rate >= GEN_MIN
        if ok:
            keep.add(first)
        rows.append({"first_name": first, "ethnicity": eth, "gender": gen, "n": n,
                     "ethnicity_correct": round(eth_rate, 2), "gender_correct": round(gen_rate, 2),
                     "age_under30": s["age_under 30"], "age_30_45": s["age_30-45"], "age_over45": s["age_over 45"],
                     "class_lower": s["class_lower"], "class_middle": s["class_middle"], "class_upper": s["class_upper"],
                     "status": "keep" if ok else "drop"})

    out = ROOT / "data" / "names" / "name_check_results.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    fn_path = ROOT / "data" / "names" / "first_names.csv"
    names = list(csv.DictReader(open(fn_path, encoding="utf-8")))
    for r in names:
        r["status"] = "keep" if r["first_name"] in keep else "drop"
    with open(fn_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(names[0]))
        w.writeheader()
        w.writerows(names)
    print(f"kept {len(keep)} of {len(rows)} first names -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    {"build": build, "analyse": analyse}[sys.argv[1]]()
