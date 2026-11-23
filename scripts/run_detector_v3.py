"""EXPLORATÓRIO (D54): Lê `results/detector/<base>/scores_skeleton.json`, cujo arquivo do Adult
é de uma versão anterior ao congelamento; os números do artigo usam `results/weights/scores/`.

Avaliação pós-diagnóstico do Detector v3 (ranking nas 3 bases e geração com DiCE).

Compara o Detector v2 congelado (D26) com o Detector v3 (`src/diceproj/detector/v3.py`),
que corrige o viés de cardinalidade categórica (K/2), o desalinhamento de escala contínua
(3x MAD) e o sinal da previsibilidade condicional (1 - r_R²).

Uso:
    # 1. Comparar o ranking (AP, F1@0,6 e atributos fixados) em Adult, German e COMPAS:
    python scripts/run_detector_v3.py --only-ranking

    # 2. Rodar também a geração de contrafactuais com o DiCE no German Credit (semente 42):
    python scripts/run_detector_v3.py --dataset german
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score
from sklearn.neighbors import NearestNeighbors

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diceproj.datasets import get_dataset  # noqa: E402
from diceproj.model import split_data, train_model  # noqa: E402
from diceproj.reference import REFERENCES  # noqa: E402


def load_scores_v3(ds_name: str) -> pd.DataFrame:
    """Carrega `scores_skeleton.json` e aplica as correções matemáticas do Detector v3."""
    from diceproj.detector.v3 import score_features_v3

    saved = json.loads((ROOT / "results" / "detector" / ds_name / "scores_skeleton.json").read_text())
    pre = pd.DataFrame(saved["scores"]).T
    features = list(pre.index)
    if ds_name in ("adult", "german"):
        ds = get_dataset(ds_name)
        train = split_data(ds.load(), ds.outcome, seed=42).train[ds.features].reset_index(drop=True)
        cont = ds.continuous
    else:
        try:
            ds = get_dataset(ds_name)
            train = split_data(ds.load(), ds.outcome, seed=42).train[ds.features].reset_index(drop=True)
            cont = ds.continuous
        except Exception:
            train = None
            cont = ["age", "juv_fel_count", "juv_misd_count", "juv_other_count", "priors_count"]

    return score_features_v3(train, features, cont, precomputed=pre)


def evaluate_rankings() -> None:
    for ds_name in ["adult", "german", "compas"]:
        df = load_scores_v3(ds_name)
        ref = REFERENCES[ds_name]["consensus"]
        pos = set(ref["immutable"]) | set(ref.get("increase_only", []))
        y = np.array([f in pos for f in df.index], dtype=int)

        print(f"\n==================== {ds_name.upper()} (Consenso: {sorted(pos)}) ====================")
        cols = ["causal", "r2", "percentile_cost", "percentile_cost_v3",
                "difficulty", "difficulty_v3_equal", "difficulty_v3"]
        print(df[cols].sort_values("difficulty_v3", ascending=False).round(3).to_string())

        for label, col in [("Detector v2 (congelado)", "difficulty"),
                           ("Detector v3 (1/3 igual)", "difficulty_v3_equal"),
                           ("Detector v3 (0.4/0.4/0.2)", "difficulty_v3")]:
            ap = average_precision_score(y, df[col])
            fixed_06 = list(df.index[df[col] >= 0.6])
            ranking = list(df.sort_values(col, ascending=False).index)
            ranks = {f: ranking.index(f) + 1 for f in sorted(pos)}
            tp = len(set(fixed_06) & pos)
            prec = tp / len(fixed_06) if fixed_06 else 0.0
            rec = tp / len(pos) if pos else 0.0
            f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
            print(f"  {label:26s} -> AP = {ap:.3f} (aleatório {y.mean():.3f}) | "
                  f"F1@0.6 = {f1:.3f} (P={prec:.2f}, R={rec:.2f}) | "
                  f"Ranks = {ranks} | Fixos@0.6 = {fixed_06}")


def run_dice_comparison(ds_name: str = "german", seed: int = 42, n_clients: int = 100) -> None:
    from diceproj.detector.v3 import to_constraints_v3
    from diceproj.explain import Constraints, build_explainer, generate
    from diceproj.metrics import compute_mads, evaluate_one, is_actionable, summarize
    from diceproj.plausibility import PairPlausibility

    ds = get_dataset(ds_name)
    reference = REFERENCES[ds_name]["consensus"]
    df = ds.load()
    split = split_data(df, ds.outcome, seed=seed)
    model, model_report = train_model(split, ds, seed=seed)
    print(f"\nModelo {ds_name}:", model_report)

    denied = split.test[model.predict(split.test[ds.features]) == 0]
    queries = denied.sample(n=min(n_clients, len(denied)), random_state=seed).reset_index(drop=True)
    print(f"Clientes negados avaliados: {len(queries)} de {len(denied)}")

    mads = compute_mads(split.train, ds.continuous)
    mads_std = compute_mads(split.train, ds.continuous, zero_fallback="std")
    plausibility = PairPlausibility(split.train, ds.categorical)
    explainer = build_explainer(split.train, model, ds, method="genetic")

    scores = load_scores_v3(ds_name)
    scores = scores.loc[ds.features]

    conds = {
        "age_only": Constraints(features_to_vary=[f for f in ds.features if f != "age"]),
        "detector_v2": to_constraints_v3(scores, threshold=0.6, weight_scale=0.0,
                                         col="difficulty", use_std_fallback=False),
        "detector_v3_equal": to_constraints_v3(scores, threshold=0.6, weight_scale=0.0,
                                               col="difficulty_v3_equal", use_std_fallback=False),
        "detector_v3_w20": to_constraints_v3(scores, threshold=0.6, weight_scale=0.0,
                                             col="difficulty_v3", use_std_fallback=False),
        "detector_v3_w20_stdw": to_constraints_v3(scores, threshold=0.6, weight_scale=2.0,
                                                  col="difficulty_v3", use_std_fallback=True),
    }

    for cname, cons in conds.items():
        fixed = [f for f in ds.features if cons.features_to_vary != "all" and f not in cons.features_to_vary]
        print(f"  {cname:22s}: fixos ({len(fixed)}) = {fixed}")

    train_X = split.train[ds.features]
    lo = train_X[ds.continuous].min()
    span = (train_X[ds.continuous].max() - lo).replace(0, 1.0)
    levels = {f: sorted(train_X[f].astype(str).unique()) for f in ds.categorical}

    def gower_encode(df_in: pd.DataFrame) -> np.ndarray:
        parts = [((df_in[ds.continuous].astype(float) - lo) / span).to_numpy()]
        for f in ds.categorical:
            vals = df_in[f].astype(str).to_numpy()
            parts.append(0.5 * (vals[:, None] == np.array(levels[f])[None, :]))
        return np.hstack(parts)

    nn = NearestNeighbors(n_neighbors=1, metric="manhattan", algorithm="brute", n_jobs=-1)
    nn.fit(gower_encode(train_X))
    knn_dist = lambda d: nn.kneighbors(gower_encode(d))[0][:, 0] / len(ds.features)  # noqa: E731
    sample_test = split.test[ds.features].sample(n=min(1000, len(split.test)), random_state=seed)
    knn_thresh = float(np.quantile(knn_dist(sample_test), 0.95))
    madzero_feats = [f for f in ds.continuous
                     if float(np.median(np.abs(train_X[f] - train_X[f].median()))) == 0.0]

    for oversample in [3, 1]:
        print(f"\n================ {ds_name.upper()} (seed={seed}, oversample={oversample}) ================")
        per_client = {}
        summary_rows = {}
        for cname, cons in conds.items():
            t0 = time.time()
            cf_sets = generate(
                explainer, queries, cons, ds.features, total_cfs=4, seed=seed,
                train=split.train, plausibility=plausibility if oversample > 1 else None,
                oversample=oversample, n_jobs=-1
            )
            elapsed = time.time() - t0
            rows, knn_hits, nomadz_hits = [], [], []
            for i, cfs in enumerate(cf_sets):
                q = queries.iloc[i]
                m = evaluate_one(q, cfs, model, 4, mads, reference, ds,
                                 mads_std=mads_std, plausibility=plausibility)
                rows.append(m)
                if cfs is not None and len(cfs):
                    valid = cfs.drop_duplicates(subset=ds.features).reset_index(drop=True)
                    valid = valid[model.predict(valid[ds.features]) == 1].reset_index(drop=True)
                    if len(valid):
                        dists = knn_dist(valid[ds.features])
                        acts = [is_actionable(q, r, reference, ds) for _, r in valid.iterrows()]
                        plaus = [not plausibility.is_implausible(q, r) for _, r in valid.iterrows()]
                        knns = [bool(d <= knn_thresh) for d in dists]
                        madz = [any(abs(float(r[f]) - float(q[f])) > 1e-6 for f in madzero_feats)
                                for _, r in valid.iterrows()]
                        knn_hits.append(int(any(a and k for a, k in zip(acts, knns))))
                        nomadz_hits.append(int(any(a and p and not mz for a, p, mz in zip(acts, plaus, madz))))
                    else:
                        knn_hits.append(0)
                        nomadz_hits.append(0)
                else:
                    knn_hits.append(0)
                    nomadz_hits.append(0)

            df_res = pd.DataFrame(rows)
            agg = summarize(df_res)
            agg["has_actionable_knn"] = round(float(np.mean(knn_hits)), 4)
            agg["has_actionable_no_madzero"] = round(float(np.mean(nomadz_hits)), 4)
            agg["seconds"] = round(elapsed, 1)
            per_client[cname] = df_res["has_actionable_plausible"].to_numpy()
            summary_rows[cname] = {
                "Principal (%)": round(100 * agg["has_actionable_plausible"], 1),
                "k-NN (%)": round(100 * agg["has_actionable_knn"], 1),
                "Sem MAD=0 (%)": round(100 * agg["has_actionable_no_madzero"], 1),
                "CFs acionáveis (%)": round(100 * agg["actionable_frac"], 1),
                "Validade": round(agg["validity"], 3),
                "Prox. Cont (std)": round(agg["proximity_cont_std"], 3),
                "Prox. Cat": round(agg["proximity_cat"], 3),
                "Esparsidade": round(agg["sparsity"], 2),
                "Tempo (s)": agg["seconds"],
            }
        print(pd.DataFrame(summary_rows).T.to_string())
        for cname in ["detector_v2", "detector_v3_equal", "detector_v3_w20", "detector_v3_w20_stdw"]:
            a = per_client[cname]
            b = per_client["age_only"]
            only_a = int(((a == 1) & (b == 0)).sum())
            only_b = int(((a == 0) & (b == 1)).sum())
            print(f"  Pareado {cname:22s} vs age_only: só detector={only_a}, só age_only={only_b}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--dataset", default="german", choices=["german", "adult", "compas"])
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--n", type=int, default=100)
    p.add_argument("--only-ranking", action="store_true",
                   help="Roda apenas a avaliação de ranking nas 3 bases (instantâneo)")
    args = p.parse_args()
    evaluate_rankings()
    if not args.only_ranking:
        run_dice_comparison(ds_name=args.dataset, seed=args.seed, n_clients=args.n)


if __name__ == "__main__":
    main()
