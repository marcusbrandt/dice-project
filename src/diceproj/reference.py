"""Listas de referência de acionabilidade, por base de dados.

Servem para dois fins:
1. Medir a fração de contrafactuais acionáveis (métrica do baseline).
2. Validar o detector automático (precisão e recall), na semana 3.

Cada lista tem `immutable` e `increase_only` (os dois contam como "difícil de
mudar" na validação do detector). Campos extras são só documentação.

Padrão-ouro (D15 em DECISOES.md): Painel de listas publicadas, cada uma conferida
no PDF (versão do arXiv e página no comentário), mais a lista `consensus`, com os
atributos marcados por pelo menos metade das listas publicadas (ver `consensus`).
`provisional` foi escrita pelo grupo e fica só como registro.

Lista do grupo (`group`, D44): Maioria das marcações independentes dos três membros
(`docs/lista_grupo/`), preenchidas sem conhecer o que o detector fixava (D51). No German,
Adult e COMPAS entra como mais uma lista do painel (a principal continua `consensus`). Na
Taiwan ela é a referência principal, e `group_window` é a sensibilidade "janela móvel".

As listas `provisional` foram montadas a partir do que é comum na literatura
(atributos demográficos fixos, idade só aumenta). A lista `c_dice` foi conferida
no PDF (ver abaixo) e NÃO tem atributos imutáveis, só "só aumenta" (D14 em
DECISOES.md). As listas da literatura divergem entre si, e essa divergência deve
ser discutida no relatório.
"""

# ------------------------------------------------------------- German Credit

GERMAN_PROVISIONAL = {
    "name": "provisional",
    "immutable": ["personal_status_sex", "foreign_worker"],
    "increase_only": ["age"],
}

# C-DiCE: Afrabandpey e Spranger, "Feasible and Desirable Counterfactual
# Generation by Preserving Human Defined Constraints", arXiv 2210.05993v1, p. 6,
# seção 4.3. Quatro cientistas de dados, só restrições unânimes. Texto literal:
#   "For German credit dataset the feasibility constraints are:
#    present_employment_since_unemployed→age, job→age, U+→age."
# U+ → x quer dizer "x só aumenta" (p. 5). As restrições entre pares (x → y:
# se x aumenta, y também aumenta) não cabem nos parâmetros públicos do DiCE e
# ficam só registradas. O artigo usa 8 atributos do German Credit (duration,
# credit_history, credit_amount, employment_since, sex, age, job, num_dependents);
# os outros 12 não foram julgados pelos especialistas.
GERMAN_C_DICE = {
    "name": "c_dice",
    "immutable": [],
    "increase_only": ["age"],
    "pairwise": [["employment_since", "age"], ["job", "age"]],
    "judged": ["duration", "credit_history", "credit_amount", "employment_since",
               "personal_status_sex", "age", "job", "num_dependents"],
}

# CE-OCL: Maragno, Röber e Birbil, "Counterfactual Explanations Using
# Optimization With Constraint Learning", OPT2022, arXiv 2209.10997v2, tabela 4
# (p. 15). Imutáveis: foreign_worker, personal_status ("and sex"), purpose.
# "x_age >= x̂_age" e "x_residence_since >= x̂_residence_since": Só aumentam.
# `employment` é "conditionally immutable" (sem regra explícita; não usado).
GERMAN_CE_OCL = {
    "name": "ce_ocl",
    "immutable": ["foreign_worker", "personal_status_sex", "purpose"],
    "increase_only": ["age", "residence_since"],
    "conditional": ["employment_since"],
}

# Ensemble: Stępka, Lango e Stefanowski, "A multi-criteria approach for selecting
# an explanation from the set of counterfactuals produced by an ensemble of
# explainers", arXiv 2403.13940v2, tabela 2 (p. 8): "German ... foreign-worker".
GERMAN_ENSEMBLE = {
    "name": "ensemble",
    "immutable": ["foreign_worker"],
    "increase_only": [],
}

# ElliCE: Turbal, Voitsitska e Semenova, arXiv 2602.07674v1, apêndice B.7.1
# (p. 26): "Features such as 'Age,' 'Personal status&Sex,' and whether someone is
# a 'Foreign Worker' were held fixed". É um exemplo ilustrativo ("other features
# of choice"), não uma lista definida para todo o experimento.
GERMAN_ELLICE = {
    "name": "ellice",
    "immutable": ["age", "personal_status_sex", "foreign_worker"],
    "increase_only": [],
}

# --------------------------------------------------------------------- Adult

