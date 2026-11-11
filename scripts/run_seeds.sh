#!/usr/bin/env bash
# Rodadas de várias sementes (D33): 5 sementes x 3 bases, 5 condições, com filtro.
# Uso: bash scripts/run_seeds.sh            (todas as bases)
#      bash scripts/run_seeds.sh german     (só uma)
# Uma rodada por vez, com todos os núcleos. Rodadas já concluídas são puladas.
# Acompanhar: python scripts/progress.py --watch 60
set -u
cd "$(dirname "$0")/.."
PY=${PYTHON:-.venv/bin/python}
SEEDS=${SEEDS:-"42 1 2 3 4"}
BASES=${*:-"german adult compas"}
CONDITIONS="original manual detector detector_bk age_only"

for base in $BASES; do
  final=""
  [ "$base" != "adult" ] && final="--final"
  for seed in $SEEDS; do
    out="results/seeds/$base/seed$seed"
    if grep -q '"status": "done"' "$out/progress.json" 2>/dev/null; then
      echo "$out: Já concluída, pulando."
      continue
    fi
    mkdir -p "$out"
    echo "== $out =="
    # shellcheck disable=SC2086
    "$PY" scripts/run_baseline.py --dataset "$base" --seed "$seed" --oversample 3 \
      --conditions $CONDITIONS $final --out "$out" > "$out/run.log" 2>&1 \
      || echo "$out: Falhou (ver $out/run.log)."
  done
done
"$PY" scripts/aggregate_seeds.py
