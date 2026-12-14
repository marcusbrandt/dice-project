"""Saída viável por subgrupo nas rodadas de várias sementes (pergunta da proposta).

Lê os `<condição>_per_person.csv` de `<raiz>/<base>/seed*/` e calcula, por base, condição e
subgrupo (sexo, idade, raça ou trabalhador estrangeiro, conforme `Dataset.subgroups`), a
fração de clientes com saída acionável e plausível (`has_actionable_plausible`).

- `taxa`: Clientes das 5 sementes somados. Os clientes de sementes diferentes vêm da mesma
  base e podem se repetir, então a análise é descritiva (sem p-valor conjunto).
- `faixa`: Menor e maior taxa entre as sementes, para ver a estabilidade.
- `diferença`: Taxa do grupo de referência menos a do outro grupo (ex.: homens − mulheres),
  e em quantas sementes ela tem o mesmo sinal.

Não gera contrafactuais. Uso:

    python scripts/subgroups.py                      # results/seeds
    python scripts/subgroups.py --root results/seeds-freeze

Saída: `<raiz>/subgroups.json` e a tabela no terminal.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CONDITIONS = ["original", "manual", "manual_group_window", "detector", "detector_bk",
              "age_only", "temporal", "temporal_nobk"]
METRIC = "has_actionable_plausible"
# Grupo de referência de cada subgrupo (a diferença é referência − outro)
# Escolaridade e estado civil (Taiwan) têm mais de dois níveis: Só as taxas, sem diferença.
REFERENCE_LEVEL = {"sex": "male", "age_group": ">=25", "race": "white", "foreign_worker": "no",
                   "education": None, "marriage": None}


def load(base_dir: Path, condition: str) -> pd.DataFrame:
    frames = []
    for seed_dir in sorted(base_dir.glob("seed*")):
        f = seed_dir / f"{condition}_per_person.csv"
        if f.exists():
            df = pd.read_csv(f)
            df["seed"] = seed_dir.name
            frames.append(df)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def analyse(root: Path, metric: str = METRIC, bases: list[str] | None = None) -> dict:
    out = {}
    for base_dir in sorted(p for p in root.iterdir() if p.is_dir()
                           and (bases is None or p.name in bases)):
        groups = None
        base_out = {}
        for cond in CONDITIONS:
            df = load(base_dir, cond)
            if df.empty:
                continue
            if groups is None:
                groups = [g for g in REFERENCE_LEVEL if g in df.columns]
            if metric not in df.columns:
                continue
            df[METRIC] = df[metric].fillna(0).astype(float)
            cond_out = {}
            for g in groups:
                levels = {}
                for level, part in df.groupby(g):
                    per_seed = part.groupby("seed")[METRIC].mean()
                    levels[str(level)] = {
                        "n": int(len(part)),
                        "taxa": round(float(part[METRIC].mean()), 4),
                        "faixa": [round(float(per_seed.min()), 4), round(float(per_seed.max()), 4)],
                    }
                ref = REFERENCE_LEVEL[g]
                others = [lv for lv in levels if lv != ref]
                entry = {"levels": levels}
                if ref in levels and len(others) == 1:
                    other = others[0]
                    seed_gap = (df[df[g] == ref].groupby("seed")[METRIC].mean()
                                - df[df[g] == other].groupby("seed")[METRIC].mean()).dropna()
                    # Diferença com as taxas sem arredondar (a taxa gravada tem 4 casas).
                    gap = (df.loc[df[g] == ref, METRIC].mean()
                           - df.loc[df[g] == other, METRIC].mean())
                    entry["diferença"] = {
                        "entre": f"{ref} − {other}", "pontos": round(float(100 * gap), 1),
                        "mesmo_sinal": int((np.sign(seed_gap) == np.sign(gap)).sum()),
                        "sementes": int(len(seed_gap)),
                    }
                cond_out[g] = entry
            base_out[cond] = cond_out
        if base_out:
            out[base_dir.name] = base_out
    return out


def show(result: dict) -> None:
    for base, conds in result.items():
        print(f"\n== {base} ({METRIC}, %, 5 sementes somadas) ==")
        rows = []
        for cond, groups in conds.items():
            for g, entry in groups.items():
                row = {"condição": cond, "subgrupo": g}
                for level, v in entry["levels"].items():
                    row[level] = f"{100 * v['taxa']:.1f} (n={v['n']})"
                if "diferença" in entry:
                    d = entry["diferença"]
                    row["diferença"] = f"{d['pontos']:+.1f} ({d['mesmo_sinal']}/{d['sementes']})"
                rows.append(row)
        table = pd.DataFrame(rows).fillna("")
        for g in table["subgrupo"].unique():
            part = table[table["subgrupo"] == g].dropna(axis=1, how="all")
            part = part.loc[:, (part != "").any()]
            print(part.drop(columns="subgrupo").to_string(index=False))
            print()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root", default=str(ROOT / "results" / "seeds"))
    p.add_argument("--metric", default=METRIC,
                   help="coluna do <condição>_per_person.csv (ex.: "
                        "has_actionable_plausible_group_window, D44)")
    p.add_argument("--bases", nargs="+", default=None, help="só estas bases")
    args = p.parse_args()
    root = Path(args.root)
    result = analyse(root, args.metric, args.bases)
    name = "subgroups.json" if args.metric == METRIC else f"subgroups_{args.metric}.json"
    (root / name).write_text(json.dumps(result, indent=2, ensure_ascii=False))
    show(result)
    print(f"Resumo em {root / name}")


if __name__ == "__main__":
    main()
