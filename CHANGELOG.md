# Registro de mudanças e decisões

Registro do que foi feito, corrigido e decidido no projeto, da entrada mais nova para a
mais antiga. As decisões têm número (D1, D2...) para serem citadas no relatório e nos
commits. Uma decisão revista ganha um número novo, e a antiga é marcada como substituída.

Categorias usadas em cada entrada:

- **Adicionado:** Funcionalidade ou base nova.
- **Corrigido:** Erro que afetava resultados.
- **Alterado:** Mudança de estrutura ou de comportamento sem erro envolvido.
- **Resultados:** Números novos ou que mudaram (o README tem a tabela atual).
- **Decisões:** Escolhas de método ou de protocolo, com o motivo.
- **Pendências:** O que ficou em aberto.

## Em andamento

- **Padrão-ouro da validação (D14, aguardando o grupo):** A lista do C-DiCE não tem
  atributos imutáveis, então não serve sozinha para validar um detector de imutabilidade.
- **Avaliação final no German Credit:** Só depois de congelar o detector (D11), com
  `--final`.
- **Lista provisória do Adult:** Ainda precisa ser conferida em um artigo (D6).

## 2026-11-10: Protocolo de validação, detector v2 e lista do C-DiCE

**Adicionado**
- Listas do C-DiCE em `reference.py` (`c_dice`, nas duas bases), conferidas no PDF
  (arXiv 2210.05993v1, p. 6, seção 4.3), com o texto literal no comentário.
- "Só aumenta" em categóricos ordenados: `Dataset.orders` e `Constraints.orders`. O
  `education` do Adult usa a ordem de `education_num`, tirada do próprio arquivo.
- Detector com três modos de pontuação causal (`skeleton`, `directed`, `background`) e
  `Dataset.background_roots` para a variante com conhecimento de fundo (D13).
- Condições `detector` e `detector_bk` em `run_baseline.py`, com as opções `--conditions`,
  `--threshold` e `--final`.
- `scripts/run_detector.py` (substitui `score_features.py`): Pontuações, grafo e
  avaliação (precisão, recall e precisão média) contra todas as listas da base.
- Métricas secundárias `proximity_cont_std` e `diversity_cont_std` (D12).
- A acionabilidade é medida contra todas as listas da base na mesma execução
  (`actionable_frac_<lista>`, `has_actionable_<lista>`).

**Alterado**
- O detector padrão passa a usar a pontuação causal `skeleton` (versão 2).
- Os arquivos da versão 1 do detector no German Credit foram renomeados para
  `scores_v1_directed.json` e `graph_v1_directed.json`, e ficam como registro.

**Resultados**
- Detector no Adult (desenvolvimento), precisão média contra a lista provisória (ordem
  aleatória = 0,33): `directed` (v1) 0,39; `skeleton` (v2) 0,63; `background` 0,89. Contra
  o C-DiCE do Adult, só 2 positivos em 8 atributos julgados, e nenhum modo se destaca do
  aleatório (0,25), exceto `background` (0,39).
- Baseline no German Credit (só `original` e `manual`, D11): Números iguais aos
  anteriores. Contra a lista do C-DiCE, o DiCE original tem 35% de contrafactuais
  acionáveis e 71% dos clientes com saída acionável.
- Baseline no Adult com as quatro condições (27 minutos no total). A condição `detector`
  **piora** em relação ao original: 48% de contrafactuais acionáveis (original 57%),
  validade 0,88 e 11% de recurso para não brancos (original 32%). Causa: Fixa
  `relationship`, a principal alavanca do DiCE no Adult, e o peso maior em `age` e
  `hours_per_week` deixa `capital_gain` relativamente barato, então o DiCE sugere saltos
  grandes de ganho de capital (25% dos contrafactuais, contra 4%). Também não fixa `race`
  nem impõe "idade só aumenta". `detector_bk` fica perto do original (61% e 81%), porque
  só fixa `native_country`. Os números completos estão na tabela do README.

