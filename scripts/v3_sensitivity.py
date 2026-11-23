"""Detector v3: Ablação das três correções e sensibilidade às constantes (D55, exploratório).

Pergunta: O v3 merece um teste registrado na base de Taiwan? Para isso, o ganho no Adult
(base de desenvolvimento) precisa vir de correções com fundamento e não depender de
constantes escolhidas no ponto exato. A Taiwan não é usada aqui, para continuar limpa.

Correções do v3 (`src/diceproj/detector/v3.py`):
  1. Cardinalidade: Frequência da alternativa multiplicada por K/2 nos categóricos.
  2. Escala: Custo dos contínuos multiplicado por `cont_scale` (3 no v3).
  3. R² invertido: Usa 1 - posto do R².

Saída: `results/v3/sensitivity.json` e tabelas no terminal. Usa as pontuações de grafo e R²
salvas em `results/weights/scores/` (5 sementes) e recalcula só o custo.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from diceproj.datasets import get_dataset  # noqa: E402
from diceproj.detector import percentile_cost  # noqa: E402
from diceproj.detector.v3 import percentile_cost_v3  # noqa: E402
from diceproj.model import split_data  # noqa: E402
from diceproj.reference import REFERENCES  # noqa: E402  (só avaliação)
from weights_analysis import SEEDS, ap, grid, load_scores  # noqa: E402

BASES = ["adult", "german", "compas"]  # German e COMPAS: Já usadas no desenho do v3
OUT = ROOT / "results" / "v3"


def norm_rank(s: pd.Series) -> pd.Series:
    r = s.rank(pct=True, method="average")
    return (r - r.min()) / (r.max() - r.min())


def cost(train, cont, card: bool, scale: float) -> pd.Series:
    """Custo com ou sem a correção de cardinalidade, e com o fator de escala nos contínuos."""
    if card:
        c = percentile_cost_v3(train, cont, cont_scale=1.0)
    else:
        c = percentile_cost(train, cont).copy()
    for f in cont:
        c[f] = min(1.0, scale * float(c[f]))
    return c


def difficulty(sc: pd.DataFrame, c: pd.Series, invert_r2: bool, w=(1 / 3, 1 / 3, 1 / 3)):
    r2 = norm_rank(sc["r2"])
    return (w[0] * norm_rank(sc["causal"]) + w[1] * norm_rank(c.loc[sc.index])
            + w[2] * ((1 - r2) if invert_r2 else r2))


def main() -> None:
    rows, wrows = [], []
    for base in BASES:
        ds = get_dataset(base)
        data = ds.load()
        ref = REFERENCES[base]["consensus"]
        target = set(ref["immutable"]) | set(ref.get("increase_only", []))
        for seed in SEEDS:
            sc = load_scores(base, seed, False, 1).astype(float)
            tr = split_data(data, ds.outcome, seed=seed).train[ds.features].reset_index(drop=True)
            cont = [f for f in ds.continuous if f in ds.features]
            costs = {}
            for card, scale in itertools.product([False, True], [1, 1.5, 2, 2.5, 2.73, 3, 4, 6, 10]):
                costs[(card, scale)] = cost(tr, cont, card, scale)
            for (card, scale), c in costs.items():
                for inv in [False, True]:
                    d = difficulty(sc, c, inv)
                    fixed = set(d.index[d >= 0.6])
                    rows.append({"base": base, "semente": seed, "cardinalidade": card,
                                 "escala": scale, "r2_invertido": inv,
                                 "ap": ap(d, ref), "acerta_fixos": fixed == target,
                                 "fixos": ",".join(sorted(fixed))})
            # Pesos: v3 completo (K/2, escala 3, R² invertido), grade de 0,1.
            c = costs[(True, 3)]
            for w in grid():
                d = difficulty(sc, c, True, w)
                fixed = set(d.index[d >= 0.6])
                wrows.append({"base": base, "semente": seed, "w": w, "ap": ap(d, ref),
                              "acerta_fixos": fixed == target})
    df, wdf = pd.DataFrame(rows), pd.DataFrame(wrows)
    pd.set_option("display.width", 250)

    abl = df[df.escala.isin([1, 3])]
    abl = abl.assign(config=abl.apply(lambda r: "+".join(
        [n for n, on in [("K/2", r.cardinalidade), ("escala3", r.escala == 3),
                         ("R2inv", r.r2_invertido)] if on]) or "congelado", axis=1))
    t_abl = (abl.groupby(["base", "config"])
             .agg(ap=("ap", "mean"), acerta_fixos=("acerta_fixos", "sum")).round(3).unstack(0))
    print("\nAblação (AP média de 5 sementes; acerta_fixos = sementes em que o limiar 0,6 fixa "
          "exatamente o consenso)")
    print(t_abl.to_string())

    sens = df[df.cardinalidade & df.r2_invertido]
    t_sens = (sens.groupby(["base", "escala"])
              .agg(ap=("ap", "mean"), acerta_fixos=("acerta_fixos", "sum")).round(3).unstack(0))
    print("\nSensibilidade ao fator de escala (com K/2 e R² invertido)")
    print(t_sens.to_string())

    wm = wdf.groupby(["base", "w"]).agg(ap=("ap", "mean"), acerta=("acerta_fixos", "sum")).reset_index()
    t_w = wm.groupby("base").agg(
        pesos=("w", "size"), ap_1=("ap", lambda s: int((s >= 0.999).sum())),
        acerta_5=("acerta", lambda s: int((s == 5).sum())), ap_mediana=("ap", "median"))
    print("\nPesos (v3 completo, 66 combinações): Quantas dão AP 1 e quantas acertam os fixos nas 5 sementes")
    print(t_w.to_string())

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "sensitivity.json").write_text(json.dumps({
        "ablacao": json.loads(t_abl.to_json()), "escala": json.loads(t_sens.to_json()),
        "pesos": json.loads(t_w.to_json()),
        "fixos_adult_v3": sorted(set(df[(df.base == "adult") & df.cardinalidade & (df.escala == 3)
                                        & df.r2_invertido].fixos)),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
