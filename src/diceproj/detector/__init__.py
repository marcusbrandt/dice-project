"""Detector automático de atributos difíceis de mudar (semana 2).

Ideia: Calcular, só a partir dos dados, uma pontuação de dificuldade por atributo
e transformá-la nos parâmetros do DiCE (`explain.Constraints`).

Pontuações previstas:
1. Grafo causal (algoritmo PC): Atributos sem pais e com muitos descendentes
   tendem a ser exógenos e difíceis de mudar.
2. Previsibilidade condicional: R² de um regressor que prevê o atributo a partir
   dos demais. Alto = o atributo está "amarrado" aos outros.
3. Custo por percentil (Ustun et al., 2019): Esforço de mover o atributo,
   medido pelo deslocamento na distribuição.

Saída esperada de `score_features`: DataFrame com uma linha por atributo e
colunas `causal`, `r2`, `percentile_cost` e `difficulty` (combinada, de 0 a 1).
Depois, `to_constraints` aplica o limiar: Acima dele o atributo fica fixo,
abaixo ele recebe peso proporcional à dificuldade.
"""

from __future__ import annotations

import pandas as pd

from ..explain import Constraints


def score_features(train: pd.DataFrame) -> pd.DataFrame:
    raise NotImplementedError("Semana 2: implementar as três pontuações.")


def to_constraints(scores: pd.DataFrame, threshold: float = 0.7) -> Constraints:
    raise NotImplementedError("Semana 2: converter pontuações em restrições do DiCE.")
