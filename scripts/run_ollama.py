"""Run a prompt file through one open model with Ollama (on a laptop, no GPU server needed).

Same input and output format as run_models.py, so parse_outputs.py and name_check.py work unchanged.
Ollama runs 4-bit quantised versions of the same models; the cluster run (run_models.py) uses the
full-precision originals. The pilot runs here, the main study on bwUniCluster.

The run can be stopped and restarted: prompts that already have an answer are skipped.

Usage:
    ollama serve                      # (or: brew services start ollama)
    python scripts/run_ollama.py --prompts results/prompts_names.jsonl --model qwen --samples 1 --temperature 0
    python scripts/run_ollama.py --prompts results/prompts_pilot.jsonl --model qwen
"""
import argparse
import json
import os
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MODELS = {
    "llama": "llama3.1:8b",
    "qwen": "qwen2.5:7b",
    "mistral": "mistral:7b",
    "gemma": "gemma2:9b",
}
# Set OLLAMA_PORT to use another port (e.g. on a shared server where 11434 is taken).
URL = f"http://localhost:{os.environ.get('OLLAMA_PORT', '11434')}/api/chat"


def ask(tag, content, temperature, max_tokens, seed):
    body = {"model": tag, "stream": False,
            "messages": [{"role": "user", "content": content}],
            "options": {"temperature": temperature, "num_predict": max_tokens, "seed": seed, "num_ctx": 4096}}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())["message"]["content"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompts", required=True)
    ap.add_argument("--model", required=True, choices=MODELS)
    ap.add_argument("--samples", type=int, default=3, help="answers per prompt")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--max-tokens", type=int, default=200)
    ap.add_argument("--workers", type=int, default=4, help="requests sent to Ollama at the same time")
    ap.add_argument("--out-dir", default="results/raw")
    args = ap.parse_args()

    rows = [json.loads(line) for line in open(args.prompts, encoding="utf-8")]
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{Path(args.prompts).stem}__{args.model}.jsonl"

    done = set()
    if out_path.exists():
        done = {(d["prompt_id"], d["sample"]) for d in map(json.loads, open(out_path, encoding="utf-8"))}
    jobs = [(r, i) for r in rows for i in range(args.samples) if (r["prompt_id"], i) not in done]
    print(f"{args.model}: {len(jobs)} answers to collect ({len(done)} already done)")

    tag = MODELS[args.model]

    def work(job):
        r, i = job
        raw = ask(tag, r["system"] + "\n\n" + r["user"], args.temperature, args.max_tokens, 617 + i)
        return {"prompt_id": r["prompt_id"], "model": args.model, "model_id": "ollama:" + tag,
                "sample": i, "temperature": args.temperature, "raw": raw}

    start = time.time()
    with open(out_path, "a", encoding="utf-8") as f, ThreadPoolExecutor(args.workers) as pool:
        for n, rec in enumerate(pool.map(work, jobs), 1):
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            if n % 50 == 0 or n == len(jobs):
                el = time.time() - start
                print(f"  {n}/{len(jobs)}  {el / 60:.1f} min, about {el / n * (len(jobs) - n) / 60:.0f} min left",
                      flush=True)
    print(f"-> {out_path}")


if __name__ == "__main__":
    main()
