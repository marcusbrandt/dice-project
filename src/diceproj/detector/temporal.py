"""Detector temporal (D43): Mutabilidade a partir da variação dentro da mesma pessoa.

Só se aplica a bases com atributos medidos várias vezes na mesma pessoa
(`Dataset.repeated`, hoje só a Taiwan, com 6 meses). Para cada grupo de atributos
repetidos, calcula a fração da variância que é dentro da pessoa:

    fração = média, entre as pessoas, da variância entre os meses dessa pessoa
             / variância de todos os valores do grupo (todas as pessoas e meses)

Fração alta: O valor muda de um mês para outro na mesma pessoa, então é mudável. Fração
baixa: As diferenças são entre pessoas, e cada pessoa fica parecida ao longo do tempo.

Regras (fixadas no protocolo antes de rodar):
- Fração >= 0,10: O grupo fica livre. Abaixo: Fixo.
- Atributos sem repetição: Fixos (não há evidência de que mudem). A variante
  `fix_unrepeated=False` os deixa livres, para ver o que o sinal temporal faz sozinho.

Ressalva (vai para o relatório): Quais colunas a base repete foi escolha de quem montou a
base. Fixar "o que não tem repetição" usa esse conhecimento, não descobre imutabilidade.

Como o detector congelado, não usa a variável de saída nem as listas de `reference.py`.
Só fixa atributos: Os pesos ficam os do DiCE (`inverse_mad`), como na condição manual.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..explain import Constraints

TEMPORAL = {"threshold": 0.10}


def within_share(values: np.ndarray) -> float:
    """`values[i, t]`: Pessoa i no momento t. Fração da variância que é dentro da pessoa."""
    values = np.asarray(values, dtype=float)
    total = values.var()
    if total == 0:
        return 0.0
    return float(values.var(axis=1).mean() / total)


def temporal_scores(train: pd.DataFrame, repeated: dict[str, list[str]]) -> pd.DataFrame:
    """Uma linha por grupo: Fração dentro da pessoa e as colunas do grupo."""
    rows = [{"group": g, "within_share": within_share(train[cols].to_numpy()),
             "columns": list(cols)} for g, cols in repeated.items()]
    return pd.DataFrame(rows).set_index("group")


def temporal_constraints(scores: pd.DataFrame, features: list[str],
                         threshold: float = TEMPORAL["threshold"],
                         fix_unrepeated: bool = True) -> Constraints:
    repeated_cols = {c for cols in scores["columns"] for c in cols}
    free = {c for _, r in scores.iterrows() if r.within_share >= threshold for c in r.columns}
    if not fix_unrepeated:
        free |= {f for f in features if f not in repeated_cols}
    return Constraints(features_to_vary=[f for f in features if f in free])
