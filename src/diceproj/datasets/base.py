"""Descrição comum das bases de dados.

Cada base é um `Dataset`: Como carregar, quais atributos são contínuos, qual é a
saída e como formar os subgrupos da auditoria. Modelo, DiCE, métricas e detector
recebem um `Dataset` em vez de importar constantes de uma base específica.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import pandas as pd


@dataclass(frozen=True)
class Dataset:
    name: str
    load: Callable[[], pd.DataFrame]
    features: list[str]
    continuous: list[str]
    outcome: str  # 1 = classe desejada (crédito aprovado, renda alta)
    subgroups: dict[str, Callable[[pd.DataFrame], pd.Series]] = field(default_factory=dict)
    # Atributos "de origem" (nascimento, demografia), que nada nos dados pode causar.
    # É conhecimento de especialista: Só a variante `background` do detector usa,
    # para medir quanto esse conhecimento acrescenta (D13 em DECISOES.md).
    background_roots: list[str] = field(default_factory=list)
    # Ordem das categorias de atributos categóricos ordinais (do menor para o maior),
    # usada para restrições do tipo "só aumenta" em categóricos.
    orders: dict[str, list[str]] = field(default_factory=dict)
    # Nome do atributo de idade (controle `age_only`, D29).
    age: str = "age"
    # Atributos medidos várias vezes na mesma pessoa, por grupo, em ordem no tempo. Só o
    # detector temporal usa (D43); vazio nas bases de um único momento.
    repeated: dict[str, list[str]] = field(default_factory=dict)

    @property
    def categorical(self) -> list[str]:
        return [f for f in self.features if f not in self.continuous]


def age_group(age: pd.Series) -> pd.Series:
    """Subgrupo de idade, com o corte de 25 anos usado na literatura de fairness."""
    return (age < 25).map({True: "<25", False: ">=25"})
