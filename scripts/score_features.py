"""Pontuações do detector de atributos difíceis de mudar, por base.

Roda só o detector (sem DiCE) no conjunto de treino, com a mesma divisão e
semente do baseline, e salva:

- `results/detector/<base>/scores.json`: Pontuações por atributo (versionado).
- `results/detector/<base>/graph_edges.json`: Arestas do grafo do PC (versionado).

Uso:
    python scripts/score_features.py --dataset german
    python scripts/score_features.py --dataset adult
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diceproj.datasets import DATASETS, get_dataset  # noqa: E402
from diceproj.detector import causal_graph, score_features, to_constraints  # noqa: E402
from diceproj.model import split_data  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", default="german", choices=list(DATASETS))
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--threshold", type=float, default=0.7)
    args = p.parse_args()

    ds = get_dataset(args.dataset)
    out = ROOT / "results" / "detector" / ds.name
    out.mkdir(parents=True, exist_ok=True)
    split = split_data(ds.load(), ds.outcome, seed=args.seed)
    train = split.train[ds.features]

    t0 = time.time()
    scores = score_features(train, ds.features, ds.continuous, seed=args.seed)
    cons = to_constraints(scores, threshold=args.threshold)
    elapsed = round(time.time() - t0, 1)

    g = causal_graph(train.reset_index(drop=True), ds.continuous)
    f = ds.features
    edges = {
        "directed": [[f[i], f[j]] for i, j in zip(*np.nonzero((g == -1) & (g.T == 1)))],
        "undirected": [[f[i], f[j]] for i, j in zip(*np.nonzero(np.triu((g == -1) & (g.T == -1))))],
    }

    cols = ["parents", "children", "undirected", "exogeneity", "descendants",
            "causal", "r2", "percentile_cost", "difficulty"]
    result = {
        "config": {**vars(args), "n_train": len(train)},
        "seconds": elapsed,
        "fixed": [x for x in ds.features if x not in cons.features_to_vary],
        "scores": scores[cols].round(4).to_dict("index"),
    }
    (out / "scores.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))
    (out / "graph_edges.json").write_text(json.dumps(edges, indent=2, ensure_ascii=False))
    print(scores[["causal", "r2", "percentile_cost", "difficulty"]].round(3).to_string())
    print(f"\nFixos com limiar {args.threshold}: {result['fixed']}  ({elapsed}s)")


if __name__ == "__main__":
    main()
