# Protocolo: Teste do detector v3 na base de Taiwan (registrado antes de rodar)

23/11/2026, antes de calcular qualquer pontuação do v3 ou do grafo nesta base para este
teste. O commit que adiciona este arquivo é o registro. Contexto: `docs/analise_sugestoes_ricardo.md`
(seção 9) e D55.

## O que já se sabia da base antes deste registro

- Os atributos que o detector congelado fixou nas rodadas do artigo (semente 42: LIMIT_BAL,
  BILL_AMT4, BILL_AMT5, PAY_AMT2 e PAY_AMT3) e os resultados de geração.
- Os tipos dos atributos: 3 categóricos (SEX, EDUCATION, MARRIAGE) e 20 numéricos.
- A AP da regra trivial "categórico primeiro", calculada em 23/11 só com os tipos e as
  listas: Grupo 0,89 (acaso 0,91), janela móvel 0,49 (0,13), Ustun 0,45 (0,39), StEP 0,79
  (0,17).
- Nenhuma pontuação do v3 ou do grafo foi olhada para este teste.

## O que é testado

- **v3 principal:** Exatamente o `src/diceproj/detector/v3.py` de 23/11: Cardinalidade K/2,
  escala 3, R² invertido, **pesos iguais**, limiar 0,6.
- **Secundário:** v3 com pesos 0,4/0,4/0,2.
- **Comparações:** Detector congelado, regra "categórico primeiro" e o acaso.
- **Dados:** Pontuações de grafo, R² e custo do detector congelado em cada uma das 5
  sementes (42, 1, 2, 3, 4), calculadas por `scripts/weights_analysis.py --bases taiwan`.
- **Avaliação:** `scripts/v3_taiwan.py`, que calcula a AP de cada ranking contra cada lista
  e os atributos fixados no limiar.

## Listas e o que cada uma pode mostrar

| Lista | Positivos | Acaso | Informativa? |
|---|---|---|---|
| Grupo (principal) | 21 de 23 | 0,91 | **Não**: Com quase todos positivos, qualquer ordem fica perto de 0,91 |
| Janela móvel | 3 de 23 (SEX; AGE e EDUCATION só aumentam) | 0,13 | Sim. **Lista do critério** |
| Ustun et al. | 9 de 21 julgados (AGE, MARRIAGE, 6 PAY, EDUCATION) | 0,43 | Sim |
| StEP | 4 de 23 (AGE, MARRIAGE, SEX, EDUCATION) | 0,17 | Sim |

A lista principal do grupo não serve para comparar rankings, e isso foi decidido antes de
rodar, pela proporção de positivos. O critério usa a janela móvel, que é a leitura
secundária do grupo.

## Critério para rodar o DiCE com o v3

O v3 principal passa se as duas condições valerem:
1. A AP na janela móvel é maior que a do congelado em pelo menos 4 das 5 sementes.
2. A AP média na janela móvel é maior que a da regra "categórico primeiro" (0,49).

Se passar, o v3 entra como condição do DiCE e é avaliado pela janela móvel. Se não passar,
o v3 é reportado só como ranking, e o DiCE não roda.

## Previsões

- **V1 (janela móvel):** O v3 supera o congelado em pelo menos 4 de 5 sementes.
- **V2 (StEP):** O v3 supera o congelado em pelo menos 4 de 5 sementes.
- **V3 (Ustun):** O v3 **não** supera o congelado (no máximo 2 de 5 sementes). O motivo é
  que 6 dos 9 positivos são a situação do pagamento (PAY), muito acoplada aos outros meses.
  O R² invertido manda esses atributos para o fim, e o custo deles é baixo (MAD zero em
  PAY_2 a PAY_6).
- **V4 (grupo):** A AP do v3 e a do congelado ficam a menos de 0,05 uma da outra, perto do
  acaso. É esperado e não conta como resultado.
- **V5 (fixos):** No limiar de 0,6, o v3 fixa SEX e nenhum PAY em pelo menos 4 de 5
  sementes.
- **V6 (regra trivial):** O v3 não supera a regra "categórico primeiro" na StEP (média). Os
  4 positivos da StEP incluem os 3 categóricos, e a regra trivial já chega a 0,79.

Se o v3 só ganhar onde a regra "categórico primeiro" também ganha, a leitura é que o ganho
vem de priorizar categóricos, não de medir dificuldade.