# Mesmo critério da lista provisória do German Credit: Atributos demográficos
# fixos e idade só aumenta. Também é provisória e deve ser conferida em um artigo
# antes do relatório (candidata a discutir: `education` só aumenta).
ADULT_PROVISIONAL = {
    "name": "provisional",
    "immutable": ["sex", "race", "native_country"],
    "increase_only": ["age"],
}

# C-DiCE, mesma fonte (p. 6), texto literal: "Constraints defined for adult
# dataset are: education→ age, U + → age, and U + → education." O artigo usa a
# versão com 8 atributos (sem relationship, capital_gain, capital_loss e
# native_country). `education` só aumenta segue a ordem de `education_num`.
ADULT_C_DICE = {
    "name": "c_dice",
    "immutable": [],
    "increase_only": ["age", "education"],
    "pairwise": [["education", "age"]],
    "judged": ["age", "workclass", "education", "marital_status", "occupation",
               "race", "sex", "hours_per_week"],
}

# CARLA: Pawelczyk et al., "CARLA: A Python Library to Benchmark Algorithmic
# Recourse and Counterfactual Explanation Algorithms", NeurIPS 2021 (Datasets and
# Benchmarks), arXiv 2108.00783v1, p. 8 e tabela 3: "The features age, sex and
# race are set as immutable." (O CARLA binariza os categóricos do Adult.)
ADULT_CARLA = {
    "name": "carla",
    "immutable": ["age", "sex", "race"],
    "increase_only": [],
}

# Ensemble: Stępka, Lango e Stefanowski, arXiv 2403.13940v2, tabela 2 (p. 8):
# "Adult ... race, sex, native-country".
ADULT_ENSEMBLE = {
    "name": "ensemble",
    "immutable": ["race", "sex", "native_country"],
    "increase_only": [],
}

# MCCE: Redelmeier, Jullum, Aas e Løland, "MCCE: Monte Carlo sampling of valid and
# realistic counterfactual explanations for tabular data", arXiv 2111.09790v2,
# p. 10: "The features age and sex are set as immutable." Não é independente do
# CARLA: O artigo diz que segue o pré-processamento do CARLA e deixa a raça de
# fora porque o código do CARLA não a fixava.
ADULT_MCCE = {
    "name": "mcce",
    "immutable": ["age", "sex"],
    "increase_only": [],
}

# --------------------------------------------------------------------- COMPAS

# CARLA, mesma fonte, apêndice (p. 21): "Similar to Adult, the immutable features
# for COMPAS are age, sex and race." A tabela 3 (p. 8) lista só "Sex, Race" para o
# COMPAS; usamos o texto, que é explícito, e registramos a divergência.
COMPAS_CARLA = {
    "name": "carla",
    "immutable": ["age", "sex", "race"],
    "increase_only": [],
}

# Ensemble: Stępka, Lango e Stefanowski, arXiv 2403.13940v2, tabela 2 (p. 8):
# "Compas ... age, sex, race, charge-degree".
COMPAS_ENSEMBLE = {
    "name": "ensemble",
    "immutable": ["age", "sex", "race", "c_charge_degree"],
    "increase_only": [],
}

# --------------------------------------------------------------------- Taiwan

# Ustun, Spangher e Liu, "Actionable Recourse in Linear Classification", FAT* 2019,
# arXiv 1809.06514v2. Seção 4.1 (p. 10): "We assume that individuals can only change their
# spending and payment patterns and education" e "EducationLevel can only increase";
# tabela 1 do apêndice C.1 (p. 25) marca como não mutáveis Married, Single, as faixas de
# idade, TotalOverdueCounts, TotalMonthsOverdue e HistoryOfOverduePayments.
# Mapeamento para as colunas brutas (D45), conferido nos dados deles
# (`data/candidates/taiwan_ustun/`): TotalMonthsOverdue = soma dos PAY_* positivos e
# HistoryOfOverduePayments = algum PAY_* positivo (iguais em 100% das linhas), então os
# atributos de atraso imutáveis são PAY_0 a PAY_6. Os mutáveis (maior fatura, último
# pagamento etc.) vêm de BILL_AMT* e PAY_AMT*. A base deles não tem SEX nem LIMIT_BAL.
# A idade é imutável (não "só aumenta") na tabela deles.
TAIWAN_USTUN = {
    "name": "ustun",
    "immutable": ["AGE", "MARRIAGE", "PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"],
    "increase_only": ["EDUCATION"],
    "not_judged": ["SEX", "LIMIT_BAL"],
}

