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
src/diceproj/
  datasets/                 Uma descrição (`Dataset`) por base: german.py, adult.py
  model.py                  Rede neural pequena (1 camada oculta, 20 neurônios), como no artigo
  explain.py                Chamada ao DiCE; restrições entram só por `Constraints`
  metrics.py                Validade, proximidade, esparsidade, diversidade, acionabilidade
  reference.py              Listas de referência por base (padrão-ouro, só para avaliação)
  detector/                 Detector automático (versão 2; modos skeleton, directed, background)
scripts/run_baseline.py     Condições original, manual, detector e detector_bk, por base
scripts/run_detector.py     Pontuações, grafo do PC e avaliação do detector, por base
results/baseline/<base>/    summary.json (versionado) e CSVs (regenerados pelo script)
results/detector/<base>/    scores_<modo>.json, graph_<modo>.json, evaluation.json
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

## Resultado parcial: Baseline (semana 1), German Credit

| Métrica (média por cliente) | DiCE original | DiCE + restrições manuais |
|---|---|---|
| Validade | 1,00 | 1,00 |
| Proximidade contínua (dist./MAD, menor = melhor) | 0,86 | 0,65 |
| Proximidade categórica (fração alterada) | 0,43 | 0,40 |
| Esparsidade (nº de atributos alterados) | 8,6 | 7,6 |
| Diversidade contínua | 0,80 | 0,62 |
| Diversidade categórica | 0,47 | 0,40 |
| **Contrafactuais acionáveis** (lista provisória) | **18%** | 100% |
| **Clientes com ao menos 1 saída acionável** (provisória) | **46%** | 100% |
| Contrafactuais acionáveis (lista do C-DiCE) | 35% | 100% |
| Clientes com ao menos 1 saída acionável (C-DiCE) | 71% | 100% |

O German Credit é a base de teste do detector (`CHANGELOG.md`, D11): As condições do
detector só serão rodadas nele uma vez, com o detector congelado.

Recurso acionável por subgrupo, no DiCE original: mulheres 53% (n=15), homens 42% (n=33);
menores de 25 anos 89% (n=9), 25 anos ou mais 36% (n=39).

**Leitura:** Sem restrições, o DiCE sugere mudar `personal_status_sex` para 75% dos clientes
e altera a idade de todos, às vezes para menos. Só 18% dos contrafactuais seriam viáveis.
É exatamente a falha que o detector automático deve corrigir. A condição "manual" é o teto
de comparação: O objetivo é o detector chegar perto dela sem lista escrita à mão.

**Ressalvas:**
- A lista do C-DiCE não tem atributos imutáveis, só "idade só aumenta" (D14 no
  `CHANGELOG.md`). Por isso a lista provisória continua sendo a principal até o grupo
  decidir o padrão-ouro.
- Os subgrupos são pequenos (48 clientes). Para o relatório final, rodar com várias sementes
  ou validação cruzada.
- Todos os 48 negados são trabalhadores estrangeiros (96% da base é), então esse subgrupo não
  é comparável.
- O método genético altera muitos atributos (~8,6 de 20). Vale testar o pós-processamento de
  esparsidade do artigo ou o `proximity_weight` maior.

## Adult (base de desenvolvimento do detector)

Modelo: Acurácia 0,85, AUC 0,90. Lista de referência provisória: `sex`, `race` e
`native_country` imutáveis, `age` só aumenta. Condições do detector (limiar 0,7):
`detector` fixa `sex` e `relationship`; `detector_bk` (com conhecimento de fundo no PC)
fixa `native_country`.

| Métrica (média por cliente) | Original | Manual | Detector | Detector + fundo |
|---|---|---|---|---|
| Validade | 1,00 | 0,98 | 0,88 | 0,99 |
| Proximidade contínua (dist./MAD)* | 8,14 | 29,53 | 3.258 | 33,14 |
| Proximidade contínua (MAD zero → desvio padrão) | 0,16 | 0,14 | 0,88 | 0,18 |
| Proximidade categórica (fração alterada) | 0,42 | 0,36 | 0,39 | 0,41 |
| Esparsidade (nº de atributos alterados, de 12) | 3,9 | 3,2 | 4,2 | 3,8 |
| Diversidade contínua (MAD zero → desvio padrão) | 0,13 | 0,09 | 0,39 | 0,16 |
| Diversidade categórica | 0,24 | 0,22 | 0,27 | 0,24 |
| **Contrafactuais acionáveis** (provisória) | **57%** | 100% | 48% | 61% |
| **Clientes com ao menos 1 saída acionável** (provisória) | **77%** | 100% | 60% | 81% |
| Contrafactuais acionáveis (C-DiCE) | 83% | 96% | 71% | 82% |
| Clientes com ao menos 1 saída acionável (C-DiCE) | 96% | 99% | 84% | 96% |
| Tempo (s) | 104 | 306 | 919 | 179 |

Recurso acionável (lista provisória) por raça: Não brancos 32% (original), 100% (manual),
11% (detector) e 32% (detector + fundo), com n=19; brancos 88%, 100%, 72% e 93%, com
n=81. Por sexo, no original: Mulheres 78% (n=40), homens 77% (n=60).

\* `capital_gain` e `capital_loss` têm MAD zero (cerca de 92% de zeros), que vira 1. Uma
mudança rara e grande nesses atributos domina a média. A linha com desvio padrão é a
métrica secundária (D12 no `CHANGELOG.md`).

**Leitura:**
- **Original:** Sem restrições, o DiCE é menos inviável que no German Credit, mas o viés
  aparece por raça: Para não brancos, a saída sugerida muitas vezes é mudar a raça.
- **Detector:** A versão 2 **piora** o resultado em relação ao original. Ela fixa
  `relationship` (mutável na referência), que é a principal alavanca do DiCE no Adult, e
  encarece `age` e `hours_per_week`. O DiCE passa a sugerir saltos grandes em
  `capital_gain` (25% dos contrafactuais, contra 4% no original). Ela não fixa `race` nem
  impõe "idade só aumenta", então não protege os não brancos. A boa ordenação (precisão
  média de 0,63, contra 0,33 do aleatório) não se traduz em restrições boas no limiar 0,7.
- **Detector + fundo:** Fica perto do original, porque só fixa `native_country`.

## Próximos passos

1. **Feito:** Detector v2, protocolo de validação (Adult para desenvolvimento, German Credit
   para teste), lista do C-DiCE, avaliação do detector (`scripts/run_detector.py`) e
   condições `detector` e `detector_bk` no baseline.
2. **Decidir o padrão-ouro** (D14 no `CHANGELOG.md`): O C-DiCE não tem imutáveis.
3. **Melhorar o detector no Adult:** Escolher o limiar pela curva de precisão e recall,
   gerar "só aumenta" (a parte de `permitted_range` da proposta, ainda não implementada)
   e rever o peso dos contínuos.
4. **Congelar o detector e rodar uma vez no German Credit** (`--final`).
4. **Opcional:** Backend PyTorch com o método `gradient` do artigo, para comparar `genetic` × `gradient` (detalhes no `CLAUDE.md`).

## Referências

- Mothilal, Sharma e Tan (2020). Explaining Machine Learning Classifiers through Diverse
  Counterfactual Explanations. FAT* 2020.
- C-DiCE: Feasible and Desirable Counterfactual Generation. https://arxiv.org/abs/2210.05993
- Ustun, Spangher e Liu (2019). Actionable Recourse in Linear Classification. FAT* 2019.
- Dados: Hofmann, H. (1994). Statlog (German Credit Data). UCI Machine Learning Repository, CC BY 4.0.
