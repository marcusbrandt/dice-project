"""Detector automático de atributos difíceis de mudar (semana 2).

Ideia: Calcular, só a partir dos dados, uma pontuação de dificuldade por atributo
e transformá-la nos parâmetros do DiCE (`explain.Constraints`).

Pontuações:
1. `causal` (grafo causal, algoritmo PC), em três modos (D13 em DECISOES.md):
   - `skeleton` (padrão, versão 2): Fração dos outros atributos ligados a este no
     grafo, sem considerar a direção. Mudar um atributo muito conectado tende a
     deixar a pessoa inconsistente com muitos outros. Usa só a parte do PC que é
     confiável (o esqueleto), porque a orientação das arestas errou justamente os
     atributos demográficos (`job -> age`, `education -> sex`).
   - `directed` (versão 1): Média de "exogeneidade" (fração das arestas que saem
     do atributo) e da fração de descendentes.
   - `background`: Igual a `directed`, mas o PC recebe conhecimento de fundo:
     Nenhuma aresta pode entrar nos atributos de `Dataset.background_roots`. É
     conhecimento de especialista, e serve só como variante de comparação.
2. `r2` (previsibilidade condicional): R² com validação cruzada de um modelo que
   prevê o atributo a partir dos demais. Para categóricos, o análogo é o
   pseudo-R² de McFadden (1 - log-loss do modelo / log-loss da distribuição
   marginal). Alto = o atributo está "amarrado" aos outros. Em bases grandes,
   usa uma amostra de até 10 mil linhas.
3. `percentile_cost` (Ustun et al., 2019): Deslocamento médio no percentil da
   distribuição ao mover o atributo um passo (1 MAD, ou 1 unidade se a MAD for
   zero) para cima. Para categóricos: 1 - frequência da categoria alternativa
   mais comum (mudar para uma categoria rara custa mais).

As três pontuações têm escalas diferentes, então `difficulty` é a média dos
postos normalizados (0 a 1) de cada uma entre os atributos.

O detector não usa a variável de saída nem as listas de `reference.py`.

Limitação do DiCE (`genetic`): A perda de proximidade só usa os pesos dos
atributos contínuos. Por isso, um categórico difícil só pode ser tratado
fixando-o (`features_to_vary`); o peso só afeta contínuos.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from ..explain import Constraints

SCORES = ["causal", "r2", "percentile_cost"]


def _mad(col: pd.Series) -> float:
    col = col.astype(float)
    mad = float(np.median(np.abs(col - col.median())))
    return mad if mad > 0 else 1.0


# ---------------------------------------------------------------- 1. causal

def _discretize(train: pd.DataFrame, continuous: list[str], bins: int) -> np.ndarray:
    """Codifica tudo como inteiros: contínuos em quantis, categóricos em rótulos."""
    cols = []
    for f in train.columns:
        if f in continuous:
            codes = pd.qcut(train[f].astype(float), q=bins, labels=False, duplicates="drop")
        else:
            codes = pd.Series(pd.factorize(train[f])[0])
        cols.append(np.asarray(codes, dtype=float))
    return np.column_stack(cols)


def causal_graph(train: pd.DataFrame, continuous: list[str], alpha: float = 0.05,
                 bins: int = 5, roots: list[str] | None = None, fast: bool = True,
                 n_jobs: int = -1, stats: list | None = None,
                 skeleton_cache: dict | None = None,
                 max_depth: int | None = None) -> np.ndarray:
    """Roda o PC com teste G² (dados mistos discretizados).

    `roots`: Atributos que não podem ter pais (conhecimento de fundo).
    `fast` (D48): Esqueleto em paralelo (`fast_pc`), com o mesmo resultado da biblioteca
    (conferido em `scripts/check_fast_pc.py`). `n_jobs=-1` usa todos os núcleos.
    `stats` recebe testes e tempo por profundidade; `skeleton_cache` reaproveita o
    esqueleto entre chamadas com os mesmos dados. `max_depth` (D58, só com `fast`): Para o
    esqueleto nessa profundidade; é uma aproximação, usada só para guardar o grafo da
    Taiwan sem rodar o PC inteiro. O detector congelado usa o PC completo (`None`).
    Devolve a matriz do causal-learn: `G[i, j] == -1 and G[j, i] == 1` é i -> j;
    os dois -1 é aresta não orientada.
    """
    from causallearn.search.ConstraintBased.PC import pc
    from causallearn.utils.PCUtils.BackgroundKnowledge import BackgroundKnowledge

    names = list(train.columns)
    bk = None
    if roots:
        bk = BackgroundKnowledge()
        for r in roots:
            for other in names:
                if other != r and other not in roots:
                    bk.add_forbidden_by_pattern(f"^{other}$", f"^{r}$")
    data = _discretize(train, continuous, bins)
    if not fast:
        if max_depth is not None:
            raise ValueError("max_depth só existe no PC paralelo (fast=True)")
        cg = pc(data, alpha=alpha, indep_test="gsq", stable=True, show_progress=False,
                node_names=names, background_knowledge=bk)
        return cg.G.graph
    import os

    from .fast_pc import patched_skeleton
    jobs = os.cpu_count() if n_jobs == -1 else n_jobs
    with patched_skeleton(jobs, stats=stats, skeleton_cache=skeleton_cache, max_depth=max_depth):
        cg = pc(data, alpha=alpha, indep_test="gsq", stable=True, show_progress=False,
                node_names=names, background_knowledge=bk)
    return cg.G.graph


def causal_scores(graph: np.ndarray) -> pd.DataFrame:
    p = graph.shape[0]
    directed = (graph == -1) & (graph.T == 1)  # directed[i, j]: i -> j
    undirected = (graph == -1) & (graph.T == -1)
    rows = []
    for i in range(p):
        n_par, n_chi, n_und = directed[:, i].sum(), directed[i, :].sum(), undirected[i, :].sum()
        degree = n_par + n_chi + n_und
        # Aresta não orientada conta meio pai.
        exog = 1.0 if degree == 0 else 1.0 - (n_par + 0.5 * n_und) / degree
        # Descendentes pelas arestas orientadas (busca em largura).
        seen, frontier = set(), [i]
        while frontier:
            nxt = [j for k in frontier for j in np.flatnonzero(directed[k]) if j not in seen and j != i]
            seen.update(nxt)
            frontier = nxt
        desc = len(seen) / (p - 1)
        rows.append({"parents": int(n_par), "children": int(n_chi), "undirected": int(n_und),
                     "exogeneity": exog, "descendants": desc,
                     "connectivity": degree / (p - 1),
                     "causal_directed": 0.5 * exog + 0.5 * desc})
    return pd.DataFrame(rows)


# ------------------------------------------------------------ 2. previsibilidade

def predictability(train: pd.DataFrame, continuous: list[str], seed: int = 42,
                   folds: int = 5, max_rows: int = 10_000, n_jobs: int = -1) -> pd.Series:
    """R² (ou pseudo-R²) com validação cruzada.

    Usa no máximo `max_rows` linhas (amostra fixa pela semente), porque a
    floresta é a etapa lenta em bases grandes como o Adult.
    """
    if len(train) > max_rows:
        train = train.sample(n=max_rows, random_state=seed)
    out = {}
    cv = KFold(folds, shuffle=True, random_state=seed)
    for f in train.columns:
        X = train.drop(columns=f)
        cats = [c for c in X.columns if c not in continuous]
        pre = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), cats)],
                                remainder="passthrough")
        y = train[f]
        if f in continuous:
            est = Pipeline([("pre", pre), ("rf", RandomForestRegressor(
                n_estimators=200, min_samples_leaf=5, random_state=seed, n_jobs=n_jobs))])
            pred = cross_val_predict(est, X, y.astype(float), cv=cv)
            sst = float(((y - y.mean()) ** 2).sum())
            score = 1.0 - float(((y - pred) ** 2).sum()) / sst
        else:
            est = Pipeline([("pre", pre), ("rf", RandomForestClassifier(
                n_estimators=200, min_samples_leaf=5, random_state=seed, n_jobs=n_jobs))])
            with warnings.catch_warnings():  # categorias raras faltam em alguns folds
                warnings.simplefilter("ignore")
                proba = cross_val_predict(est, X, y, cv=cv, method="predict_proba")
            classes = np.sort(y.unique())
            idx = np.searchsorted(classes, y)
            ll_model = -np.mean(np.log(np.clip(proba[np.arange(len(y)), idx], 1e-6, 1)))
            freq = y.value_counts(normalize=True).reindex(classes).to_numpy()
            ll_marg = -np.mean(np.log(freq[idx]))
            score = 1.0 - ll_model / ll_marg
        out[f] = float(np.clip(score, 0.0, 1.0))
    return pd.Series(out, name="r2")


# ---------------------------------------------------------- 3. custo percentil

def percentile_cost(train: pd.DataFrame, continuous: list[str]) -> pd.Series:
    out = {}
    for f in train.columns:
        col = train[f]
        if f in continuous:
            x = np.sort(col.astype(float).to_numpy())
            step = _mad(col)
            cdf = lambda v: np.searchsorted(x, v, side="right") / len(x)  # noqa: E731
            vals = col.astype(float).to_numpy()
            out[f] = float(np.mean(cdf(vals + step) - cdf(vals)))
        else:
            freq = col.value_counts(normalize=True)
            alt = {c: freq.drop(c).max() for c in freq.index}
            out[f] = float(np.mean([1.0 - alt[v] for v in col]))
    return pd.Series(out, name="percentile_cost")


# -------------------------------------------------------------- interface

CAUSAL_MODES = ["skeleton", "directed", "background"]


def score_features(train: pd.DataFrame, features: list[str], continuous: list[str],
                   seed: int = 42, alpha: float = 0.05, causal_mode: str = "skeleton",
                   roots: list[str] | None = None,
                   components: list[str] | None = None,
                   cache: dict | None = None, n_jobs: int = -1,
                   weights: dict[str, float] | None = None) -> pd.DataFrame:
    """Uma linha por atributo, colunas `causal`, `r2`, `percentile_cost`, `difficulty`.

    `train` pode conter a coluna de saída; ela é descartada (o detector usa só X).
    `roots` só é usado com `causal_mode="background"`. `components` escolhe quais
    pontuações entram em `difficulty` (padrão: as três). A versão 3 (D25) usa
    `["causal", "percentile_cost"]`: R² alto indica atributo acoplado, e o
    acoplamento fica a cargo do filtro de plausibilidade.

    `cache`: Dicionário reaproveitado entre chamadas com o mesmo `train` e a mesma
    semente. A previsibilidade (a etapa lenta) e o custo por percentil não dependem do
    modo causal, então são calculados uma vez só.

    `weights`: Peso de cada pontuação em `components` (soma 1). Padrão: Pesos iguais, o
    detector congelado (D26). Outros pesos são só a análise exploratória (D53).
    """
    components = list(components or SCORES)
    if not set(components) <= set(SCORES):
        raise ValueError(f"components: subconjunto de {SCORES}")
    if causal_mode not in CAUSAL_MODES:
        raise ValueError(f"causal_mode: {CAUSAL_MODES}")
    if causal_mode == "background" and not roots:
        raise ValueError("causal_mode='background' exige `roots`")
    X = train[features].reset_index(drop=True)
    cont = [f for f in continuous if f in features]
    cache = {} if cache is None else cache
    pc_stats: list = []
    graph = causal_graph(X, cont, alpha=alpha, roots=roots if causal_mode == "background" else None,
                         stats=pc_stats, skeleton_cache=cache.setdefault("skeleton", {}),
                         n_jobs=n_jobs)
    if pc_stats:  # testes e tempo por profundidade do PC (D48)
        cache.setdefault("pc_stats", {})[causal_mode] = pc_stats
    cache.setdefault("graph", {})[causal_mode] = graph  # para guardar as arestas (D58)
    causal = causal_scores(graph)
    causal.index = features
    causal["causal"] = causal["connectivity"] if causal_mode == "skeleton" else causal["causal_directed"]
    if "r2" not in cache:
        cache["r2"] = predictability(X, cont, seed=seed, n_jobs=n_jobs)
        cache["percentile_cost"] = percentile_cost(X, cont)
    scores = causal.join(cache["r2"]).join(cache["percentile_cost"])
    ranks = scores[components].rank(pct=True, method="average")
    norm = (ranks - ranks.min()) / (ranks.max() - ranks.min())
    if weights is None:
        scores["difficulty"] = norm.mean(axis=1)
    else:
        w = pd.Series(weights, dtype=float).reindex(components).fillna(0.0)
        if not np.isclose(w.sum(), 1.0):
            raise ValueError("weights: a soma precisa ser 1")
        scores["difficulty"] = (norm * w).sum(axis=1)
    scores["continuous"] = scores.index.isin(cont)
    scores["mad"] = [(_mad(X[f]) if f in cont else np.nan) for f in features]
    return scores.sort_values("difficulty", ascending=False)


# Configuração congelada (D26 em DECISOES.md), escolhida só no Adult: Pontuação causal
# `skeleton`, as três pontuações, limiar 0,6, sem peso extra nos contínuos, e filtro
# de plausibilidade com fator 3 (`run_baseline.py --oversample 3`).
FROZEN = {"causal_mode": "skeleton", "components": SCORES, "threshold": 0.6,
          "weight_scale": 0.0, "oversample": 3}


# Análise exploratória (D53): Melhor peso na lista principal do Adult (base de
# desenvolvimento), grade de 0,1, média de 5 sementes (`scripts/weights_analysis.py`).
# Não substitui o congelado; entra só na condição `detector_pesos` de `run_baseline.py`.
WEIGHTS_ADULT = {"causal": 0.8, "r2": 0.0, "percentile_cost": 0.2}


def to_constraints(scores: pd.DataFrame, threshold: float = 0.6,
                   weight_scale: float = 0.0) -> Constraints:
    """Acima do limiar o atributo fica fixo; abaixo, contínuos ficam mais caros.

    Peso de um contínuo = (1 / MAD) * (1 + weight_scale * difficulty). Com
    `difficulty = 0` é o `inverse_mad` padrão do DiCE. O dicionário precisa
    trazer todos os contínuos: O DiCE usa 1/max para os que faltarem.
    """
    fixed = scores.index[scores["difficulty"] >= threshold]
    vary = [f for f in scores.index if f not in fixed]
    cont = scores[scores["continuous"]]
    weights = {f: float((1.0 / r.mad) * (1.0 + weight_scale * r.difficulty))
               for f, r in cont.iterrows()}
    return Constraints(features_to_vary=vary, feature_weights=weights)
