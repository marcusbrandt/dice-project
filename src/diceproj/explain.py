"""Geração de contrafactuais com o DiCE, sem modificar a biblioteca.

A extensão do projeto entra apenas pelos parâmetros públicos do DiCE, reunidos
em `Constraints`:

- `features_to_vary`: Atributos que podem mudar (os difíceis ficam fixos).
- `feature_weights`: Peso de cada atributo na distância (difícil = mais caro).
- `permitted_range`: Faixa permitida (ex.: idade só pode aumentar).

O baseline é `Constraints()` vazio, ou seja, o DiCE original.
"""

from __future__ import annotations

import copy
import random
from dataclasses import dataclass, field

import dice_ml
import numpy as np
import pandas as pd

from .datasets import Dataset


@dataclass
class Constraints:
    features_to_vary: list[str] | str = "all"
    feature_weights: dict[str, float] | str = "inverse_mad"
    permitted_range: dict[str, list] | None = None
    # Atributos que só podem aumentar (ex.: idade). Convertidos em faixa por pessoa.
    # Categóricos precisam de uma ordem em `orders`; viram a lista de categorias
    # iguais ou acima da atual.
    increase_only: list[str] = field(default_factory=list)
    orders: dict[str, list[str]] = field(default_factory=dict)

    def range_for(self, query: pd.Series) -> dict[str, list] | None:
        rng = dict(self.permitted_range or {})
        for feat in self.increase_only:
            if feat in self.orders:
                order = self.orders[feat]
                rng[feat] = order[order.index(query[feat]):]
            else:
                rng[feat] = [int(query[feat]), int(self._max[feat])]
        return rng or None

    _max: dict = field(default_factory=dict, repr=False)


def build_explainer(train: pd.DataFrame, model, ds: Dataset, method: str = "genetic") -> dice_ml.Dice:
    data = dice_ml.Data(dataframe=train[ds.features + [ds.outcome]],
                        continuous_features=ds.continuous, outcome_name=ds.outcome)
    wrapped = dice_ml.Model(model=model, backend="sklearn")
    return dice_ml.Dice(data, wrapped, method=method)


def generate(
    explainer: dice_ml.Dice,
    queries: pd.DataFrame,
    constraints: Constraints,
    features: list[str],
    total_cfs: int = 4,
    seed: int = 42,
    train: pd.DataFrame | None = None,
    plausibility=None,
    oversample: int = 1,
    n_jobs: int = 1,
) -> list[pd.DataFrame | None]:
    """Gera `total_cfs` contrafactuais para cada linha de `queries`.

    Com `plausibility` (uma `PairPlausibility`) e `oversample` > 1, pede ao DiCE
    `total_cfs * oversample` contrafactuais, descarta os implausíveis e fica com os
    `total_cfs` primeiros na ordem do DiCE (D22). Se sobrarem menos, fica com menos:
    Nunca completa com implausíveis.

    Retorna uma lista (um item por pessoa) com o DataFrame de contrafactuais,
    ou None quando o DiCE não encontra nenhum.
    """
    if train is not None:
        constraints._max = {f: train[f].max() for f in constraints.increase_only
                            if f not in constraints.orders}

    jobs = [(explainer, row, constraints, features, queries[features].dtypes.to_dict(),
             total_cfs, seed, plausibility, oversample)
            for _, row in queries[features].iterrows()]
    if n_jobs == 1:
        return [_generate_one(*j) for j in jobs]
    # Cada cliente fixa as próprias sementes, então o resultado em paralelo é igual
    # ao sequencial.
    from joblib import Parallel, delayed
    return Parallel(n_jobs=n_jobs)(delayed(_generate_one)(*j) for j in jobs)


def _generate_one(explainer, row, constraints, features, dtypes, total_cfs, seed,
                  plausibility, oversample):
    # O método genetic usa `np.random` e `random` sem aceitar semente. Fixar as
    # duas antes de cada cliente torna o resultado reprodutível e independente
    # da ordem dos clientes, das condições e do paralelismo.
    random.seed(seed)
    np.random.seed(seed)
    is_torch = explainer.__class__.__name__ == "DicePyTorch"
    if is_torch:
        import torch
        torch.manual_seed(seed)
        torch.set_num_threads(1)  # os clientes já rodam em paralelo
        # O DicePyTorch grava o `permitted_range` no `data_interface` compartilhado,
        # o que vazaria a faixa de um cliente para o próximo. Cópia por cliente.
        explainer = copy.deepcopy(explainer)
        if any(f in constraints.orders for f in constraints.increase_only):
            raise ValueError("O DiCE (PyTorch) só aceita permitted_range em contínuos")
    q = row.to_frame().T.astype(dtypes)
    kwargs = dict(
        total_CFs=total_cfs * oversample,
        desired_class="opposite",
        features_to_vary=constraints.features_to_vary,
        permitted_range=constraints.range_for(row),
    )
    if is_torch and kwargs["permitted_range"]:
        # O DicePyTorch exige faixa para todos os contínuos (o genetic completa sozinho).
        full = {f: list(r) for f, r in explainer.data_interface.permitted_range.items()
                if f in explainer.data_interface.continuous_feature_names}
        full.update(kwargs["permitted_range"])
        kwargs["permitted_range"] = full
    # Cada método do DiCE aceita parâmetros diferentes.
    if explainer.__class__.__name__ == "DiceRandom":
        kwargs["random_seed"] = seed  # o random ignora feature_weights
    else:
        kwargs["feature_weights"] = constraints.feature_weights
    try:
        exp = explainer.generate_counterfactuals(q, **kwargs)
        cfs = exp.cf_examples_list[0].final_cfs_df
        if cfs is not None and len(cfs) and plausibility is not None:
            keep = [not plausibility.is_implausible(row, cf) for _, cf in cfs[features].iterrows()]
            cfs = cfs[keep].head(total_cfs)
        return None if cfs is None or len(cfs) == 0 else cfs.reset_index(drop=True)
    except Exception as err:  # o DiCE levanta erro quando não acha CF
        print(f"  [aviso] sem contrafactual: {err.__class__.__name__}: {str(err)[:80]}")
        return None
