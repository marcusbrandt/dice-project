"""COMPAS (ProPublica), uma das bases do artigo do DiCE. Base de teste (D24).

Os dados NÃO são versionados: O repositório da ProPublica não tem licença, e o
arquivo traz nome e data de nascimento de pessoas reais. `load_compas` baixa o
arquivo de um commit fixo e confere o SHA-256, para ser sempre o mesmo, e guarda
em `data/raw/compas/` (fora do git). Só os atributos abaixo são usados.

Pré-processamento (filtros da análise original da ProPublica):
- `days_b_screening_arrest` entre -30 e 30, `is_recid` != -1,
  `c_charge_degree` != "O" e `score_text` != "N/A".

Atributos: Idade, sexo, raça, contagens de infrações juvenis e anteriores e grau
da acusação (F = crime, M = contravenção).

Alvo: `no_recid` = 1 (não reincidiu em dois anos, classe desejada) e 0 (reincidiu).
"""

from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

import pandas as pd

from .base import Dataset, age_group

ROOT = Path(__file__).resolve().parents[3]
RAW_DIR = ROOT / "data" / "raw" / "compas"
COMMIT = "c062fbb5fa84f6c99d82f432c46b405f3a0ca5ec"
URL = (f"https://raw.githubusercontent.com/propublica/compas-analysis/{COMMIT}/"
       "compas-scores-two-years.csv")
SHA256 = "c451db85908b2f7fef1d83203bedf6b71ecda0d5af468d82ae62178f91d0cc7d"

OUTCOME = "no_recid"
CONTINUOUS = ["age", "juv_fel_count", "juv_misd_count", "juv_other_count", "priors_count"]
FEATURES = ["age", "sex", "race", "juv_fel_count", "juv_misd_count", "juv_other_count",
            "priors_count", "c_charge_degree"]


def _download(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = urllib.request.urlopen(URL, timeout=60).read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        raise RuntimeError(f"SHA-256 inesperado para o COMPAS: {digest}")
    path.write_bytes(data)


def load_compas(raw_dir: Path | str = RAW_DIR) -> pd.DataFrame:
    path = Path(raw_dir) / "compas-scores-two-years.csv"
    if not path.exists():
        _download(path)
    df = pd.read_csv(path)
    df = df[df["days_b_screening_arrest"].between(-30, 30)
            & (df["is_recid"] != -1)
            & (df["c_charge_degree"] != "O")
            & (df["score_text"] != "N/A")]
    df = df.assign(**{OUTCOME: 1 - df["two_year_recid"]})
    for col in CONTINUOUS:
        df[col] = df[col].astype(int)
    return df[FEATURES + [OUTCOME]].reset_index(drop=True)


DATASET = Dataset(
    name="compas",
    load=load_compas,
    features=FEATURES,
    continuous=CONTINUOUS,
    outcome=OUTCOME,
    background_roots=["age", "sex", "race"],
    subgroups={
        "sex": lambda df: df["sex"].str.lower(),
        "age_group": lambda df: age_group(df["age"]),
        "race": lambda df: (df["race"] == "Caucasian").map({True: "white", False: "non_white"}),
    },
)