**Decisões**
- **D11 (substitui D9). Protocolo de validação:** O Adult é a base de desenvolvimento,
  onde o detector pode ser ajustado olhando as listas. O German Credit é a base de teste:
  O detector é congelado e avaliado nele uma única vez. Os scripts recusam as condições
  do detector no German Credit sem `--final`. Em vez de um único limiar, reportamos
  precisão e recall para vários limiares e a precisão média.
  *Transparência:* As pontuações da versão 1 no German Credit já tinham sido vistas
  antes desta decisão (entrada anterior), mas sem cálculo de precisão ou recall.
- **D12. MAD zero:** A métrica principal continua como no artigo (MAD zero vira 1). A
  versão `_std` troca a MAD zero pelo desvio padrão e entra como métrica secundária.
- **D13. Grafo causal sem especialista no detector principal:** A orientação das arestas
  do PC errou os atributos demográficos nas duas bases, e o conhecimento de fundo que
  corrigiria isso é praticamente a resposta. O detector principal (`skeleton`) usa só a
  conectividade do atributo no grafo, sem direção. A variante `background` proíbe arestas
  que entram em `background_roots` (Adult: age, sex, race, native_country; German: age,
  personal_status_sex, foreign_worker) e mede quanto o conhecimento de especialista
  acrescenta. *Transparência:* A troca para `skeleton` foi motivada pelas orientações
  erradas de atributos demográficos que vimos, não pela precisão contra a lista.
- **D14 (aguardando o grupo). Padrão-ouro:** A proposta previa usar o C-DiCE como
  padrão-ouro de imutabilidade, mas o artigo não lista nenhum atributo imutável, só
  "só aumenta" (`age`; `education` no Adult) e restrições entre pares (`job -> age`,
  `employment_since -> age`, `education -> age`), que não cabem nos parâmetros do DiCE.
  Os especialistas só julgaram 8 atributos de cada base. Opções: (a) Usar o C-DiCE como
  está, com 1 ou 2 positivos, o que dá precisão e recall pouco informativos; (b) Montar
  um painel com várias listas publicadas, cada uma conferida no PDF, e avaliar contra
  cada lista e contra o consenso; (c) Manter a lista provisória como principal e
  justificá-la no texto. Recomendação: (b). Ela também atende à recomendação da proposta
  de discutir a divergência entre listas.

**Pendências**
- Decidir o padrão-ouro (D14).
- Melhorar o detector no Adult (permitido por D11): Escolher o limiar pela curva, gerar
  "só aumenta" (a parte de `permitted_range` da proposta, que ainda não existe) e rever
  o peso `1 + 2 × difficulty` nos contínuos, que empurra o DiCE para `capital_gain`.
- O Adult com as quatro condições leva cerca de 27 minutos (`detector` sozinho, 15).
- As restrições entre pares do C-DiCE não são usadas por nenhuma condição.

## 2026-11-10: Segunda base (Adult) e camada de datasets

**Adicionado**
- Base **Adult** (UCI, CC BY 4.0) em `data/raw/adult/`, com os arquivos originais
  `adult.data` e `adult.test`.
- `src/diceproj/datasets/`: Cada base é um `Dataset` (carga, atributos, contínuos, saída e
  subgrupos). Modelo, DiCE, métricas e detector recebem o `Dataset` em vez de importar
  constantes do German Credit.
- Opção `--dataset {german,adult}` em `scripts/run_baseline.py`.
- `scripts/score_features.py`: Roda só o detector e salva as pontuações e as arestas do
  grafo em `results/detector/<base>/`.
- Lista de referência provisória do Adult em `reference.py` (ver D6).
- Este arquivo (`CHANGELOG.md`).

