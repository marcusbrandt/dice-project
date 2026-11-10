"""Listas de referência de acionabilidade para o German Credit.

Servem para dois fins:
1. Medir a fração de contrafactuais acionáveis (métrica do baseline).
2. Validar o detector automático (precisão e recall), na semana 3.

ATENÇÃO: `PROVISIONAL` é uma lista de trabalho montada a partir do que é comum
na literatura (atributos demográficos fixos, idade só aumenta). Antes do
resultado parcial, ela deve ser conferida e substituída pela lista do C-DiCE
(https://arxiv.org/abs/2210.05993), que vamos usar como padrão-ouro.
As listas da literatura divergem entre si, e essa divergência deve ser
discutida no relatório.
"""

PROVISIONAL = {
    "name": "provisional",
    "immutable": ["personal_status_sex", "foreign_worker"],
    "increase_only": ["age"],
}

# TODO (semana 3): preencher a partir da tabela de restrições do C-DiCE.
C_DICE = None

REFERENCES = {"provisional": PROVISIONAL}
