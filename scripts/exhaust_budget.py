"""Busca exaustiva para os clientes do detector no teto de chamadas (sensibilidade da D41).

Na rodada `results/seeds-freeze/adult/` (sem `capital_gain` e `capital_loss`), testa, para
cada cliente do detector que bateu no teto, todas as combinações dos atributos que o
detector deixou livres (`hours_per_week` em passos de 10, de 5 a 95; categóricos com todos
os valores do treino). Mostra quantos têm alguma saída aprovada pelo modelo e quantos têm
alguma também plausível pela regra de pares (até 300 saídas conferidas por cliente).

Uso: python scripts/exhaust_budget.py
"""
import sys, json, ast, itertools, re
sys.path.insert(0,"src")
import numpy as np, pandas as pd
from diceproj.datasets import get_dataset
from diceproj.model import split_data, train_model
from diceproj.plausibility import PairPlausibility
ds=get_dataset("adult"); tot={"teto":0,"valido":0,"valido_plaus":0}
for s in [42,1,2,3,4]:
    d=f"results/seeds-freeze/adult/seed{s}"
    fixed=ast.literal_eval(re.search(r"^detector: atributos fixos = (\[.*\])",open(d+"/run.log").read(),re.M).group(1))
    fixed=set(fixed)|{"capital_gain","capital_loss"}
    free=[f for f in ds.features if f not in fixed]
    sp=split_data(ds.load(),ds.outcome,seed=s); model,_=train_model(sp,ds,seed=s)
    pl=PairPlausibility(sp.train,ds.categorical)
    grid={f:(list(range(5,100,10)) if f=="hours_per_week" else sorted(sp.train[f].unique())) for f in free}
    combos=pd.DataFrame(list(itertools.product(*grid.values())),columns=free)
    pp=pd.read_csv(d+"/detector_per_person.csv"); q=pd.read_csv(d+"/queries.csv").set_index("person")
    hit=pp[pp.budget_exceeded.fillna(False).astype(bool)].person
    nv=npl=0
    for p in hit:
        X=q.loc[[p]*len(combos), ds.features].reset_index(drop=True)
        for f in free: X[f]=combos[f].to_numpy()
        ok=X[model.predict(X[ds.features])==1]
        if len(ok): nv+=1
        if len(ok) and any(not pl.is_implausible(q.loc[p],ok.iloc[i]) for i in range(min(len(ok),300))): npl+=1
    print(s,"livres:",free,"combinações:",len(combos),"no teto:",len(hit),"com saída válida:",nv,"válida e plausível:",npl,flush=True)
    tot["teto"]+=len(hit); tot["valido"]+=nv; tot["valido_plaus"]+=npl
print(tot)
