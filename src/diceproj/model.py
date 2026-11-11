"""Modelo de crédito: Rede neural pequena, no estilo do artigo do DiCE.

Mothilal et al. (2020) usam uma rede com uma camada oculta de 20 neurônios.
Aqui ela é um `MLPClassifier` do scikit-learn dentro de um Pipeline com o
pré-processamento, então o DiCE recebe dados brutos (com rótulos legíveis)
e o Pipeline cuida do one-hot e da padronização.

Com ~60 entradas após o one-hot, a rede tem cerca de 1.200 pesos e treina em segundos.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.compose import ColumnTransformer
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .datasets import Dataset


@dataclass
class Split:
    train: pd.DataFrame
    test: pd.DataFrame


def split_data(df: pd.DataFrame, outcome: str, test_size: float = 0.2, seed: int = 42) -> Split:
    train, test = train_test_split(df, test_size=test_size, stratify=df[outcome], random_state=seed)
    return Split(train.reset_index(drop=True), test.reset_index(drop=True))


def build_model(ds: Dataset, hidden: tuple[int, ...] = (20,), seed: int = 42) -> Pipeline:
    pre = ColumnTransformer([
        ("num", StandardScaler(), ds.continuous),
        ("cat", OneHotEncoder(handle_unknown="ignore"), ds.categorical),
    ])
    mlp = MLPClassifier(
        hidden_layer_sizes=hidden,
        # alpha=1.0 foi escolhido por validação cruzada no German Credit (AUC ~0,77)
        # e é mantido nas outras bases (mesmo modelo para todas). Com 800
        # exemplos de treino, regularização forte evita sobreajuste, e o
        # early stopping piorava muito o modelo (AUC ~0,56).
        alpha=1.0,
        max_iter=500,
        random_state=seed,
    )
    return Pipeline([("pre", pre), ("clf", mlp)])


def train_model(split: Split, ds: Dataset, seed: int = 42) -> tuple[Pipeline, dict]:
    model = build_model(ds, seed=seed)
    model.fit(split.train[ds.features], split.train[ds.outcome])
    X, y = split.test[ds.features], split.test[ds.outcome]
    proba = model.predict_proba(X)[:, 1]
    pred = (proba >= 0.5).astype(int)
    report = {
        "accuracy": float(accuracy_score(y, pred)),
        "f1": float(f1_score(y, pred)),
        "roc_auc": float(roc_auc_score(y, proba)),
        "n_test": int(len(y)),
        "n_denied_test": int((pred == 0).sum()),
    }
    return model, report


class SingleRowPredictor:
    """`predict_proba` rápido para uma linha, com resultado idêntico ao do Pipeline.

    Na inicialização, o `genetic` do DiCE chama o modelo uma linha por vez, até dezenas
    de milhares de vezes por cliente. No Pipeline, mais de 80% desse tempo é sobrecarga
    do `ColumnTransformer` (validação e montagem de DataFrame), não a rede. Aqui a
    linha é codificada direto com os parâmetros ajustados (média e escala do
    `StandardScaler`, categorias do `OneHotEncoder`) e passada à mesma rede, no mesmo
    formato (esparso ou denso) que o Pipeline usaria. As operações são as mesmas, então
    as probabilidades saem iguais bit a bit (`check_single_row_predictor` confere).
    """

    def __init__(self, model: Pipeline):
        pre, self.clf = model.named_steps["pre"], model.named_steps["clf"]
        (_, scaler, num), (_, onehot, cat) = pre.transformers_[:2]
        if not isinstance(scaler, StandardScaler) or not isinstance(onehot, OneHotEncoder):
            raise TypeError("Pipeline diferente do de `build_model`")
        self.num, self.cat = list(num), list(cat)
        self.mean, self.scale = scaler.mean_, scaler.scale_
        self.sparse = bool(pre.sparse_output_)
        self.n_out = len(self.num) + sum(len(c) for c in onehot.categories_)
        self.slots, start = [], len(self.num)
        for cats in onehot.categories_:
            self.slots.append({c: start + i for i, c in enumerate(cats)})
            start += len(cats)

    def encode(self, X: pd.DataFrame):
        row = dict(zip(X.columns, X.to_numpy()[0]))
        v = np.zeros((1, self.n_out))
        v[0, :len(self.num)] = (np.array([float(row[f]) for f in self.num]) - self.mean) / self.scale
        for f, slot in zip(self.cat, self.slots):
            j = slot.get(row[f])  # categoria desconhecida fica zerada (handle_unknown="ignore")
            if j is not None:
                v[0, j] = 1.0
        return sparse.csr_matrix(v) if self.sparse else v

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        return self.clf.predict_proba(self.encode(X))


def check_single_row_predictor(model: Pipeline, X: pd.DataFrame, n: int = 500,
                               seed: int = 0) -> SingleRowPredictor:
    """Devolve o preditor rápido, depois de conferir igualdade exata em `n` linhas."""
    fast = SingleRowPredictor(model)
    sample = X.sample(n=min(n, len(X)), random_state=seed)
    for i in range(len(sample)):
        row = sample.iloc[[i]]
        if not np.array_equal(fast.predict_proba(row), model.predict_proba(row)):
            raise AssertionError("SingleRowPredictor difere do Pipeline")
    return fast
