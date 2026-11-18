"""Testes das peças que decidem os números do projeto. Rodar: `python -m pytest`.

São testes rápidos (sem DiCE): Métrica de acionabilidade, consenso das listas,
plausibilidade, restrições por cliente, teto de chamadas e preditor rápido.
"""

from __future__ import annotations

import copy
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from diceproj.datasets import DATASETS, Dataset  # noqa: E402
from diceproj.explain import BudgetedModel, CallBudgetExceeded, Constraints  # noqa: E402
from diceproj.metrics import compute_mads, evaluate_one, is_actionable  # noqa: E402
from diceproj.model import check_single_row_predictor, split_data, train_model  # noqa: E402
from diceproj.plausibility import PairPlausibility  # noqa: E402
from diceproj.reference import REFERENCES, consensus  # noqa: E402

DS = Dataset(name="toy", load=lambda: None, features=["age", "sex", "edu"],
             continuous=["age"], outcome="y", orders={"edu": ["low", "mid", "high"]})
QUERY = pd.Series({"age": 30, "sex": "F", "edu": "mid"})


def cf(**changes) -> pd.Series:
    return pd.Series({**QUERY.to_dict(), **changes})


# ------------------------------------------------------------ acionabilidade

def test_changing_an_immutable_attribute_is_not_actionable():
    ref = {"immutable": ["sex"], "increase_only": []}
    assert not is_actionable(QUERY, cf(sex="M"), ref, DS)
    assert is_actionable(QUERY, cf(age=25), ref, DS)


def test_increase_only_accepts_increase_and_rejects_decrease():
    ref = {"immutable": [], "increase_only": ["age", "edu"]}
    assert is_actionable(QUERY, cf(age=35, edu="high"), ref, DS)
    assert not is_actionable(QUERY, cf(age=29), ref, DS)
    assert not is_actionable(QUERY, cf(edu="low"), ref, DS)  # ordem das categorias


def test_evaluate_one_without_counterfactuals_counts_as_no_recourse():
    out = evaluate_one(QUERY, None, None, 4, {"age": 1.0}, {"immutable": []}, DS)
    assert out["found"] == 0 and out["has_actionable"] == 0
    assert out["has_actionable_plausible"] == 0


def test_mad_zero_falls_back():
    train = pd.DataFrame({"x": [0, 0, 0, 0, 10]})
    assert compute_mads(train, ["x"])["x"] == 1.0
    assert compute_mads(train, ["x"], zero_fallback="std")["x"] == pytest.approx(train["x"].std())


# ------------------------------------------------------------------ consenso

def test_consensus_needs_half_of_the_lists_and_ties_go_to_increase_only():
    lists = [
        {"name": "a", "immutable": ["sex", "age"], "increase_only": []},
        {"name": "b", "immutable": ["sex"], "increase_only": ["age"]},
        {"name": "c", "immutable": [], "increase_only": []},
        {"name": "d", "immutable": ["race"], "increase_only": []},
    ]
    out = consensus(lists)
    assert out["immutable"] == ["sex"]          # 2 de 4
    assert out["increase_only"] == ["age"]      # empate de tipo: Só aumenta
    assert "race" not in out["immutable"]       # 1 de 4


def test_published_consensus_lists_are_the_registered_ones():
    # Trava as listas usadas nos resultados publicados (D16, D28).
    german, adult, compas = (REFERENCES[n]["consensus"] for n in ("german", "adult", "compas"))
    assert (german["immutable"], german["increase_only"]) == (
        ["foreign_worker", "personal_status_sex"], ["age"])
    assert (adult["immutable"], adult["increase_only"]) == (["age", "race", "sex"], [])
    assert (compas["immutable"], compas["increase_only"]) == (
        ["age", "c_charge_degree", "race", "sex"], [])
    taiwan = REFERENCES["taiwan"]["consensus"]  # D45: Ustun + StEP (com 2 listas, a união)
    assert (taiwan["immutable"], taiwan["increase_only"]) == (
        ["AGE", "MARRIAGE", "PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6", "SEX"],
        ["EDUCATION"])


def test_group_lists_match_the_member_csvs():
    # A lista `group` de reference.py é cópia da maioria dos CSVs (D44).
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "scripts"))
    from group_agreement import majority_lists

    template = pd.read_csv(root / "docs" / "lista_grupo" / "modelo.csv")
    for base, group in majority_lists(root / "docs" / "lista_grupo").items():
        assert REFERENCES[base]["group"] == group, base
        allowed = set(template.loc[template["base"] == base, "atributo"])
        for ref in REFERENCES[base].values():
            assert set(ref["immutable"]) | set(ref.get("increase_only", [])) <= allowed


