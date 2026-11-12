"""Robustez dos contrafactuais a pequenos desvios (D36), calculada depois da geração.

Lê os `<condição>_cfs.csv` de uma rodada do `run_baseline.py`, treina de novo o mesmo
modelo (mesma base e semente do `summary.json`) e mede, para cada contrafactual válido, em
quantas cópias com ruído ele continua aprovado. Uso:

    python scripts/run_robustness.py results/baseline/german-filter3
    python scripts/run_robustness.py results/seeds/*/seed*

O ruído vai só nos atributos contínuos: Normal com desvio `--scale` (padrão 0,05) vezes o
desvio-padrão do atributo no treino, com corte na faixa do treino. Representa a pessoa que
segue a recomendação com pouca precisão (chega a 4.900 em vez de 5.000). São `--draws`
cópias por contrafactual (padrão 100), com semente fixa.

Saída: `robustness.json` no mesmo diretório, por condição:
- `noise_validity`: Média, entre clientes, da fração de cópias que continuam aprovadas
  (média dos contrafactuais de cada cliente). 1 = nenhum contrafactual perde a aprovação.
- `fragile_frac`: Fração dos contrafactuais com menos de 95% das cópias aprovadas.
- `margin`: Média da probabilidade de aprovação dos contrafactuais (0,5 = na fronteira).

Não gera contrafactuais nem roda o detector: Só reavalia os arquivos já gravados.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diceproj.datasets import get_dataset  # noqa: E402
from diceproj.metrics import noise_validity  # noqa: E402
from diceproj.model import split_data, train_model  # noqa: E402

FRAGILE_BELOW = 0.95


def run(path: Path, scale: float, draws: int) -> dict | None:
    summary_file = path / "summary.json"
    if not summary_file.exists():
        print(f"{path}: Sem summary.json, pulando.")
        return None
    summary = json.loads(summary_file.read_text())
    config = summary["config"]
    ds = get_dataset(config["dataset"])
    split = split_data(ds.load(), ds.outcome, seed=config["seed"])
    if config.get("backend", "sklearn") == "torch":
        from diceproj.model_torch import train_torch_model
        model, report, _ = train_torch_model(split, ds, seed=config["seed"])
    else:
        model, report = train_model(split, ds, seed=config["seed"])
    if report != summary["model"]:
        sys.exit(f"{path}: O modelo treinado ({report}) difere do registrado "
                 f"({summary['model']}).")

    result = {"config": {"scale": scale, "draws": draws, "seed": config["seed"],
                         "fragile_below": FRAGILE_BELOW}, "conditions": {}}
    for name in summary["conditions"]:
        cf_file = path / f"{name}_cfs.csv"
        if not cf_file.exists():
            continue
        cfs = pd.read_csv(cf_file)
        proba = model.predict_proba(cfs[ds.features])[:, 1]
        valid = cfs[proba >= 0.5].reset_index(drop=True)
        if valid.empty:
            continue
        kept = noise_validity(valid[ds.features], model, split.train, ds.continuous,
                              scale=scale, draws=draws, seed=config["seed"])
        per_client = pd.Series(kept).groupby(valid["person"].to_numpy()).mean()
        result["conditions"][name] = {
            "noise_validity": round(float(per_client.mean()), 4),
            "fragile_frac": round(float((kept < FRAGILE_BELOW).mean()), 4),
            "margin": round(float(proba[proba >= 0.5].mean()), 4),
            "n_clients": int(per_client.size), "n_cfs": int(len(valid)),
        }
    (path / "robustness.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))
    return result


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("paths", nargs="+", help="diretórios de saída do run_baseline.py")
    p.add_argument("--scale", type=float, default=0.05,
                   help="desvio do ruído, em desvios-padrão do treino (padrão 0,05)")
    p.add_argument("--draws", type=int, default=100, help="cópias por contrafactual")
    args = p.parse_args()
    for raw in args.paths:
        path = Path(raw)
        result = run(path, args.scale, args.draws)
        if result is None:
            continue
        print(f"\n== {path} ==")
        print(pd.DataFrame(result["conditions"]).T.to_string())


if __name__ == "__main__":
    main()
