"""Semana 1: Baseline do DiCE no German Credit.

Treina o modelo, escolhe clientes negados do conjunto de teste e gera
contrafactuais em duas condições:

- `original`: DiCE sem restrições (o baseline da Modalidade A).
- `manual`: DiCE com as restrições da lista de referência, escritas à mão.
  Serve de teto de comparação para o detector automático (semana 4).

Uso:
    python scripts/run_baseline.py --n 50 --k 4 --method genetic
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diceproj.data import FEATURES, age_group, load_german_credit, sex_group  # noqa: E402
from diceproj.explain import Constraints, build_explainer, generate  # noqa: E402
from diceproj.metrics import compute_mads, evaluate_one, summarize  # noqa: E402
from diceproj.model import split_data, train_model  # noqa: E402
from diceproj.reference import REFERENCES  # noqa: E402


def conditions(reference: dict) -> dict[str, Constraints]:
    return {
        "original": Constraints(),
        "manual": Constraints(
            features_to_vary=[f for f in FEATURES if f not in reference["immutable"]],
            increase_only=list(reference.get("increase_only", [])),
        ),
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=50, help="número de clientes negados")
    p.add_argument("--k", type=int, default=4, help="contrafactuais por cliente")
    p.add_argument("--method", default="genetic", choices=["genetic", "random", "kdtree"])
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--reference", default="provisional", choices=list(REFERENCES))
    p.add_argument("--out", default=str(ROOT / "results" / "baseline"))
    args = p.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    reference = REFERENCES[args.reference]

    df = load_german_credit()
    split = split_data(df, seed=args.seed)
    model, model_report = train_model(split, seed=args.seed)
    print("Modelo:", model_report)

    denied = split.test[model.predict(split.test[FEATURES]) == 0]
    queries = denied.sample(n=min(args.n, len(denied)), random_state=args.seed).reset_index(drop=True)
    print(f"Clientes negados avaliados: {len(queries)} de {len(denied)}")

    mads = compute_mads(split.train)
    explainer = build_explainer(split.train, model, method=args.method)

    summary = {"config": vars(args), "model": model_report, "reference": reference, "conditions": {}}
    for name, cons in conditions(reference).items():
        print(f"\n== Condição: {name} ==")
        t0 = time.time()
        cf_sets = generate(explainer, queries, cons, total_cfs=args.k, seed=args.seed, train=split.train)
        elapsed = time.time() - t0

        rows, all_cfs = [], []
        for i, cfs in enumerate(cf_sets):
            q = queries.iloc[i]
            m = evaluate_one(q, cfs, model, args.k, mads, reference)
            m.update(person=i, sex=sex_group(pd.Series([q["personal_status_sex"]]))[0],
                     age_group=age_group(pd.Series([q["age"]]))[0],
                     foreign_worker=q["foreign_worker"])
            rows.append(m)
            if cfs is not None:
                all_cfs.append(cfs.assign(person=i))

        per_person = pd.DataFrame(rows)
        per_person.to_csv(out / f"{name}_per_person.csv", index=False)
        queries.assign(person=range(len(queries))).to_csv(out / "queries.csv", index=False)
        if all_cfs:
            pd.concat(all_cfs).to_csv(out / f"{name}_cfs.csv", index=False)

        agg = summarize(per_person)
        agg["seconds"] = round(elapsed, 1)
        agg["recourse_by_subgroup"] = {
            g: per_person.groupby(g)["has_actionable"].agg(["mean", "count"]).round(3).to_dict("index")
            for g in ["sex", "age_group", "foreign_worker"]
        }
        if "changed_features" in per_person:
            changed = per_person["changed_features"].dropna().str.split(";").explode()
            agg["features_changed_freq"] = (changed.value_counts() / len(per_person)).round(3).to_dict()
        summary["conditions"][name] = agg
        print(json.dumps({k: v for k, v in agg.items() if k != "features_changed_freq"}, indent=2))

    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"\nResultados em {out}")


if __name__ == "__main__":
    main()
