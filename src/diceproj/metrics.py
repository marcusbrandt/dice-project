"""Métricas de avaliação dos contrafactuais (Mothilal et al., 2020, seção 4).

Todas são calculadas por pessoa e depois agregadas. Convenções:

- Distâncias contínuas usam |a - b| / MAD, com a MAD calculada no treino.
- Proximidade é reportada como distância (menor = mais próximo). O artigo usa o
  negativo dessa distância, então o sentido é o inverso, mas o valor é o mesmo.
- Acionabilidade compara cada contrafactual com uma lista de referência
  (`reference.py`): Ele é acionável se não muda nenhum atributo imutável e não
  diminui nenhum atributo que só pode aumentar.
"""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd

from .data import CATEGORICAL, CONTINUOUS, FEATURES


def compute_mads(train: pd.DataFrame) -> dict[str, float]:
    mads = {}
    for f in CONTINUOUS:
        col = train[f].astype(float)
        mad = float(np.median(np.abs(col - col.median())))
        mads[f] = mad if mad > 0 else 1.0
    return mads


def _cont_dist(a: pd.Series, b: pd.Series, mads: dict) -> float:
    return float(np.mean([abs(float(a[f]) - float(b[f])) / mads[f] for f in CONTINUOUS]))


def _cat_dist(a: pd.Series, b: pd.Series) -> float:
    return float(np.mean([a[f] != b[f] for f in CATEGORICAL]))


def _changed(a: pd.Series, b: pd.Series) -> list[str]:
    out = []
    for f in FEATURES:
        if f in CONTINUOUS:
            if abs(float(a[f]) - float(b[f])) > 1e-6:
                out.append(f)
        elif a[f] != b[f]:
            out.append(f)
    return out


def is_actionable(query: pd.Series, cf: pd.Series, reference: dict) -> bool:
    changed = set(_changed(query, cf))
    if changed & set(reference["immutable"]):
        return False
    for f in reference.get("increase_only", []):
        if float(cf[f]) < float(query[f]):
            return False
    return True


def evaluate_one(query: pd.Series, cfs: pd.DataFrame | None, model, k: int,
                 mads: dict, reference: dict) -> dict:
    """Métricas de um conjunto de contrafactuais de uma pessoa."""
    if cfs is None or len(cfs) == 0:
        return {"found": 0, "validity": 0.0, "n_unique_valid": 0,
                "actionable_frac": 0.0, "has_actionable": 0}

    cfs = cfs.drop_duplicates(subset=FEATURES).reset_index(drop=True)
    preds = model.predict(cfs[FEATURES])
    valid = cfs[preds == 1].reset_index(drop=True)
    n = len(valid)
    out = {"found": 1, "validity": n / k, "n_unique_valid": n}
    if n == 0:
        out.update(actionable_frac=0.0, has_actionable=0)
        return out

    rows = [valid.iloc[i] for i in range(n)]
    out["proximity_cont"] = float(np.mean([_cont_dist(query, r, mads) for r in rows]))
    out["proximity_cat"] = float(np.mean([_cat_dist(query, r) for r in rows]))
    out["sparsity"] = float(np.mean([len(_changed(query, r)) for r in rows]))

    pairs = list(combinations(rows, 2))
    if pairs:
        out["diversity_cont"] = float(np.mean([_cont_dist(a, b, mads) for a, b in pairs]))
        out["diversity_cat"] = float(np.mean([_cat_dist(a, b) for a, b in pairs]))
        out["count_diversity"] = float(np.mean([len(_changed(a, b)) / len(FEATURES) for a, b in pairs]))

    act = [is_actionable(query, r, reference) for r in rows]
    out["actionable_frac"] = float(np.mean(act))
    out["has_actionable"] = int(any(act))

    changed_all = [f for r in rows for f in _changed(query, r)]
    out["changed_features"] = ";".join(sorted(set(changed_all)))
    return out


def summarize(per_person: pd.DataFrame) -> dict:
    """Agrega as métricas de todas as pessoas (médias simples)."""
    cols = ["found", "validity", "proximity_cont", "proximity_cat", "sparsity",
            "diversity_cont", "diversity_cat", "count_diversity",
            "actionable_frac", "has_actionable"]
    return {c: round(float(per_person[c].mean()), 4) for c in cols if c in per_person}
