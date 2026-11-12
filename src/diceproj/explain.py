"""Geração de contrafactuais com o DiCE, sem modificar a biblioteca.

A extensão do projeto entra apenas pelos parâmetros públicos do DiCE, reunidos
em `Constraints`:

- `features_to_vary`: Atributos que podem mudar (os difíceis ficam fixos).
- `feature_weights`: Peso de cada atributo na distância (difícil = mais caro).
- `permitted_range`: Faixa permitida.
- `increase_only`: Atributos que só podem aumentar (ex.: idade); viram uma faixa
  por cliente.

O baseline é `Constraints()` vazio, ou seja, o DiCE original.

O modelo vai ao DiCE dentro de `BudgetedModel`, que conta as chamadas por cliente
(teto de D32 e D34) e usa um preditor rápido de uma linha, com resultado idêntico.
"""

from __future__ import annotations

import copy
import random
import sys
import time
from dataclasses import dataclass, field

import dice_ml
import numpy as np
import pandas as pd

from .datasets import Dataset
from .model import check_single_row_predictor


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


# Teto de chamadas ao modelo por cliente (D32). Na inicialização, o `genetic` sorteia
# candidatos até achar um número fixo que mude a decisão, sem limite de tentativas
# (`do_random_init` no DiCE 0.12). Quando as restrições fecham demais a região
# permitida, o laço não termina. O teto conta chamadas, não tempo, para o resultado
# não depender da carga da máquina.
#
# O valor vale para `total_cfs` contrafactuais pedidos sem filtro. O número de sorteios
# de que o DiCE precisa é proporcional à população do genético (10 x contrafactuais
# pedidos), então com `oversample` o teto efetivo é `call_budget * oversample` (D34):
# O mesmo cliente não pode ficar sem contrafactual só por o filtro pedir mais.
DEFAULT_CALL_BUDGET = 50_000


class CallBudgetExceeded(RuntimeError):
    """O DiCE passou do teto de chamadas ao modelo para um cliente."""


class BudgetedModel:
    """Envolve o classificador e conta as chamadas que o DiCE faz a ele.

    Não altera previsões: Só levanta `CallBudgetExceeded` quando o teto é atingido,
    e o cliente passa a contar como "sem contrafactual" (D32).
    """

    def __init__(self, model, budget: int | None = DEFAULT_CALL_BUDGET, fast=None):
        self.model = model
        self.budget = budget
        self.calls = 0
        # Preditor de uma linha com resultado idêntico ao do modelo (ver
        # `model.SingleRowPredictor`); None usa sempre o modelo.
        self.fast = fast

    def reset(self, budget: int | None) -> None:
        self.budget = budget
        self.calls = 0

    def _tick(self) -> None:
        self.calls += 1
        if self.budget is not None and self.calls > self.budget:
            raise CallBudgetExceeded(f"mais de {self.budget} chamadas ao modelo")

    def predict_proba(self, X):
        self._tick()
        if self.fast is not None and len(X) == 1 and isinstance(X, pd.DataFrame):
            return self.fast.predict_proba(X)
        return self.model.predict_proba(X)

    def predict(self, X):
        self._tick()
        return self.model.predict(X)

    def __getattr__(self, name):  # classes_, etc.
        # Na desserialização (workers do joblib) `model` ainda não existe: Sem esta
        # guarda, o acesso a `self.model` chamaria __getattr__ de novo, sem fim.
        if name in ("model", "fast", "budget", "calls"):
            raise AttributeError(name)
        return getattr(self.model, name)


