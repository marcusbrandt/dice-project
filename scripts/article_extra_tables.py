"""Tabelas extras da versão longa do artigo, a partir de resultados já gravados (D61).

Não roda o DiCE nem o PC: Lê `results/seeds/`, `results/weights/`, `results/v3/` e
`results/seeds/subgroups.json`. Saída: `results/article/extra.json` e as linhas LaTeX das
tabelas impressas na tela.

- Plausibilidade (Tabela IV) e base de Taiwan (Tabela VI) com média e desvio de 5 sementes.
- Ranking completo: Acaso (precisão média esperada de uma ordem sorteada), detector, cada pontuação sozinha, regra "categórico primeiro",
  peso escolhido no Adult, uma por base, todas (deixa a base de fora) e oráculo.
- Subgrupos: Número de clientes e taxa por condição.
- Atributos fixados pelo detector em cada base, com o número de sementes.
- Versão corrigida nas quatro listas da base de Taiwan.
- Testes do PC por profundidade na semente 42 da base de Taiwan.

Uso: python scripts/article_extra_tables.py
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from diceproj.datasets import get_dataset  # noqa: E402
from diceproj.reference import REFERENCES  # noqa: E402  (só avaliação)
from weights_analysis import (MAIN, SEEDS, SINGLES, ap, best, chance, grid,  # noqa: E402
                              load_scores, norm_ranks)

SEEDS_DIR = ROOT / "results" / "seeds"
OUT = ROOT / "results" / "article"


def chance_random(features, ref: dict) -> float:
    """Precisão média esperada de uma ordem sorteada, sem empates (valor exato).

    Com p atributos, m deles na lista e H_p o p-ésimo número harmônico:
    E[AP] = (m − 1)/(p − 1) + (p − m)/(p(p − 1))·H_p. É maior que a prevalência m/p
    (`weights_analysis.chance`), que é a precisão média de uma ordem toda empatada.
    """
    universe = [f for f in features if f in ref.get("judged", features)]
    positives = set(ref["immutable"]) | set(ref.get("increase_only", []))
    p, m = len(universe), sum(f in positives for f in universe)
    harmonic = sum(1 / k for k in range(1, p + 1))
    return (m - 1) / (p - 1) + (p - m) / (p * (p - 1)) * harmonic


def fmt(x: float, nd: int = 1) -> str:
    return f"{x:.{nd}f}".replace(".", "{,}")


def ms(vals: list[float], scale: float = 100.0, nd: int = 1) -> str:
    """Média (desvio) no formato do artigo; desvio-padrão amostral das sementes."""
    v = [scale * x for x in vals]
    return f"{fmt(st.mean(v), nd)} ({fmt(st.stdev(v), nd)})"


def posthoc(base: str, cond: str, key: str) -> list[float]:
    return [json.loads((SEEDS_DIR / base / f"seed{s}" / "posthoc.json").read_text())
            ["conditions"][cond][key] for s in SEEDS]


def table_posthoc() -> list[str]:
    rows = []
    names = {"original": "Original", "detector": "Detector", "age_only": r"\texttt{age\_only}",
             "detector_bk": "Detector + fundo"}
    for base, label in [("german", "German"), ("adult", "Adult"), ("compas", "COMPAS")]:
        for i, (c, n) in enumerate(names.items()):
            vals = [ms(posthoc(base, c, k)) for k in
                    ("has_actionable_plausible", "has_actionable_knn",
                     "has_actionable_plausible_no_madzero")]
            rows.append(f"{label if i == 0 else ''} & {n} & " + " & ".join(vals) + r" \\")
        rows.append(r"\midrule")
    return rows[:-1]


def table_taiwan() -> list[str]:
    conds = [("original", "Original"), ("manual", "Manual (grupo)"),
             ("manual_group_window", "Manual (janela móvel)"), ("age_only", r"\texttt{age\_only}"),
             ("temporal", "Detector temporal"), ("temporal_nobk", "Temporal, variante"),
             ("detector", "Detector"), ("detector_bk", "Detector + fundo")]
    lists = ["group", "group_window", "consensus", "step"]
    return [f"{n} & " + " & ".join(ms(posthoc("taiwan", c, f"has_actionable_plausible_{l}"))
                                   for l in lists) + r" \\" for c, n in conds]


def table_ranking() -> tuple[list[str], dict]:
    """AP por semente de cada esquema de pesos, na lista principal (Taiwan: janela móvel)."""
    W = grid()
    lists = {"adult": "consensus", "german": "consensus", "compas": "consensus",
             "taiwan": "group_window"}
    nr = {b: {s: norm_ranks(load_scores(b, s, False, 1)) for s in SEEDS} for b in lists}

    def ap_w(b, s, w, lst):
        return ap((nr[b][s] * np.array(w)).sum(axis=1), REFERENCES[b][lst])

    def mean_table(b, lst):  # AP média das sementes para cada peso da grade
        return pd.DataFrame([{"w_grafo": w[0], "w_r2": w[1], "w_custo": w[2],
                              "ap": st.mean(ap_w(b, s, w, lst) for s in SEEDS)} for w in W])

    means = {b: mean_table(b, MAIN[b]) for b in lists}
    w_adult = best(means["adult"])
    per_base = json.loads((ROOT / "results" / "weights" / "per_base.json").read_text())
    rows, out = [], {}
    for b, lst in lists.items():
        ref = REFERENCES[b][lst]
        ds = get_dataset(b)
        others = pd.concat([means[o] for o in lists if o != b]).groupby(
            ["w_grafo", "w_r2", "w_custo"]).ap.mean().reset_index()
        w_loo = best(others)
        sel = [r for r in per_base["por_semente"] if r["base"] == b and r["lista"] == lst]
        loo = [r["por_base_deixa_um_atributo"] for r in sel]
        oracle = [r["oraculo"] for r in sel]  # melhor peso de cada semente, como no artigo
        feats = list(nr[b][SEEDS[0]].index)
        cat = pd.Series({f: float(f in ds.categorical) for f in feats})
        cols = {
            "acaso": [chance_random(feats, ref)] * len(SEEDS),
            "prevalencia": [chance(feats, ref)] * len(SEEDS),
            "detector": [ap(nr[b][s].mean(axis=1), ref) for s in SEEDS],
            **{k: [ap_w(b, s, w, lst) for s in SEEDS] for k, w in SINGLES.items()},
            "categorico": [ap(cat, ref)] * len(SEEDS),
            "adult": [ap_w(b, s, w_adult, lst) for s in SEEDS],
            "uma_por_base": loo,
            "todas": [ap_w(b, s, w_loo, lst) for s in SEEDS],
            "oraculo": oracle,
        }
        out[b] = {k: {"media": st.mean(v), "desvio": st.stdev(v)} for k, v in cols.items()}
        cells = [fmt(st.mean(v), 2) if k in ("acaso", "categorico")
                 else f"{fmt(st.mean(v), 2)} ({fmt(st.stdev(v), 2)})" for k, v in cols.items()
                 if k != "prevalencia"]
        rows.append({"adult": "Adult", "german": "German", "compas": "COMPAS",
                     "taiwan": "Taiwan"}[b] + " & " + " & ".join(cells) + r" \\")
    out["peso_adult"] = list(w_adult)
    return rows, out


def table_subgroups() -> list[str]:
    d = json.loads((SEEDS_DIR / "subgroups.json").read_text())
    conds = ["original", "manual", "detector", "age_only"]
    names = {"sex": "Sexo", "age_group": "Idade", "race": "Raça"}
    lv = {"male": "homens", "female": "mulheres", ">=25": "25 ou mais", "<25": "menos de 25",
          "white": "brancos", "non_white": "não brancos"}
    rows = []
    for base, label in [("german", "German"), ("adult", "Adult"), ("compas", "COMPAS")]:
        first = True
        for g, gname in names.items():
            if g not in d[base]["original"]:
                continue
            for level, info in d[base]["original"][g]["levels"].items():
                rates = [fmt(100 * d[base][c][g]["levels"][level]["taxa"]) for c in conds]
                rows.append(f"{label if first else ''} & {gname}, {lv[level]} & {info['n']} & "
                            + " & ".join(rates) + r" \\")
                first = False
        rows.append(r"\midrule")
    return rows[:-1]


def table_fixed() -> list[str]:
    s = json.loads((SEEDS_DIR / "summary.json").read_text())["datasets"]
    rows = []
    for base, label in [("adult", "Adult"), ("german", "German"), ("compas", "COMPAS"),
                        ("taiwan", "Taiwan")]:
        counts = s[base]["detector_fixed_counts"]
        txt = ", ".join(f"\\texttt{{{f.replace('_', chr(92) + '_')}}} ({n})"
                        for f, n in sorted(counts.items(), key=lambda kv: -kv[1]))
        rows.append(f"{label} & {txt} \\\\")
    return rows


def table_v3() -> list[str]:
    d = json.loads((ROOT / "results" / "v3" / "taiwan.json").read_text())
    feats = get_dataset("taiwan").features
    # Médias das sementes sem arredondar (`ap_media` do JSON tem 3 casas: 0,1252 virava 0,12)
    per = pd.DataFrame(d["ap_por_semente"])
    m = {l: per[per.lista == l].drop(columns=["lista", "semente"]).mean().to_dict()
         for l in d["ap_media"]}
    acaso = {l: chance_random(feats, REFERENCES["taiwan"][l]) for l in m}
    names = [("congelado", "Detector"), ("v3", "Versão corrigida"),
             ("v3_0.4/0.4/0.2", "Corrigida, 0,4/0,4/0,2"),
             ("categorico_primeiro", "Categórico primeiro")]
    lists = ["group_window", "step", "ustun", "group"]
    rows = ["Acaso & " + " & ".join(fmt(acaso[l], 2) for l in lists) + r" \\"]
    rows += [f"{n} & " + " & ".join(fmt(m[l][k], 2) for l in lists) + r" \\" for k, n in names]
    return rows


def table_pc() -> list[str]:
    d = json.loads((ROOT / "results" / "weights" / "scores" / "taiwan_seed42.json").read_text())
    rows = []
    for r in d["pc_stats"]["skeleton"]:
        rows.append(f"{r['depth']} & {r['max_degree']} & {r['edges_before']} & "
                    f"{r['edges_after']} & {r['tests_library']:,} & {r['tests_unique']:,} & "
                    f"{fmt(r['seconds'] / 60, 1)} \\\\".replace(",", ".").replace("{.}", "{,}"))
    return rows


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rank_rows, rank = table_ranking()
    tables = {"posthoc": table_posthoc(), "taiwan": table_taiwan(), "ranking": rank_rows,
              "subgrupos": table_subgroups(), "fixos": table_fixed(), "v3": table_v3(),
              "pc": table_pc()}
    (OUT / "extra.json").write_text(json.dumps({"ranking": rank, "latex": tables}, indent=2,
                                               ensure_ascii=False))
    for name, rows in tables.items():
        print(f"%% {name}")
        print("\n".join(rows))


if __name__ == "__main__":
    main()
