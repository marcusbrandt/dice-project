# DiCE com detecção automática de atributos difíceis de mudar

Projeto final da disciplina PGENE587 (Inteligência Artificial Explicável), Modalidade A
(Sugestão 9, auditoria de recurso). Grupo: Marcus Brandt, Ricardo Gorayeb e André Feitosa.

**Pergunta:** Que fração dos clientes negados tem uma saída viável, por subgrupo, e como
essa fração muda quando as restrições de acionabilidade são **detectadas automaticamente
a partir dos dados**, sem especialista?

**Abordagem:** O DiCE (Mothilal et al., 2020) não é modificado. A extensão é um módulo
externo (`src/diceproj/detector`) que calcula a dificuldade de mudar cada atributo e
a converte nos parâmetros públicos do DiCE (`features_to_vary`, `feature_weights`,
`permitted_range`). Assim o baseline continua sendo o DiCE original, no mesmo protocolo.

## Estrutura

```
data/raw/german.csv         German Credit (Statlog, UCI), arquivo original
data/raw/adult/             Adult (UCI), arquivos originais adult.data e adult.test
data/raw/compas/            COMPAS (ProPublica): Baixado na primeira execução, fora do git
src/diceproj/
  datasets/                 Uma descrição (`Dataset`) por base: german.py, adult.py, compas.py
  model.py                  Rede neural pequena (1 camada oculta, 20 neurônios), como no artigo
  model_torch.py            Mesma rede em PyTorch, para o método gradient (opcional)
  plausibility.py           Pares de categorias raros no treino (métrica e filtro)
  explain.py                Chamada ao DiCE; restrições entram só por `Constraints`
  progress.py               Arquivo de progresso de cada rodada (progress.json)
  metrics.py                Validade, proximidade, esparsidade, diversidade, acionabilidade
  reference.py              Listas de referência por base (padrão-ouro, só para avaliação)
  detector/                 Detector automático (versão 2; modos skeleton, directed, background)
scripts/run_baseline.py     Condições original, manual, detector, detector_bk e controles, por base
scripts/run_detector.py     Pontuações, grafo do PC e avaliação do detector, por base
scripts/progress.py         Andamento das rodadas: Porcentagem, tempo restante, travamentos
scripts/run_robustness.py   Robustez dos contrafactuais a pequenos desvios (D36), pós-geração
scripts/run_seeds.sh        Várias sementes (D33): 5 sementes x 3 bases, com filtro
scripts/aggregate_seeds.py  Junta as sementes em results/seeds/summary.json
results/baseline/<base>/    summary.json (versionado) e CSVs (regenerados pelo script)
results/detector/<base>/    scores_<modo>.json, graph_<modo>.json, evaluation.json
tests/                      Testes rápidos das métricas, listas, filtro e teto (python -m pytest)
CHANGELOG.md                Registro de mudanças, correções e decisões (D1, D2...)
```

## Como rodar

