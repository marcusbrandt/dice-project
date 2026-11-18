#!/usr/bin/env bash
# Fila do detector congelado (D48): Uma semente por vez, com PC_JOBS núcleos.
# Várias filas podem rodar ao mesmo tempo sobre a mesma lista: Cada uma pega a próxima
# semente livre (trava atômica com mkdir) e pula as que já têm detector e detector_bk.
# Uso: PC_JOBS=8 bash scripts/run_detector_queue.sh taiwan
#      tmux new -d -s fila_a 'PC_JOBS=8 bash scripts/run_detector_queue.sh taiwan'
set -u
cd "$(dirname "$0")/.."
PY=${PYTHON:-.venv/bin/python}
PC_JOBS=${PC_JOBS:-8}
SEEDS=${SEEDS:-"42 1 2 3 4"}
base=${1:?base}
reference=""
[ "$base" = "taiwan" ] && reference="--reference group"
export PYTHONUNBUFFERED=1
for seed in $SEEDS; do
  out="results/seeds/$base/seed$seed"
  done_already=$("$PY" -c "import json,sys
try: c=json.load(open('$out/summary.json'))['conditions']
except Exception: c={}
print(int('detector' in c and 'detector_bk' in c))")
  [ "$done_already" = "1" ] && { echo "$out: Detector já feito."; continue; }
  mkdir "$out/.detector_lock" 2>/dev/null || { echo "$out: Outra fila está nela."; continue; }
  echo "== $out: detector detector_bk ($PC_JOBS núcleos, $(date '+%d/%m %H:%M')) =="
  # shellcheck disable=SC2086
  "$PY" scripts/run_baseline.py --dataset "$base" --seed "$seed" --oversample 3 \
    --conditions detector detector_bk $reference --final --jobs "$PC_JOBS" \
    --pc-jobs "$PC_JOBS" --out "$out" >> "$out/run.log" 2>&1 \
    && echo "$out: Concluída ($(date '+%d/%m %H:%M'))." \
    || echo "$out: Falhou (ver $out/run.log)."
  rmdir "$out/.detector_lock"
done
