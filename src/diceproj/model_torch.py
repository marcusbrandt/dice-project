"""Backend PyTorch (opcional): A mesma rede do artigo, para o método `gradient`.

Mothilal et al. (2020) usam uma rede com uma camada oculta de 20 neurônios e o
método `gradient` do DiCE. No backend PyTorch, o DiCE passa ao modelo os dados já
codificados por ele (one-hot e normalização min-max do `data_interface`). Por isso
a rede é treinada nessa codificação, e não no Pipeline do scikit-learn.

`TorchClassifier` envolve a rede com `predict` e `predict_proba` sobre DataFrames
brutos, para que métricas, filtro e script funcionem igual nos dois backends.

GPU: Não é usada. A rede tem cerca de 1.200 pesos e treina em segundos na CPU, e o
DiCE não move tensores para a GPU no backend PyTorch.

Requer `pip install -r requirements-torch.txt`.
"""

from __future__ import annotations

import dice_ml
import numpy as np
import pandas as pd
import torch
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from torch import nn

from .datasets import Dataset
from .model import Split


class TorchClassifier:
    """Rede treinada na codificação do DiCE, com interface do scikit-learn."""

    def __init__(self, net: nn.Module, data_interface, features: list[str]):
        self.net = net
        self.data_interface = data_interface
        self.features = features
        self.columns: list[str] | None = None  # colunas da codificação do treino

    def encode(self, X: pd.DataFrame) -> torch.Tensor:
        enc = self.data_interface.get_ohe_min_max_normalized_data(X[self.features])
        # Categoria que não aparece no treino (ex.: Um país raro só no teste) criaria uma
        # coluna a mais. Fica com as colunas do treino: A categoria nova vira tudo zero,
        # como no `handle_unknown="ignore"` do Pipeline do scikit-learn.
        if self.columns is None:
            self.columns = list(enc.columns)  # primeira chamada: O treino
        else:
            enc = enc.reindex(columns=self.columns, fill_value=0)
        return torch.tensor(enc.to_numpy(dtype=np.float64)).float()

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        self.net.eval()
        with torch.no_grad():
            p = self.net(self.encode(X)).numpy().ravel()
        return np.column_stack([1 - p, p])

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)


def build_net(n_inputs: int, hidden: int = 20) -> nn.Module:
    # Saída sigmoide com um nó: O DiCE (PyTorch) espera a probabilidade da classe 1.
    return nn.Sequential(nn.Linear(n_inputs, hidden), nn.ReLU(), nn.Linear(hidden, 1), nn.Sigmoid())


def train_torch_model(split: Split, ds: Dataset, seed: int = 42, epochs: int = 200,
                      lr: float = 1e-3, weight_decay: float = 1e-3,
                      batch_size: int = 64) -> tuple[TorchClassifier, dict, dice_ml.Data]:
    """Treina a rede e devolve (classificador, relatório no teste, Data do DiCE).

    O `dice_ml.Data` é devolvido porque a codificação da rede depende dele: O
    explainer precisa usar o mesmo objeto.
    """
    torch.manual_seed(seed)
    np.random.seed(seed)
    data = dice_ml.Data(dataframe=split.train[ds.features + [ds.outcome]],
                        continuous_features=ds.continuous, outcome_name=ds.outcome)
    clf = TorchClassifier(None, data, ds.features)
    X = clf.encode(split.train)
    y = torch.tensor(split.train[ds.outcome].to_numpy(), dtype=torch.float32).unsqueeze(1)
    net = build_net(X.shape[1])
    opt = torch.optim.Adam(net.parameters(), lr=lr, weight_decay=weight_decay)
    loss_fn = nn.BCELoss()
    gen = torch.Generator().manual_seed(seed)
    for _ in range(epochs):
        net.train()
        for idx in torch.randperm(len(X), generator=gen).split(batch_size):
            opt.zero_grad()
            loss_fn(net(X[idx]), y[idx]).backward()
            opt.step()
    clf.net = net

    yt = split.test[ds.outcome]
    proba = clf.predict_proba(split.test)[:, 1]
    pred = (proba >= 0.5).astype(int)
    report = {
        "backend": "torch",
        "accuracy": float(accuracy_score(yt, pred)),
        "f1": float(f1_score(yt, pred)),
        "roc_auc": float(roc_auc_score(yt, proba)),
        "n_test": int(len(yt)),
        "n_denied_test": int((pred == 0).sum()),
        "epochs": epochs, "lr": lr, "weight_decay": weight_decay, "batch_size": batch_size,
    }
    return clf, report, data


def build_torch_explainer(clf: TorchClassifier, data: dice_ml.Data) -> dice_ml.Dice:
    model = dice_ml.Model(model=clf.net, backend="PYT", func="ohe-min-max")
    return dice_ml.Dice(data, model, method="gradient")
