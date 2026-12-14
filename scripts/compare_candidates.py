"""Compara as bases candidatas a nova base de teste com o que os artigos descrevem.

Só estatísticas descritivas (linhas, colunas, proporção de classes). Não treina modelo nem
roda o detector. Os arquivos ficam em `data/candidates/` (fora do git); a escolha está em D38
(`DECISOES.md`). Uso: python scripts/compare_candidates.py [data/candidates]
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "data/candidates")


def lending_club() -> None:
    cols = ["issue_d", "loan_status", "term", "emp_length", "annual_inc", "open_acc",
            "earliest_cr_line", "grade", "home_ownership", "purpose", "addr_state"]
    df = pd.read_csv(ROOT / "lc_repo/loan.csv", usecols=cols, low_memory=False)
    print(f"Lending Club (repositório): {len(df)} linhas; DiCE: 2007-2011, treino 8.133 "
          "(cerca de 10.166 no total), 4 contínuos + 4 categóricos, cerca de 20% Default")
    year = df["issue_d"].str[-4:].astype(int)
    print("  Empréstimos por ano:", year.value_counts().sort_index().to_dict())
    old = df[year <= 2011]
    print(f"  2007-2011: {len(old)} linhas; situação:", old["loan_status"].value_counts().to_dict())
    done = old[old["loan_status"].isin(["Fully Paid", "Charged Off"])]
    feats = [c for c in cols if c not in ("issue_d", "loan_status", "term")]
    variants = {
        "Fully Paid/Charged Off": done,
        "+ sem faltantes nos 8 atributos": done.dropna(subset=feats),
        "+ só 36 meses": done[done["term"].str.strip() == "36 months"].dropna(subset=feats),
        "+ só 60 meses": done[done["term"].str.strip() == "60 months"].dropna(subset=feats),
        "+ emp_length informado": done[~done["emp_length"].isin(["n/a"])].dropna(subset=feats),
    }
    for name, d in variants.items():
        bad = (d["loan_status"] == "Charged Off").mean()
        print(f"  {name}: {len(d)} linhas, {100 * bad:.1f}% Charged Off")
    for y in range(2007, 2012):
        d = done[year.loc[done.index] == y]
        print(f"    {y}: {len(d)} encerrados, {100 * (d['loan_status'] == 'Charged Off').mean():.1f}% Charged Off")
    print("  Atributos protegidos (sexo, raça, idade): Nenhum no arquivo")


def taiwan() -> None:
    print("\nTaiwan (default of credit card clients); Ustun et al.: n = 30.000, d = 16")
    raw = pd.read_csv(ROOT / "taiwan_ustun/credit_raw.csv")
    proc = pd.read_csv(ROOT / "taiwan_ustun/credit_processed.csv")
    print(f"  Ustun bruto: {raw.shape}; colunas: {list(raw.columns)[:8]}...")
    print(f"  Ustun processado: {proc.shape}; colunas: {list(proc.columns)}")
    target = proc.columns[0]
    print(f"  Alvo '{target}':", proc[target].value_counts(normalize=True).round(3).to_dict())
    xls = next((ROOT / "taiwan_uci/x").glob("*.xls"), None)
    if xls is not None:
        try:
            uci = pd.read_excel(xls, header=1)
            print(f"  UCI: {uci.shape}; colunas: {list(uci.columns)[:7]}...; inadimplentes: "
                  f"{uci.iloc[:, -1].mean():.3f}")
            for c in ("SEX", "EDUCATION", "MARRIAGE"):
                print(f"    {c}:", uci[c].value_counts().sort_index().to_dict())
            print("    AGE:", uci["AGE"].describe()[["min", "50%", "max"]].to_dict())
        except ImportError as e:
            print("  UCI: Falta leitor de .xls:", e)


def gmc() -> None:
    print("\nGive Me Some Credit; Ustun: n = 150.000, d = 10; CARLA: 150.000 | 11, 93% positivos")
    ustun = pd.read_csv(ROOT / "gmc_ustun/cs-training.csv", index_col=0)
    carla_raw = pd.read_csv(ROOT / "gmc_carla/raw_givemecredit.csv")
    carla = pd.read_csv(ROOT / "gmc_carla/give_me_some_credit.csv")
    for name, d in (("Ustun (cs-training)", ustun), ("CARLA bruto", carla_raw), ("CARLA processado", carla)):
        tcol = "SeriousDlqin2yrs"
        print(f"  {name}: {d.shape}; sem faltantes: {len(d.dropna())}; {tcol} = 1: "
              f"{d[tcol].mean():.3f}; colunas: {[c for c in d.columns if c != tcol]}")
    print("    age:", ustun["age"].describe()[["min", "50%", "max"]].to_dict())


if __name__ == "__main__":
    lending_club()
    taiwan()
    gmc()