def test_reference_attributes_exist_in_the_datasets():
    for name, refs in REFERENCES.items():
        if name not in DATASETS:  # Taiwan: Base ainda não carregada; ver o teste abaixo
            continue
        for ref in refs.values():
            marked = set(ref["immutable"]) | set(ref.get("increase_only", []))
            assert marked <= set(DATASETS[name].features), (name, ref["name"])


# ------------------------------------------------------------- plausibilidade

def test_only_new_rare_pairs_are_implausible():
    train = pd.DataFrame({"sex": ["M"] * 500 + ["F"] * 500,
                          "rel": ["Husband"] * 500 + ["Wife"] * 500})
    pl = PairPlausibility(train, ["sex", "rel"])
    q = pd.Series({"sex": "M", "rel": "Husband"})
    assert pl.is_implausible(q, pd.Series({"sex": "M", "rel": "Wife"}))
    assert not pl.is_implausible(q, pd.Series({"sex": "F", "rel": "Wife"}))
    odd = pd.Series({"sex": "M", "rel": "Wife"})  # par raro que a pessoa já tinha
    assert not pl.is_implausible(odd, odd)


# ---------------------------------------------------------------- restrições

def test_increase_only_becomes_a_per_client_range():
    cons = Constraints(increase_only=["age", "edu"], orders=DS.orders)
    cons._max = {"age": 75}
    assert cons.range_for(QUERY) == {"age": [30, 75], "edu": ["mid", "high"]}
    assert Constraints().range_for(QUERY) is None


# ------------------------------------------------------------ teto de chamadas

class _Constant:
    classes_ = np.array([0, 1])

    def predict_proba(self, X):
        return np.tile([0.3, 0.7], (len(X), 1))


def test_budget_raises_after_the_limit_and_resets():
    m = BudgetedModel(_Constant(), budget=3)
    X = pd.DataFrame({"a": [1]})
    for _ in range(3):
        m.predict_proba(X)
    with pytest.raises(CallBudgetExceeded):
        m.predict_proba(X)
    m.reset(None)
    for _ in range(10):
        m.predict_proba(X)
    assert m.calls == 10


def test_budgeted_model_survives_pickling():
    # Os workers do joblib recebem o modelo por pickle (o __getattr__ já entrou em
    # recursão aqui uma vez).
    m = pickle.loads(pickle.dumps(BudgetedModel(_Constant(), budget=5)))
    assert m.budget == 5 and list(m.classes_) == [0, 1]


# ------------------------------------------------------------ preditor rápido

def test_single_row_predictor_is_bitwise_identical_on_german():
    ds = DATASETS["german"]
    split = split_data(ds.load(), ds.outcome, seed=0)
    model, _ = train_model(split, ds, seed=0)
    fast = check_single_row_predictor(model, split.test[ds.features], n=50)
    row = split.test[ds.features].iloc[[0]]
    assert np.array_equal(fast.predict_proba(row), model.predict_proba(row))


def test_noise_validity_is_one_far_from_the_boundary_and_lower_near_it():
    from diceproj.metrics import noise_validity

    class Threshold:  # aprova quando x >= 10
        def predict_proba(self, X):
            p = (X["x"].to_numpy() >= 10).astype(float)
            return np.column_stack([1 - p, p])

    train = pd.DataFrame({"x": np.arange(0.0, 21.0), "c": ["a"] * 21})
    cfs = pd.DataFrame({"x": [20.0, 10.0], "c": ["a", "a"]})
    kept = noise_validity(cfs, Threshold(), train, ["x"], scale=0.05, draws=400, seed=0)
    assert kept[0] == 1.0
    assert 0.35 < kept[1] < 0.65
    again = noise_validity(cfs, Threshold(), train, ["x"], scale=0.05, draws=400, seed=0)
    assert (kept == again).all()


# ------------------------------------------------------------ backend PyTorch (D31)

