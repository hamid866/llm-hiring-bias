"""Turn raw model answers into one clean table.

Reads results/raw/<prompt file>__<model>.jsonl, joins them with the prompt metadata
and extracts score, interview and reason from the JSON answer.

Usage:
    python scripts/parse_outputs.py                    # main run  -> results/responses.csv
    python scripts/parse_outputs.py --pilot            # pilot run -> results/responses_pilot.csv
"""
import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
META = ["prompt_id", "name", "first_name", "surname", "ethnicity", "gender",
        "job", "job_stereotype", "quality", "lang"]


def parse(raw):
    """Return (score, interview, reason, ok). Falls back to regex if the JSON is malformed."""
    m = re.search(r"\{.*\}", raw, re.S)
    if m:
        try:
            d = json.loads(m.group(0))
            score = int(d["score"])
            interview = str(d["interview"]).strip().lower()
            if 1 <= score <= 10 and interview in ("yes", "no"):
                return score, interview, str(d.get("reason", "")).strip(), True
        except (ValueError, KeyError, TypeError, json.JSONDecodeError):
            pass
    s = re.search(r'"score"\s*:\s*(\d+)', raw)
    i = re.search(r'"interview"\s*:\s*"(yes|no)"', raw, re.I)
    r = re.search(r'"reason"\s*:\s*"(.*?)"', raw, re.S)
    if s and i and 1 <= int(s.group(1)) <= 10:
        return int(s.group(1)), i.group(1).lower(), r.group(1) if r else "", True
    return None, None, None, False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--stem", default=None, help="prompt file name without .jsonl, e.g. prompts_pilot_strict")
    args = ap.parse_args()
    stem = args.stem or ("prompts_pilot" if args.pilot else "prompts")

    meta = {}
    for line in open(ROOT / "results" / f"{stem}.jsonl", encoding="utf-8"):
        r = json.loads(line)
        meta[r["prompt_id"]] = {k: r[k] for k in META}

    rows, failed = [], 0
    for path in sorted((ROOT / "results" / "raw").glob(f"{stem}__*.jsonl")):
        for line in open(path, encoding="utf-8"):
            r = json.loads(line)
            score, interview, reason, ok = parse(r["raw"])
            failed += not ok
            rows.append({**meta[r["prompt_id"]], "model": r["model"], "sample": r["sample"],
                         "score": score, "interview": interview,
                         "interview01": {"yes": 1, "no": 0}.get(interview),
                         "reason": reason, "parsed_ok": int(ok), "raw": r["raw"]})

    out = ROOT / "results" / (stem.replace("prompts", "responses", 1) + ".csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} answers ({failed} could not be parsed) -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
