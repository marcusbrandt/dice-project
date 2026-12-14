"""Detector: Pontuações por atributo e avaliação contra as listas de referência.

Para cada modo da pontuação causal, roda o detector no treino (mesma divisão e
semente do baseline) e compara a lista de atributos difíceis com cada lista de
`reference.py`:

- Positivos da referência: `immutable` + `increase_only` (os dois são "difícil de
  mudar"). Se a lista tem `judged`, só esses atributos entram na conta: Um
  atributo que os especialistas não julgaram não é contado como negativo.
- Precisão e recall para limiares de 0 a 1, e precisão média (average precision),
  que não depende de limiar.

Protocolo (D11 em DECISOES.md): O Adult é a base de desenvolvimento. O German
Credit é a base de teste e só roda com `--final`, uma única vez, com o detector
congelado.

Saída em `results/detector/<base>/` (JSON versionados):
- `scores_<modo>.json`: Pontuações e atributos fixos no limiar padrão.
- `graph_<modo>.json`: Arestas do grafo do PC.
- `evaluation.json`: Precisão, recall e precisão média por modo e lista.

Uso:
    python scripts/run_detector.py --dataset adult
    python scripts/run_detector.py --dataset german --final
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from sklearn.metrics import average_precision_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diceproj.datasets import DATASETS, get_dataset  # noqa: E402
from diceproj.detector import CAUSAL_MODES, SCORES, causal_graph, score_features, to_constraints  # noqa: E402
from diceproj.model import split_data  # noqa: E402
from diceproj.reference import REFERENCES  # noqa: E402  (só avaliação, nunca no detector)

TEST_DATASETS = ["german", "compas"]  # D11 e D24
THRESHOLDS = [round(x, 2) for x in np.arange(0.0, 1.0001, 0.05)]
SCORE_COLS = ["parents", "children", "undirected", "exogeneity", "descendants",
              "connectivity", "causal", "r2", "percentile_cost", "difficulty"]


def evaluate(scores, reference: dict, features: list[str]) -> dict:
    universe = [f for f in features if f in reference.get("judged", features)]
    positives = set(reference["immutable"]) | set(reference.get("increase_only", []))
    y = np.array([f in positives for f in universe], dtype=int)
    s = scores.loc[universe, "difficulty"].to_numpy()
    curve = []
    for t in THRESHOLDS:
        pred = s >= t
        tp = int((pred & (y == 1)).sum())
        curve.append({"threshold": t, "n_fixed": int(pred.sum()), "tp": tp,
                      "precision": round(tp / pred.sum(), 4) if pred.sum() else None,
                      "recall": round(tp / y.sum(), 4) if y.sum() else None})
    ranking = list(scores.loc[universe].sort_values("difficulty", ascending=False).index)
    # Regra de escolha do limiar (D18): Maior F1; no empate, o limiar mais alto.
    f1 = [(2 * c["precision"] * c["recall"] / (c["precision"] + c["recall"])
           if c["precision"] and c["recall"] else 0.0, c["threshold"]) for c in curve]
    best = max(f1)
    return {
        "n_features": len(universe), "positives": sorted(positives),
        "best_f1": round(best[0], 4), "best_f1_threshold": best[1],
        "average_precision": round(float(average_precision_score(y, s)), 4) if y.sum() else None,
        "baseline_ap": round(float(y.mean()), 4),  # precisão média de uma ordem aleatória
        "positive_ranks": {f: ranking.index(f) + 1 for f in sorted(positives) if f in ranking},
        "curve": curve,
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", default="adult", choices=list(DATASETS))
    p.add_argument("--modes", nargs="+", default=CAUSAL_MODES, choices=CAUSAL_MODES)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--threshold", type=float, default=0.6, help="congelado, D26")
    p.add_argument("--components", nargs="+", default=SCORES, choices=SCORES)
    p.add_argument("--out", default=None, help="padrão: results/detector/<base>")
    p.add_argument("--final", action="store_true", help="avaliação única na base de teste (D11)")
    args = p.parse_args()
    if args.dataset in TEST_DATASETS and not args.final:
        p.error(f"{args.dataset} é base de teste do detector (D11, D24); use --final.")

    ds = get_dataset(args.dataset)
    out = Path(args.out) if args.out else ROOT / "results" / "detector" / ds.name
    out.mkdir(parents=True, exist_ok=True)
    train = split_data(ds.load(), ds.outcome, seed=args.seed).train[ds.features].reset_index(drop=True)

    evaluation = {"config": {**vars(args), "n_train": len(train)}, "modes": {}}
    for mode in args.modes:
        t0 = time.time()
        roots = ds.background_roots if mode == "background" else None
        scores = score_features(train, ds.features, ds.continuous, seed=args.seed,
                                causal_mode=mode, roots=roots, components=args.components)
        cons = to_constraints(scores, threshold=args.threshold)
        fixed = [f for f in ds.features if f not in cons.features_to_vary]
        g = causal_graph(train, ds.continuous, roots=roots)
        f = ds.features
        edges = {
            "directed": [[f[i], f[j]] for i, j in zip(*np.nonzero((g == -1) & (g.T == 1)))],
            "undirected": [[f[i], f[j]] for i, j in zip(*np.nonzero(np.triu((g == -1) & (g.T == -1))))],
        }
        (out / f"scores_{mode}.json").write_text(json.dumps({
            "config": {**vars(args), "mode": mode, "roots": roots},
            "seconds": round(time.time() - t0, 1), "fixed": fixed,
            "scores": scores[SCORE_COLS].round(4).to_dict("index"),
        }, indent=2, ensure_ascii=False))
        (out / f"graph_{mode}.json").write_text(json.dumps(edges, indent=2, ensure_ascii=False))

        evaluation["modes"][mode] = {"fixed": fixed, "references": {
            name: evaluate(scores, ref, ds.features) for name, ref in REFERENCES[ds.name].items()}}
        print(f"\n== {mode} ==")
        print(scores[["causal", "r2", "percentile_cost", "difficulty"]].round(3).to_string())
        print(f"Fixos (limiar {args.threshold}): {fixed}")
        for name, ev in evaluation["modes"][mode]["references"].items():
            print(f"  {name}: AP = {ev['average_precision']} (aleatório {ev['baseline_ap']}), "
                  f"melhor F1 = {ev['best_f1']} no limiar {ev['best_f1_threshold']}, "
                  f"posições dos positivos = {ev['positive_ranks']}")

    (out / "evaluation.json").write_text(json.dumps(evaluation, indent=2, ensure_ascii=False))
    print(f"\nResultados em {out}")


if __name__ == "__main__":
    main()
