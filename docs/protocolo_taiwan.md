# Protocolo da rodada na base Taiwan (D43, D44)

Proposta registrada em 14/11/2026 (D43), **antes** de carregar a base no projeto, treinar
qualquer modelo ou rodar o detector nela. Ajustada e aprovada pelo grupo em 17/11/2026
(D44), depois das listas do grupo e ainda sem nenhuma rodada: As seções 3 e 4 passam a usar
a lista do grupo real, e as previsões P7 e P8 foram acrescentadas; P1 a P6 ficam como
estavam. Daqui em diante nada aqui muda por causa dos resultados; um desvio entra no
`CHANGELOG.md` como decisão nova, com o motivo.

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

Listas em `src/diceproj/reference.py` (`REFERENCES["taiwan"]`):

| Lista | Imutáveis | Só aumenta | Livres |
|---|---|---|---|
| `group` (principal): Maioria do grupo, cega | `SEX`, `PAY_*`, `BILL_AMT*`, `PAY_AMT*` | `AGE`, `EDUCATION` | `LIMIT_BAL`, `MARRIAGE` |
| `group_window` (sensibilidade "janela móvel") | `SEX` | `AGE`, `EDUCATION` | `LIMIT_BAL`, `MARRIAGE` e os 18 mensais |
| `ustun`: Ustun, Spangher e Liu (2019), publicada | `MARRIAGE`, `AGE`, `PAY_*` | `EDUCATION` | `BILL_AMT*`, `PAY_AMT*` (`SEX` e `LIMIT_BAL` não julgados) |
| `step`: Hamer et al. (2024), publicada | `MARRIAGE`, `AGE`, `SEX` | `EDUCATION` | o resto, inclusive todos os mensais |
| `consensus` das duas publicadas (secundária) | `MARRIAGE`, `AGE`, `SEX`, `PAY_*` | `EDUCATION` | `LIMIT_BAL`, `BILL_AMT*`, `PAY_AMT*` |

- **Referência principal: A lista do grupo.** Foi preenchida sem conhecer o que o detector fixa (D51). Kappa de Fleiss 0,51; os membros divergiram em `EDUCATION` e nos `PAY_*`. A
  secundária é o `consensus` das listas publicadas.
- **Por que há a sensibilidade:** A proposta (D43) supunha que o grupo trataria os
  atributos mensais como "janela móvel" (mudáveis, porque o cliente pode pagar em dia daqui
  para frente). A maioria os marcou como imutáveis: As colunas têm nome de mês fixo
  ("setembro/2005") e foram lidas como passado encerrado. O critério de histórico (D42) não
  previa esse caso. A lista principal não foi trocada, porque saiu do procedimento cego; a
  leitura "janela móvel" entra como `group_window`.
- **Consequência a reportar:** Com a lista principal, uma saída só é acionável se mudar
  `LIMIT_BAL` (decidido pelo banco, não pelo cliente), `MARRIAGE` (o caso ético citado no
  formulário) ou `AGE`/`EDUCATION` para cima.
- Mapeamento da lista de Ustun (D45, conferido no PDF e nos dados processados deles): Os
  três atributos de atraso imutáveis são derivados só dos `PAY_*` (iguais em 100% das
  linhas), e os padrões de gasto e pagamento mutáveis vêm de `BILL_AMT*` e `PAY_AMT*`. A
  base deles não tem `SEX` nem `LIMIT_BAL`.
- Segunda lista publicada (D45): Hamer et al. (2024), StEP, que usa as colunas brutas. Com
  duas listas, o `consensus` (regra da D15, metade das listas) é a união das duas.
- As listas publicadas divergem entre si justamente nos `PAY_*` (Ustun fixa, StEP não), e
  as duas deixam livres `BILL_AMT*` e `PAY_AMT*`, que a maioria do grupo fixou.

## 4. Condições

1. **Original**, **manual** (lista principal, `--reference group`), **`age_only`**: Como
   nas outras bases.
2. **Manual com a "janela móvel"** (nova, D44): A condição manual com `--reference
   group_window`, na mesma rodada e com os mesmos clientes. Todas as condições também são
   avaliadas com as duas listas.
3. **Detector congelado** e **detector + fundo**: Sem nenhuma mudança. Raízes do fundo,
   fixadas agora: `SEX`, `AGE`.
4. **Detector temporal (novo):** Usa a variação dentro da mesma pessoa ao longo dos 6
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
5. **Detector temporal sem a regra de fundo (variante):** Igual ao anterior, mas os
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

P1 a P6 foram escritas em 14/11/2026, antes das listas do grupo. P3 e P4 supunham que a lista
do grupo deixaria os pagamentos livres; ficam como estão. P7 e P8 foram acrescentadas em
17/11/2026, depois das listas e antes de qualquer rodada:

| | Previsão | Por quê |
|---|---|---|
| P7 | Com a lista principal, o original tem saída acionável e plausível para menos de 20% dos clientes, e a maioria das saídas que sobram muda `LIMIT_BAL` ou `MARRIAGE` | Os atributos mensais, principal alavanca do modelo, ficam fixos |
| P8 | A condição manual com a "janela móvel" tem pelo menos 30 pontos a mais que a manual com a lista principal | Libera a principal alavanca do modelo |

Cada previsão será marcada como confirmada ou não no relatório, sem reescrever.

## 6. Ordem dos passos

1. ~~Lista do grupo com a parte da Taiwan preenchida pelos três.~~ Feito em 17/11/2026.
2. ~~Procurar a segunda lista publicada e conferir o mapeamento da lista de Ustun.~~ Feito em
   17/11/2026 (D45).
3. ~~Aprovação deste protocolo pelo grupo.~~ Feito em 17/11/2026 (D44).
4. ~~Implementar o `Dataset` da Taiwan e o detector temporal, com teste em dados
   sintéticos.~~ Feito em 17/11/2026 (D46).
5. Rodar as 5 sementes no `tmux`; depois as métricas pós-geração e os subgrupos.
