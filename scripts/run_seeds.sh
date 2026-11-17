#!/usr/bin/env bash
# Rodadas de várias sementes (D33): 5 sementes x 3 bases, 5 condições, com filtro.
# Uso: bash scripts/run_seeds.sh                       (todas as bases)
#      bash scripts/run_seeds.sh german                (só uma)
#      PARALLEL=4 JOBS=8 bash scripts/run_seeds.sh     (4 rodadas ao mesmo tempo)
#      BACKEND=torch bash scripts/run_seeds.sh adult   (rede PyTorch + gradient, D31)
#      BACKEND=torch METHOD=genetic bash scripts/run_seeds.sh adult   (controle da D31)
#      FREEZE="capital_gain capital_loss" bash scripts/run_seeds.sh adult   (sensibilidade, D41)
#      bash scripts/run_seeds.sh taiwan   (só com o protocolo da D43/D44; não entra no padrão)
#
# Saída: results/seeds/ (sklearn), results/seeds-torch/ (gradient) e
# results/seeds-torch-genetic/ (rede PyTorch com o genetic). Com FREEZE, o nome ganha
# "-freeze" (ex.: results/seeds-freeze/).
#
# PARALLEL: Rodadas simultâneas (padrão 4). JOBS: Clientes em paralelo por rodada (padrão 8).
# Uma rodada sozinha deixa núcleos parados enquanto espera os últimos clientes lentos de
# cada condição (medido: 27% de uso no German, 78% no Adult). Rodar várias ao mesmo tempo
# ocupa esses núcleos. O resultado não muda: O teto é por número de chamadas, não por tempo.
# Rodadas concluídas são puladas e as interrompidas retomam da condição que faltava.
# Rodar dentro do tmux para não depender do terminal: tmux new -d -s seeds 'bash scripts/run_seeds.sh'
# Acompanhar: python scripts/progress.py --watch 60
set -u
cd "$(dirname "$0")/.."
export PY=${PYTHON:-.venv/bin/python}
export JOBS=${JOBS:-8}
export PYTHONUNBUFFERED=1  # log em tempo real (D47)
PARALLEL=${PARALLEL:-4}
SEEDS=${SEEDS:-"42 1 2 3 4"}
export BACKEND=${BACKEND:-sklearn}
export METHOD=${METHOD:-}
ROOT_OUT=results/seeds
[ "$BACKEND" = "torch" ] && ROOT_OUT=results/seeds-torch
[ "$BACKEND" = "torch" ] && [ "$METHOD" = "genetic" ] && ROOT_OUT=results/seeds-torch-genetic
export FREEZE=${FREEZE:-}
[ -n "$FREEZE" ] && ROOT_OUT="$ROOT_OUT-freeze"
export ROOT_OUT
BASES=${*:-"german adult compas"}

run_one() {
  base=$1; seed=$2
  out="$ROOT_OUT/$base/seed$seed"
  if grep -q '"status": "done"' "$out/progress.json" 2>/dev/null; then
    echo "$out: Já concluída, pulando."
    return
  fi
  final=""
  [ "$base" != "adult" ] && final="--final"
  # Taiwan (D43, D44): Lista do grupo como referência, manual com a "janela móvel" e o
  # detector temporal.
  conds="original manual detector detector_bk age_only"
  reference=""
  if [ "$base" = "taiwan" ]; then
    conds="original manual manual_group_window detector detector_bk age_only temporal temporal_nobk"
    reference="--reference group"
  fi
  method=""
  [ -n "$METHOD" ] && method="--method $METHOD"
  freeze=""
  [ -n "$FREEZE" ] && freeze="--freeze $FREEZE"
  mkdir -p "$out"
  # Retomada: Só as condições que ainda não estão no summary.json (gravado a cada condição).
  # Cada condição é independente das outras (mesma semente por cliente), então o resultado
  # é o mesmo de uma rodada sem interrupção.
  todo=$("$PY" - "$out/summary.json" "$conds" <<'PYEOF'
import json, sys
try:
    done = json.load(open(sys.argv[1]))["conditions"]
except (OSError, ValueError, KeyError):
    done = {}
print(" ".join(c for c in sys.argv[2].split() if c not in done))
PYEOF
)
  if [ -z "$todo" ]; then
    echo "$out: Todas as condições já estão no resumo, pulando."
    return
  fi
  echo "== $out: $todo =="
  # `manual_<lista>` vira --extra-manual <lista> (D44).
  plain=""; extra=""
  for c in $todo; do
    case $c in
      manual_*) extra="$extra ${c#manual_}" ;;
      *) plain="$plain $c" ;;
    esac
  done
  [ -n "$extra" ] && extra="--extra-manual$extra"
  # shellcheck disable=SC2086
  "$PY" scripts/run_baseline.py --dataset "$base" --seed "$seed" --oversample 3 \
    --conditions $plain $extra $reference $final --jobs "$JOBS" --backend "$BACKEND" $method $freeze \
    --out "$out" >> "$out/run.log" 2>&1 || echo "$out: Falhou (ver $out/run.log)."
}
export -f run_one

for base in $BASES; do
  for seed in $SEEDS; do
    echo "$base $seed"
  done
done | xargs -P "$PARALLEL" -n 2 bash -c 'run_one "$0" "$1"'
"$PY" scripts/aggregate_seeds.py --root "$ROOT_OUT"
