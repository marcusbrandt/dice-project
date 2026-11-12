"""Clientes no teto de chamadas do `genetic` comparados, um a um, com o `gradient` (D31).

Usa as rodadas `results/seeds-torch/` (gradient, sem teto) e
`results/seeds-torch-genetic/` (genetic), que têm a mesma rede e os mesmos clientes.
Responde quantos clientes que bateram no teto têm saída quando a busca não tem teto.

Uso: python scripts/compare_budget.py [--dataset compas]
"""
import argparse
import glob
import os

import pandas as pd

CONDITIONS = ["manual", "detector", "detector_bk", "age_only"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dataset", default="compas")
    args = parser.parse_args()
    seeds = sorted(glob.glob(f"results/seeds-torch-genetic/{args.dataset}/seed*"))
    rows = []
    for cond in CONDITIONS:
        total = {"no_teto": 0, "no_teto_com_saida_gradient": 0, "no_teto_com_valido_gradient": 0,
                 "fora_do_teto_sem_saida": 0}
        for gen_dir in seeds:
            grad_dir = gen_dir.replace("seeds-torch-genetic", "seeds-torch")
            # A comparação só vale se os clientes forem os mesmos
            if not pd.read_csv(os.path.join(gen_dir, "queries.csv")).equals(
                    pd.read_csv(os.path.join(grad_dir, "queries.csv"))):
                raise SystemExit(f"Clientes diferentes em {gen_dir} e {grad_dir}")
            gen = pd.read_csv(os.path.join(gen_dir, f"{cond}_per_person.csv")).set_index("person")
            grad = pd.read_csv(os.path.join(grad_dir, f"{cond}_per_person.csv")).set_index("person")
            hit = gen["budget_exceeded"].fillna(False).astype(bool)
            grad_ok = grad["has_actionable_plausible"].fillna(0) > 0
            grad_valid = grad["validity"].fillna(0) > 0
            gen_ok = gen["has_actionable_plausible"].fillna(0) > 0
            total["no_teto"] += int(hit.sum())
            total["no_teto_com_saida_gradient"] += int((hit & grad_ok).sum())
            total["no_teto_com_valido_gradient"] += int((hit & grad_valid).sum())
            total["fora_do_teto_sem_saida"] += int((~hit & ~gen_ok).sum())
        rows.append({"condition": cond, **total})
    print(f"{args.dataset}: {len(seeds)} sementes somadas")
    print(pd.DataFrame(rows).set_index("condition").to_string())


if __name__ == "__main__":
    main()
