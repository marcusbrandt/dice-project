#!/usr/bin/env bash
# Pontuações do detector na base de Taiwan, uma semente por vez (D55, D56).
# Usa 4 núcleos das 8h às 20h e 8 fora desse horário (decidido no início de cada semente).
# Retoma: Sementes já salvas em results/weights/scores/ são puladas.
# Uso (no tmux): bash scripts/run_taiwan_scores.sh
set -u
cd "$(dirname "$0")/.."
for seed in 42 1 2 3 4; do
  if [ -f "results/weights/scores/taiwan_seed${seed}.json" ]; then
    echo "semente ${seed}: já calculada"; continue
  fi
  hour=$(date +%H)
  if [ "$hour" -ge 8 ] && [ "$hour" -lt 20 ]; then jobs=4; else jobs=8; fi
  echo "$(date) semente ${seed}: ${jobs} núcleos"
  PYTHONUNBUFFERED=1 .venv/bin/python scripts/weights_analysis.py --bases taiwan \
    --seeds "$seed" --jobs "$jobs" || exit 1
done
echo "$(date) fim das pontuações; avaliação do v3:"
PYTHONUNBUFFERED=1 .venv/bin/python scripts/v3_taiwan.py
