"""Métricas pós-geração: Plausibilidade pelo vizinho mais próximo (D40) e MAD zero (D41).

Lê os `<condição>_cfs.csv` de rodadas do `run_baseline.py`, treina de novo o mesmo modelo
(para saber quais contrafactuais são válidos) e grava `posthoc.json` no diretório. Não gera
contrafactuais nem roda o detector. Uso:

    python scripts/run_posthoc.py results/seeds/*/seed*
    python scripts/run_posthoc.py --aggregate results/seeds results/seeds-torch

D40, vizinho mais próximo (independente da regra de pares do filtro):
- Distância de Gower ao vizinho mais próximo no treino: Contínuos divididos pela faixa do
  treino; categóricos 0 ou 1; média entre os atributos.
- Limiar: Percentil 95 da mesma distância para 1.000 pessoas reais do teste.
- `knn_out_frac`: Fração dos contrafactuais válidos acima do limiar.
- `has_actionable_knn`: Cliente com ao menos um contrafactual válido, acionável e abaixo do
  limiar.

D41, MAD zero (atributos contínuos com MAD zero no treino; o DiCE usa peso 1 neles):
- `madzero_change_frac`: Fração dos contrafactuais válidos que mudam um desses atributos.
- `has_actionable_plausible_no_madzero`: Métrica principal (D23) contando só contrafactuais
  que não mudam atributo de MAD zero.
- `madzero_jump_pct`: Mediana do salto, em percentis do treino, nas mudanças desses
  atributos.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diceproj.datasets import get_dataset  # noqa: E402
from diceproj.reference import REFERENCES  # noqa: E402
from diceproj.metrics import is_actionable  # noqa: E402
from diceproj.model import split_data, train_model  # noqa: E402
from diceproj.plausibility import PairPlausibility  # noqa: E402

KNN_QUANTILE = 0.95
KNN_REFERENCE_ROWS = 1000
MAIN_CONDITIONS = ["original", "manual", "manual_group_window", "detector", "detector_bk",
                   "age_only", "temporal", "temporal_nobk"]
JOBS = -1  # núcleos do vizinho mais próximo (--jobs)


class GowerSpace:
    """Codificação em que a distância L1 dividida pelo número de atributos é a de Gower."""

    def __init__(self, train: pd.DataFrame, ds):
        self.ds = ds
        self.lo = train[ds.continuous].min()
        self.span = (train[ds.continuous].max() - self.lo).replace(0, 1.0)
        self.levels = {f: sorted(train[f].astype(str).unique()) for f in ds.categorical}
        self.n_features = len(ds.features)

    def encode(self, df: pd.DataFrame) -> np.ndarray:
        parts = [((df[self.ds.continuous].astype(float) - self.lo) / self.span).to_numpy()]
        for f in self.ds.categorical:
            values = df[f].astype(str).to_numpy()
            # Meio ponto por coluna: Um categórico diferente soma 0,5 + 0,5 = 1 na L1
            parts.append(0.5 * (values[:, None] == np.array(self.levels[f])[None, :]))
        return np.hstack(parts)


def madzero_features(train: pd.DataFrame, continuous: list[str]) -> list[str]:
    return [f for f in continuous
            if float(np.median(np.abs(train[f] - train[f].median()))) == 0.0]


def run(path: Path) -> dict | None:
    summary_file = path / "summary.json"
    if not summary_file.exists():
        print(f"{path}: Sem summary.json, pulando.")
        return None
    summary = json.loads(summary_file.read_text())
    config = summary["config"]
    ds = get_dataset(config["dataset"])
    split = split_data(ds.load(), ds.outcome, seed=config["seed"])
    if config.get("backend", "sklearn") == "torch":
        from diceproj.model_torch import train_torch_model
        model, report, _ = train_torch_model(split, ds, seed=config["seed"])
    else:
        model, report = train_model(split, ds, seed=config["seed"])
    if report != summary["model"]:
        sys.exit(f"{path}: O modelo treinado ({report}) difere do registrado "
                 f"({summary['model']}).")

    reference = summary["reference"]
    train = split.train[ds.features]
    pairs = PairPlausibility(split.train, ds.categorical)
    space = GowerSpace(train, ds)
    nn = NearestNeighbors(n_neighbors=1, metric="manhattan", algorithm="brute", n_jobs=JOBS)
    nn.fit(space.encode(train))

    def knn_dist(df: pd.DataFrame) -> np.ndarray:
        return nn.kneighbors(space.encode(df))[0][:, 0] / space.n_features

    test = split.test[ds.features]
    sample = test.sample(n=min(KNN_REFERENCE_ROWS, len(test)), random_state=config["seed"])
    threshold = float(np.quantile(knn_dist(sample), KNN_QUANTILE))
    zero = madzero_features(train, ds.continuous)
    sorted_train = {f: np.sort(train[f].to_numpy(dtype=float)) for f in zero}

    def pct(f: str, x: float) -> float:
        return float(np.searchsorted(sorted_train[f], x, side="right")) / len(sorted_train[f])

    queries = pd.read_csv(path / "queries.csv").set_index("person")
    result = {"config": {"seed": config["seed"], "knn_quantile": KNN_QUANTILE,
                         "knn_reference_rows": len(sample), "knn_threshold": round(threshold, 5),
                         "madzero_features": zero},
              "conditions": {}}
    for name in summary["conditions"]:
        cf_file = path / f"{name}_cfs.csv"
        if not cf_file.exists():
            continue
        cfs = pd.read_csv(cf_file)
        n_clients = len(queries)
        if cfs.empty:
            result["conditions"][name] = {"n_clients": n_clients, "n_cfs": 0}
            continue
        # Mesma regra de `metrics.evaluate_one`: Sem duplicatas, só os aprovados pelo modelo
        cfs = cfs.drop_duplicates(subset=["person"] + ds.features).reset_index(drop=True)
        cfs = cfs[model.predict(cfs[ds.features]) == 1].reset_index(drop=True)
        dist = knn_dist(cfs[ds.features]) if len(cfs) else np.array([])
        rows = []
        for i, cf in cfs.iterrows():
            q = queries.loc[cf["person"]]
            changed_zero = [f for f in zero if abs(float(cf[f]) - float(q[f])) > 1e-6]
            rows.append({
                "person": cf["person"],
                "actionable": is_actionable(q, cf, reference, ds),
                # D50: A métrica principal com cada lista da base (ex.: lista do grupo)
                **{f"act_{n}": is_actionable(q, cf, ref, ds)
                   for n, ref in REFERENCES[ds.name].items()},
                "pair_ok": not pairs.is_implausible(q, cf),
                "knn_ok": bool(dist[i] <= threshold),
                "madzero": bool(changed_zero),
                "jumps": [abs(pct(f, float(cf[f])) - pct(f, float(q[f]))) for f in changed_zero],
            })
        r = pd.DataFrame(rows)
        if r.empty:
            result["conditions"][name] = {"n_clients": n_clients, "n_cfs": 0}
            continue
        per = r.groupby("person")
        main = per.apply(lambda g: bool((g.actionable & g.pair_ok).any()))
        knn = per.apply(lambda g: bool((g.actionable & g.knn_ok).any()))
        no_zero = per.apply(lambda g: bool((g.actionable & g.pair_ok & ~g.madzero).any()))
        jumps = [j for js in r["jumps"] for j in js]
        result["conditions"][name] = {
            "n_clients": n_clients, "n_cfs": int(len(r)),
            "has_actionable_plausible": round(float(main.sum()) / n_clients, 4),
            "has_actionable_knn": round(float(knn.sum()) / n_clients, 4),
            "knn_out_frac": round(float((~r.knn_ok).mean()), 4),
            "pair_ok_but_knn_out": round(float((r.pair_ok & ~r.knn_ok).mean()), 4),
            "madzero_change_frac": round(float(r.madzero.mean()), 4),
            "has_actionable_plausible_no_madzero": round(float(no_zero.sum()) / n_clients, 4),
            "madzero_jump_pct": round(float(np.median(jumps)), 4) if jumps else None,
            **{f"has_actionable_plausible_{n}": round(float(per.apply(
                lambda g, n=n: bool((g[f"act_{n}"] & g.pair_ok).any())).sum()) / n_clients, 4)
               for n in REFERENCES[ds.name]},
            **{f"has_actionable_knn_{n}": round(float(per.apply(
                lambda g, n=n: bool((g[f"act_{n}"] & g.knn_ok).any())).sum()) / n_clients, 4)
               for n in REFERENCES[ds.name]},
            **{f"has_actionable_plausible_no_madzero_{n}": round(float(per.apply(
                lambda g, n=n: bool((g[f"act_{n}"] & g.pair_ok & ~g.madzero).any())).sum())
                / n_clients, 4)
               for n in REFERENCES[ds.name]},
        }
    (path / "posthoc.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))
    return result


def aggregate(roots: list[str]) -> None:
    metrics = ["has_actionable_plausible", "has_actionable_knn", "knn_out_frac",
               "madzero_change_frac", "has_actionable_plausible_no_madzero"]
    for root in roots:
        for base_dir in sorted(Path(root).glob("*")):
            files = sorted(base_dir.glob("seed*/posthoc.json"))
            if not files:
                continue
            data = [json.loads(f.read_text())["conditions"] for f in files]
            table = {}
            for cond in MAIN_CONDITIONS:
                vals = [d[cond] for d in data if cond in d]
                table[cond] = {m: round(100 * float(np.mean([v.get(m) or 0 for v in vals])), 1)
                               for m in metrics}
            print(f"\n== {base_dir} ({len(files)} sementes, %, média) ==")
            print(pd.DataFrame(table).T.to_string())


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("paths", nargs="+", help="diretórios de rodada (ou raízes, com --aggregate)")
    p.add_argument("--jobs", type=int, default=-1, help="núcleos do vizinho mais próximo")
    p.add_argument("--aggregate", action="store_true",
                   help="só junta os posthoc.json já gravados, por base")
    args = p.parse_args()
    global JOBS
    JOBS = args.jobs
    if args.aggregate:
        aggregate(args.paths)
        return
    for raw in args.paths:
        result = run(Path(raw))
        if result is not None:
            print(f"\n== {raw} (limiar {result['config']['knn_threshold']}, "
                  f"MAD zero: {result['config']['madzero_features']}) ==")
            print(pd.DataFrame(result["conditions"]).T.to_string())


if __name__ == "__main__":
    main()
