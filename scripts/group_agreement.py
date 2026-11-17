"""Concordância entre as listas do grupo (D15) e lista da maioria.

Lê `docs/lista_grupo/*.csv` (um arquivo por membro, copiado de `modelo.csv`), confere o
preenchimento e mostra, por base:
- O kappa de Fleiss entre os membros (três categorias: `imutavel`, `so_aumenta`,
  `mutavel`).
- Os atributos sem unanimidade.
- A lista da maioria (mais da metade dos membros) no formato de `reference.py`, e a
  diferença para a lista `consensus` do painel, quando ela existe.

Não escreve em `reference.py`: A lista da maioria foi copiada para lá à mão (D44), e
`tests/test_core.py` confere que as duas continuam iguais.

Uso: python scripts/group_agreement.py [--dir docs/lista_grupo]
"""

from __future__ import annotations

import argparse
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diceproj.reference import REFERENCES  # noqa: E402

LABELS = ["imutavel", "so_aumenta", "mutavel"]


def normalize(label: str) -> str:
    """Aceita a grafia com acento e espaço ("só aumenta", "imutável")."""
    plain = unicodedata.normalize("NFKD", label).encode("ascii", "ignore").decode()
    return "_".join(plain.strip().lower().split())


def fleiss_kappa(counts: np.ndarray) -> float:
    """`counts[i, j]`: Quantos membros deram a categoria j ao atributo i."""
    n = counts.sum(axis=1)[0]
    if n < 2:
        return float("nan")
    p_j = counts.sum(axis=0) / counts.sum()
    p_i = ((counts ** 2).sum(axis=1) - n) / (n * (n - 1))
    p_bar, p_e = p_i.mean(), (p_j ** 2).sum()
    return float((p_bar - p_e) / (1 - p_e)) if p_e < 1 else 1.0


def load(folder: Path) -> pd.DataFrame:
    template = pd.read_csv(folder / "modelo.csv")
    frames = []
    for f in sorted(folder.glob("*.csv")):
        if f.name == "modelo.csv":
            continue
        df = pd.read_csv(f, dtype=str).fillna("")
        df["marcacao"] = df["marcacao"].map(normalize)
        merged = template[["base", "atributo"]].merge(df, on=["base", "atributo"], how="left")
        missing = merged[~merged["marcacao"].isin(LABELS)]
        if len(missing):
            print(f"[aviso] {f.name}: {len(missing)} linhas sem marcação válida "
                  f"(ex.: {missing['base'].iloc[0]}/{missing['atributo'].iloc[0]}); "
                  "ficam de fora.")
        merged["membro"] = f.stem
        frames.append(merged[merged["marcacao"].isin(LABELS)])
    if not frames:
        sys.exit(f"Nenhuma lista preenchida em {folder} (copie modelo.csv para <iniciais>.csv).")
    return pd.concat(frames, ignore_index=True)


def majority_list(table: pd.DataFrame) -> dict:
    """Lista da maioria (mais da metade dos membros) no formato de `reference.py`.

    `table`: Uma linha por atributo e uma coluna por membro, sem marcações faltando.
    """
    half = table.shape[1] / 2
    majority = {lab: sorted(a for a, row in table.iterrows() if (row == lab).sum() > half)
                for lab in ("imutavel", "so_aumenta")}
    return {"name": "group", "immutable": majority["imutavel"],
            "increase_only": majority["so_aumenta"]}


def majority_lists(folder: Path) -> dict[str, dict]:
    """Lista da maioria de cada base, a partir dos CSVs de `folder`."""
    data = load(folder)
    out = {}
    for base, part in data.groupby("base", sort=False):
        table = part.pivot_table(index="atributo", columns="membro", values="marcacao",
                                 aggfunc="first").dropna()
        out[base] = majority_list(table)
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--dir", default=str(ROOT / "docs" / "lista_grupo"))
    args = p.parse_args()
    data = load(Path(args.dir))
    members = sorted(data["membro"].unique())
    print(f"Membros: {', '.join(members)}")
    for base, part in data.groupby("base", sort=False):
        table = part.pivot_table(index="atributo", columns="membro", values="marcacao",
                                 aggfunc="first")
        complete = table.dropna()
        counts = np.array([[(row == lab).sum() for lab in LABELS]
                           for _, row in complete.iterrows()])
        kappa = fleiss_kappa(counts) if len(complete) else float("nan")
        print(f"\n== {base}: {len(complete)} atributos com todas as marcações; "
              f"kappa de Fleiss {kappa:.2f} ==")
        split = complete[complete.nunique(axis=1) > 1]
        if len(split):
            print("Sem unanimidade:")
            print(split.to_string())
        group = majority_list(complete)
        print(f"Lista da maioria: {group}")
        ref = REFERENCES.get(base, {}).get("consensus")
        if ref:
            hard_group = set(group["immutable"]) | set(group["increase_only"])
            hard_ref = set(ref["immutable"]) | set(ref.get("increase_only", []))
            print(f"Só no grupo: {sorted(hard_group - hard_ref)}; "
                  f"só no consenso publicado: {sorted(hard_ref - hard_group)}")


if __name__ == "__main__":
    main()
