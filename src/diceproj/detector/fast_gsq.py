"""Teste G² esparso, com a mesma conta da `causal-learn` (D49).

A biblioteca (`Chisq_or_Gsq.chisq_or_gsq_test`) monta a tabela completa de contagens
(combinações do conjunto S × valores de x × valores de y) e calcula a estatística sobre todas
as células. Com |S| grande, a tabela tem até n × card(x) × card(y) células, quase todas zero.
Aqui a estatística é calculada só nas células não vazias:

    G² = 2 Σ O ln(O / E),  E = O(s, x) · O(s, y) / O(s)

Células com O = 0 contribuem 0 nas duas versões, e os graus de liberdade usam a mesma regra
(por estrato de S, desconta as linhas e colunas sem observações). A diferença é só a ordem da
soma em ponto flutuante: O p-valor pode diferir no último dígito, e a decisão (p > alfa) só
mudaria com um p-valor colado em alfa. `scripts/check_fast_pc.py` confere que o grafo é o
mesmo da biblioteca.
"""

from __future__ import annotations

import numpy as np
from scipy.stats import chi2


def gsq_pvalue(dataSXY: np.ndarray, cardSXY: np.ndarray) -> float:
    """Mesma entrada de `chisq_or_gsq_test`: `dataSXY` em (|S| + 2, n), códigos 0..card − 1."""
    cx, cy = int(cardSXY[-2]), int(cardSXY[-1])
    x, y = dataSXY[-2], dataSXY[-1]
    if len(cardSXY) > 2:
        cards = cardSXY[:-2]
        prod = np.ones_like(cards)
        prod[:-1] = np.cumprod(cards[1:][::-1])[::-1]
        s_key = np.dot(prod[None], dataSXY[:-2])[0]
        _, s_idx, n_s = np.unique(s_key, return_inverse=True, return_counts=True)
    else:
        s_idx = np.zeros(dataSXY.shape[1], dtype=np.int64)
        n_s = np.array([dataSXY.shape[1]])
    k = len(n_s)
    sx = np.bincount(s_idx * cx + x, minlength=k * cx)
    sy = np.bincount(s_idx * cy + y, minlength=k * cy)
    cells, counts = np.unique(s_idx * (cx * cy) + x * cy + y, return_counts=True)
    s = cells // (cx * cy)
    xv = (cells // cy) % cx
    yv = cells % cy
    expected = sx[s * cx + xv] * sy[s * cy + yv] / n_s[s]
    g2 = 2 * np.sum(counts * np.log(counts / expected))
    zero_rows = (sx.reshape(k, cx) == 0).sum(axis=1)
    zero_cols = (sy.reshape(k, cy) == 0).sum(axis=1)
    df = int(np.sum((cx - 1 - zero_rows) * (cy - 1 - zero_cols)))
    return 1 if df == 0 else float(chi2.sf(g2, df))
