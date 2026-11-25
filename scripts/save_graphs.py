"""Grafos do PC (arestas) por base e semente, para testes que precisam de quem liga a quem (D58).

As pontuações em `results/weights/scores/` guardam só a conectividade de cada atributo, não
as arestas. Este script refaz o PC e grava as arestas em `results/graphs/<base>_seed<k>.json`.

- Adult, German e COMPAS: PC completo (minutos). A conectividade tem de bater exatamente com
  a gravada; se não bater, o script para.
- Taiwan: PC só até a profundidade `--taiwan-depth` (padrão 5, alguns minutos por semente),
  porque o completo leva de 4 a 7,5 horas. É uma aproximação: O script compara a
  conectividade de cada atributo com a do PC completo (gravada) e diz se os atributos fixados
  pelo detector congelado mudariam.

Uso: python scripts/save_graphs.py [--bases ...] [--seeds ...] [--jobs 8]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from diceproj.datasets import get_dataset  # noqa: E402
from diceproj.detector import causal_graph, causal_scores  # noqa: E402
from diceproj.model import split_data  # noqa: E402
from weights_analysis import BASES, SEEDS, SCORES_DIR, graph_edges, norm_ranks  # noqa: E402

OUT = ROOT / "results" / "graphs"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--bases", nargs="+", default=BASES, choices=BASES)
    p.add_argument("--seeds", nargs="+", type=int, default=SEEDS)
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--taiwan-depth", type=int, default=5)
    args = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    summary = []
    for base in args.bases:
        ds = get_dataset(base)
        data = ds.load()
        depth = args.taiwan_depth if base == "taiwan" else None
        cont = [f for f in ds.continuous if f in ds.features]
        for seed in args.seeds:
            train = split_data(data, ds.outcome, seed=seed).train[ds.features].reset_index(drop=True)
            stats: list = []
            t0 = time.time()
            g = causal_graph(train, cont, stats=stats, n_jobs=args.jobs, max_depth=depth)
            secs = round(time.time() - t0, 1)
            conn = causal_scores(g)["connectivity"].to_numpy()
            p_ = len(ds.features)
            deg = pd.Series(np.rint(conn * (p_ - 1)).astype(int), index=ds.features)

            saved = pd.DataFrame(json.loads((SCORES_DIR / f"{base}_seed{seed}.json").read_text())
                                 ["scores"]).T.astype(float)
            full = pd.Series(np.rint(saved["connectivity"] * (p_ - 1)).astype(int), index=saved.index)
            diff = (deg - full.loc[ds.features])
            # Atributos fixados pelo congelado com a conectividade aproximada no lugar da completa.
            approx = saved.copy()
            approx["causal"] = conn
            approx.index = saved.index
            approx["causal"] = pd.Series(conn, index=ds.features).loc[saved.index]
            fixed_full = sorted(saved.index[saved["difficulty"] >= 0.6])
            d_approx = norm_ranks(approx).mean(axis=1)
            fixed_approx = sorted(d_approx.index[d_approx >= 0.6])
            row = {"base": base, "semente": seed, "profundidade_max": depth,
                   "segundos": secs, "arestas": int(deg.sum() // 2),
                   "arestas_completo": int(full.sum() // 2),
                   "atributos_com_grau_diferente": int((diff != 0).sum()),
                   "maior_diferenca_grau": int(diff.abs().max()),
                   "spearman_conectividade": round(float(deg.corr(full.loc[ds.features],
                                                                  method="spearman")), 4),
                   "fixos_iguais": fixed_full == fixed_approx}
            if depth is None and row["atributos_com_grau_diferente"]:
                raise SystemExit(f"{base} semente {seed}: PC completo não reproduz o gravado {row}")
            (OUT / f"{base}_seed{seed}.json").write_text(json.dumps({
                "config": {"dataset": base, "seed": seed, "max_depth": depth,
                           "completo": depth is None, "n_train": len(train)},
                "comparacao_com_completo": {**row, "diferenca_grau": diff[diff != 0].to_dict(),
                                            "fixos_completo": fixed_full,
                                            "fixos_aproximado": fixed_approx},
                "edges": graph_edges(g, ds.features), "pc_stats": stats,
            }, indent=2, ensure_ascii=False))
            summary.append(row)
            print(row, flush=True)
    pd.set_option("display.width", 250)
    print(pd.DataFrame(summary).to_string(index=False))


if __name__ == "__main__":
    main()
