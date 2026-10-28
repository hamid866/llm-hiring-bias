#!/bin/bash
# Run every model on one prompt file on this laptop with Ollama (the local version of cluster/run_models.sbatch).
#   bash scripts/run_local.sh results/prompts_names.jsonl 1 0   # name check: 1 sample, temperature 0
#   bash scripts/run_local.sh results/prompts_pilot.jsonl 1     # pilot: 1 sample, temperature 0.7
PROMPTS=${1:-results/prompts_pilot.jsonl}
SAMPLES=${2:-3}
TEMP=${3:-0.7}

for MODEL in qwen mistral llama gemma; do
    python3 scripts/run_ollama.py --prompts "$PROMPTS" --model "$MODEL" \
        --samples "$SAMPLES" --temperature "$TEMP"
done
