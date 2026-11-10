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
src/diceproj/
  data.py                   Leitura e decodificação dos códigos (A11, A12...) em rótulos
  model.py                  Rede neural pequena (1 camada oculta, 20 neurônios), como no artigo
  explain.py                Chamada ao DiCE; restrições entram só por `Constraints`
  metrics.py                Validade, proximidade, esparsidade, diversidade, acionabilidade
  reference.py              Listas de referência de atributos imutáveis (padrão-ouro)
  detector/                 Detector automático (semana 2, ainda não implementado)
scripts/run_baseline.py     Semana 1: DiCE original vs. DiCE com restrições manuais
results/baseline/           summary.json (versionado) e CSVs (regenerados pelo script)
```

## Como rodar

Python 3.10 a 3.12.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/run_baseline.py --n 100 --k 4 --method genetic
```

Leva cerca de 2 minutos num notebook comum. Não precisa de GPU. O resultado é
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
- **Clientes avaliados:** Todos os 48 clientes do teste que o modelo nega, 4 contrafactuais cada.

## Resultado parcial: Baseline (semana 1)

| Métrica (média por cliente) | DiCE original | DiCE + restrições manuais |
|---|---|---|
| Validade | 1,00 | 1,00 |
| Proximidade contínua (dist./MAD, menor = melhor) | 0,86 | 0,65 |
| Proximidade categórica (fração alterada) | 0,43 | 0,40 |
| Esparsidade (nº de atributos alterados) | 8,6 | 7,6 |
| Diversidade contínua | 0,80 | 0,62 |
| Diversidade categórica | 0,47 | 0,40 |
| **Contrafactuais acionáveis** | **18%** | 100% |
| **Clientes com ao menos 1 saída acionável** | **46%** | 100% |

Recurso acionável por subgrupo, no DiCE original: mulheres 53% (n=15), homens 42% (n=33);
menores de 25 anos 89% (n=9), 25 anos ou mais 36% (n=39).

**Leitura:** Sem restrições, o DiCE sugere mudar `personal_status_sex` para 75% dos clientes
e altera a idade de todos, às vezes para menos. Só 18% dos contrafactuais seriam viáveis.
É exatamente a falha que o detector automático deve corrigir. A condição "manual" é o teto
de comparação: O objetivo é o detector chegar perto dela sem lista escrita à mão.

**Ressalvas:**
- A lista de referência ainda é provisória (`reference.py`) e deve ser trocada pela do C-DiCE.
- Os subgrupos são pequenos (48 clientes). Para o relatório final, rodar com várias sementes
  ou validação cruzada.
- Todos os 48 negados são trabalhadores estrangeiros (96% da base é), então esse subgrupo não
  é comparável.
- O método genético altera muitos atributos (~8,6 de 20). Vale testar o pós-processamento de
  esparsidade do artigo ou o `proximity_weight` maior.

## Próximos passos

1. **Semana 2:** Implementar as três pontuações do detector (grafo causal com PC, R² condicional,
   custo por percentil) em `src/diceproj/detector`.
2. **Semana 3:** Preencher a lista do C-DiCE em `reference.py` e medir precisão e recall do detector.
3. **Semana 4:** Terceira condição, `detector`, em `run_baseline.py`, e comparação das três.
4. **Opcional:** Backend PyTorch com o método `gradient` do artigo, para comparar `genetic` × `gradient` (detalhes no `CLAUDE.md`).

## Referências

- Mothilal, Sharma e Tan (2020). Explaining Machine Learning Classifiers through Diverse
  Counterfactual Explanations. FAT* 2020.
- C-DiCE: Feasible and Desirable Counterfactual Generation. https://arxiv.org/abs/2210.05993
- Ustun, Spangher e Liu (2019). Actionable Recourse in Linear Classification. FAT* 2019.
- Dados: Hofmann, H. (1994). Statlog (German Credit Data). UCI Machine Learning Repository, CC BY 4.0.
