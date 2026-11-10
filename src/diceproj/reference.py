"""Listas de referência de acionabilidade, por base de dados.

Servem para dois fins:
1. Medir a fração de contrafactuais acionáveis (métrica do baseline).
2. Validar o detector automático (precisão e recall), na semana 3.

Cada lista tem `immutable` e `increase_only` (os dois contam como "difícil de
mudar" na validação do detector). Campos extras são só documentação.

As listas `provisional` foram montadas a partir do que é comum na literatura
(atributos demográficos fixos, idade só aumenta). A lista `c_dice` foi conferida
no PDF (ver abaixo) e NÃO tem atributos imutáveis, só "só aumenta" (D14 no
CHANGELOG). As listas da literatura divergem entre si, e essa divergência deve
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

# Listas por base: REFERENCES[base][nome].
REFERENCES = {
    "german": {"provisional": GERMAN_PROVISIONAL, "c_dice": GERMAN_C_DICE},
    "adult": {"provisional": ADULT_PROVISIONAL, "c_dice": ADULT_C_DICE},
}
