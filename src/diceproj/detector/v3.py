"""EXPLORATÓRIO (D54): Não é o detector congelado (D26) e não entra nos resultados do artigo.
As correções foram escolhidas olhando German e COMPAS; só o Adult e a Taiwan servem de
avaliação. Ver `docs/analise_sugestoes_ricardo.md`.

Detector v3 (análise pós-diagnóstico): Correção de cardinalidade, escala e acoplamento.

Mantém o detector congelado (`src/diceproj/detector/__init__.py`, D26) intacto e implementa
as três correções matemáticas identificadas na análise pós-diagnóstico:

1. Viés de cardinalidade nos categóricos (`percentile_cost_v3`):
   Em uma distribuição uniforme com K categorias, `1 - max_{c != v} P(X = c)` vale
   `1 - 1/K`, crescendo de 0,50 (K=2, ex.: `sex`) até 0,93 (K=14, ex.: `occupation`).
   Multiplicar a frequência da categoria alternativa mais comum por `K / 2` (limitada a 1)
   nivela qualquer distribuição uniforme em 0,50.

2. Desalinhamento de escala entre contínuos e categóricos (`percentile_cost_v3`):
   Em uma distribuição Normal, o deslocamento médio de +1 MAD na distribuição acumulada vale
   `Phi(Phi^{-1}(0,75) / sqrt(2)) - 1/2 ~ 0,1833`, mantendo todos os contínuos abaixo de
   0,22 e todos os categóricos acima de 0,50. Multiplicar o deslocamento contínuo por 3
   alinha a referência Normal (~0,55) à referência categórica (0,50).

3. Sinal da previsibilidade condicional (`r2`) e pesos de MAD zero (`to_constraints_v3`):
   Atributos com R² alto são alavancas acopladas do domínio (`relationship`, `credit_amount`,
   `priors_count`), cuja coerência conjunta já é tratada pelo filtro de plausibilidade,
   enquanto atributos demográficos exógenos têm R² baixo. Substituir o posto `r_R²` por
   `1 - r_R²` evita bloquear as alavancas do modelo. Nos contínuos com MAD zero, usa o
   desvio-padrão do treino nos pesos (`1 / std`) em vez do fallback `1.0`.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..explain import Constraints
from . import CAUSAL_MODES, _mad, causal_graph, causal_scores, predictability


def _mad_std(col: pd.Series) -> float:
    """MAD do atributo; se for zero (>50% de zeros), usa o desvio-padrão (como em D12)."""
    col = col.astype(float)
    mad = float(np.median(np.abs(col - col.median())))
    if mad > 0:
        return mad
    std = float(col.std())
    return std if std > 0 else 1.0


def _norm_rank(s: pd.Series) -> pd.Series:
    r = s.rank(pct=True, method="average")
    return (r - r.min()) / (r.max() - r.min()) if r.max() > r.min() else r * 0.0


def percentile_cost_v3(train: pd.DataFrame, continuous: list[str],
                       cont_scale: float = 3.0) -> pd.Series:
    """Custo por percentil corrigido quanto à cardinalidade K e à escala contínua."""
    out = {}
    for f in train.columns:
        col = train[f]
        if f in continuous:
            vals = col.astype(float).to_numpy()
            step = _mad(col)
            x = np.sort(vals)
            cdf = lambda v: np.searchsorted(x, v, side="right") / len(x)  # noqa: E731
            shift = float(np.mean(cdf(vals + step) - cdf(vals)))
            out[f] = min(1.0, cont_scale * shift)
        else:
            freq = col.value_counts(normalize=True)
            k = len(freq)
            alt = {c: min(1.0, (k / 2.0) * freq.drop(c).max()) for c in freq.index}
            out[f] = float(np.mean([1.0 - alt[v] for v in col]))
    return pd.Series(out, name="percentile_cost_v3")


def score_features_v3(
    train: pd.DataFrame,
    features: list[str],
    continuous: list[str],
    seed: int = 42,
    alpha: float = 0.05,
    causal_mode: str = "skeleton",
    roots: list[str] | None = None,
    weights: tuple[float, float, float] = (0.4, 0.4, 0.2),
    cont_scale: float = 3.0,
    cache: dict | None = None,
    precomputed: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Calcula as pontuações do Detector v3 para cada atributo.

    `weights`: Pesos `(w_causal, w_pcost_v3, w_unpred)` para o posto da conectividade
    causal, do custo por percentil corrigido e da imprevisibilidade `(1 - r_R²)`.
    Se `precomputed` for fornecido (ex.: DataFrame lido de `scores_skeleton.json`),
    reaproveita `causal`, `r2` e `percentile_cost` sem rodar o PC nem a floresta de novo.
    """
    if causal_mode not in CAUSAL_MODES:
        raise ValueError(f"causal_mode: {CAUSAL_MODES}")
    X = train[features].reset_index(drop=True) if train is not None else None
    cont = [f for f in continuous if f in features]

    if precomputed is not None:
        scores = precomputed.copy()
    else:
        if X is None:
            raise ValueError("Forneça `train` ou `precomputed`.")
        graph = causal_graph(X, cont, alpha=alpha,
                             roots=roots if causal_mode == "background" else None)
        causal = causal_scores(graph)
        causal.index = features
        causal["causal"] = (causal["connectivity"] if causal_mode == "skeleton"
                            else causal["causal_directed"])
        cache = {} if cache is None else cache
        if "r2" not in cache:
            cache["r2"] = predictability(X, cont, seed=seed)
        scores = causal.join(cache["r2"])

    if X is not None:
        scores["percentile_cost_v3"] = percentile_cost_v3(X, cont, cont_scale=cont_scale)
    else:
        # D54: Sem os dados, o custo corrigido dos categóricos não pode ser calculado. A
        # versão anterior aproximava e fixava à mão o custo da raça no COMPAS (0,456), o que
        # muda quais atributos ficam fixos. Agora exige os dados.
        raise ValueError("percentile_cost_v3 precisa dos dados de treino (`train`)")

    r_causal = _norm_rank(scores["causal"])
    r_pcost = _norm_rank(scores["percentile_cost_v3"])
    r_unpred = 1.0 - _norm_rank(scores["r2"])

    wc, wp, wu = weights
    scores["difficulty_v3_equal"] = (r_causal + r_pcost + r_unpred) / 3.0
    scores["difficulty_v3"] = wc * r_causal + wp * r_pcost + wu * r_unpred
    scores["continuous"] = scores.index.isin(cont)
    if X is not None:
        scores["mad"] = [(_mad(X[f]) if f in cont else np.nan) for f in features]
        scores["mad_std"] = [(_mad_std(X[f]) if f in cont else np.nan) for f in features]
    return scores.sort_values("difficulty_v3", ascending=False)


def to_constraints_v3(scores: pd.DataFrame, threshold: float = 0.6,
                      weight_scale: float = 0.0, col: str = "difficulty_v3",
                      use_std_fallback: bool = True) -> Constraints:
    """Converte as pontuações do Detector v3 em `Constraints` do DiCE."""
    fixed = scores.index[scores[col] >= threshold]
    vary = [f for f in scores.index if f not in fixed]
    cont = scores[scores["continuous"]]
    mad_col = "mad_std" if (use_std_fallback and "mad_std" in cont.columns) else "mad"
    weights = {f: float((1.0 / r[mad_col]) * (1.0 + weight_scale * r[col]))
               for f, r in cont.iterrows()}
    return Constraints(features_to_vary=vary, feature_weights=weights)
