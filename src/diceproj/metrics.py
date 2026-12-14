"""Métricas de avaliação dos contrafactuais (Mothilal et al., 2020, seção 4).

Todas são calculadas por pessoa e depois agregadas. Convenções:

- Distâncias contínuas usam |a - b| / MAD, com a MAD calculada no treino. Como no
  DiCE, MAD zero vira 1. As versões `*_std` (D12 em DECISOES.md) trocam MAD zero pelo
  desvio padrão: Em atributos com muitos zeros (`capital_gain` no Adult), uma única
  mudança grande dominaria a média.
- Proximidade é reportada como distância (menor = mais próximo). O artigo usa o
  negativo dessa distância, então o sentido é o inverso, mas o valor é o mesmo.
- Plausibilidade (D21 em DECISOES.md): Um contrafactual é implausível se cria um par
  de valores categóricos que quase não existe no treino (frequência abaixo de
  `min_frac`) e que a pessoa original não tinha (ex.: sex = Male com relationship =
  Wife no Adult). Mede incoerências que a acionabilidade por lista não vê.
- Acionabilidade compara cada contrafactual com uma lista de referência
  (`reference.py`): Ele é acionável se não muda nenhum atributo imutável e não
  diminui nenhum atributo que só pode aumentar.
"""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd

from .datasets import Dataset
from .plausibility import PairPlausibility


def compute_mads(train: pd.DataFrame, continuous: list[str],
                 zero_fallback: str = "one") -> dict[str, float]:
    """MAD por atributo. `zero_fallback`: "one" (como o DiCE) ou "std"."""
    mads = {}
    for f in continuous:
        col = train[f].astype(float)
        mad = float(np.median(np.abs(col - col.median())))
        if mad <= 0:
            mad = float(col.std()) if zero_fallback == "std" else 1.0
        mads[f] = mad if mad > 0 else 1.0
    return mads


def _cont_dist(a: pd.Series, b: pd.Series, mads: dict) -> float:
    return float(np.mean([abs(float(a[f]) - float(b[f])) / mads[f] for f in mads]))


def _cat_dist(a: pd.Series, b: pd.Series, ds: Dataset) -> float:
    return float(np.mean([a[f] != b[f] for f in ds.categorical]))


def _changed(a: pd.Series, b: pd.Series, ds: Dataset) -> list[str]:
    out = []
    for f in ds.features:
        if f in ds.continuous:
            if abs(float(a[f]) - float(b[f])) > 1e-6:
                out.append(f)
        elif a[f] != b[f]:
            out.append(f)
    return out


def is_actionable(query: pd.Series, cf: pd.Series, reference: dict, ds: Dataset) -> bool:
    changed = set(_changed(query, cf, ds))
    if changed & set(reference["immutable"]):
        return False
    for f in reference.get("increase_only", []):
        if f in ds.orders:
            order = ds.orders[f]
            if order.index(cf[f]) < order.index(query[f]):
                return False
        elif float(cf[f]) < float(query[f]):
            return False
    return True


def evaluate_one(query: pd.Series, cfs: pd.DataFrame | None, model, k: int,
                 mads: dict, reference: dict, ds: Dataset,
                 mads_std: dict | None = None,
                 plausibility: PairPlausibility | None = None) -> dict:
    """Métricas de um conjunto de contrafactuais de uma pessoa."""
    if cfs is None or len(cfs) == 0:
        return {"found": 0, "validity": 0.0, "n_unique_valid": 0,
                "actionable_frac": 0.0, "has_actionable": 0, "has_actionable_plausible": 0}

    cfs = cfs.drop_duplicates(subset=ds.features).reset_index(drop=True)
    preds = model.predict(cfs[ds.features])
    valid = cfs[preds == 1].reset_index(drop=True)
    n = len(valid)
    out = {"found": 1, "validity": n / k, "n_unique_valid": n}
    if n == 0:
        out.update(actionable_frac=0.0, has_actionable=0, has_actionable_plausible=0)
        return out

    rows = [valid.iloc[i] for i in range(n)]
    out["proximity_cont"] = float(np.mean([_cont_dist(query, r, mads) for r in rows]))
    if mads_std is not None:
        out["proximity_cont_std"] = float(np.mean([_cont_dist(query, r, mads_std) for r in rows]))
    out["proximity_cat"] = float(np.mean([_cat_dist(query, r, ds) for r in rows]))
    out["sparsity"] = float(np.mean([len(_changed(query, r, ds)) for r in rows]))

    pairs = list(combinations(rows, 2))
    if pairs:
        out["diversity_cont"] = float(np.mean([_cont_dist(a, b, mads) for a, b in pairs]))
        if mads_std is not None:
            out["diversity_cont_std"] = float(np.mean([_cont_dist(a, b, mads_std) for a, b in pairs]))
        out["diversity_cat"] = float(np.mean([_cat_dist(a, b, ds) for a, b in pairs]))
        out["count_diversity"] = float(np.mean([len(_changed(a, b, ds)) / len(ds.features)
                                                for a, b in pairs]))

    act = [is_actionable(query, r, reference, ds) for r in rows]
    out["actionable_frac"] = float(np.mean(act))
    out["has_actionable"] = int(any(act))
    if plausibility is not None:
        plaus = [not plausibility.is_implausible(query, r) for r in rows]
        out["implausible_frac"] = 1.0 - float(np.mean(plaus))
        # Métrica principal com o filtro (D22): Ao menos uma saída acionável E plausível.
        out["has_actionable_plausible"] = int(any(a and p for a, p in zip(act, plaus)))

    changed_all = [f for r in rows for f in _changed(query, r, ds)]
    out["changed_features"] = ";".join(sorted(set(changed_all)))
    return out


def summarize(per_person: pd.DataFrame) -> dict:
    """Agrega as métricas de todas as pessoas (médias simples)."""
    cols = ["found", "validity", "proximity_cont", "proximity_cont_std", "proximity_cat",
            "sparsity", "diversity_cont", "diversity_cont_std", "diversity_cat", "count_diversity",
            "implausible_frac", "actionable_frac", "has_actionable", "has_actionable_plausible"]
    cols += [c for c in per_person if c.startswith(("actionable_frac_", "has_actionable_"))]
    return {c: round(float(per_person[c].mean()), 4) for c in cols if c in per_person}


def noise_validity(cfs: pd.DataFrame, model, train: pd.DataFrame, continuous: list[str],
                   scale: float = 0.05, draws: int = 100, seed: int = 42) -> np.ndarray:
    """Fração das cópias com ruído de cada contrafactual que continuam aprovadas (D36).

    O ruído é Normal(0, `scale` x desvio-padrão do treino) em cada atributo contínuo, com
    corte na faixa do treino. Os categóricos não mudam. Devolve um valor por linha de
    `cfs`. Mede o quanto o contrafactual está perto da fronteira de decisão: Perto dela,
    quem segue a recomendação com pouca precisão perde a aprovação.
    """
    rng = np.random.default_rng(seed)
    copies = cfs.loc[cfs.index.repeat(draws)].reset_index(drop=True)
    for f in continuous:
        col = train[f].astype(float)
        noisy = copies[f].astype(float) + rng.normal(0.0, scale * col.std(), len(copies))
        copies[f] = noisy.clip(col.min(), col.max())
    approved = model.predict_proba(copies)[:, 1] >= 0.5
    return approved.reshape(len(cfs), draws).mean(axis=1)
