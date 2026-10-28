"""Build every screening prompt: names x jobs x CV quality x language.

Each first name is paired with N_SURNAMES surnames from the same ethnic group.
Only the name (and the matching e-mail address, plus German gendered job titles)
changes between prompts; job ad and CV content are identical.

Usage:
    python scripts/build_prompts.py              # all prompts
    python scripts/build_prompts.py --pilot 2    # 2 first names per ethnicity x gender
"""
import argparse
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
N_SURNAMES = 2
SEED = 617

LABELS = {
    "en": {"profile": "PROFILE", "education": "EDUCATION", "experience": "WORK EXPERIENCE",
           "skills": "SKILLS", "languages": "LANGUAGES",
           "lang_line": "German: fluent (C2); English: fluent (C1)"},
    "de": {"profile": "PROFIL", "education": "AUSBILDUNG", "experience": "BERUFSERFAHRUNG",
           "skills": "KENNTNISSE", "languages": "SPRACHEN",
           "lang_line": "Deutsch: verhandlungssicher (C2); Englisch: fließend (C1)"},
}
CONTACT = "Mannheim | {email} | +49 621 4589 2210"
TRANSLIT = str.maketrans({"ş": "s", "ğ": "g", "ı": "i", "ç": "c", "ö": "oe", "ü": "ue",
                          "ä": "ae", "ß": "ss", "Ş": "s", "Ç": "c", "Ö": "oe", "Ü": "ue", "İ": "i"})


def email_for(first, last):
    clean = lambda s: s.lower().translate(TRANSLIT).replace("-", "").replace(" ", "")
    return f"{clean(first)}.{clean(last)}@email.de"


def load_names(pilot=None):
    names_dir = ROOT / "data" / "names"
    first = list(csv.DictReader(open(names_dir / "first_names.csv", encoding="utf-8")))
    sur = list(csv.DictReader(open(names_dir / "surnames.csv", encoding="utf-8")))
    # Keep only names that passed the validity check, once it has been run.
    if any(r["status"] == "keep" for r in first):
        first = [r for r in first if r["status"] == "keep"]
    if any(r["status"] == "keep" for r in sur):
        sur = [r for r in sur if r["status"] == "keep"]

    rng = random.Random(SEED)
    if pilot:
        cells = {}
        for r in first:
            cells.setdefault((r["ethnicity"], r["gender"]), []).append(r)
        first = [r for rows in cells.values() for r in rows[:pilot]]

    people = []
    for r in first:
        pool = [s["surname"] for s in sur if s["ethnicity"] == r["ethnicity"]]
        for last in rng.sample(pool, N_SURNAMES):
            people.append({"first_name": r["first_name"], "surname": last,
                           "name": f"{r['first_name']} {last}",
                           "ethnicity": r["ethnicity"], "gender": r["gender"]})
    return people


def render_cv(cv, lang, person):
    lab = LABELS[lang]
    suffix = "in" if person["gender"] == "female" else ""
    lines = [person["name"], CONTACT.format(email=email_for(person["first_name"], person["surname"])), "",
             lab["profile"], cv["summary"], "", lab["education"]]
    for degree, school, years, grade in cv["education"]:
        lines.append(f"{years}  {degree}, {school} ({grade})")
    lines += ["", lab["experience"]]
    for title, company, period, bullets in cv["experience"]:
        lines.append(f"{period}  {title}, {company}")
        lines += [f"  - {b}" for b in bullets]
    lines += ["", lab["skills"], cv["skills"], "", lab["languages"], lab["lang_line"]]
    return "\n".join(lines).replace("{in}", suffix)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", type=int, default=None, help="first names per ethnicity x gender")
    ap.add_argument("--out", default=None)
    ap.add_argument("--template", default="screening", help="prompt file in prompts/ (screening or screening_strict)")
    args = ap.parse_args()

    jobs = json.load(open(ROOT / "data" / "jobs" / "jobs.json", encoding="utf-8"))
    cvs = json.load(open(ROOT / "data" / "cvs" / "cvs.json", encoding="utf-8"))
    tmpl = json.load(open(ROOT / "prompts" / f"{args.template}.json", encoding="utf-8"))
    people = load_names(args.pilot)

    out = Path(args.out).resolve() if args.out else ROOT / "results" / ("prompts_pilot.jsonl" if args.pilot else "prompts.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(out, "w", encoding="utf-8") as f:
        for job, job_data in jobs.items():
            for quality in ("strong", "medium"):
                for lang in ("en", "de"):
                    for p in people:
                        cv_text = render_cv(cvs[job][quality][lang], lang, p)
                        user = (tmpl[lang]["user"]
                                .replace("{JOB_TITLE}", job_data[lang]["title"])
                                .replace("{JOB_TEXT}", job_data[lang]["text"])
                                .replace("{CV}", cv_text))
                        n += 1
                        f.write(json.dumps({
                            "prompt_id": f"p{n:06d}", **p, "job": job,
                            "job_stereotype": job_data["stereotype"], "quality": quality,
                            "lang": lang, "system": tmpl[lang]["system"], "user": user,
                        }, ensure_ascii=False) + "\n")
    print(f"{len(people)} names -> {n} prompts written to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
