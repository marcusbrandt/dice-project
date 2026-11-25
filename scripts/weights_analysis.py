"""Pesos das três pontuações do detector: Análise exploratória de ranking (sem DiCE).

O detector congelado (D26) usa a média simples dos postos normalizados das três
pontuações (grafo, R², custo por percentil). Aqui testamos uma grade de pesos e medimos a
precisão média (AP) do ranking contra cada lista de referência, em cada base e semente.

Esquemas comparados (AP média das sementes):
- `congelado`: Pesos iguais (1/3), o detector avaliado no artigo.
- `so_grafo`, `so_r2`, `so_custo`: Uma pontuação sozinha.
- `escolhido_adult`: Melhor peso na lista principal do Adult (base de desenvolvimento),
  aplicado às outras bases.
- `deixa_uma_fora`: Para cada base, o peso com maior AP média nas listas principais das
  outras bases.
- `oraculo`: Melhor peso escolhido olhando a própria lista. É um limite superior otimista,
  não um detector: Usa a resposta para escolher.

As listas entram só como avaliação; nada aqui altera o detector congelado.

Uso:
    python scripts/weights_analysis.py                 # Adult, German e COMPAS (minutos)
    python scripts/weights_analysis.py --bases taiwan  # calcula as da Taiwan (horas)
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diceproj.datasets import get_dataset  # noqa: E402
from diceproj.detector import SCORES, score_features  # noqa: E402
from diceproj.model import split_data  # noqa: E402
from diceproj.reference import REFERENCES  # noqa: E402  (só avaliação)

BASES = ["adult", "german", "compas", "taiwan"]
MAIN = {"adult": "consensus", "german": "consensus", "compas": "consensus", "taiwan": "group"}
SEEDS = [42, 1, 2, 3, 4]
STEP = 0.1
OUT = ROOT / "results" / "weights"
SCORES_DIR = OUT / "scores"
KEY = ["w_grafo", "w_r2", "w_custo"]
EQUAL = (1 / 3, 1 / 3, 1 / 3)
SINGLES = {"so_grafo": (1.0, 0.0, 0.0), "so_r2": (0.0, 1.0, 0.0), "so_custo": (0.0, 0.0, 1.0)}


def grid(step: float = STEP) -> list[tuple[float, float, float]]:
    n = round(1 / step)
    return [(a / n, b / n, (n - a - b) / n)
            for a, b in itertools.product(range(n + 1), repeat=2) if a + b <= n]


def norm_ranks(scores: pd.DataFrame) -> pd.DataFrame:
    """Mesma normalização do detector: Posto percentual, depois min-max por pontuação."""
    r = scores[SCORES].astype(float).rank(pct=True, method="average")
    return (r - r.min()) / (r.max() - r.min())


def ap(difficulty: pd.Series, ref: dict) -> float | None:
    universe = [f for f in difficulty.index if f in ref.get("judged", difficulty.index)]
    positives = set(ref["immutable"]) | set(ref.get("increase_only", []))
    y = np.array([f in positives for f in universe], dtype=int)
    if not y.sum():
        return None
    # Arredonda para empates exatos continuarem empates: Somas em ordens diferentes geram
    # ruído de 1e-16 que desempata ao acaso (ex.: raça e ocupação no Adult, semente 42).
    return float(average_precision_score(y, difficulty.loc[universe].to_numpy().round(10)))


def chance(features, ref: dict) -> float:
    universe = [f for f in features if f in ref.get("judged", features)]
    positives = set(ref["immutable"]) | set(ref.get("increase_only", []))
    return sum(f in positives for f in universe) / len(universe)


def graph_edges(graph: np.ndarray, names: list[str]) -> dict:
    """Arestas do grafo do PC: Esqueleto e, após a orientação, orientadas e não orientadas."""
    d = (graph == -1) & (graph.T == 1)  # d[i, j]: i -> j
    u = np.triu((graph == -1) & (graph.T == -1))
    sk = np.triu((graph != 0) | (graph.T != 0), k=1)
    pairs = lambda m: [[names[i], names[j]] for i, j in zip(*np.nonzero(m))]
    return {"skeleton": pairs(sk), "directed": pairs(d), "undirected": pairs(u)}


def compute_scores(base: str, seed: int, n_jobs: int) -> pd.DataFrame:
    """Pontuações do detector congelado (modo `skeleton`) no treino da base e semente."""
    ds = get_dataset(base)
    train = split_data(ds.load(), ds.outcome, seed=seed).train[ds.features].reset_index(drop=True)
    t0 = time.time()
    cache: dict = {}
    scores = score_features(train, ds.features, ds.continuous, seed=seed,
                            causal_mode="skeleton", cache=cache, n_jobs=n_jobs)
    SCORES_DIR.mkdir(parents=True, exist_ok=True)
    cols = ["connectivity", "causal", "r2", "percentile_cost", "difficulty"]
    (SCORES_DIR / f"{base}_seed{seed}.json").write_text(json.dumps({
        "config": {"dataset": base, "seed": seed, "mode": "skeleton", "n_train": len(train)},
        "seconds": round(time.time() - t0, 1),
        "fixed": list(scores.index[scores["difficulty"] >= 0.6]),
        "scores": scores[cols].to_dict("index"),
        "pc_stats": cache.get("pc_stats", {}),
        "edges": graph_edges(cache["graph"]["skeleton"], ds.features),  # D58
    }, indent=2, ensure_ascii=False))
    print(f"{base} semente {seed}: {time.time() - t0:.0f} s", flush=True)
    return scores


def load_scores(base: str, seed: int, compute: bool, n_jobs: int) -> pd.DataFrame | None:
    f = SCORES_DIR / f"{base}_seed{seed}.json"
    if f.exists():
        return pd.DataFrame(json.loads(f.read_text())["scores"]).T
    return compute_scores(base, seed, n_jobs) if compute else None


def best(table: pd.DataFrame) -> tuple:
    """Maior AP; no empate, o peso mais perto de pesos iguais."""
    t = table.assign(dist=((table[KEY] - 1 / 3) ** 2).sum(axis=1))
    return tuple(t.sort_values(["ap", "dist"], ascending=[False, True]).iloc[0][KEY])


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--bases", nargs="+", default=["adult", "german", "compas"], choices=BASES,
                   help="bases cujas pontuações podem ser calculadas agora (Taiwan: horas)")
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--seeds", nargs="+", type=int, default=SEEDS,
                   help="sementes a calcular agora (as já salvas são sempre lidas)")
    args = p.parse_args()

    W = grid()
    rows, features = [], {}
    for base in BASES:
        for seed in SEEDS:
            s = load_scores(base, seed, base in args.bases and seed in args.seeds, args.jobs)
            if s is None:
                continue
            nr = norm_ranks(s)
            # Pesos iguais reproduzem a dificuldade do detector congelado.
            assert np.allclose(nr.mean(axis=1), s["difficulty"].astype(float), atol=1e-9), base
            features[base] = list(s.index)
            for ref_name, ref in REFERENCES[base].items():
                for w in W:
                    v = ap((nr * np.array(w)).sum(axis=1), ref)
                    if v is not None:
                        rows.append({"base": base, "semente": seed, "lista": ref_name,
                                     **dict(zip(KEY, w)), "ap": v})
    df = pd.DataFrame(rows)
    # AP média das sementes, por base, lista e peso.
    mean = df.groupby(["base", "lista", *KEY]).ap.mean().reset_index()
    n_seeds = df.groupby("base").semente.nunique().to_dict()
    main_mean = mean[mean.apply(lambda r: r.lista == MAIN[r.base], axis=1)]

    def at(base, lista, w):
        m = mean[(mean.base == base) & (mean.lista == lista)
                 & np.isclose(mean.w_grafo, w[0]) & np.isclose(mean.w_r2, w[1])]
        return round(float(m.ap.iloc[0]), 3)

    def at_equal(base, lista):  # pesos iguais não estão na grade de 0,1
        sub = df[(df.base == base) & (df.lista == lista)]
        vals = []
        for seed in sub.semente.unique():
            s = load_scores(base, seed, False, 1)
            vals.append(ap(norm_ranks(s).mean(axis=1), REFERENCES[base][lista]))
        return round(float(np.mean(vals)), 3)

    w_adult = best(main_mean[main_mean.base == "adult"]) if "adult" in n_seeds else None
    summary = []
    for base in n_seeds:
        others = main_mean[main_mean.base != base].groupby(KEY).ap.mean().reset_index()
        w_loo = best(others) if len(others) else None
        for lista in REFERENCES[base]:
            sub = mean[(mean.base == base) & (mean.lista == lista)]
            if sub.empty:
                continue
            summary.append({
                "base": base, "lista": lista, "principal": lista == MAIN[base],
                "sementes": n_seeds[base],
                "aleatorio": round(chance(features[base], REFERENCES[base][lista]), 3),
                "congelado": at_equal(base, lista),
                **{k: at(base, lista, w) for k, w in SINGLES.items()},
                "escolhido_adult": at(base, lista, w_adult) if w_adult else None,
                "deixa_uma_fora": at(base, lista, w_loo) if w_loo else None,
                "peso_deixa_uma_fora": w_loo,
                "oraculo": round(float(sub.ap.max()), 3), "peso_oraculo": best(sub),
            })
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps({
        "grade": STEP, "n_pesos": len(W), "ordem_pesos": KEY,
        "peso_escolhido_adult": w_adult, "linhas": summary}, indent=2, ensure_ascii=False))
    pd.set_option("display.width", 250)
    print(f"Peso escolhido no Adult (grafo, R², custo): {w_adult}")
    print(pd.DataFrame(summary).to_string(index=False))


if __name__ == "__main__":
    main()
