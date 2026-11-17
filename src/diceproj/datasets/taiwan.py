"""Default of credit card clients (Taiwan, UCI, CC BY 4.0). Última base de teste (D38, D43).

Yeh e Lien (2009): 30.000 clientes de cartão de crédito de um banco de Taiwan, com 6 meses
de histórico (abril a setembro de 2005). Protocolo em `docs/protocolo_taiwan.md`.

Os dados NÃO são versionados. `load_taiwan` baixa o arquivo da UCI, confere o SHA-256 (o
mesmo registrado na D38) e guarda em `data/raw/taiwan/` (fora do git).

Limpeza (fixada no protocolo antes de carregar): `EDUCATION` 0, 5 e 6 (sem documentação)
vão para "outros" (4), e `MARRIAGE` 0 vai para "outros" (3). Conferido ao carregar: Não há
outros códigos.

Ordem de `EDUCATION` para "só aumenta": "outros" fica abaixo do ensino médio, como no
`EducationLevel` de Ustun et al. (2019), em que os códigos 0, 4, 5 e 6 viram o nível 0
(conferido nos dados processados deles).

Alvo: `no_default` = 1 (não inadimplente no mês seguinte, classe desejada) e 0.
"""

from __future__ import annotations

import hashlib
import io
import urllib.request
import warnings
import zipfile
from pathlib import Path

import pandas as pd

from .base import Dataset, age_group

ROOT = Path(__file__).resolve().parents[3]
RAW_DIR = ROOT / "data" / "raw" / "taiwan"
URL = "https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip"
SHA256 = "56c885f84457f6680f8438f02bfcdac9579323d8a94465ee5f26e32baa727602"

OUTCOME = "no_default"
PAY = ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]  # situação do pagamento
BILL = [f"BILL_AMT{i}" for i in range(1, 7)]                  # valor da fatura
PAY_AMT = [f"PAY_AMT{i}" for i in range(1, 7)]                # valor pago
CATEGORICAL = ["SEX", "EDUCATION", "MARRIAGE"]
CONTINUOUS = ["LIMIT_BAL", "AGE"] + PAY + BILL + PAY_AMT
FEATURES = ["LIMIT_BAL", "SEX", "EDUCATION", "MARRIAGE", "AGE"] + PAY + BILL + PAY_AMT

LABELS = {
    "SEX": {1: "male", 2: "female"},
    "EDUCATION": {1: "graduate_school", 2: "university", 3: "high_school", 4: "others",
                  0: "others", 5: "others", 6: "others"},
    "MARRIAGE": {1: "married", 2: "single", 3: "others", 0: "others"},
}


def _download(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = urllib.request.urlopen(URL, timeout=120).read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        raise RuntimeError(f"SHA-256 inesperado para a Taiwan: {digest}")
    path.write_bytes(data)


def load_taiwan(raw_dir: Path | str = RAW_DIR) -> pd.DataFrame:
    path = Path(raw_dir) / "taiwan.zip"
    if not path.exists():
        _download(path)
    with zipfile.ZipFile(path) as z:
        content = z.read(z.namelist()[0])
    with warnings.catch_warnings():  # aviso do pandas sobre o motor xlrd
        warnings.simplefilter("ignore")
        df = pd.read_excel(io.BytesIO(content), header=1)
    for col, labels in LABELS.items():
        unknown = set(df[col].unique()) - set(labels)
        if unknown:
            raise ValueError(f"Códigos não previstos no protocolo em {col}: {sorted(unknown)}")
        df[col] = df[col].map(labels)
    df[OUTCOME] = 1 - df["default payment next month"]
    for col in CONTINUOUS:
        df[col] = df[col].astype(int)
    return df[FEATURES + [OUTCOME]].reset_index(drop=True)


DATASET = Dataset(
    name="taiwan",
    load=load_taiwan,
    features=FEATURES,
    continuous=CONTINUOUS,
    outcome=OUTCOME,
    background_roots=["SEX", "AGE"],
    orders={"EDUCATION": ["others", "high_school", "university", "graduate_school"]},
    age="AGE",
    repeated={"PAY": PAY, "BILL_AMT": BILL, "PAY_AMT": PAY_AMT},
    subgroups={
        "sex": lambda df: df["SEX"],
        "age_group": lambda df: age_group(df["AGE"]),
        "education": lambda df: df["EDUCATION"],
        "marriage": lambda df: df["MARRIAGE"],
    },
)
