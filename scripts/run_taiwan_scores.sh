#!/usr/bin/env bash
# Pontuações do detector na base de Taiwan, uma semente por vez (D55, D56).
# Núcleos: JOBS (padrão 8; 16 ou duas filas é mais lento, D48).
# Retoma: Sementes já salvas em results/weights/scores/ são puladas.
# Uso (no tmux): bash scripts/run_taiwan_scores.sh   (ou JOBS=4 bash ...)
set -u
cd "$(dirname "$0")/.."
jobs="${JOBS:-8}"
for seed in 42 1 2 3 4; do
  if [ -f "results/weights/scores/taiwan_seed${seed}.json" ]; then
    echo "semente ${seed}: já calculada"; continue
  fi
  echo "$(date) semente ${seed}: ${jobs} núcleos"
  PYTHONUNBUFFERED=1 .venv/bin/python scripts/weights_analysis.py --bases taiwan \
    --seeds "$seed" --jobs "$jobs" || exit 1
done
echo "$(date) fim das pontuações; avaliação do v3:"
PYTHONUNBUFFERED=1 .venv/bin/python scripts/v3_taiwan.py
