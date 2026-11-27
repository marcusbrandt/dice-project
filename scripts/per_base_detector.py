"""Detector treinado em cada base, deixando um atributo de fora (sugestão do professor, D59).

O professor sugeriu treinar o detector junto com o modelo, um para cada base. Treinar exige
rótulos, e os únicos que temos são as listas de referência. Para não avaliar com os mesmos
rótulos usados no treino, cada atributo é pontuado com os pesos escolhidos sem ele:

1. Para o atributo j, escolhe na grade de pesos (passo 0,1, 66 combinações) o peso com
   maior AP nos outros atributos da mesma base e semente (empate: o mais perto de pesos
   iguais, como em `weights_analysis.best`).
2. A dificuldade de j é a média ponderada dos postos normalizados de j com esse peso.
3. A AP do ranking montado assim é comparada com a do congelado, a do acaso e a do treino
   com todos os atributos (o "oráculo", que vê a resposta).

Também calcula a versão "um detector para todas as bases" (deixa uma base de fora), que já
está em `results/weights/summary.json`, para a tabela ficar completa.

É uma análise exploratória: Usa as listas para escolher os pesos, o que o detector congelado
não faz. Lê as pontuações de `results/weights/scores/` (nada é recalculado).

Uso: python scripts/per_base_detector.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from diceproj.reference import REFERENCES  # noqa: E402  (só avaliação e treino supervisionado)
from weights_analysis import (KEY, MAIN, SEEDS, OUT, ap, best, chance, grid,  # noqa: E402
                              load_scores, norm_ranks)

# Listas avaliadas: A principal de cada base e, na base de Taiwan, também a janela móvel
# (na lista do grupo da Taiwan, 21 de 23 atributos são positivos e o acaso já dá 0,91).
LISTS = {"adult": ["consensus"], "german": ["consensus"], "compas": ["consensus"],
         "taiwan": ["group", "group_window"]}


def labels(features: list[str], ref: dict) -> tuple[list[str], set[str]]:
    universe = [f for f in features if f in ref.get("judged", features)]
    return universe, set(ref["immutable"]) | set(ref.get("increase_only", []))


def best_weight(nr: pd.DataFrame, ref: dict, W: list) -> tuple:
    """Peso com maior AP nos atributos de `nr` (os de treino)."""
    rows = []
    for w in W:
        v = ap((nr * np.array(w)).sum(axis=1), ref)
        rows.append({**dict(zip(KEY, w)), "ap": -1.0 if v is None else v})
    return best(pd.DataFrame(rows))


def loo_feature(nr: pd.DataFrame, ref: dict, W: list) -> tuple[pd.Series, dict]:
    """Dificuldade de cada atributo com o peso escolhido sem ele."""
    universe, _ = labels(list(nr.index), ref)
    diff, chosen = {}, {}
    for f in universe:
        w = best_weight(nr.drop(index=f), ref, W)
        diff[f] = float((nr.loc[f] * np.array(w)).sum())
        chosen[f] = [round(x, 1) for x in w]
    return pd.Series(diff), chosen


def main() -> None:
    W = grid()
    rows, weights_used = [], {}
    for base, lists in LISTS.items():
        for seed in SEEDS:
            s = load_scores(base, seed, compute=False, n_jobs=1)
            if s is None:
                continue
            nr = norm_ranks(s)
            for lst in lists:
                ref = REFERENCES[base][lst]
                loo, chosen = loo_feature(nr, ref, W)
                w_all = best_weight(nr, ref, W)
                rows.append({
                    "base": base, "lista": lst, "semente": seed,
                    "acaso": chance(list(nr.index), ref),
                    "congelado": ap(nr.mean(axis=1), ref),
                    "por_base_deixa_um_atributo": ap(loo, ref),
                    "oraculo": ap((nr * np.array(w_all)).sum(axis=1), ref),
                    "pesos_distintos": len({tuple(v) for v in chosen.values()}),
                })
                weights_used[f"{base}/{lst}/{seed}"] = {
                    "peso_com_todos": [round(x, 1) for x in w_all], "sem_cada_atributo": chosen}
    df = pd.DataFrame(rows)
    mean = df.groupby(["base", "lista"], sort=False).mean(numeric_only=True).drop(columns="semente")
    wins = (df.por_base_deixa_um_atributo > df.congelado).groupby([df.base, df.lista],
                                                                    sort=False).sum()
    mean["vence_congelado"] = wins.astype(int)

    # Um detector para todas as bases (deixa a base de fora), de summary.json.
    summ = json.loads((OUT / "summary.json").read_text())
    other = {(r["base"], r["lista"]): r["deixa_uma_fora"] for r in summ["linhas"]}
    mean["todas_deixa_uma_base"] = [other.get(i) for i in mean.index]
    mean = mean[["acaso", "congelado", "todas_deixa_uma_base", "por_base_deixa_um_atributo",
                 "oraculo", "vence_congelado", "pesos_distintos"]].round(3)

    pd.set_option("display.width", 200)
    print(mean.to_string())
    (OUT / "per_base.json").write_text(json.dumps({
        "descricao": "AP média de 5 sementes; por_base_deixa_um_atributo: pesos escolhidos "
                     "na própria base sem o atributo avaliado (D59)",
        "media": json.loads(mean.reset_index().to_json(orient="records")),
        "por_semente": json.loads(df.to_json(orient="records")),
        "pesos": weights_used}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