Python 3.10 a 3.12.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/run_baseline.py --dataset german --conditions original manual  # cerca de 1 minuto
python scripts/run_baseline.py --dataset adult --n 100 --k 4    # 4 condições, cerca de 27 minutos
python scripts/run_detector.py --dataset adult                  # detector, cerca de 3 minutos
```

Para acompanhar rodadas longas, em outro terminal:

```bash
python scripts/progress.py             # todas as rodadas em andamento em results/
python scripts/progress.py --watch 60  # atualiza a cada minuto (Ctrl+C sai)
```

Mostra, para cada rodada, a condição atual, a porcentagem de clientes concluídos, o tempo
restante estimado e dois avisos: Processo encerrado sem terminar e nenhum cliente
concluído há mais de 15 minutos (`--stall` muda o limite). A estimativa usa o ritmo médio
desde o início e tende a ser otimista no fim de cada condição, quando restam os clientes
mais lentos.

Num notebook comum. Não precisa de GPU. O resultado é
reprodutível: `explain.generate` fixa as sementes de `random` e `numpy` antes de cada
cliente, porque o método `genetic` do DiCE não aceita semente.

> Se o `pip install dice-ml` demorar muito baixando `xgboost`/`nvidia-nccl`, eles não são
> usados aqui: `pip install --no-deps dice-ml raiutils` e depois o restante do
> `requirements.txt` resolve.

## Decisões de implementação

- **Modelo:** `MLPClassifier` do scikit-learn com 20 neurônios ocultos, a mesma arquitetura
  do artigo, dentro de um Pipeline com one-hot e padronização. A regularização (`alpha=1.0`)
  foi escolhida por validação cruzada. Teste: acurácia 0,71, AUC 0,75.
- **Método do DiCE:** `genetic`. Funciona com qualquer modelo do scikit-learn e respeita
  `feature_weights`, que é onde a pontuação contínua do detector vai entrar. O método
  `random` ignora `feature_weights`. O método `gradient` (o do artigo) exige PyTorch ou
  TensorFlow e pode ser adicionado depois, se o grupo quiser replicar o artigo à risca.
- **Clientes avaliados:** No German Credit, todos os 48 clientes do teste que o modelo nega.
  No Adult, 100 dos 7.176 negados, sorteados com a semente. Quatro contrafactuais cada.
- **Bases:** German Credit é a principal; Adult é a segunda, para verificar se o efeito do
  detector se repete fora da base em que ele foi pensado (ver `CHANGELOG.md`, D5 e D10).

## Padrão-ouro: Painel de listas publicadas

A acionabilidade e o detector são avaliados contra listas publicadas de restrições,
cada uma conferida no PDF (fonte e página em `src/diceproj/reference.py`), e contra o
**consenso**: Os atributos marcados por pelo menos metade das listas (D15 e D16 no
`CHANGELOG.md`).

| Base | Lista | Imutáveis | Só aumenta |
|---|---|---|---|
| German | C-DiCE (Afrabandpey e Spranger, 2022) | – | age |
| German | CE-OCL (Maragno, Röber e Birbil, 2022) | foreign_worker, personal_status_sex, purpose | age, residence_since |
| German | Ensemble (Stępka, Lango e Stefanowski, 2024) | foreign_worker | – |
| German | ElliCE (Turbal, Voitsitska e Semenova, 2026) | age, personal_status_sex, foreign_worker | – |
| German | **Consenso** | **foreign_worker, personal_status_sex** | **age** |
| Adult | C-DiCE | – | age, education |
| Adult | CARLA (Pawelczyk et al., 2021) | age, sex, race | – |
| Adult | Ensemble (Stępka et al., 2024) | race, sex, native_country | – |
| Adult | MCCE (Redelmeier et al., 2021) | age, sex | – |
| Adult | **Consenso** | **age, race, sex** | – |

As listas divergem bastante, e isso é um resultado em si: Conforme a lista, a fração de
contrafactuais acionáveis do DiCE original no German Credit vai de 3% a 93%.

## Resultado parcial: German Credit (base de teste do detector)

| Métrica (média por cliente) | DiCE original | DiCE + restrições manuais (consenso) |
|---|---|---|
| Validade | 1,00 | 1,00 |
| Proximidade contínua (dist./MAD, menor = melhor) | 0,86 | 0,65 |
| Proximidade categórica (fração alterada) | 0,43 | 0,40 |
| Esparsidade (nº de atributos alterados, de 20) | 8,6 | 7,6 |
| Diversidade contínua | 0,80 | 0,62 |
| Diversidade categórica | 0,47 | 0,40 |
| Contrafactuais implausíveis (par de categorias raro no treino) | 20% | 14% |
| **Contrafactuais acionáveis** (consenso) | **18%** | 100% |
| **Clientes com ao menos 1 saída acionável** (consenso) | **46%** | 100% |

Acionabilidade do DiCE original contra cada lista (contrafactuais / clientes): C-DiCE
35% / 71%; CE-OCL 5% / 12%; Ensemble 93% / 100%; ElliCE 3% / 10%.

O German Credit é a base de teste do detector (`CHANGELOG.md`, D11): As condições do
detector só serão rodadas nele uma vez, com o detector congelado.

Recurso acionável por subgrupo, no DiCE original: Mulheres 53% (n=15), homens 42% (n=33);
menores de 25 anos 89% (n=9), 25 anos ou mais 36% (n=39).

**Leitura:** Sem restrições, o DiCE sugere mudar `personal_status_sex` para 75% dos clientes
e altera a idade de todos, às vezes para menos. Só 18% dos contrafactuais seriam viáveis.
É exatamente a falha que o detector automático deve corrigir. A condição "manual" é o teto
de comparação: O objetivo é o detector chegar perto dela sem lista escrita à mão.

**Ressalvas:**
- Os subgrupos são pequenos (48 clientes). Para o relatório final, rodar com várias sementes
  ou validação cruzada.
- Todos os 48 negados são trabalhadores estrangeiros (96% da base é), então esse subgrupo não
  é comparável.
- O método genético altera muitos atributos (~8,6 de 20). Vale testar o pós-processamento de
  esparsidade do artigo ou o `proximity_weight` maior.

## Avaliação final no German Credit (detector congelado, D26)

Rodada única, com o detector congelado no Adult. Clientes com ao menos uma saída
acionável e plausível (consenso):

| Condição | Atributos fixos | Sem filtro | Com filtro |
|---|---|---|---|
| Original | – | 46% | 67% |
| Manual (consenso) | personal_status_sex, foreign_worker; age só aumenta | 100% | 100% |
| **Detector** | credit_history, credit_amount, employment_since, property, age, housing, job | **90%** | **94%** |
| Detector + fundo | credit_amount, other_debtors, age, housing, existing_credits, foreign_worker | 75% | 90% |

> Nota (14/12/2026, D62): Nas seções abaixo, "aleatório" é a fração de atributos da lista
> (m/p). A precisão média esperada de uma ordem sorteada é maior: 0,39 (Adult), 0,27
> (German), 0,62 (COMPAS) e 0,24 (Taiwan, janela móvel). Por ela, o detector fica abaixo do
> acaso no German Credit e na base de Taiwan.

**Leitura:** Como restrição, o detector melhora muito o DiCE, mas não por ter
encontrado os atributos imutáveis. Do consenso, ele só fixa a idade (precisão média do
ranking de 0,23, contra 0,15 do aleatório). A melhora vem de fixar a idade (o DiCE
original muda a idade de todos os clientes) e de restringir a busca: Com 7 atributos
fixos, cada contrafactual muda 4,3 atributos (contra 8,6), e cresce a chance de algum dos
4 não mexer no sexo. As condições de controle, abaixo, separam esses efeitos.

## Condições de controle (D29)

Para saber se o ganho do detector vem dos atributos que ele escolhe ou só de restringir a
busca, duas condições de controle: `age_only` (fixa só a idade) e `random_k` (fixa o mesmo
número de atributos que o detector, sorteados; 5 sorteios). Clientes com ao menos uma saída
acionável e plausível (consenso):

| Base | Condição | Sem filtro | Com filtro |
|---|---|---|---|
| German (48) | Original | 46% | 67% |
| German | **Detector** (7 fixos) | **90%** | **94%** |
| German | `age_only` | 79% | 90% |
| German | `random_k`, média (faixa) | 70% (52–85) | 74% (60–92) |
| Adult (100, dev) | Original | 61% | 63% |
| Adult | **Detector** (5 fixos) | **41%** | **54%** |
| Adult | `age_only` | 85% | 89% |
| Adult | `random_k`, média (faixa) | 32% (6–64) | 43% (5–93) |

Detector contra `age_only`, cliente a cliente (só o detector acerta / só o `age_only`
acerta, teste de McNemar): German sem filtro 7 / 2 (p = 0,18); com filtro 4 / 2
(p = 0,69); Adult com filtro 4 / 39 (p < 0,001).

**Leitura:**
- **German:** O detector fica acima dos 5 sorteios sem filtro e empata com o melhor com
  filtro. Mas o melhor sorteio (`random_k_s1`, 85% e 92%) é o único que fixa a idade, e só
  fixar a idade já leva de 46% a 79%. Contra o `age_only`, a diferença não é
  significativa com 48 clientes. O detector continua mudando o sexo em 75% dos clientes.
- **Adult:** O detector supera a média dos sorteios, mas fica bem abaixo do `age_only`. Ao
  fixar `occupation` e `relationship`, acoplados a outros atributos, ele trava a busca.
- **Em geral:** Uma regra trivial, "não mexer na idade", empata com o detector ou o supera.
  A métrica também favorece restringir a busca: Com menos atributos variando, cresce a
  chance de um dos 4 contrafactuais não tocar em atributo imutável, e até sorteios
  melhoram em relação ao original.

## COMPAS (segunda base de teste, avaliação única)

Rodada única, com o detector congelado (D26) e as listas fechadas antes (D28). Modelo:
Acurácia 0,67, AUC 0,73. 100 clientes com previsão de reincidência. Consenso: `age`,
`c_charge_degree`, `race` e `sex` imutáveis.

**Detector como ranking** (precisão média contra o consenso; aleatório = 0,50):
`skeleton` (o congelado) 0,68; `directed` 0,75; `background` 0,89. O congelado fixa `age`,
`priors_count` e `c_charge_degree`; os outros dois modos fixam `age` e `sex`.

| Condição | Atributos fixos | Sem filtro | Com filtro | Clientes no teto (D32) |
|---|---|---|---|---|
| Original | – | 41% | 73% | 0 / 0 |
| Manual (consenso) | age, sex, race, c_charge_degree | 78% | 80% | 22 / 20 |
| **Detector** | age, priors_count, c_charge_degree | **44%** | **58%** | 6 / 7 |
| Detector + fundo | age, sex | 75% | 73% | 0 / 4 |
| `age_only` | age | 71% | 72% | 0 / 0 |
| `random_k`, média (faixa) | 3 sorteados | 38% (2–75) | 39% (3–72) | |

A coluna "com filtro" usa o teto de chamadas proporcional ao pedido (D34: 150.000 com
filtro, 50.000 sem). Com o teto antigo, igual nos dois casos, ela dava 61% (manual), 58%
(detector), 70% (detector + fundo) e 69% (`age_only`); ver o `CHANGELOG.md`.

Detector contra `age_only`, cliente a cliente: Sem filtro 6 / 33 (p < 0,001); com filtro
4 / 18 (p = 0,004).

**Leitura:**
- **Como ranking, o detector acerta mais que no German Credit**, mas como restrição fica
  perto do original sem filtro e abaixo dele com filtro. Ele fixa `priors_count` (número
  de antecedentes), a principal alavanca do modelo. Com ela fixa, sobram para o DiCE
  sobretudo sexo, raça e as contagens juvenis. Os dois sorteios que fixam `priors_count`
  dão 2% a 4%.
- **O teto de chamadas pesa no COMPAS:** Com só 9 atributos, as restrições fecham a região
  e parte dos clientes fica sem contrafactual mesmo com o teto triplicado (20 na condição
  manual com filtro, 7 no detector). Esses clientes contam como sem saída, e não dá para
  saber se uma busca mais longa acharia uma.
- **O COMPAS é uma base difícil para recurso:** Na prática, nenhum atributo pode ser
  mudado pela pessoa. Antecedentes só aumentam, e as listas publicadas os tratam como
  mutáveis. Fixar `priors_count` é defensável na realidade, mas conta como erro contra o
  consenso.
- **A variante com conhecimento de fundo (`detector_bk`) é a melhor** (75% e 73%, perto do
  `age_only`), mas não é a configuração congelada e não pode ser trocada depois de ver o
  resultado.

## Adult (base de desenvolvimento do detector)

Modelo: Acurácia 0,85, AUC 0,90. Consenso: `age`, `race` e `sex` imutáveis. Condições do
detector (limiar 0,7): `detector` fixa `sex` e `relationship`; `detector_bk` (com
conhecimento de fundo no PC) fixa `native_country`.

| Métrica (média por cliente) | Original | Manual (consenso) | Detector | Detector + fundo |
|---|---|---|---|---|
| Validade | 1,00 | 0,98 | 0,88 | 0,99 |
| Proximidade contínua (dist./MAD)* | 8,14 | 6,63 | 3.258 | 33,14 |
| Proximidade contínua (MAD zero → desvio padrão) | 0,16 | 0,15 | 0,88 | 0,18 |
| Proximidade categórica (fração alterada) | 0,42 | 0,38 | 0,39 | 0,41 |
| Esparsidade (nº de atributos alterados, de 12) | 3,9 | 3,2 | 4,2 | 3,8 |
| Diversidade contínua (MAD zero → desvio padrão) | 0,13 | 0,09 | 0,39 | 0,16 |
| Diversidade categórica | 0,24 | 0,22 | 0,27 | 0,24 |
| Contrafactuais implausíveis (par de categorias raro no treino) | 11% | 31% | 59% | 16% |
| **Contrafactuais acionáveis** (consenso) | **46%** | 100% | 41% | 44% |
| **Clientes com ao menos 1 saída acionável** (consenso) | **63%** | 100% | 50% | 61% |
| Tempo (s) | 117 | 322 | 834 | 143 |

Clientes com saída acionável (consenso) por subgrupo, original / detector / detector +
fundo: Não brancos (n=19) 32% / 16% / 26%; brancos (n=81) 70% / 58% / 69%; mulheres
(n=40) 45% / 28% / 45%; homens (n=60) 75% / 65% / 72%; menores de 25 anos (n=18) 28% /
17% / 28%. Na condição manual, todos têm 100%.

Detector como ranking (precisão média contra o consenso; ordem aleatória = 0,25): v1
`directed` 0,26; v2 `skeleton` **0,70**; `background` 0,53.

\* `capital_gain` e `capital_loss` têm MAD zero (cerca de 92% de zeros), que vira 1. Uma
mudança rara e grande nesses atributos domina a média. A linha com desvio padrão é a
métrica secundária (D12 no `CHANGELOG.md`).

**Leitura:**
- **Original:** O viés aparece por raça, por sexo e por idade. Para não brancos, mulheres e
  jovens, a saída sugerida muitas vezes é mudar justamente o atributo protegido.
- **Detector:** A versão 2 ordena bem os atributos, mas como restrição **piora** o
  resultado em relação ao original. Ela fixa `relationship` (mutável em todas as listas),
  que é a principal alavanca do DiCE no Adult, e encarece `age` e `hours_per_week`. Com
  isso, o DiCE passa a sugerir saltos grandes em `capital_gain` (25% dos contrafactuais,
  contra 4% no original). Ela também não fixa `race` nem `age`.
- **Detector + fundo:** Fica perto do original, porque só fixa `native_country`.
- **Implausibilidade:** As restrições aumentam a fração de contrafactuais implausíveis.
  Na condição manual, 22% dos contrafactuais são "Male + Wife" ou "Female + Husband": O
  sexo está fixo, mas o DiCE o muda por `relationship`. Fixar um atributo empurra a
  mudança para os atributos ligados a ele.
- **Desenvolvimento (limiar 0,6, `results/dev/`):** O detector fixa `age`, `occupation`,
  `relationship`, `race` e `sex`, e todos os clientes têm saída acionável. Mas 82% dos
  contrafactuais são implausíveis, e 58% dos clientes recebem saltos em `capital_gain`.
  A forma de tratar atributos acoplados está em discussão (`CHANGELOG.md`).

## Com filtro de plausibilidade (D22)

O filtro pede 12 contrafactuais por cliente ao DiCE, descarta os que criam combinações de
categorias raras no treino (como "Male + Wife") e fica com até 4. Ele é aplicado em todas
as condições. Métrica principal: Clientes com ao menos uma saída acionável **e** plausível
(consenso). Resultados em `results/baseline/<base>-filter3/`.

| Base | Condição | Sem filtro | Com filtro |
|---|---|---|---|
| German | Original | 46% | 67% |
| German | Manual | 100% | 100% |
| Adult | Original | 61% | 63% |
| Adult | Manual | 88% | 96% |
| Adult | Detector (limiar 0,6, `results/dev/` sem filtro) | 100%** | 54% |
| Adult | Detector + fundo (limiar 0,6) | – | 70% |

\*\* Sem filtro, o detector no limiar 0,6 dá saída acionável a todos, mas 82% dos
contrafactuais são implausíveis. Com o filtro, sobram contrafactuais plausíveis para
54% dos clientes.

**Leitura:** A coluna "com filtro" junta dois efeitos (D35): A busca maior (12
contrafactuais em vez de 4) e o descarte dos implausíveis. Na condição original, pedir 12
e ficar com os 4 primeiros, sem descartar nenhum, já dá os mesmos 67% (German), 63% (Adult)
e 73% (COMPAS): Ali o ganho vem da busca maior. O descarte pesa onde há muitos
implausíveis, como no Adult com restrições. Na semente 42 o detector fica abaixo do
DiCE original no Adult (54% contra 63%), mas isso não se repete nas outras sementes (ver a
seção seguinte): Em média ele fica 9 pontos acima. O mecanismo continua valendo onde ele
perde: Ao fixar atributos acoplados (`relationship`, `occupation`), ele bloqueia os caminhos
coerentes, e o DiCE só encontra mudanças incoerentes, que o filtro descarta.

## Várias sementes (D33)

Cinco sementes (42, 1, 2, 3 e 4) por base: Cada uma muda a divisão treino/teste, o modelo e a
amostra de clientes negados. Cinco condições, com filtro (`--oversample 3`). Métrica
principal: Clientes com ao menos uma saída acionável e plausível, em %; média e
desvio-padrão entre sementes. Reproduzir: `bash scripts/run_seeds.sh`; resumo em
`results/seeds/summary.json`.

| Condição | German | Adult | COMPAS |
|---|---|---|---|
| Original | 62,2 (±5,2) | 62,6 (±6,2) | 74,4 (±2,4) |
| Manual | 100,0 (±0,0) | 94,8 (±0,8) | 65,4 (±20,5) |
| Detector | 88,0 (±6,4) | 71,2 (±13,0) | 46,6 (±17,4) |
| Detector + fundo | 88,6 (±5,0) | 74,2 (±10,9) | 67,0 (±17,4) |
| `age_only` | 87,6 (±2,8) | 89,2 (±2,8) | 70,8 (±13,4) |

Clientes por semente: 44 a 59 no German, 100 no Adult e no COMPAS.

| Diferença (pontos) | German | Adult | COMPAS |
|---|---|---|---|
| Detector − original | +25,8 (+13,6 a +38,3), melhor em 5 de 5 | +8,6 (−9,0 a +18,0), melhor em 4 de 5 | −27,8 (−55,0 a −15,0), pior em 5 de 5 |
| Detector − `age_only` | +0,4 (−9,1 a +6,4), melhor em 3 de 5 | −18,0 (−35,0 a −5,0), pior em 5 de 5 | −24,2 (−32,0 a −13,0), pior em 5 de 5 |

**Leitura:**

- **O sinal de viés do DiCE original é estável:** Entre 62% e 74% dos clientes recebem
  alguma saída acionável e plausível, com desvio pequeno entre sementes.
- **O detector não supera o `age_only` em nenhuma base:** Empata no German e perde em
  todas as sementes do Adult e do COMPAS. As sementes confirmam o resultado central.
- **Contra o original, o resultado depende da base:** O detector ganha no German em todas
  as sementes, ganha no Adult em 4 de 5 (a semente 42, usada até aqui, era a pior) e perde
  no COMPAS em todas.
- **O detector é instável como restrição:** O desvio entre sementes é de 13 pontos no Adult
  e 17 no COMPAS, contra 3 a 6 do original. Os atributos escolhidos quase não mudam (no
  COMPAS são os mesmos três nas 5 sementes); o que muda é o efeito de fixá-los.
- **No COMPAS os números dependem do teto de chamadas (D32):** Clientes no teto contam como
  sem contrafactual. Na semente 4 foram 65 (manual), 61 (detector), 62 (detector + fundo) e
  45 (`age_only`) de 100; nas outras sementes, de 0 a 43. A condição original não bate no
  teto em nenhuma semente. A queda das condições com restrição no COMPAS mistura "não
  existe saída" com "a busca não terminou dentro do teto".
- **Robustez (D36), média das 5 sementes** (`noise_validity` / contrafactuais frágeis):
  German 0,99 / 3% a 4% em todas as condições; Adult 0,98 / 7% a 11%; COMPAS de 0,87 / 45%
  (detector) e 0,88 / 44% (original) a 0,94 / 23% (manual). O detector não deixa os
  contrafactuais mais robustos nem mais frágeis que o original.

As comparações cliente a cliente (McNemar) por semente estão em `results/seeds/summary.json`.
A análise é descritiva: Os clientes de sementes diferentes vêm da mesma base e podem se
repetir, então não há p-valor conjunto.

## Método `gradient` do artigo (D31)

Mesma rodada das várias sementes (5 condições, com filtro, 5 sementes), agora com uma rede
PyTorch e o método `gradient`, que é o do artigo do DiCE. O controle usa o `genetic` sobre
a mesma rede e os mesmos clientes, para separar o efeito do método do efeito do modelo.
Reproduzir: `BACKEND=torch bash scripts/run_seeds.sh` e `BACKEND=torch METHOD=genetic bash
scripts/run_seeds.sh`; resumos em `results/seeds-torch/` e `results/seeds-torch-genetic/`.

Clientes com ao menos uma saída acionável e plausível, em %; média (desvio) entre sementes:

| Base | Condição | PyTorch + `gradient` | PyTorch + `genetic` | scikit-learn + `genetic` (D33) |
|---|---|---|---|---|
| Adult | Original | 31,4 (±3,6) | 65,0 (±5,3) | 62,6 (±6,2) |
| Adult | Manual | 71,0 (±4,7) | 95,4 (±2,9) | 94,8 (±0,8) |
| Adult | Detector | 86,2 (±10,7) | 70,6 (±12,1) | 71,2 (±13,0) |
| Adult | Detector + fundo | 89,4 (±9,0) | 68,0 (±17,1) | 74,2 (±10,9) |
| Adult | `age_only` | 63,2 (±6,7) | 89,0 (±1,6) | 89,2 (±2,8) |
| German | Original | 88,9 (±4,7) | 59,6 (±4,6) | 62,2 (±5,2) |
| German | Manual | 100,0 (±0,0) | 100,0 (±0,0) | 100,0 (±0,0) |
| German | Detector | 78,5 (±5,0) | 86,2 (±5,0) | 88,0 (±6,4) |
| German | Detector + fundo | 92,7 (±3,7) | 85,6 (±3,6) | 88,6 (±5,0) |
| German | `age_only` | 95,8 (±0,7) | 84,4 (±4,4) | 87,6 (±2,8) |
| COMPAS | Original | 0,4 (±0,9) | 65,0 (±8,5) | 74,4 (±2,4) |
| COMPAS | Manual | 83,6 (±9,2) | 39,8 (±7,4) | 65,4 (±20,5) |
| COMPAS | Detector | 0,0 (±0,0) | 3,2 (±1,1) | 46,6 (±17,4) |
| COMPAS | Detector + fundo | 30,4 (±7,4) | 71,4 (±8,8) | 67,0 (±17,4) |
| COMPAS | `age_only` | 6,4 (±6,2) | 68,4 (±10,7) | 70,8 (±13,4) |

| Detector − `age_only` (pontos) | PyTorch + `gradient` | PyTorch + `genetic` |
|---|---|---|
| Adult (desenvolvimento) | +23,0, melhor em 5 de 5 | −18,4, pior em 5 de 5 |
| German (teste) | −17,3, pior em 5 de 5 | +1,8, melhor em 2 e pior em 1 de 5 |
| COMPAS (teste) | −6,4, pior em 3 de 5 e igual em 2 | −65,2, pior em 5 de 5 |

**Leitura:**

- **O resultado depende do método de busca:** No Adult e no German o controle repete a
  rodada com o scikit-learn, então a diferença do `gradient` vem do método, não da rede.
- **O ganho do detector com o `gradient` só aparece no Adult, e é artefato:** Lá ele supera
  o `age_only` em todas as sementes, mas 98% a 100% dos contrafactuais de todas as condições
  pedem um ganho de capital (mediana de US$ 31 mil a 41 mil); sem eles, todas as condições
  ficam entre 0% e 2% (D41, abaixo). O ganho também depende do filtro (sem filtro, na
  semente 42, o detector é o pior). Nas duas bases de teste o detector perde do `age_only`
  também com o `gradient`.
- **No COMPAS o `gradient` passa pela raça:** Ele troca a raça em 44% a 82% dos
  contrafactuais do original e em 93% a 100% dos do detector, que fixa idade, antecedentes
  e grau da acusação e deixa a raça livre. Por isso nenhum cliente recebe saída acionável
  nessas duas condições. A condição manual, que fixa a raça, chega a 83,6%.
- **O teto de chamadas esconde saídas no COMPAS:** Na condição manual, o `gradient` (sem
  teto) acha saída para 83,6% dos clientes; o `genetic`, na mesma rede e nos mesmos
  clientes, para 39,8%, com 48 a 68 clientes no teto por semente. Dos 301 clientes no teto
  nas 5 sementes, 219 têm saída pelo `gradient` (`scripts/compare_budget.py`).
- **O teto não explica a queda do detector no COMPAS:** Dos 220 clientes do detector no
  teto, nenhum tem saída acionável pelo `gradient`. O detector falha porque deixa a raça
  livre e fixa antecedentes e grau da acusação.
- **No COMPAS a troca de rede também pesa:** O controle não repete a rodada com o
  scikit-learn nas condições com restrição (detector 3,2% contra 46,6%).

Detalhes, contagens por semente e robustez no `CHANGELOG.md` (D31).

## Subgrupos (pergunta da proposta)

Clientes com saída acionável e plausível por subgrupo, rodada principal (scikit-learn +
`genetic`), clientes das 5 sementes somados (`python scripts/subgroups.py`;
`results/seeds/subgroups.json`). Descritivo: Clientes de sementes diferentes podem se
repetir.

DiCE original, % por grupo:

| Base | Sexo (homens / mulheres) | Idade (25+ / <25) | Raça (brancos / não brancos) |
|---|---|---|---|
| German | 63,9 / 59,3 | 55,5 / 85,5 | – |
| Adult | 68,5 / 53,1 | 72,6 / 15,9 | 70,0 / 21,1 |
| COMPAS | 72,8 / 91,1 | 85,2 / 52,1 | 80,4 / 72,8 |

Diferença entre grupos (pontos; referência − outro; entre parênteses, em quantas das 5
sementes a diferença tem o mesmo sinal):

| Base | Subgrupo | Original | Manual | Detector | `age_only` |
|---|---|---|---|---|---|
| German | Sexo | +4,5 (3) | 0,0 | +0,5 (2) | +1,6 (3) |
| German | Idade | −29,9 (4) | 0,0 | −3,5 (4) | +5,4 (4) |
| Adult | Sexo | +15,4 (5) | −4,2 (4) | +1,4 (3) | +7,0 (3) |
| Adult | Idade | +56,7 (5) | +15,7 (5) | +2,3 (3) | +4,8 (4) |
| Adult | Raça | +49,0 (5) | +12,5 (5) | +15,7 (5) | +55,5 (5) |
| COMPAS | Sexo | −18,4 (5) | −25,8 (5) | −29,4 (5) | −12,6 (5) |
| COMPAS | Idade | +33,0 (5) | +57,0 (5) | +16,3 (5) | +45,9 (5) |
| COMPAS | Raça | +7,6 (3) | +17,9 (5) | +12,0 (5) | −2,1 (2) |

**Leitura:**

- **No Adult, o DiCE original quase não oferece saída aos jovens e aos não brancos:** 16% e
  21%, contra 73% e 70% dos outros grupos, nas 5 sementes. Para eles, a saída sugerida muda
  justamente o atributo protegido (idade ou raça), o que não conta como acionável.
- **Fixar só a idade fecha a diferença de idade, mas não a de raça:** No `age_only` do
  Adult, a diferença de raça fica em +55,5 pontos (não brancos 42%, brancos 98%): O DiCE
  passa a sugerir mudar a raça. A condição manual, que fixa raça, sexo e idade, reduz as três
  diferenças.
- **O detector reduz as diferenças de idade e sexo no Adult**, porque fixa esses atributos,
  mas com taxas gerais mais baixas, e a de raça continua (+15,7).
- **No German, os mais velhos têm menos saída no original** (56% contra 86%): O DiCE diminui
  a idade em 56% dos contrafactuais dos clientes com 25 anos ou mais (22% nos mais jovens), e
  a idade só pode aumentar.
- **No COMPAS, os jovens têm menos saída em todas as condições**, e a diferença cresce com
  restrições (manual +57). As condições com restrição dependem do teto de chamadas (D32), e
  não separamos o teto por subgrupo. As mulheres têm mais saída que os homens em todas as
  condições.
- Trabalhador estrangeiro (German) fica de fora: Só 1 dos 246 clientes negados não é
  estrangeiro.

## Plausibilidade independente e MAD zero (D40, D41)

Duas verificações feitas depois da geração, sobre os contrafactuais já gravados
(`python scripts/run_posthoc.py results/seeds*/*/seed*`; `posthoc.json` em cada rodada):

- **Plausibilidade independente (D40):** Um contrafactual é implausível se fica mais longe
  do treino (distância de Gower ao vizinho mais próximo) do que 95% das pessoas reais do
  teste. Não usa a regra de pares do filtro.
- **MAD zero (D41):** Atributos contínuos quase sempre zero (`capital_gain` e
  `capital_loss` no Adult; contagens juvenis no COMPAS; `existing_credits` e
  `num_dependents` no German) têm MAD zero, e o DiCE usa peso 1 neles. Mede-se quanto do
  resultado depende de mudá-los.

Rodada principal (scikit-learn + `genetic`, 5 sementes), % de clientes com saída. Em cada
célula: Métrica principal / plausibilidade independente / sem mudar atributo de MAD zero.

| Condição | German | Adult | COMPAS |
|---|---|---|---|
| Original | 62,2 / 61,1 / 59,2 | 62,6 / 62,6 / 61,2 | 74,4 / 74,4 / 54,8 |
| Manual | 100,0 / 98,4 / 99,2 | 94,8 / 94,2 / 90,4 | 65,4 / 62,8 / 58,8 |
| Detector | 88,0 / 86,4 / 83,6 | 71,2 / 59,6 / 26,6 | 46,6 / 3,4 / 0,0 |
| Detector + fundo | 88,6 / 86,1 / 86,1 | 74,2 / 65,4 / 39,6 | 67,0 / 65,0 / 58,0 |
| `age_only` | 87,6 / 85,1 / 83,9 | 89,2 / 89,0 / 84,8 | 70,8 / 67,4 / 56,0 |

**Sensibilidade no Adult** (base de desenvolvimento): A mesma rodada com `capital_gain` e
`capital_loss` fixos em todas as condições (`FREEZE="capital_gain capital_loss" bash
scripts/run_seeds.sh adult`; `results/seeds-freeze/`):

| Condição | Rodada principal | Sem ganho e perda de capital | Clientes no teto (5 sementes) |
|---|---|---|---|
| Original | 62,6 (±6,2) | 63,8 (±4,7) | 0 |
| Manual | 94,8 (±0,8) | 93,2 (±1,9) | 2 |
| Detector | 71,2 (±13,0) | 31,2 (±5,2) | 285 |
| Detector + fundo | 74,2 (±10,9) | 41,2 (±27,1) | 124 |
| `age_only` | 89,2 (±2,8) | 87,8 (±2,9) | 0 |

**Leitura:**

- **Nas condições sem o detector, as duas verificações confirmam a métrica principal:**
  Diferenças de até 3,4 pontos com a plausibilidade independente, e a sensibilidade no
  Adult muda o original, o manual e o `age_only` em menos de 2 pontos.
- **O detector depende de saídas estranhas:** No Adult, 58% dos seus contrafactuais pedem
  um ganho de capital (mediana de US$ 28 mil; no original, 5% e US$ 285). Sem ganho de
  capital, ele cai de 71,2% para 31,2% e fica abaixo do original em todas as sementes
  (−32,6 pontos); a distância para o `age_only` vai de −18 para −57.
  Os clientes no teto não têm saída: Numa busca exaustiva nos atributos que o detector deixa
  livres, só 15 dos 285 têm alguma combinação aprovada, e só 1 plausível
  (`scripts/exhaust_budget.py`).
- **No COMPAS, o detector pede para aumentar o histórico juvenil:** 60% dos contrafactuais
  mudam as contagens juvenis, quase sempre para cima (mediana de 8 ocorrências), e 61%
  ficam fora da distribuição. Histórico não muda, mas nenhuma lista de referência marca
  esses atributos, então eles contavam como acionáveis. Sem eles, o detector fica em 0%.
- **German:** Nada muda de forma relevante; o empate entre o detector e o `age_only` se
  mantém.

## Base de Taiwan (D43 a D52)

Protocolo em `docs/protocolo_taiwan.md`, registrado antes de carregar a base. Referência
principal: Lista do grupo (`group`, cega); sensibilidade "janela móvel" (`group_window`, com os
18 atributos mensais livres). Rodada: `bash scripts/run_seeds.sh taiwan` (condições sem o
grafo causal) e `PC_JOBS=8 bash scripts/run_detector_queue.sh taiwan` (detector, D48 e D49).
Pós-geração: `scripts/run_posthoc.py`. Subgrupos: `scripts/subgroups.py --metric
has_actionable_plausible_group_window --bases taiwan`.

Clientes com saída acionável e plausível (%), média de 5 sementes:

| Condição | Grupo (principal) | Janela móvel | Janela, vizinho mais próximo | Janela, sem MAD zero | StEP |
|---|---|---|---|---|---|
| Original | 0,0 | 64,0 | 61,6 | 18,2 | 21,8 |
| Manual (grupo) | 87,2 | 87,2 | 41,4 | 87,2 | 50,8 |
| Manual (janela móvel) | 0,0 | 100,0 | 99,0 | 39,6 | 88,8 |
| `age_only` | 0,0 | 91,8 | 89,6 | 29,4 | 83,4 |
| Detector temporal | 0,0 | 100,0 | 99,0 | 38,4 | 100,0 |
| Temporal, variante | 0,0 | 64,0 | 61,6 | 18,2 | 21,8 |
| **Detector** | **0,0** | **62,2** | 60,4 | 18,6 | 24,2 |
| Detector + fundo | 0,0 | 70,4 (dp 24,1) | 66,4 | 18,8 | 45,2 |

- **Pela lista do grupo, só a condição manual dá saída**, e sempre mudando o limite de
  crédito (decisão do banco); pelo vizinho mais próximo, 41,4% (mais da metade dessas saídas
  fica fora da distribuição). Com a de Ustun ou o consenso publicado, todas as outras ficam em
  0%.
- **Janela móvel:** O detector fica 29,6 pontos abaixo do `age_only` (pior em 5 de 5
  sementes) e no nível do original (−1,8). Fixa o limite de crédito, de 2 a 4 faturas e dois
  valores pagos; nunca uma situação de pagamento. O detector + fundo varia de 36% a 94%.
- **MAD zero na Taiwan:** São `PAY_2` a `PAY_6` (a maioria paga em dia). Sem os contrafactuais
  que os mudam, todas as condições caem; a ordem entre elas se mantém.
- **Subgrupos (janela móvel, original):** Mulheres 71,8% e homens 56,0%; menores de 25 anos
  91,8% e 25 ou mais 60,1% (o DiCE diminui a idade); pós-graduação 43,4%.
- **Grafo causal no treino completo (24 mil linhas):** De 30,6 a 56,1 milhões de testes e de
  3,7 a 7,1 horas por semente, com 8 núcleos (D48, D49).

## Limitações

- **Espaço de busca pequeno depois das restrições:** Em bases com poucos atributos, como o
  COMPAS (8), fixar alguns deles deixa pouco para a busca mexer. Isso pode eliminar a saída
  de fato ou só torná-la rara demais para o `genetic` achá-la dentro do teto de chamadas
  (D32), e as duas coisas aparecem como "sem contrafactual". Na rede PyTorch, o `gradient`
  (sem teto) mostrou que, na condição manual, 219 dos 301 clientes no teto tinham saída; na
  condição do detector, nenhum dos 220 (`scripts/compare_budget.py`). No German Credit (20
  atributos) nenhum cliente bate no teto.
- **Mutabilidade não é identificável com dados de um único momento:** O detector mede
  acoplamento entre atributos e custo de mudança, não se o atributo pode mudar. Ele gera
  candidatos; não substitui uma lista conferida.
- **O resultado depende do método de busca e do filtro:** O detector supera o `age_only`
  com o `gradient` no Adult, mas não com o `genetic`, e o ganho some sem o filtro de
  plausibilidade (D31).
- **Atributos de MAD zero:** O DiCE dá a eles peso 1 em vez de 1/MAD, e saltos grandes
  saem baratos na busca (ganho de capital de US$ 28 mil no Adult). Parte dos resultados do
  detector vinha disso (D41).
- **A lista de referência não cobre histórico:** As contagens juvenis do COMPAS não estão
  em nenhuma lista publicada, e aumentá-las contava como acionável. A lista do grupo
  (D15, D44; `group` em `reference.py`) trata histórico explicitamente, mas os membros
  divergiram justamente aí (kappa de Fleiss 0,16 no COMPAS).

## Próximos passos

1. **Feito:** Detector v2, protocolo de validação (Adult para desenvolvimento, German Credit
   para teste), painel de listas publicadas com consenso, avaliação do detector
   (`scripts/run_detector.py`) e condições `detector` e `detector_bk` no baseline.
2. **Feito:** Filtro de plausibilidade (D22) e iteração do R² (D25, não superou o original).
3. **Feito:** Detector congelado (D26) e avaliação única no German Credit.
4. **Feito:** Condições de controle (D29) e avaliação única no COMPAS.
5. **Feito:** Várias sementes (D33), 5 por base. No COMPAS, o efeito do teto de chamadas foi
   separado na rodada D31 (item 7), na rede PyTorch.
6. **Depois:** Lista do próprio grupo, como complemento ao painel (D15).
7. **Feito:** Rodada com o método `gradient` do artigo e controle `genetic` sobre a rede
   PyTorch (D31), com a comparação cliente a cliente no COMPAS.

## Referências

- Mothilal, Sharma e Tan (2020). Explaining Machine Learning Classifiers through Diverse
  Counterfactual Explanations. FAT* 2020.
- Afrabandpey e Spranger (2022). Feasible and Desirable Counterfactual Generation by
  Preserving Human Defined Constraints (C-DiCE). https://arxiv.org/abs/2210.05993
- Maragno, Röber e Birbil (2022). Counterfactual Explanations Using Optimization With
  Constraint Learning. OPT2022. https://arxiv.org/abs/2209.10997
- Stępka, Lango e Stefanowski (2024). A multi-criteria approach for selecting an
  explanation from the set of counterfactuals produced by an ensemble of explainers.
  https://arxiv.org/abs/2403.13940
- Turbal, Voitsitska e Semenova (2026). ElliCE: Efficient and Provably Robust Algorithmic
  Recourse via the Rashomon Sets. https://arxiv.org/abs/2602.07674
- Pawelczyk et al. (2021). CARLA: A Python Library to Benchmark Algorithmic Recourse and
  Counterfactual Explanation Algorithms. NeurIPS Datasets and Benchmarks.
  https://arxiv.org/abs/2108.00783
- Redelmeier, Jullum, Aas e Løland (2021). MCCE: Monte Carlo sampling of valid and
  realistic counterfactual explanations for tabular data. https://arxiv.org/abs/2111.09790
- Ustun, Spangher e Liu (2019). Actionable Recourse in Linear Classification. FAT* 2019.
- Dados: Hofmann, H. (1994). Statlog (German Credit Data). UCI Machine Learning Repository, CC BY 4.0.
- Dados: Becker, B. e Kohavi, R. (1996). Adult. UCI Machine Learning Repository, CC BY 4.0.