**Alterado**
- `src/diceproj/data.py` virou `src/diceproj/datasets/german.py`.
- `REFERENCES` agora é indexado por base: `REFERENCES["german"]["provisional"]`.
- Os resultados do baseline foram para `results/baseline/<base>/`. O antigo
  `results/baseline/summary.json` está em `results/baseline/german/summary.json`.
- O `summary.json` grava `out` como caminho relativo à raiz, para não mudar de máquina
  para máquina.
- Detector: A previsibilidade condicional usa no máximo 10 mil linhas (amostra fixa pela
  semente), porque a floresta aleatória é lenta no Adult. Não muda nada no German Credit
  (800 linhas).

**Resultados**
- German Credit: Idêntico ao da entrada anterior (a refatoração não alterou números).
- Adult (100 de 7.176 negados no teste, `k=4`, cerca de 6 minutos): Modelo com
  acurácia 0,85 e AUC 0,90. DiCE original: 57% de contrafactuais acionáveis e 77% dos
  clientes com saída acionável; restrições manuais: 100%. O DiCE muda `sex` para 29% dos
  clientes, `race` para 22% e reduz a idade com frequência.
- Adult, viés por raça: No DiCE original, só 32% dos não brancos (n=19) têm saída
  acionável, contra 88% dos brancos (n=81). Por sexo não há diferença (78% e 77%).
- Detector no Adult: Fixa `relationship`, `occupation` e `native_country`. Contra a lista
  provisória (`sex`, `race`, `native_country`), acerta 1 de 3. O PC orienta `sex` como
  efeito de 6 atributos (`age -> sex`, `education -> sex`...), então o sexo fica com
  pontuação baixa mesmo com 36 mil linhas de treino.

**Decisões**
- **D5. Adult com 12 atributos:** São removidos `fnlwgt`, que é o peso amostral do censo
  e não um atributo da pessoa, e `education_num`, que é a codificação numérica exata de
  `education` e teria previsibilidade 1 por construção. Linhas com "?" são removidas
  (cerca de 7%), e `adult.data` e `adult.test` são concatenados e passam pela mesma
  divisão 80/20 estratificada das outras bases. O artigo do DiCE usa só 8 atributos;
  aqui ficam mais, para o detector ter estrutura a analisar.
- **D6. Lista provisória do Adult:** Mesmo critério da lista provisória do German Credit:
  `sex`, `race` e `native_country` imutáveis, e `age` só aumenta. Precisa ser conferida em
  um artigo antes do relatório. Candidato a discutir: `education` só aumenta.
- **D7. Mesmo modelo em todas as bases:** MLP com 20 neurônios e `alpha=1.0`, escolhido no
  German Credit. Não foi reajustado para o Adult, para manter o protocolo igual.
- **D10. Bases do projeto:** German Credit é a base principal do resultado parcial, e o
  Adult é a segunda base. O COMPAS fica como terceira opção, se houver tempo.
  LendingClub, HELOC e Give Me Some Credit foram descartados por licença ou download
  (exigem cadastro).

**Pendências**
- Conferir a lista de referência do Adult em um artigo (D6).
- ~~Decidir o protocolo de ajuste do detector (D9).~~ Decidido em D11.
- **MAD zero (resolvida em D12):** Em `capital_gain` e `capital_loss` (cerca de 92% de zeros), a MAD é zero e
  vira 1, tanto no DiCE quanto em `metrics.py`. Um único contrafactual que soma 7 mil em
  `capital_gain` vale 7 mil unidades de distância, e por isso a proximidade contínua do
  Adult (8,1 e 29,5) não é comparável com a do German Credit. Opções: Usar outro
  denominador na métrica (desvio padrão ou IQR) ou fixar esses atributos. Precisa de
  decisão do grupo, porque muda a métrica.
- (Resolvida em D13.) O PC tende a orientar atributos demográficos como efeitos (`job -> age` no German,
  `education -> sex` no Adult). Uma saída possível é proibir arestas que entram em
  atributos medidos antes do resto (conhecimento de fundo), mas isso é informação de
  especialista e precisa ser discutido à luz da proposta (detecção "sem especialista").

