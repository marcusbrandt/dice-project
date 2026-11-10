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

- **Detector (semana 2):** A versão 1 existe, mas não separa bem os atributos no German
  Credit (ver D8). Falta definir o protocolo de ajuste sem usar a lista de referência
  (proposta em D9, aguardando o grupo).
- **Listas de referência:** As duas são provisórias. A do German Credit será trocada pela do
  C-DiCE (semana 3). A do Adult precisa ser conferida em um artigo.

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
- Decidir o protocolo de ajuste do detector (D9).
- **MAD zero:** Em `capital_gain` e `capital_loss` (cerca de 92% de zeros), a MAD é zero e
  vira 1, tanto no DiCE quanto em `metrics.py`. Um único contrafactual que soma 7 mil em
  `capital_gain` vale 7 mil unidades de distância, e por isso a proximidade contínua do
  Adult (8,1 e 29,5) não é comparável com a do German Credit. Opções: Usar outro
  denominador na métrica (desvio padrão ou IQR) ou fixar esses atributos. Precisa de
  decisão do grupo, porque muda a métrica.
- O PC tende a orientar atributos demográficos como efeitos (`job -> age` no German,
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
- **D9 (proposta, aguardando o grupo). Protocolo de ajuste:** Ajustar o detector numa base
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
