"""Modelo de crédito: Rede neural pequena, no estilo do artigo do DiCE.

Mothilal et al. (2020) usam uma rede com uma camada oculta de 20 neurônios.
Aqui ela é um `MLPClassifier` do scikit-learn dentro de um Pipeline com o
pré-processamento, então o DiCE recebe dados brutos (com rótulos legíveis)
e o Pipeline cuida do one-hot e da padronização.

Com ~60 entradas após o one-hot, a rede tem cerca de 1.200 pesos e treina em segundos.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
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
