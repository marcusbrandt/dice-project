"""Confere que o PC paralelo (D48, `detector/fast_pc.py`) dá o mesmo resultado da `causal-learn`.

Para cada base, usa o treino da semente 42 discretizado como no detector e roda o PC das
duas formas, sem e com o conhecimento de fundo (`background_roots`). Compara o grafo
orientado (`cg.G.graph`) e os conjuntos separadores (`cg.sepset`), e grava os tempos e os
testes por profundidade.

Na Taiwan usa amostras do treino (`--taiwan-rows`), porque a versão original não termina
no treino inteiro; acima de `--max-original` linhas, roda só a versão paralela.

Não mostra o grafo nem quais atributos o detector fixaria.

Uso: python scripts/check_fast_pc.py [--bases adult german compas taiwan]
         [--taiwan-rows 1000 2000 4000 8000] [--jobs 12]
Saída: results/fast_pc/check.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from causallearn.search.ConstraintBased.PC import pc  # noqa: E402
from causallearn.utils.PCUtils.BackgroundKnowledge import BackgroundKnowledge  # noqa: E402

from diceproj.datasets import get_dataset  # noqa: E402
from diceproj.detector import _discretize  # noqa: E402
from diceproj.detector.fast_pc import patched_skeleton, worst_case_tests  # noqa: E402
from diceproj.model import split_data  # noqa: E402


def background(names, roots):
    bk = BackgroundKnowledge()
    for r in roots:
        for other in names:
            if other != r and other not in roots:
                bk.add_forbidden_by_pattern(f"^{other}$", f"^{r}$")
    return bk


def run(data, names, roots, fast, jobs, stats=None, cache=None):
    kwargs = dict(alpha=0.05, indep_test="gsq", stable=True, show_progress=False,
                  node_names=names, background_knowledge=background(names, roots) if roots else None)
    t0 = time.time()
    if fast:
        with patched_skeleton(jobs, stats=stats, skeleton_cache=cache):
            cg = pc(data, **kwargs)
    else:
        cg = pc(data, **kwargs)
    return cg, round(time.time() - t0, 2)


def same(a, b) -> dict:
    graph = bool(np.array_equal(a.G.graph, b.G.graph))
    sepset = all(repr(a.sepset[i, j]) == repr(b.sepset[i, j])
                 for i in range(a.sepset.shape[0]) for j in range(a.sepset.shape[1]))
    return {"graph": graph, "sepset": sepset}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--bases", nargs="+", default=["adult", "german", "compas", "taiwan"])
    p.add_argument("--taiwan-rows", nargs="+", type=int, default=[1000, 2000, 4000])
    p.add_argument("--max-original", type=int, default=4000,
                   help="acima disso, a Taiwan roda só a versão paralela")
    p.add_argument("--jobs", type=int, default=12)
    p.add_argument("--out", default=str(ROOT / "results" / "fast_pc" / "check.json"))
    args = p.parse_args()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    report = json.loads(out.read_text()) if out.exists() else {}

    for base in args.bases:
        ds = get_dataset(base)
        train = split_data(ds.load(), ds.outcome, seed=42).train[ds.features]
        cont = [f for f in ds.continuous if f in ds.features]
        sizes = args.taiwan_rows if base == "taiwan" else [len(train)]
        for n in sizes:
            sample = train.sample(n=n, random_state=0) if n < len(train) else train
            data = _discretize(sample.reset_index(drop=True), cont, 5)
            names = list(ds.features)
            entry = {"base": base, "rows": int(len(sample)), "features": len(names),
                     "worst_case_tests": worst_case_tests(len(names)), "jobs": args.jobs}
            stats: list = []
            cache: dict = {}
            fast_plain, entry["fast_seconds"] = run(data, names, None, True, args.jobs, stats, cache)
            fast_bk, entry["fast_bk_seconds"] = run(data, names, ds.background_roots, True,
                                                    args.jobs, None, cache)
            entry["depths"] = stats
            entry["tests_library"] = sum(s["tests_library"] for s in stats)
            entry["tests_unique"] = sum(s["tests_unique"] for s in stats)
            if base != "taiwan" or n <= args.max_original:
                orig_plain, entry["original_seconds"] = run(data, names, None, False, 1)
                orig_bk, entry["original_bk_seconds"] = run(data, names, ds.background_roots,
                                                            False, 1)
                entry["identical"] = {"plain": same(orig_plain, fast_plain),
                                      "background": same(orig_bk, fast_bk)}
                entry["speedup"] = round((entry["original_seconds"] + entry["original_bk_seconds"])
                                         / (entry["fast_seconds"] + entry["fast_bk_seconds"]), 1)
            report[f"{base}-{len(sample)}"] = entry
            out.write_text(json.dumps(report, indent=2))
            shown = {k: v for k, v in entry.items() if k != "depths"}
            print(json.dumps(shown), flush=True)
    print(f"Resultado em {out}")


if __name__ == "__main__":
    main()
