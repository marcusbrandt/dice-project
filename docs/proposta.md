# Proposta do projeto final (PGENE587, Modalidade A)

Registro da proposta e das decisões tomadas nas discussões do grupo, para quem for
continuar a implementação.

## Contexto

- **Disciplina:** PGENE587, Inteligência Artificial Explicável (mestrado).
- **Grupo:** Marcus Brandt, Ricardo Gorayeb e André Feitosa.
- **Artigo de base (seminário S09):** Mothilal, Sharma e Tan (2020), DiCE.
- **Sugestão do guia:** Sugestão 9, Modalidade A (auditoria de recurso). A Modalidade A
  exige propor uma modificação ou extensão e avaliá-la contra o DiCE original, no mesmo protocolo.
- **Prazo:** Resultado parcial dos testes até o fim de novembro de 2026.

## Pergunta

Que fração dos clientes negados tem uma saída viável, por subgrupo, e como essa fração
muda quando se aplicam restrições de acionabilidade **detectadas automaticamente, por
critério matemático e sem especialista**?

## Contribuição

Trabalhos anteriores inferem relações causais (FCx) ou custos a partir de trajetórias
(Asemota e Hooker; DDAR), ou dependem de pessoas para definir restrições (Mahajan et al.;
PEAR). A proposta é identificar automaticamente a imutabilidade a partir de **dados
transversais** e avaliar esse detector contra listas definidas por especialistas.

A versão original da ideia só definia restrições à mão, o que seria uma contribuição
fraca. A detecção automática é o que torna a extensão nova.

## Método

### 1. Pontuações de dificuldade por atributo

1. **Grafo causal (algoritmo PC):** Atributos sem pais (exógenos) tendem a ser
   demográficos, como idade e sexo. Atributos com muitos descendentes também são
   difíceis de mexer sem efeitos colaterais.
2. **Previsibilidade condicional:** Treinar um regressor (ou classificador, para
   categóricos) que prevê o atributo x_j a partir dos demais. R² alto indica que o
   atributo está "amarrado" aos outros, e mudá-lo sozinho leva a pessoa para fora da
   distribuição dos dados (ex.: escolaridade alta sem a idade correspondente).
   Pontuação contínua sugerida: Var(x_j | x_-j) / Var(x_j).
3. **Custo por percentil (Ustun et al., 2019):** Esforço medido pelo deslocamento no
   percentil da distribuição. Subir do percentil 90 para o 99 custa mais que do 40 para o 50.

Se houvesse dados longitudinais, o critério direto seria variância dentro do indivíduo
versus entre indivíduos. O German Credit não tem isso.

### 2. Conversão em parâmetros do DiCE (sem modificar a biblioteca)

- **`features_to_vary`:** Atributos com dificuldade acima do limiar ficam fixos.
- **`feature_weights`:** Abaixo do limiar, peso proporcional à dificuldade
  (difícil, mas não impossível = mais caro).
- **`permitted_range`:** Direção imposta pelo grafo causal (ex.: idade só aumenta).

### 3. Avaliação

- **Condições:** DiCE original, DiCE com restrições manuais (teto) e DiCE com o detector.
- **Métricas do artigo:** Validade, proximidade, esparsidade e diversidade.
- **Métricas da proposta:** Fração de contrafactuais acionáveis e fração de clientes com
  ao menos uma saída viável, por subgrupo (sexo, idade).
- **Validação do detector:** Precisão e recall da lista automática contra a lista do
  C-DiCE (quatro cientistas de dados, só restrições unânimes), usada como padrão-ouro.

## Recomendações do grupo

- **Manter a rodada sem restrições:** Fixar sexo deixa os contrafactuais úteis para a
  pessoa, mas esconde o sinal de viés (no artigo, mudar a raça alterava decisões no COMPAS).
  Reportar as duas versões mostra a diferença entre explicação contrafactual (útil para
  auditor) e recurso algorítmico (útil para a pessoa).
- **Discutir a divergência entre listas:** As listas da literatura para o German Credit não
  concordam entre si (em uma, trabalhador estrangeiro, estado civil/sexo e até finalidade do
  crédito são imutáveis). Isso mostra que "imutável" não é um conceito objetivo.
- **Repetir a busca bibliográfica perto da entrega:** A área está andando rápido.

## Trabalhos relacionados

| Grupo | Trabalho | Relação |
|---|---|---|
| Inferem causalidade, não imutabilidade | FCx (Markou, Kalogeraki e Gunopulos, 2026), https://arxiv.org/html/2609.19383v1 | Mais próximo em método. PC antes do treino, mas imutáveis definidos à mão. Compara com DiCE. Principal referência para diferenciação. |
| Exigem dados ao longo do tempo | Asemota e Hooker (2024), https://arxiv.org/abs/2403.00105 | No Adult, com dados longitudinais simulados, o recurso cai de 93% para 53%. |
| | DDAR, Madaan e Bedathur (2026), https://arxiv.org/abs/2610.36580 | Custos a partir de trajetórias frequentes. |
| Dependem de pessoas | Mahajan, Tan e Sharma (2019), https://arxiv.org/abs/1912.03277 | Viabilidade é causal; aprende restrições com feedback. Contraponto à premissa. |
| | Rawal e Lakkaraju (2024), https://arxiv.org/html/2409.13940; PEAR (De Toni et al., 2024) | Custos por comparações humanas. |
| Mostram o problema, assumem restrições dadas | Cheon et al. (ICLR 2025), https://arxiv.org/pdf/2410.22598 | SHAP/LIME destacam atributos imutáveis. |
| | Kothari et al. (ICLR 2024) | DiCE gera ações que violam acionabilidade. Boa motivação. |
| | FRPD, Nguyen et al. (2023), https://arxiv.org/pdf/2302.11213 | Resume a lacuna: Restrições exigem especialista. |
| | DiCE-Extended, Bakir, Goktas e Akyuz (2025), https://arxiv.org/abs/2504.19027 | Termo de robustez na perda do DiCE (método `gradient`). Imutáveis dados à mão; deixa "restrições do domínio" como trabalho futuro. Usamos a ideia só como métrica (D36). |
| Padrão-ouro | C-DiCE, https://arxiv.org/pdf/2210.05993 | Lista de restrições para o German Credit. |
