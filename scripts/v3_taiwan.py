"""Teste registrado do detector v3 na base de Taiwan (`docs/protocolo_v3_taiwan.md`).

Lê as pontuações do detector congelado por semente (`results/weights/scores/taiwan_seed*.json`,
de `scripts/weights_analysis.py --bases taiwan`), calcula o v3 com os dados de treino e
compara a AP de cada ranking contra cada lista. Saída: `results/v3/taiwan.json`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from diceproj.datasets import get_dataset  # noqa: E402
from diceproj.detector.v3 import score_features_v3  # noqa: E402
from diceproj.model import split_data  # noqa: E402
from diceproj.reference import REFERENCES  # noqa: E402  (só avaliação)
from weights_analysis import SEEDS, SCORES_DIR, ap, chance  # noqa: E402

LISTS = ["group", "group_window", "ustun", "step"]
CRITERION_LIST = "group_window"
TRIVIAL_CRITERION = 0.49  # AP da regra "categórico primeiro" na janela móvel (protocolo)


def main() -> None:
    ds = get_dataset("taiwan")
    data = ds.load()
    rows, fixed = [], {}
    for seed in SEEDS:
        f = SCORES_DIR / f"taiwan_seed{seed}.json"
        if not f.exists():
            print(f"semente {seed}: sem pontuações, fica de fora")
            continue
        pre = pd.DataFrame(json.loads(f.read_text())["scores"]).T.astype(float)
        train = split_data(data, ds.outcome, seed=seed).train[ds.features].reset_index(drop=True)
        sc = score_features_v3(train, list(pre.index), ds.continuous, precomputed=pre,
                               weights=(0.4, 0.4, 0.2))
        rankings = {
            "congelado": sc["difficulty"],
            "v3": sc["difficulty_v3_equal"],
            "v3_0.4/0.4/0.2": sc["difficulty_v3"],
            "categorico_primeiro": pd.Series({f: float(f in ds.categorical) for f in sc.index}),
        }
        for name, s in rankings.items():
            if name != "categorico_primeiro":
                fixed.setdefault(name, {})[seed] = sorted(s.index[s >= 0.6])
            for lst in LISTS:
                rows.append({"semente": seed, "ranking": name, "lista": lst,
                             "ap": ap(s, REFERENCES["taiwan"][lst])})
    df = pd.DataFrame(rows)
    if df.empty:
        print("Nenhuma semente com pontuações.")
        return
    mean = df.pivot_table(index="ranking", columns="lista", values="ap", aggfunc="mean").round(3)
    wide = df.pivot_table(index=["lista", "semente"], columns="ranking", values="ap")
    wins = {lst: int((wide.loc[lst, "v3"] > wide.loc[lst, "congelado"]).sum()) for lst in LISTS}
    n = df.semente.nunique()
    acaso = {lst: round(chance(ds.features, REFERENCES["taiwan"][lst]), 3) for lst in LISTS}
    crit = (wins[CRITERION_LIST] >= 4 and n == 5
            and mean.loc["v3", CRITERION_LIST] > TRIVIAL_CRITERION)
    pay = [f for f in ds.features if f.startswith("PAY_") and not f.startswith("PAY_AMT")]
    v5 = sum("SEX" in fx and not set(fx) & set(pay) for fx in fixed["v3"].values())

    pd.set_option("display.width", 200)
    print(f"Sementes: {n}. Acaso: {acaso}")
    print(mean.to_string())
    print(f"Sementes em que o v3 supera o congelado: {wins}")
    print(f"V5 (fixa SEX e nenhum PAY): {v5} de {n}")
    print(f"Critério para rodar o DiCE: {'passa' if crit else 'não passa'}")
    for name, by_seed in fixed.items():
        print(f"Fixos {name}: {by_seed}")
    out = ROOT / "results" / "v3"
    out.mkdir(parents=True, exist_ok=True)
    (out / "taiwan.json").write_text(json.dumps({
        "sementes": n, "acaso": acaso, "ap_media": json.loads(mean.to_json()),
        "ap_por_semente": json.loads(wide.reset_index().to_json(orient="records")),
        "v3_vence_congelado": wins, "v5_sex_sem_pay": v5, "criterio_dice": bool(crit),
        "fixos": fixed}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
