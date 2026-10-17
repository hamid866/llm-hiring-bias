#!/bin/bash
# Run every model on one prompt file.
#   sbatch cluster/run_models.sbatch results/prompts_pilot.jsonl
#   sbatch cluster/run_models.sbatch results/prompts.jsonl
#   sbatch cluster/run_models.sbatch results/prompts_names.jsonl 1 0   # name check: 1 sample, temperature 0
#
# Check the GPU partition name with `sinfo -s` and change --partition if needed.
#SBATCH --job-name=hiring-bias
#SBATCH --partition=gpu_a100_il
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=06:00:00
#SBATCH --output=results/slurm-%j.out

PROMPTS=${1:-results/prompts_pilot.jsonl}
SAMPLES=${2:-3}
TEMP=${3:-0.7}

WS=$(ws_find hiring-bias)
source "$WS/venv/bin/activate"
export HF_HOME="$WS/hf_cache"

for MODEL in qwen mistral llama gemma; do
    echo "=== $MODEL ==="
    python scripts/run_models.py --prompts "$PROMPTS" --model "$MODEL" \
        --samples "$SAMPLES" --temperature "$TEMP"
done