def build_explainer(train: pd.DataFrame, model, ds: Dataset, method: str = "genetic") -> dice_ml.Dice:
    data = dice_ml.Data(dataframe=train[ds.features + [ds.outcome]],
                        continuous_features=ds.continuous, outcome_name=ds.outcome)
    try:
        # Confere igualdade exata com o Pipeline em 200 linhas antes de usar.
        fast = check_single_row_predictor(model, train[ds.features], n=200)
    except (AttributeError, KeyError, TypeError, ValueError):
        fast = None  # modelo que não é o Pipeline de `build_model`
    wrapped = dice_ml.Model(model=BudgetedModel(model, fast=fast), backend="sklearn")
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
    call_budget: int | None = DEFAULT_CALL_BUDGET,
    stats: list | None = None,
    on_done=None,
) -> list[pd.DataFrame | None]:
    """Gera `total_cfs` contrafactuais para cada linha de `queries`.

    Com `plausibility` (uma `PairPlausibility`) e `oversample` > 1, pede ao DiCE
    `total_cfs * oversample` contrafactuais, descarta os implausíveis e fica com os
    `total_cfs` primeiros na ordem do DiCE (D22). Se sobrarem menos, fica com menos:
    Nunca completa com implausíveis.

    `call_budget` limita as chamadas ao modelo por cliente (D32); None desliga. O teto
    efetivo é `call_budget * oversample` (D34). Se
    `stats` for uma lista, recebe por cliente {"model_calls", "budget_exceeded",
    "client_seconds"}. `on_done(i, info)` é chamada a cada cliente concluído, na ordem em que
    terminam (para acompanhar o progresso).

    Retorna uma lista (um item por pessoa) com o DataFrame de contrafactuais,
    ou None quando o DiCE não encontra nenhum.
    """
    if train is not None:
        constraints._max = {f: train[f].max() for f in constraints.increase_only
                            if f not in constraints.orders}

    jobs = [(explainer, row, constraints, features, queries[features].dtypes.to_dict(),
             total_cfs, seed, plausibility, oversample,
             call_budget * oversample if call_budget else None)
            for _, row in queries[features].iterrows()]
    results = [None] * len(jobs)
    if n_jobs == 1:
        done = ((i, _generate_one(*j)) for i, j in enumerate(jobs))
    else:
        # Cada cliente fixa as próprias sementes e zera o próprio contador, então o
        # resultado em paralelo é igual ao sequencial. Os resultados chegam na ordem
        # em que terminam e voltam ao lugar pelo índice.
        from joblib import Parallel, delayed
        done = Parallel(n_jobs=n_jobs, return_as="generator_unordered")(
            delayed(_indexed)(i, j) for i, j in enumerate(jobs))
    for i, res in done:
        results[i] = res
        if on_done is not None:
            on_done(i, res[1])
    if stats is not None:
        stats.extend(info for _, info in results)
    return [cfs for cfs, _ in results]


def _indexed(i, job):
    return i, _generate_one(*job)


def _generate_one(explainer, row, constraints, features, dtypes, total_cfs, seed,
                  plausibility, oversample, call_budget=DEFAULT_CALL_BUDGET):
    # O método genetic usa `np.random` e `random` sem aceitar semente. Fixar as
    # duas antes de cada cliente torna o resultado reprodutível e independente
    # da ordem dos clientes, das condições e do paralelismo.
    random.seed(seed)
    np.random.seed(seed)
    is_torch = explainer.__class__.__name__ == "DicePyTorch"
    if "torch" in sys.modules:  # rede PyTorch, com o gradient ou com o genetic (D31)
        import torch
        torch.manual_seed(seed)
        torch.set_num_threads(1)  # os clientes já rodam em paralelo
    if is_torch:
        # O DicePyTorch grava o `permitted_range` no `data_interface` compartilhado,
        # o que vazaria a faixa de um cliente para o próximo. Cópia por cliente.
        explainer = copy.deepcopy(explainer)
        if any(f in constraints.orders for f in constraints.increase_only):
            raise ValueError("O DiCE (PyTorch) só aceita permitted_range em contínuos")
    counter = getattr(explainer.model, "model", None)
    if isinstance(counter, BudgetedModel):
        counter.reset(call_budget)
    else:
        counter = None  # backend PyTorch: O gradient não tem o laço sem limite
    info = {"model_calls": None, "budget_exceeded": False}
    t0 = time.time()
    cfs = _run_dice(explainer, row, constraints, features, dtypes, total_cfs, seed,
                    plausibility, oversample, is_torch, info)
    if counter is not None:
        info["model_calls"] = counter.calls
    info["client_seconds"] = round(time.time() - t0, 2)
    return cfs, info


def _run_dice(explainer, row, constraints, features, dtypes, total_cfs, seed, plausibility,
              oversample, is_torch, info):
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
        if is_torch and cfs is not None and len(cfs) and constraints.range_for(row):
            # O gradient do DiCE 0.12 pode devolver um contínuo 1 unidade fora da faixa
            # (arredondamento na borda; medido: 8 de 233 no German, sempre idade - 1).
            # Sem modificar a biblioteca, o contrafactual fora da faixa é descartado.
            inside = pd.Series(True, index=cfs.index)
            for feat, rng in constraints.range_for(row).items():
                if feat not in constraints.orders:
                    inside &= cfs[feat].astype(float).between(rng[0], rng[1])
            cfs = cfs[inside]
        if cfs is not None and len(cfs) and plausibility is not None:
            keep = [not plausibility.is_implausible(row, cf) for _, cf in cfs[features].iterrows()]
            cfs = cfs[keep].head(total_cfs)
        return None if cfs is None or len(cfs) == 0 else cfs.reset_index(drop=True)
    except CallBudgetExceeded as err:
        info["budget_exceeded"] = True
        print(f"  [aviso] teto de chamadas (D32): {err}")
        return None
    except Exception as err:  # o DiCE levanta erro quando não acha CF
        print(f"  [aviso] sem contrafactual: {err.__class__.__name__}: {str(err)[:80]}")
        return None