# StEP: Hamer, Perello, Valladares, Viswanathan e Zick, "Simple Steps to Success: A Method
# for Step-Based Counterfactual Explanations", TMLR 10/2024, arXiv 2306.15557v3, apêndice
# C.1 (p. 21), colunas brutas da UCI: "We set "MARRIAGE", "AGE", and "SEX" as immutable
# features. For StEP we set "EDUCATION" as an ordinal feature that can only increase."
# (O "só aumenta" vale só para o método deles; registrado como está.)
TAIWAN_STEP = {
    "name": "step",
    "immutable": ["AGE", "MARRIAGE", "SEX"],
    "increase_only": ["EDUCATION"],
}

PUBLISHED = {
    "german": [GERMAN_C_DICE, GERMAN_CE_OCL, GERMAN_ENSEMBLE, GERMAN_ELLICE],
    "adult": [ADULT_C_DICE, ADULT_CARLA, ADULT_ENSEMBLE, ADULT_MCCE],
    "compas": [COMPAS_CARLA, COMPAS_ENSEMBLE],
    "taiwan": [TAIWAN_USTUN, TAIWAN_STEP],
}


def consensus(lists: list[dict], min_frac: float = 0.5) -> dict:
    """Atributos marcados (imutável ou só aumenta) por pelo menos `min_frac` das listas.

    O tipo é o da maioria das listas que marcam o atributo; no empate, "só aumenta"
    (a restrição menos forte).
    """
    feats = {f for ref in lists for f in ref["immutable"] + ref.get("increase_only", [])}
    out = {"name": "consensus", "immutable": [], "increase_only": [],
           "sources": [ref["name"] for ref in lists], "min_frac": min_frac}
    for f in sorted(feats):
        imm = sum(f in ref["immutable"] for ref in lists)
        inc = sum(f in ref.get("increase_only", []) for ref in lists)
        if (imm + inc) / len(lists) >= min_frac:
            out["immutable" if imm > inc else "increase_only"].append(f)
    return out


# ------------------------------------------------------------ Lista do grupo

# Maioria (2 de 3) das listas em `docs/lista_grupo/` (af, mb, rgc), preenchidas de forma
# independente até 17/11/2026 com o critério de histórico da D42. Copiadas da saída de
# `scripts/group_agreement.py`; `tests/test_core.py` confere que continuam iguais aos CSVs.
# Kappa de Fleiss: German 0,57; Adult 0,82; COMPAS 0,16; Taiwan 0,51.
GROUP = {
    "german": {"name": "group",
               "immutable": ["checking_status", "foreign_worker"],
               "increase_only": ["age", "residence_since"]},
    "adult": {"name": "group",
              "immutable": ["native_country", "race", "relationship", "sex"],
              "increase_only": ["age", "education"]},
    "compas": {"name": "group",
               "immutable": ["c_charge_degree", "juv_fel_count", "juv_misd_count",
                             "juv_other_count", "race", "sex"],
               "increase_only": ["age", "priors_count"]},
    "taiwan": {"name": "group",
               "immutable": ["BILL_AMT1", "BILL_AMT2", "BILL_AMT3", "BILL_AMT4", "BILL_AMT5",
                             "BILL_AMT6", "PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5",
                             "PAY_6", "PAY_AMT1", "PAY_AMT2", "PAY_AMT3", "PAY_AMT4",
                             "PAY_AMT5", "PAY_AMT6", "SEX"],
               "increase_only": ["AGE", "EDUCATION"]},
}

# Sensibilidade "janela móvel" na Taiwan (D44): Igual à lista do grupo, mas os 18
# atributos mensais ficam livres (o cliente pode pagar em dia daqui para frente). Os
# membros divergiram sobre essas colunas: O nome de mês fixo ("setembro/2005") levou a
# lê-las como passado encerrado.
TAIWAN_MONTHLY = [f"{p}{i}" for p in ("BILL_AMT", "PAY_AMT") for i in range(1, 7)] + [
    "PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]
TAIWAN_GROUP_WINDOW = {
    "name": "group_window",
    "immutable": [f for f in GROUP["taiwan"]["immutable"] if f not in TAIWAN_MONTHLY],
    "increase_only": GROUP["taiwan"]["increase_only"],
}

PROVISIONAL = {"german": GERMAN_PROVISIONAL, "adult": ADULT_PROVISIONAL}

# Listas por base: REFERENCES[base][nome]. `consensus` é a principal (D15).
REFERENCES = {
    name: {"consensus": consensus(lists), **{ref["name"]: ref for ref in lists},
           **({"provisional": PROVISIONAL[name]} if name in PROVISIONAL else {})}
    for name, lists in PUBLISHED.items()
}
for _name, _ref in GROUP.items():
    REFERENCES.setdefault(_name, {})["group"] = _ref
# Taiwan (D44): A principal é `group`, não `consensus` (protocolo, seção 3).
REFERENCES["taiwan"]["group_window"] = TAIWAN_GROUP_WINDOW
