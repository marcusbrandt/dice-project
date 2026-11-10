"""Adult / Census Income (UCI), uma das bases do artigo do DiCE.

Arquivos originais em `data/raw/adult/` (`adult.data` e `adult.test`, CC BY 4.0).
Os dois são concatenados e passam pela mesma divisão treino/teste das outras
bases, para manter o protocolo.

Pré-processamento:
- Linhas com valor faltante ("?") são removidas (cerca de 7%).
- `fnlwgt` é removido: É o peso amostral do censo, não um atributo da pessoa.
- `education_num` é removido: É a codificação numérica exata de `education`, e
  manter os dois deixaria um par com previsibilidade 1 por construção.

O artigo do DiCE usa uma versão com 8 atributos (sem `relationship`, capital e
país). Aqui ficam os 12 atributos, para o detector ter mais estrutura a analisar.

Alvo: `income` = 1 (renda > 50 mil, classe desejada) e 0 (<= 50 mil).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .base import Dataset, age_group

ROOT = Path(__file__).resolve().parents[3]
RAW_DIR = ROOT / "data" / "raw" / "adult"

OUTCOME = "income"

COLUMNS = [
    "age", "workclass", "fnlwgt", "education", "education_num", "marital_status",
    "occupation", "relationship", "race", "sex", "capital_gain", "capital_loss",
    "hours_per_week", "native_country", OUTCOME,
]
DROPPED = ["fnlwgt", "education_num"]
FEATURES = [c for c in COLUMNS if c not in DROPPED + [OUTCOME]]
CONTINUOUS = ["age", "capital_gain", "capital_loss", "hours_per_week"]

# Ordem de `education` tirada de `education_num` no próprio arquivo (correspondência
# exata, de 1 = Preschool a 16 = Doctorate).
EDUCATION_ORDER = [
    "Preschool", "1st-4th", "5th-6th", "7th-8th", "9th", "10th", "11th", "12th",
    "HS-grad", "Some-college", "Assoc-voc", "Assoc-acdm", "Bachelors", "Masters",
    "Prof-school", "Doctorate",
]


def load_adult(raw_dir: Path | str = RAW_DIR) -> pd.DataFrame:
    raw_dir = Path(raw_dir)
    opts = dict(header=None, names=COLUMNS, skipinitialspace=True, na_values="?")
    df = pd.concat([
        pd.read_csv(raw_dir / "adult.data", **opts),
        pd.read_csv(raw_dir / "adult.test", skiprows=1, **opts),  # 1ª linha é comentário
    ], ignore_index=True)
    df = df.dropna().drop(columns=DROPPED).reset_index(drop=True)
    # No adult.test os rótulos terminam com ponto (">50K.").
    df[OUTCOME] = (df[OUTCOME].str.rstrip(".") == ">50K").astype(int)
    for col in CONTINUOUS:
        df[col] = df[col].astype(int)
    return df[FEATURES + [OUTCOME]]


DATASET = Dataset(
    name="adult",
    load=load_adult,
    features=FEATURES,
    continuous=CONTINUOUS,
    outcome=OUTCOME,
    background_roots=["age", "sex", "race", "native_country"],
    orders={"education": EDUCATION_ORDER},
    subgroups={
        "sex": lambda df: df["sex"].str.lower(),
        "age_group": lambda df: age_group(df["age"]),
        "race": lambda df: (df["race"] == "White").map({True: "white", False: "non_white"}),
    },
)
