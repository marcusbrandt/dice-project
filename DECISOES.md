# Registro de decisões

Cada decisão de método do projeto, com a data e o motivo. Os números (D1 a D63) são os
citados no código, no README e nos protocolos. O registro detalhado de cada etapa, com os
números intermediários, está no histórico do git (versões anteriores do `CHANGELOG.md`).

As decisões foram tomadas pelo Marcus, em discussão com o grupo. Muitas partiram de propostas
da ferramenta de IA durante a implementação (ver "Uso de IA" no README). Quando a proposta
veio do professor ou de outro membro do grupo, isso está indicado.

## Ambiente e modelo (10/11/2026)

- **D1.** Python 3.11 com `uv`, sem mexer no Python do sistema (3.14, fora da faixa do DiCE).
- **D2.** `max_iter` da rede mantido em 500. O scikit-learn avisa que não convergiu, mas a AUC
  é a registrada (0,75) e mudar alteraria o baseline.
- **D7.** Mesmo modelo em todas as bases: MLP com 20 neurônios e `alpha=1.0`, escolhido no
  German Credit e não reajustado.
- **D30.** PyTorch só na CPU. O DiCE não usa a GPU no backend PyTorch, e a rede é pequena.

## Bases (10/11 a 17/11/2026)

- **D5.** Adult com 12 atributos. Saem `fnlwgt` (peso amostral) e `education_num` (cópia
  numérica de `education`), e as linhas com "?".
- **D10.** German Credit e Adult como bases principais, COMPAS se houvesse tempo.
  LendingClub, HELOC e Give Me Some Credit descartadas por licença ou cadastro.
- **D24.** COMPAS como segunda base de teste, nunca olhada antes da avaliação final.
- **D27.** Dados do COMPAS fora do git (sem licença e com dados pessoais). O loader baixa de
  um commit fixo e confere o SHA-256.
- **D38.** Taiwan como quarta base, escolha do grupo. Licença CC BY 4.0, seis meses de
  histórico e atributos para a auditoria por subgrupo.

## Detector (10/11/2026)

- **D3.** As três pontuações (grafo causal, R² e custo por percentil) têm escalas diferentes
  e são combinadas pela média dos postos.
- **D4.** No `genetic`, pesos só valem para contínuos. Categóricos difíceis são fixados, e
  contínuos difíceis, encarecidos.
- **D8.** O desempenho ruim da versão 1 no German Credit é resultado e não foi corrigido
  olhando a lista de referência.
- **D13.** O grafo usa só a conectividade (`skeleton`), sem direção. A orientação do PC errava
  os demográficos, e o conhecimento de fundo que a corrigiria é quase a resposta. A variante
  com fundo mede quanto esse conhecimento acrescenta.
- **D18, D19.** Limiar 0,6, escolhido no Adult. Sem peso extra nos contínuos, que não mudava
  o resultado.
- **D20.** "Só aumenta" não é inferido. Dados de um único momento não dizem a direção da
  mudança.
- **D25.** Regra combinada antes de rodar: Se tirar o R² melhorasse o Adult, essa versão seria
  a congelada. Não melhorou.
- **D26.** Detector congelado (`skeleton`, três pontuações, limiar 0,6). O congelamento foi
  registrado em commit antes de qualquer execução nas bases de teste.

## Protocolo de avaliação (10/11 a 12/11/2026)

- **D9, D11.** Adult como base de desenvolvimento e German Credit como base de teste, avaliada
  uma única vez (`--final`). Reportamos precisão e recall em vários limiares e a precisão
  média.
- **D12.** MAD zero vira 1, como no DiCE. A versão com desvio padrão é métrica secundária.
- **D21.** Um contrafactual é implausível se cria um par de categorias raro no treino (menos de
  0,1%) que a pessoa não tinha.
- **D22.** Filtro de plausibilidade: Gerar 12 contrafactuais e descartar os implausíveis, igual
  em todas as condições.
- **D23.** Métrica principal `has_actionable_plausible`: Cliente com ao menos um contrafactual
  acionável e plausível.
- **D29.** Controles `age_only` (fixa só a idade) e `random_k` (fixa atributos sorteados). No
  German Credit, entraram depois de ver o resultado do detector.
- **D32, D34.** Teto de chamadas ao modelo por cliente (50.000 vezes o fator do filtro), para o
  laço sem fim do `genetic`. Por chamadas e não por tempo, para ser reprodutível.
- **D33.** Cinco sementes por base (42, 1, 2, 3 e 4), plano registrado antes de rodar. Análise
  descritiva, porque as bases de teste já tinham sido vistas na semente 42.