## 2026-11-10: Detector, versão 1

**Adicionado**
- `src/diceproj/detector`: `score_features` e `to_constraints`, com três pontuações
  calculadas só a partir de X:
  - **Grafo causal:** PC do `causal-learn` com teste G² e contínuos em quintis.
    Pontuação = Média de exogeneidade e fração de descendentes.
  - **Previsibilidade:** R² (contínuos) ou pseudo-R² de McFadden (categóricos), com
    floresta aleatória e validação cruzada de 5 partes.
  - **Custo por percentil:** Deslocamento médio no percentil ao subir 1 MAD. Para
    categóricos, 1 menos a frequência da categoria alternativa mais comum.
- Dependência `causal-learn` no `requirements.txt`.

**Resultados**
- German Credit: Nenhum atributo passa do limiar 0,7. O PC orienta `job -> age`,
  `telephone -> age` e `personal_status_sex -> age`, que não fazem sentido causal. O
  `foreign_worker` (96% "sim") fica isolado no grafo. Os atributos mais previsíveis são
  `credit_amount` e `duration`, que são condições do empréstimo e fáceis de mudar.

**Decisões**
- **D3. Combinação por postos:** As três pontuações têm escalas diferentes (o custo por
  percentil é sistematicamente maior nos categóricos), então `difficulty` é a média dos
  postos normalizados entre 0 e 1.
- **D4. Pesos só em contínuos:** No método `genetic`, a perda de proximidade ignora os
  pesos de atributos categóricos, e um contínuo fora do dicionário recebe peso `1/max` em
  vez de `1/MAD`. Por isso `to_constraints` fixa categóricos difíceis
  (`features_to_vary`) e só encarece contínuos, com peso `(1/MAD) × (1 + 2 × difficulty)`.
- **D8. Versão 1 registrada como está:** O desempenho ruim no German Credit é um resultado
  e não será corrigido olhando a lista de referência (regra do `CLAUDE.md`).
- **D9 (substituída por D11). Protocolo de ajuste:** Ajustar o detector numa base
  e testar na outra (por exemplo, desenvolver no Adult e testar no German Credit), e
  reportar a curva de precisão e recall em função do limiar, em vez de escolher um único
  limiar.

## 2026-11-10: Ambiente local e reprodutibilidade

**Corrigido**
- **Baseline não reprodutível:** O método `genetic` do DiCE sorteia com `np.random` e
  `random` e não aceita semente, então cada execução gerava contrafactuais diferentes, e o
  `summary.json` não podia ser reproduzido. Agora `explain.generate` fixa as duas sementes
  antes de cada cliente, sem modificar o DiCE.

**Resultados**
- German Credit, DiCE original: 18% de contrafactuais acionáveis (antes 22%) e 46% dos
  clientes com ao menos uma saída acionável (antes 48%). Restrições manuais: 100%. A
  conclusão não muda.

**Decisões**
- **D1. Ambiente com `uv` e Python 3.11:** O sistema só tinha Python 3.14, e o projeto
  pede 3.10 a 3.12. O `uv` baixa o Python 3.11 para o `.venv`, sem mexer no sistema.
- **D2. `max_iter` do MLP mantido em 500:** O scikit-learn avisa que o otimizador não
  convergiu, mas a AUC bate com a registrada (0,75). Mudar alteraria o modelo e o baseline.

## 2026-11-10: Início do projeto

**Adicionado**
- Esqueleto do projeto, leitura do German Credit, modelo (MLP com 20 neurônios, AUC 0,75),
  geração com DiCE, métricas e baseline (`original` contra `manual`).
- `CLAUDE.md` e `docs/proposta.md` com a proposta e as decisões do grupo.
- Ideia opcional de backend PyTorch com o método `gradient` (seção no `CLAUDE.md`).