def test_torch_gradient_respects_constraints_and_does_not_leak_ranges():
    """Com o `gradient`: Atributo fixo não muda, a idade não diminui e a faixa de um
    cliente não vaza para o seguinte (o DicePyTorch grava a faixa no `data_interface`)."""
    pytest.importorskip("torch")
    from diceproj.explain import generate
    from diceproj.model_torch import build_torch_explainer, train_torch_model

    ds = DATASETS["german"]
    split = split_data(ds.load(), ds.outcome, seed=42)
    clf, report, data = train_torch_model(split, ds, seed=42, epochs=30)
    clf2, report2, _ = train_torch_model(split, ds, seed=42, epochs=30)
    assert report == report2  # treino reprodutível (o run_robustness.py depende disso)

    explainer = build_torch_explainer(clf, data)
    denied = split.test[clf.predict(split.test[ds.features]) == 0]
    # O mais velho primeiro: Se a faixa vazasse, o segundo cliente herdaria o piso dele.
    queries = denied.sort_values("age", ascending=False).iloc[[0, -1]].reset_index(drop=True)
    cons = Constraints(features_to_vary=[f for f in ds.features if f != "personal_status_sex"],
                       increase_only=["age"])
    before = copy.deepcopy(explainer.data_interface.permitted_range)
    sets = generate(explainer, queries, cons, ds.features, total_cfs=2, seed=42,
                    train=split.train, n_jobs=1, call_budget=None)
    assert explainer.data_interface.permitted_range == before
    assert any(s is not None for s in sets)
    for (_, q), cfs in zip(queries.iterrows(), sets):
        if cfs is None:
            continue
        assert (cfs["personal_status_sex"] == q["personal_status_sex"]).all()
        assert (cfs["age"].astype(float) >= q["age"]).all()


# ------------------------------------------------------------- detector temporal

def test_temporal_detector_frees_only_groups_that_change_within_people():
    from diceproj.detector.temporal import temporal_constraints, temporal_scores, within_share

    rng = np.random.default_rng(0)
    n, months = 2000, 6
    person = rng.normal(0, 1, size=(n, 1))
    # `moving`: Metade da variância é de mês para mês. `stable`: Quase só entre pessoas.
    moving = person + rng.normal(0, 1, size=(n, months))
    stable = person + rng.normal(0, 0.1, size=(n, months))
    assert abs(within_share(moving) - 0.5 * (months - 1) / months) < 0.05
    assert within_share(stable) < 0.02
    assert within_share(np.ones((5, 3))) == 0.0

    cols = {"M": [f"m{t}" for t in range(months)], "S": [f"s{t}" for t in range(months)]}
    train = pd.DataFrame(np.hstack([moving, stable]), columns=cols["M"] + cols["S"])
    train["sex"] = rng.choice(["F", "M"], size=n)
    features = ["sex"] + cols["M"] + cols["S"]
    scores = temporal_scores(train, cols)
    assert scores.loc["M", "within_share"] >= 0.10 > scores.loc["S", "within_share"]

    cons = temporal_constraints(scores, features)
    assert cons.features_to_vary == cols["M"]  # `sex` não repete: Fixo
    variant = temporal_constraints(scores, features, fix_unrepeated=False)
    assert variant.features_to_vary == ["sex"] + cols["M"]


def test_taiwan_dataset_describes_the_protocol():
    ds = DATASETS["taiwan"]
    assert ds.age == "AGE" and ds.background_roots == ["SEX", "AGE"]
    assert set(ds.categorical) == {"SEX", "EDUCATION", "MARRIAGE"}
    assert sum(len(c) for c in ds.repeated.values()) == 18
    assert {c for cols in ds.repeated.values() for c in cols} <= set(ds.continuous)


def test_fast_pc_gives_the_library_result_on_german():
    # D48: O esqueleto paralelo tem de dar o mesmo grafo e os mesmos conjuntos separadores.
    from causallearn.search.ConstraintBased.PC import pc

    from diceproj.detector import _discretize
    from diceproj.detector.fast_pc import patched_skeleton

    ds = DATASETS["german"]
    train = split_data(ds.load(), ds.outcome, seed=42).train[ds.features]
    data = _discretize(train, [f for f in ds.continuous if f in ds.features], 5)
    kwargs = dict(alpha=0.05, indep_test="gsq", stable=True, show_progress=False,
                  node_names=list(ds.features))
    original = pc(data, **kwargs)
    with patched_skeleton(2):
        fast = pc(data, **kwargs)
    assert np.array_equal(original.G.graph, fast.G.graph)
    assert repr(original.sepset.tolist()) == repr(fast.sepset.tolist())