- **D35.** "Com filtro" mistura dois efeitos: Busca maior e descarte dos implausíveis.
- **D36.** Robustez ao ruído como métrica secundária, definida antes de qualquer número, a
  partir do DiCE-Extended (**D37**).
- **D40.** Plausibilidade independente do filtro: Distância de Gower ao vizinho mais próximo no
  treino, com limiar no percentil 95 das pessoas reais.
- **D41.** Diagnóstico dos atributos com MAD zero. No Adult, o ganho do detector vem do
  `capital_gain`. No COMPAS, das contagens juvenis.

## Padrão-ouro (10/11 a 19/11/2026)

- **D6.** Lista provisória do Adult, substituída pelo painel.
- **D14, D15.** O C-DiCE não lista imutáveis, só "só aumenta". O padrão-ouro passa a ser um
  painel de listas publicadas, cada uma conferida no PDF, mais o consenso.
- **D16.** Consenso: Atributo marcado por pelo menos metade das listas.
- **D17.** Ressalvas das listas registradas, sem tirar nenhuma do painel depois de ver o
  resultado.
- **D28.** Listas do COMPAS fechadas antes de qualquer resultado: CARLA e Ensemble.
- **D42.** Critério para histórico na lista do grupo: Passado encerrado é imutável, janela
  móvel é mutável com espera.
- **D45.** Listas publicadas da Taiwan: Ustun et al. (2019) e StEP (Hamer et al., 2024),
  conferidas no PDF e nos dados dos autores.
- **D50, D51.** A lista do grupo reavalia os contrafactuais já gerados nas três primeiras
  bases. Ela é cega nas quatro bases: Cada membro preencheu sem saber o que o detector fixava.

## Rodadas e enquadramento (11/11 a 20/11/2026)

- **D31.** Rodada com o `gradient` do artigo do DiCE, com a rede PyTorch e um controle
  `genetic` na mesma rede. Plano aprovado pelo grupo antes de rodar.
- **D39.** Enquadramento do relatório, fechado pelo Marcus: Resultado negativo e o que o
  detector mede de fato (acoplamento e custo). LLM fica como trabalho futuro.
- **D43, D44.** Protocolo da Taiwan, aprovado pelo grupo em 17/11: Lista do grupo como
  principal, janela móvel como sensibilidade, detector temporal e previsões P1 a P8
  registradas antes de rodar (`docs/protocolo_taiwan.md`).
- **D46.** Detalhes da Taiwan fixados antes da rodada (ordem da escolaridade, idade da base).
- **D47.** Cada condição calcula as restrições na sua vez, e as do grafo por último. Não muda
  resultados.
- **D48, D49.** PC paralelo e teste G² esparso, com o mesmo grafo da biblioteca, conferido nas
  quatro bases.
- **D52.** Detector na Taiwan, cinco sementes. Pela janela móvel, fica 29,6 pontos abaixo do
  `age_only`.

## Análises exploratórias (23/11 a 25/11/2026)

- **D53.** Pesos das três pontuações, a pedido do professor na revisão prévia. O melhor peso
  muda de base para base.
- **D54.** Sugestões do Ricardo (versão corrigida, v3) incorporadas como exploratórias, sem
  substituir o detector congelado, porque foram escolhidas olhando German e COMPAS.
- **D55.** Ablação e sensibilidade do v3 nas três primeiras bases.
- **D56, D57.** Teste do v3 na Taiwan, com protocolo registrado antes de calcular
  (`docs/protocolo_v3_taiwan.md`). Não passa no critério.
- **D58.** Arestas do grafo gravadas nas quatro bases.
- **D59.** Detector treinado em cada base, sugestão do professor. Não generaliza para o
  atributo deixado de fora.
- **D60.** P2 marcada como "não confirmada", como pede o protocolo, com o efeito de piso
  explicado no artigo.

## Artigo (27/11 a 14/12/2026)

- **D61.** Versão longa antes de cortar para 9 páginas (tags `artigo-9-paginas` e
  `artigo-versao-longa`). O relatório parcial enviado em 27/11 está na tag
  `relatorio-parcial`.
- **D62.** A linha de base do ranking passa a ser a precisão média esperada de uma ordem
  sorteada, e não a fração de positivos. Com ela, o detector fica abaixo do acaso também no
  German Credit.
- **D63.** Correções finais do texto contra os dados (Tabela IV, subgrupos de raça, teto por
  condição, P7 "em parte"). Nenhum número mudou.
