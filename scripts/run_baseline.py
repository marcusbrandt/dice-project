"""Gera contrafactuais com o DiCE em várias condições e calcula as métricas.

Treina o modelo, escolhe clientes negados do conjunto de teste e gera contrafactuais
para os mesmos clientes em cada condição:

- `original`: DiCE sem restrições (o baseline; sempre mantido).
- `manual`: Restrições da lista de referência, escritas à mão. Teto de comparação.
- `detector`: Restrições do detector congelado (D26; pontuação causal `skeleton`).
- `detector_pesos`: Detector com os pesos escolhidos no Adult (análise exploratória, D53).
- `detector_bk`: Detector com conhecimento de fundo no PC (`background_roots` da
  base). Mede quanto o conhecimento de especialista acrescenta (D13).
- `age_only`, `random_k`: Controles (D29). Fixam só a idade, ou o mesmo número de
  atributos que o detector, sorteados.
- `temporal`, `temporal_nobk` (D43): Detector temporal, só em bases com atributos
  repetidos (`Dataset.repeated`). A variante `_nobk` deixa livres os atributos sem
  repetição.
- `manual_<lista>` (D44): A condição manual com outra lista da base (`--extra-manual`),
  ex.: `manual_group_window` na Taiwan.

Protocolo (D11, D24): O detector é desenvolvido no Adult. German Credit e COMPAS são
bases de teste, e nelas as condições que dependem do detector exigem `--final`.

Uso:
    python scripts/run_baseline.py --dataset german --conditions original manual
    python scripts/run_baseline.py --dataset adult --oversample 3
    python scripts/progress.py --watch 60     # acompanhar, em outro terminal
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diceproj.datasets import DATASETS, Dataset, get_dataset  # noqa: E402
from diceproj.detector import SCORES, WEIGHTS_ADULT, score_features, to_constraints  # noqa: E402
from diceproj.detector.temporal import temporal_constraints, temporal_scores  # noqa: E402
from diceproj.explain import (DEFAULT_CALL_BUDGET, Constraints, build_explainer,  # noqa: E402
                              generate)
from diceproj.progress import ProgressFile  # noqa: E402
from diceproj.metrics import compute_mads, evaluate_one, summarize  # noqa: E402
from diceproj.plausibility import PairPlausibility  # noqa: E402
from diceproj.model import split_data, train_model  # noqa: E402
from diceproj.reference import REFERENCES  # noqa: E402


TEST_DATASETS = ["german", "compas", "taiwan"]  # D11, D24 e D43
# `random_k` depende do detector (usa o número de atributos que ele fixa), então
# também exige `--final` nas bases de teste.
DETECTOR_CONDITIONS = ["detector", "detector_bk", "random_k", "temporal", "temporal_nobk",
                       "detector_pesos"]
CONTROL_SEEDS = [0, 1, 2, 3, 4]
ALL_CONDITIONS = ["original", "manual", "detector", "detector_bk", "age_only", "random_k",
                  "temporal", "temporal_nobk", "detector_pesos"]


def manual_constraints(reference: dict, ds: Dataset) -> Constraints:
    return Constraints(
        features_to_vary=[f for f in ds.features if f not in reference["immutable"]],
        increase_only=list(reference.get("increase_only", [])),
        orders=ds.orders,
    )


def conditions(names: list[str], reference: dict, ds: Dataset, train: pd.DataFrame,
               seed: int, threshold: float, weight_scale: float,
               components: list[str], state: dict | None = None,
               pc_jobs: int = -1) -> dict[str, Constraints]:
    """Constraints de cada condição.

    `state`: Dicionário reaproveitado entre chamadas, para calcular uma condição por vez
    (D47) sem perder o que `detector`, `detector_bk` e `random_k` compartilham.

    Controles (D29), só de avaliação: `age_only` fixa só a idade; `random_k` fixa o
    mesmo número de atributos que o detector, sorteados (uma condição por semente em
    `CONTROL_SEEDS`, chamadas `random_k_s<semente>`).
    """
    out = {}
    state = {} if state is None else state
    cache: dict = state.setdefault("cache", {})  # previsibilidade e custo, iguais nos dois detectores
    for name in names:
        if name == "original":
            out[name] = Constraints()
        elif name == "manual":
            out[name] = manual_constraints(reference, ds)
        elif name.startswith("manual_"):
            out[name] = manual_constraints(REFERENCES[ds.name][name.removeprefix("manual_")], ds)
        elif name == "age_only":
            out[name] = Constraints(features_to_vary=[f for f in ds.features if f != ds.age])
        elif name in ("temporal", "temporal_nobk"):
            if not ds.repeated:
                raise ValueError(f"{name}: {ds.name} não tem atributos repetidos")
            tscores = temporal_scores(train, ds.repeated)
            out[name] = temporal_constraints(tscores, ds.features,
                                             fix_unrepeated=(name == "temporal"))
            shares = {g: round(float(s), 3) for g, s in tscores["within_share"].items()}
            fixed = [f for f in ds.features if f not in out[name].features_to_vary]
            print(f"{name}: fração dentro da pessoa = {shares}; atributos fixos = {fixed}")
        elif name in ("detector", "detector_bk", "detector_pesos") or name == "random_k":
            mode = "background" if name == "detector_bk" else "skeleton"
            if name == "random_k" and state.get("detector_fixed") is not None:
                fixed = state["detector_fixed"]
            else:
                scores = score_features(train, ds.features, ds.continuous, seed=seed,
                                        causal_mode=mode, roots=ds.background_roots,
                                        components=components, cache=cache, n_jobs=pc_jobs,
                                        weights=WEIGHTS_ADULT if name == "detector_pesos" else None)
                cons = to_constraints(scores, threshold=threshold, weight_scale=weight_scale)
                # Pontuações por atributo, para análises posteriores sem refazer o PC (D53).
                state.setdefault("scores", {})[name] = scores[
                    [c for c in ("connectivity", "causal", "r2", "percentile_cost", "difficulty")
                     if c in scores]].round(6).to_dict("index")
                fixed = [f for f in ds.features if f not in cons.features_to_vary]
            if name == "detector":
                state["detector_fixed"] = fixed
            if name == "random_k":
                for s in CONTROL_SEEDS:
                    rng = np.random.default_rng(s)
                    drawn = [str(f) for f in rng.choice(ds.features, size=len(fixed), replace=False)]
                    out[f"random_k_s{s}"] = Constraints(
                        features_to_vary=[f for f in ds.features if f not in drawn])
                    print(f"random_k_s{s}: atributos fixos = {sorted(drawn)}")
            else:
                out[name] = cons
                print(f"{name}: atributos fixos = {fixed}")
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", default="german", choices=list(DATASETS))
    p.add_argument("--n", type=int, default=100, help="número de clientes negados")
    p.add_argument("--k", type=int, default=4, help="contrafactuais por cliente")
    p.add_argument("--method", default=None, choices=["genetic", "random", "kdtree", "gradient"],
                   help="padrão: genetic no backend sklearn e gradient no torch. No torch, "
                        "genetic é o controle da D31 (mesma rede, outra busca)")
    p.add_argument("--backend", default="sklearn", choices=["sklearn", "torch"],
                   help="torch: rede do artigo em PyTorch (opcional)")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--reference", default="consensus", help="lista em reference.py (D15)")
    p.add_argument("--out", default=None, help="padrão: results/baseline/<dataset>")
    p.add_argument("--conditions", nargs="*", default=ALL_CONDITIONS[:6], choices=ALL_CONDITIONS)
    p.add_argument("--extra-manual", nargs="+", default=[],
                   help="outras listas da base para a condição manual (D44); cada uma vira a "
                        "condição manual_<lista>")
    p.add_argument("--threshold", type=float, default=0.6, help="limiar do detector (congelado, D26)")
    p.add_argument("--components", nargs="+", default=SCORES, choices=SCORES,
                   help="pontuações que entram na dificuldade do detector")
    p.add_argument("--weight-scale", type=float, default=0.0,
                   help="peso dos contínuos = (1/MAD) * (1 + weight_scale * dificuldade)")
    p.add_argument("--oversample", type=int, default=1,
                   help="> 1 liga o filtro de plausibilidade: gera k * oversample CFs e "
                        "descarta os implausíveis (D22), em todas as condições")
    p.add_argument("--jobs", type=int, default=-1,
                   help="clientes gerados em paralelo (-1 = todos os núcleos); não muda o resultado")
    p.add_argument("--call-budget", type=int, default=DEFAULT_CALL_BUDGET,
                   help="teto de chamadas ao modelo por cliente; acima dele o cliente conta "
                        "como sem contrafactual (D32). O teto efetivo é multiplicado por "
                        "--oversample (D34). 0 desliga")
    p.add_argument("--freeze", nargs="+", default=[],
                   help="sensibilidade (D41): Atributos fixados em todas as condições, inclusive "
                        "a original (ex.: capital_gain capital_loss)")
    p.add_argument("--pc-jobs", type=int, default=-1,
                   help="núcleos do PC e da floresta do detector (D48; -1 = todos). Não muda o "
                        "resultado")
    p.add_argument("--final", action="store_true",
                   help="autoriza o detector na base de teste (avaliação única, D11)")
    args = p.parse_args()
    if args.method is None:
        args.method = "gradient" if args.backend == "torch" else "genetic"
    if args.backend == "sklearn" and args.method == "gradient":
        p.error("O método gradient exige --backend torch.")
    if args.backend == "torch" and args.method not in ("gradient", "genetic"):
        p.error("No backend torch: --method gradient (padrão) ou genetic (controle, D31).")
    if args.method == "gradient":
        args.call_budget = None  # o gradient não usa o laço sem limite do genetic (D32)
    if (args.dataset in TEST_DATASETS and not args.final
            and set(args.conditions) & set(DETECTOR_CONDITIONS)):
        p.error(f"{args.dataset} é base de teste do detector (D11, D24). Use --conditions "
                "original manual, ou --final para a avaliação única.")

    ds = get_dataset(args.dataset)
    if args.reference not in REFERENCES[ds.name]:
        p.error(f"--reference para {ds.name}: {list(REFERENCES[ds.name])}")
    unknown = set(args.extra_manual) - set(REFERENCES[ds.name])
    if unknown:
        p.error(f"--extra-manual para {ds.name}: {sorted(unknown)} não existe")
    args.conditions = args.conditions + [f"manual_{r}" for r in args.extra_manual]
    if not args.conditions:
        p.error("Nenhuma condição (--conditions ou --extra-manual).")
    default_dir = (ds.name + (f"-filter{args.oversample}" if args.oversample > 1 else "")
                   + ("-torch" if args.backend == "torch" else "")
                   + ("-genetic" if args.backend == "torch" and args.method == "genetic" else ""))
    out = Path(args.out) if args.out else ROOT / "results" / "baseline" / default_dir
    out.mkdir(parents=True, exist_ok=True)
    reference = REFERENCES[ds.name][args.reference]

    df = ds.load()
    split = split_data(df, ds.outcome, seed=args.seed)
    if args.backend == "torch":
        from diceproj.model_torch import build_torch_explainer, train_torch_model
        model, model_report, torch_data = train_torch_model(split, ds, seed=args.seed)
    else:
        model, model_report = train_model(split, ds, seed=args.seed)
    print(f"Base: {ds.name} ({len(df)} linhas). Modelo:", model_report)

    denied = split.test[model.predict(split.test[ds.features]) == 0]
    queries = denied.sample(n=min(args.n, len(denied)), random_state=args.seed).reset_index(drop=True)
    print(f"Clientes negados avaliados: {len(queries)} de {len(denied)}")

    groups = pd.DataFrame({g: fn(queries).to_numpy() for g, fn in ds.subgroups.items()})
    mads = compute_mads(split.train, ds.continuous)
    mads_std = compute_mads(split.train, ds.continuous, zero_fallback="std")
    plausibility = PairPlausibility(split.train, ds.categorical)
    if args.method == "gradient":
        explainer = build_torch_explainer(model, torch_data)
    else:
        explainer = build_explainer(split.train, model, ds, method=args.method)

    # Caminho relativo à raiz, para o summary.json não depender da máquina.
    config = {**vars(args), "dataset": ds.name, "out": str(out.resolve().relative_to(ROOT))
              if out.resolve().is_relative_to(ROOT) else str(out)}
    summary = {"config": config, "model": model_report, "reference": reference, "conditions": {}}
    # Mescla com um summary.json anterior da mesma configuração (só as condições mudam).
    same = ["dataset", "backend", "n", "k", "method", "seed", "reference", "oversample", "threshold",
            "weight_scale", "components", "call_budget", "freeze"]
    previous = out / "summary.json"
    if previous.exists():
        old = json.loads(previous.read_text())
        if all(old["config"].get(key) == config.get(key) for key in same):
            summary["conditions"] = old["conditions"]
            summary["config"]["conditions"] = sorted(set(old["config"].get("conditions", []))
                                                     | set(config["conditions"]))
        else:
            diff = [key for key in same if old["config"].get(key) != config.get(key)]
            sys.exit(f"{previous} tem outra configuração ({', '.join(diff)}). Use --out para "
                     "outro diretório ou apague o resumo antigo de propósito.")
    if args.freeze:
        unknown = set(args.freeze) - set(ds.features)
        if unknown:
            p.error(f"--freeze: Atributos desconhecidos em {ds.name}: {sorted(unknown)}")
        print(f"Sensibilidade (D41): {args.freeze} fixos em todas as condições")
    # D47: Cada condição tem as restrições calculadas na sua vez, e as que usam o grafo
    # causal (lento em bases com muitos atributos) vão por último. Não muda nenhum
    # resultado: As restrições e as sementes por cliente são as mesmas.
    slow = [n for n in args.conditions if n in DETECTOR_CONDITIONS and not n.startswith("temporal")]
    order = [n for n in args.conditions if n not in slow] + slow
    names = [n2 for n in order
             for n2 in ([f"random_k_s{s}" for s in CONTROL_SEEDS] if n == "random_k" else [n])]
    label = config["out"]
    progress = ProgressFile(out, label, names, len(queries))
    state: dict = {}
    idx = 0
    for spec in order:
        t_cons = time.time()
        built = conditions([spec], reference, ds, split.train, args.seed, args.threshold,
                           args.weight_scale, args.components, state=state,
                           pc_jobs=args.pc_jobs)
        cons_seconds = round(time.time() - t_cons, 1)
        print(f"Restrições de {spec}: {cons_seconds} s", flush=True)
        if "pc_stats" in state.get("cache", {}):
            print(f"PC por profundidade: {json.dumps(state['cache']['pc_stats'])}", flush=True)
        for name, cons in built.items():
            if args.freeze:
                vary = ds.features if cons.features_to_vary == "all" else cons.features_to_vary
                cons.features_to_vary = [f for f in vary if f not in args.freeze]
            print(f"\n== Condição: {name} ==", flush=True)
            progress.start_condition(idx, name)
            idx += 1
            t0 = time.time()
            stats: list[dict] = []
            cf_sets = generate(explainer, queries, cons, ds.features, total_cfs=args.k,
                               seed=args.seed, train=split.train,
                               plausibility=plausibility if args.oversample > 1 else None,
                               oversample=args.oversample, n_jobs=args.jobs,
                               call_budget=args.call_budget or None, stats=stats,
                               on_done=lambda i, info: progress.client_done(info))
            elapsed = time.time() - t0

            rows, all_cfs = [], []
            for i, cfs in enumerate(cf_sets):
                q = queries.iloc[i]
                m = evaluate_one(q, cfs, model, args.k, mads, reference, ds, mads_std=mads_std,
                                 plausibility=plausibility)
                # Acionabilidade também contra as outras listas da base (mesmos CFs).
                for ref_name, ref in REFERENCES[ds.name].items():
                    if ref_name != args.reference:
                        other = evaluate_one(q, cfs, model, args.k, mads, ref, ds,
                                             plausibility=plausibility)
                        m[f"actionable_frac_{ref_name}"] = other["actionable_frac"]
                        m[f"has_actionable_{ref_name}"] = other["has_actionable"]
                        # Métrica principal com a outra lista (D44; ex.: P8 na Taiwan)
                        m[f"has_actionable_plausible_{ref_name}"] = other["has_actionable_plausible"]
                m.update(person=i, **groups.iloc[i].to_dict(), **stats[i])
                rows.append(m)
                if cfs is not None:
                    all_cfs.append(cfs.assign(person=i))

            per_person = pd.DataFrame(rows)
            per_person.to_csv(out / f"{name}_per_person.csv", index=False)
            queries.assign(person=range(len(queries))).to_csv(out / "queries.csv", index=False)
            if all_cfs:
                pd.concat(all_cfs).to_csv(out / f"{name}_cfs.csv", index=False)

            agg = summarize(per_person)
            agg["seconds"] = round(elapsed, 1)
            agg["constraints_seconds"] = cons_seconds
            if name in ("detector", "detector_bk", "detector_pesos") and "pc_stats" in state.get("cache", {}):
                agg["pc_stats"] = state["cache"]["pc_stats"]  # D48
            if name in state.get("scores", {}):
                agg["detector_scores"] = state["scores"][name]  # D53
            calls = per_person["model_calls"].dropna()
            agg["call_budget"] = {"limit": (args.call_budget or 0) * args.oversample or None,
                                  "exceeded": int(per_person["budget_exceeded"].sum()),
                                  "max_calls": int(calls.max()) if len(calls) else None,
                                  "median_calls": float(calls.median()) if len(calls) else None}
            agg["constraints"] = {"fixed": [f for f in ds.features if cons.features_to_vary != "all"
                                            and f not in cons.features_to_vary],
                                  "increase_only": cons.increase_only}
            agg["recourse_by_subgroup"] = {
                g: per_person.groupby(g)["has_actionable"].agg(["mean", "count"]).round(3).to_dict("index")
                for g in ds.subgroups
            }
            if "changed_features" in per_person:
                changed = per_person["changed_features"].dropna().str.split(";").explode()
                agg["features_changed_freq"] = (changed.value_counts() / len(per_person)).round(3).to_dict()
            summary["conditions"][name] = agg
            print(json.dumps({k: v for k, v in agg.items() if k != "features_changed_freq"}, indent=2))
            # Grava a cada condição, para um travamento não apagar as anteriores.
            (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))

    progress.finish()
    print(f"\nResultados em {out}")


if __name__ == "__main__":
    main()
