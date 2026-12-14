"""Plausibilidade de contrafactuais a partir dos dados (D21 e D22 em DECISOES.md).

Um contrafactual é implausível se cria um par de valores categóricos que quase não
existe no treino (frequência abaixo de `min_frac`) e que a pessoa original não
tinha. Ex.: No Adult, `sex = Male` com `relationship = Wife`.

Usada de duas formas:
- Métrica (`metrics.evaluate_one`): Fração de contrafactuais implausíveis.
- Filtro (`explain.generate`, D22): Gera mais contrafactuais e descarta os
  implausíveis. Usa só os dados, sem especialista e sem modificar o DiCE.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations

import pandas as pd


class PairPlausibility:
    """Pares de valores categóricos raros no treino (frequência < `min_frac`)."""

    def __init__(self, train: pd.DataFrame, categorical: list[str], min_frac: float = 0.001):
        self.pairs = list(combinations(categorical, 2))
        self.min_count = min_frac * len(train)
        self.counts = {(a, b): Counter(zip(train[a], train[b])) for a, b in self.pairs}

    def rare_pairs(self, row: pd.Series) -> set:
        return {(a, b, row[a], row[b]) for a, b in self.pairs
                if self.counts[(a, b)][(row[a], row[b])] < self.min_count}

    def is_implausible(self, query: pd.Series, cf: pd.Series) -> bool:
        return bool(self.rare_pairs(cf) - self.rare_pairs(query))
