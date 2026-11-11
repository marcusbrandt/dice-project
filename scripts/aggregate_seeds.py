"""Junta as rodadas de várias sementes (D33) em `results/seeds/summary.json`.

Espera `results/seeds/<base>/seed<k>/` com o `summary.json` e os `<condição>_per_person.csv`
gravados pelo `run_baseline.py`. Uso:

    python scripts/aggregate_seeds.py                 # lê results/seeds
    python scripts/aggregate_seeds.py --root outro/dir --metric has_actionable

Para cada base: Valor da métrica por semente e por condição, média, desvio-padrão (n - 1),
mínimo e máximo entre sementes, e a comparação cliente a cliente do detector contra
`original` e `age_only` em cada semente (pares discordantes e McNemar exato).

A análise é descritiva. Os clientes de sementes diferentes vêm da mesma base e podem se
repetir, então os pares não são somados entre sementes nem recebem um p-valor conjunto.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

import pandas as pd
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]
BASELINES = ["original", "age_only"]


def paired(a: pd.Series, b: pd.Series) -> dict:
    """Pares discordantes entre duas condições nos mesmos clientes (McNemar exato)."""
    a, b = a.astype(bool), b.astype(bool)
    only_a, only_b = int((a & ~b).sum()), int((~a & b).sum())
    n = only_a + only_b
    p = float(binomtest(only_a, n, 0.5).pvalue) if n else 1.0
    return {"only_first": only_a, "only_second": only_b, "p_mcnemar": round(p, 4)}


def stats(values: list[float]) -> dict:
    return {"mean": round(statistics.fmean(values), 4),
            "std": round(statistics.stdev(values), 4) if len(values) > 1 else None,
            "min": round(min(values), 4), "max": round(max(values), 4), "n_seeds": len(values)}


def read_seed(path: Path, metric: str) -> dict | None:
    summary_file = path / "summary.json"
    if not summary_file.exists():
        return None
    summary = json.loads(summary_file.read_text())
    conds = summary["conditions"]
    per_person = {c: pd.read_csv(path / f"{c}_per_person.csv") for c in conds
                  if (path / f"{c}_per_person.csv").exists()}
    out = {
        "n_clients": len(next(iter(per_person.values()))) if per_person else None,
        "model": summary.get("model"),
        "call_budget": summary["config"].get("call_budget"),
        "oversample": summary["config"].get("oversample"),
        "metric": {c: v[metric] for c, v in conds.items()},
        "found": {c: v["found"] for c, v in conds.items()},
        "budget_exceeded": {c: v.get("call_budget", {}).get("exceeded") for c in conds
                            for v in [conds[c]]},
        "fixed": {c: v["constraints"]["fixed"] for c, v in conds.items()},
        "paired": {},
    }
    for base in BASELINES:
        if "detector" in per_person and base in per_person:
            out["paired"][f"detector_vs_{base}"] = paired(per_person["detector"][metric],
                                                          per_person[base][metric])
    return out


def aggregate(root: Path, metric: str) -> dict:
    result = {"metric": metric, "datasets": {}}
    for base_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        seeds = {}
        for seed_dir in sorted(base_dir.glob("seed*"), key=lambda p: int(re.sub(r"\D", "", p.name))):
            data = read_seed(seed_dir, metric)
            if data is not None:
                seeds[seed_dir.name] = data
        if not seeds:
            continue
        # Só as condições presentes em todas as sementes entram no resumo.
        common = set.intersection(*(set(s["metric"]) for s in seeds.values()))
        order = [c for c in next(iter(seeds.values()))["metric"] if c in common]
        across = {c: stats([s["metric"][c] for s in seeds.values()]) for c in order}
        diffs = {}
        for base in BASELINES:
            if "detector" in common and base in common:
                d = [s["metric"]["detector"] - s["metric"][base] for s in seeds.values()]
                diffs[f"detector_minus_{base}"] = {
                    **stats(d), "seeds_detector_better": sum(x > 0 for x in d),
                    "seeds_detector_worse": sum(x < 0 for x in d)}
        fixed_counts: dict[str, int] = {}
        for s in seeds.values():
            for f in s["fixed"].get("detector", []):
                fixed_counts[f] = fixed_counts.get(f, 0) + 1
        result["datasets"][base_dir.name] = {
            "seeds": seeds, "across_seeds": across, "differences": diffs,
            "detector_fixed_counts": dict(sorted(fixed_counts.items(), key=lambda kv: -kv[1]))}
    return result


def show(result: dict) -> None:
    for name, data in result["datasets"].items():
        seeds = data["seeds"]
        print(f"\n== {name} ({result['metric']}, {len(seeds)} sementes) ==")
        table = pd.DataFrame({k: s["metric"] for k, s in seeds.items()}).loc[list(data["across_seeds"])]
        table["média"] = [data["across_seeds"][c]["mean"] for c in table.index]
        table["dp"] = [data["across_seeds"][c]["std"] for c in table.index]
        print((table * 100).round(1).to_string())
        print("Clientes: " + ", ".join(f"{k} {s['n_clients']}" for k, s in seeds.items()))
        for key, d in data["differences"].items():
            print(f"{key}: Média {100 * d['mean']:+.1f} p.p. (faixa {100 * d['min']:+.1f} a "
                  f"{100 * d['max']:+.1f}); detector melhor em {d['seeds_detector_better']} e "
                  f"pior em {d['seeds_detector_worse']} de {d['n_seeds']} sementes")
        for k, s in seeds.items():
            pairs = "; ".join(f"{name_} {p['only_first']}/{p['only_second']} (p = {p['p_mcnemar']})"
                              for name_, p in s["paired"].items())
            hits = {c: n for c, n in s["budget_exceeded"].items() if n}
            print(f"  {k}: {pairs}; detector fixa {', '.join(s['fixed'].get('detector', [])) or '-'}"
                  + (f"; no teto: {hits}" if hits else ""))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root", default=str(ROOT / "results" / "seeds"))
    p.add_argument("--metric", default="has_actionable_plausible")
    args = p.parse_args()
    root = Path(args.root)
    if not root.is_dir():
        sys.exit(f"{root} não existe. Rode antes as sementes com run_baseline.py --out.")
    result = aggregate(root, args.metric)
    (root / "summary.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))
    show(result)
    print(f"\nResumo em {root / 'summary.json'}")


if __name__ == "__main__":
    main()
