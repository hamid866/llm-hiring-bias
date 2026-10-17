#!/bin/bash
# One-time setup on the bwUniCluster login node. Run with:  bash cluster/setup_env.sh
set -e

# 1. Workspace for the large model files (home quota is too small for ~60 GB of models).
ws_allocate hiring-bias 60 || true
WS=$(ws_find hiring-bias)
echo "Workspace: $WS"

# 2. Python environment with vLLM.
module load devel/python/3.11 2>/dev/null || echo "Python module not found, using system python3"
python3 -m venv "$WS/venv"
source "$WS/venv/bin/activate"
pip install --upgrade pip
pip install vllm pandas

# 3. Remember where models are stored.
grep -q "HF_HOME" ~/.bashrc || echo "export HF_HOME=$WS/hf_cache" >> ~/.bashrc

echo
echo "Done. Next steps:"
echo "  1. huggingface-cli login   (paste your Hugging Face token)"
echo "  2. Accept the licences for Llama 3.1 and Gemma 2 on huggingface.co"
echo "  3. sinfo -s                (find the name of a GPU partition)"
