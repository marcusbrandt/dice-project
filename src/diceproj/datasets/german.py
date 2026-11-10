"""Carregamento e decodificação do German Credit (Statlog, UCI).

O arquivo original usa códigos (A11, A12, ...). Aqui eles viram rótulos legíveis,
para que os contrafactuais do DiCE possam ser lidos diretamente.

Alvo: `credit_risk` = 1 (bom pagador, crédito aprovado) e 0 (mau pagador, negado).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .base import Dataset, age_group

ROOT = Path(__file__).resolve().parents[3]
RAW_PATH = ROOT / "data" / "raw" / "german.csv"

OUTCOME = "credit_risk"

COLUMNS = [
    "checking_status", "duration", "credit_history", "purpose", "credit_amount",
    "savings", "employment_since", "installment_rate", "personal_status_sex",
    "other_debtors", "residence_since", "property", "age",
    "other_installment_plans", "housing", "existing_credits", "job",
    "num_dependents", "telephone", "foreign_worker", OUTCOME,
]

# Atributos numéricos. Os quatro últimos são inteiros de faixa pequena (1 a 4),
# mas são ordinais, então o DiCE os trata como contínuos e arredonda.
CONTINUOUS = [
    "duration", "credit_amount", "age",
    "installment_rate", "residence_since", "existing_credits", "num_dependents",
]

CODES = {
    "checking_status": {"A11": "<0", "A12": "0-200", "A13": ">=200", "A14": "no_account"},
    "credit_history": {
        "A30": "no_credits_all_paid", "A31": "all_paid_this_bank", "A32": "existing_paid",
        "A33": "delayed_previously", "A34": "critical_account",
    },
    "purpose": {
        "A40": "car_new", "A41": "car_used", "A42": "furniture", "A43": "radio_tv",
        "A44": "domestic_appliance", "A45": "repairs", "A46": "education",
        "A47": "vacation", "A48": "retraining", "A49": "business", "A410": "other",
    },
    "savings": {"A61": "<100", "A62": "100-500", "A63": "500-1000", "A64": ">=1000", "A65": "unknown"},
    "employment_since": {"A71": "unemployed", "A72": "<1", "A73": "1-4", "A74": "4-7", "A75": ">=7"},
    "personal_status_sex": {
        "A91": "male_div_sep", "A92": "female_div_sep_mar", "A93": "male_single",
        "A94": "male_mar_wid", "A95": "female_single",
    },
    "other_debtors": {"A101": "none", "A102": "co_applicant", "A103": "guarantor"},
    "property": {"A121": "real_estate", "A122": "savings_insurance", "A123": "car_other", "A124": "none"},
    "other_installment_plans": {"A141": "bank", "A142": "stores", "A143": "none"},
    "housing": {"A151": "rent", "A152": "own", "A153": "free"},
    "job": {
        "A171": "unskilled_nonresident", "A172": "unskilled_resident",
        "A173": "skilled", "A174": "management_highly_qualified",
    },
    "telephone": {"A191": "none", "A192": "yes"},
    "foreign_worker": {"A201": "yes", "A202": "no"},
}

CATEGORICAL = list(CODES.keys())
FEATURES = [c for c in COLUMNS if c != OUTCOME]


def load_german_credit(path: Path | str = RAW_PATH) -> pd.DataFrame:
    """Lê o CSV original e devolve um DataFrame decodificado."""
    df = pd.read_csv(path, header=None, names=COLUMNS)
    for col, mapping in CODES.items():
        df[col] = df[col].map(mapping)
        if df[col].isna().any():
            raise ValueError(f"Código desconhecido na coluna {col}")
    # Original: 1 = bom, 2 = mau. Convertido para 1 = bom (classe desejada), 0 = mau.
    df[OUTCOME] = (df[OUTCOME] == 1).astype(int)
    for col in CONTINUOUS:
        df[col] = df[col].astype(int)
    return df


def sex_group(df: pd.DataFrame) -> pd.Series:
    """Subgrupo de sexo derivado de `personal_status_sex` (usado na auditoria)."""
    return df["personal_status_sex"].str.startswith("female").map({True: "female", False: "male"})


DATASET = Dataset(
    name="german",
    load=load_german_credit,
    features=FEATURES,
    continuous=CONTINUOUS,
    outcome=OUTCOME,
    background_roots=["age", "personal_status_sex", "foreign_worker"],
    subgroups={
        "sex": sex_group,
        "age_group": lambda df: age_group(df["age"]),
        "foreign_worker": lambda df: df["foreign_worker"],
    },
)
