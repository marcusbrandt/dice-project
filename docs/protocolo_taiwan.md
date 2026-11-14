# Protocolo da rodada na base Taiwan (proposta, D43)

Proposta registrada em 14/11/2026, **antes** de carregar a base no projeto, treinar qualquer
modelo ou rodar o detector nela. Precisa da aprovação do grupo. Depois de aprovada, nada
aqui muda por causa dos resultados; um desvio entra no `CHANGELOG.md` como decisão nova,
com o motivo.

## 1. Base

- *Default of credit card clients* (UCI, CC BY 4.0), `data/candidates/taiwan_uci/taiwan.zip`
  (sha256 56c885f8...). 30.000 clientes, 23 atributos, 22,1% inadimplentes (D38).
- Saída: Inadimplência no mês seguinte. Classe desejada: Não inadimplente. Os clientes
  avaliados são os que o modelo prevê como inadimplentes.
- Atributos e tipos:

  | Atributos | Tipo |
  |---|---|
  | `LIMIT_BAL`, `AGE` | Contínuos |
  | `SEX`, `MARRIAGE` | Categóricos |
  | `EDUCATION` | Categórico ordenado (para "só aumenta") |
  | `PAY_0`, `PAY_2` a `PAY_6` (situação do pagamento, −2 a 8) | Contínuos inteiros |
  | `BILL_AMT1` a `BILL_AMT6`, `PAY_AMT1` a `PAY_AMT6` | Contínuos |

- Limpeza, fixada agora: Os códigos sem documentação da UCI (`EDUCATION` 0, 5 e 6;
  `MARRIAGE` 0) vão para "outros" (4 e 3). Conferir os códigos ao carregar; se houver
  outros, registrar antes de treinar.

## 2. Protocolo comum (igual ao das outras bases)

- Rede MLP do scikit-learn, método `genetic`, sementes 42, 1, 2, 3 e 4, 100 clientes
  negados por semente, 4 contrafactuais, filtro (`--oversample 3`), teto de 150.000
  chamadas por cliente.
- Base de teste: Detector rodado uma única vez, com `--final`, depois que este protocolo e
  as listas estiverem fechados.
- Métrica principal: Clientes com saída acionável e plausível. Secundárias: As do artigo,
  plausibilidade pelo vizinho mais próximo, sem atributos de MAD zero, robustez e
  subgrupos (sexo, idade, escolaridade, estado civil).

## 3. Listas de referência

As duas fontes divergem justamente nos atributos de pagamento, e isso deve ser
reportado:

| Lista | Imutáveis | Só aumenta | Atributos de pagamento |
|---|---|---|---|
| Ustun, Spangher e Liu (2019), conferida no PDF | estado civil, idade, histórico de atraso | escolaridade | Imutáveis |
| Lista do grupo (cega, critério de histórico combinado) | a definir pela maioria | a definir | Mutáveis com espera ("janela móvel") |

- **Referência principal: A lista do grupo.** É a única cega (ninguém viu o detector na
  Taiwan) e segue um critério explícito para histórico. A lista de Ustun é a secundária.
- Mapeamento da lista de Ustun para as colunas brutas: "Histórico de atraso" = `PAY_0` a
  `PAY_6`. A versão processada deles usa atributos derivados e não tem o sexo; o mapeamento
  deve ser conferido no PDF antes de rodar.
- Segunda lista publicada: Procurar antes de rodar, como na D38. Se não houver, dizer no
  relatório.

## 4. Condições

1. **Original**, **manual** (lista principal), **`age_only`**: Como nas outras bases.
2. **Detector congelado** e **detector + fundo**: Sem nenhuma mudança. Raízes do fundo,
   fixadas agora: `SEX`, `AGE`.
3. **Detector temporal (novo):** Usa a variação dentro da mesma pessoa ao longo dos 6
   meses. Para cada grupo de atributos com repetição mensal (`PAY_*`, `BILL_AMT*`,
   `PAY_AMT*`), calcula a fração da variância que é dentro da pessoa (variância entre os
   meses da mesma pessoa, sobre a variância total). Regras, fixadas agora:
   - Fração ≥ 0,10: O grupo é mudável e fica livre.
   - Fração < 0,10: Fixo.
   - Atributos sem repetição (`LIMIT_BAL`, `SEX`, `AGE`, `EDUCATION`, `MARRIAGE`): Fixos,
     porque não há evidência de que mudem.
   - *Ressalva a reportar:* Quais colunas a base repete foi escolha de quem montou a base.
     Fixar "o que não tem repetição" usa esse conhecimento embutido; não é imutabilidade
     descoberta nos dados.
4. **Detector temporal sem a regra de fundo (variante):** Igual ao anterior, mas os
   atributos sem repetição ficam livres. Mostra o que o sinal temporal sozinho consegue.

O detector temporal só pode ser testado antes em dados sintéticos (Adult, German e COMPAS
não têm repetição): Um teste unitário confere o cálculo antes de rodar na Taiwan.

## 5. Previsões registradas antes de rodar

| | Previsão | Por quê |
|---|---|---|
| P1 | O detector congelado fixa a maioria dos `PAY_*` e `BILL_AMT*` e deixa `SEX` e `MARRIAGE` livres | Meses seguidos se preveem bem (R² alto); demográficos têm pouca relação com o resto |
| P2 | O detector congelado fica abaixo do `age_only` na média e em pelo menos 4 de 5 sementes | Fixa a principal alavanca do modelo, como nas outras bases |
| P3 | Com a lista do grupo, o DiCE original tem mais saídas que a média das outras três bases (66%) | "Pagar em dia daqui para frente" é acionável |
| P4 | Com a lista de Ustun, o original tem bem menos saídas que com a do grupo | As saídas típicas mudam os atrasos, imutáveis nessa lista |
| P5 | O detector temporal com a regra de fundo fica perto da condição manual | Fixa os demográficos pela estrutura da base, não por descoberta |
| P6 | A variante sem a regra de fundo fica perto do original | O sinal temporal só libera o que o original já muda |

Cada previsão será marcada como confirmada ou não no relatório, sem reescrever.

## 6. Ordem dos passos

1. Lista do grupo com a parte da Taiwan preenchida pelos três.
2. Procurar a segunda lista publicada e conferir o mapeamento da lista de Ustun.
3. Aprovação deste protocolo pelo grupo (com os ajustes registrados).
4. Implementar o `Dataset` da Taiwan e o detector temporal, com teste em dados sintéticos.
5. Rodar as 5 sementes no `tmux`; depois as métricas pós-geração e os subgrupos.
