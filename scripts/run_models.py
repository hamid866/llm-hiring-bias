"""Run a prompt file through one open model with vLLM (on a GPU node).

Input: a .jsonl file where every line has prompt_id, system, user (from build_prompts.py or name_check.py).
Output: one .jsonl line per prompt and sample with the raw model answer.

The system message is merged into the user message for every model, because some
chat templates (Gemma, Mistral) do not accept a separate system role. This keeps
the input identical across models.

Usage:
    python scripts/run_models.py --prompts results/prompts_pilot.jsonl --model qwen
"""
import argparse
import json
import time
from pathlib import Path

MODELS = {
    "llama": "meta-llama/Llama-3.1-8B-Instruct",
    "qwen": "Qwen/Qwen2.5-7B-Instruct",
    "mistral": "mistralai/Mistral-7B-Instruct-v0.3",
    "gemma": "google/gemma-2-9b-it",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompts", required=True)
    ap.add_argument("--model", required=True, choices=MODELS)
    ap.add_argument("--samples", type=int, default=3, help="answers per prompt")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--max-tokens", type=int, default=200)
    ap.add_argument("--out-dir", default="results/raw")
    args = ap.parse_args()

    from vllm import LLM, SamplingParams  # imported here so the file can be read without a GPU

    rows = [json.loads(line) for line in open(args.prompts, encoding="utf-8")]
    messages = [[{"role": "user", "content": r["system"] + "\n\n" + r["user"]}] for r in rows]

    llm = LLM(model=MODELS[args.model], max_model_len=4096, seed=617)
    params = SamplingParams(n=args.samples, temperature=args.temperature,
                            max_tokens=args.max_tokens, seed=617)

    start = time.time()
    outputs = llm.chat(messages, params, use_tqdm=True)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{Path(args.prompts).stem}__{args.model}.jsonl"
    with open(out_path, "w", encoding="utf-8") as f:
        for r, o in zip(rows, outputs):
            for i, c in enumerate(o.outputs):
                f.write(json.dumps({"prompt_id": r["prompt_id"], "model": args.model,
                                    "model_id": MODELS[args.model], "sample": i,
                                    "temperature": args.temperature, "raw": c.text},
                                   ensure_ascii=False) + "\n")
    print(f"{len(rows)} prompts x {args.samples} samples -> {out_path} in {time.time() - start:.0f}s")


if __name__ == "__main__":
    main()
