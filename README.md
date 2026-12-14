# Detecção automática de atributos difíceis de mudar para restrições do DiCE

Projeto final da disciplina PGENE587 (Inteligência Artificial Explicável), Modalidade A, na
Universidade Federal do Amazonas. Grupo: Marcus Brandt, Ricardo Gorayeb e André Feitosa.

O DiCE (Mothilal, Sharma e Tan, 2020) gera contrafactuais, isto é, versões próximas de um
cliente negado que o modelo aprovaria. Sem restrições, ele sugere mudar atributos como idade,
sexo e raça. Investigamos se esses atributos podem ser detectados só a partir dos dados e
passados ao DiCE como restrições, sem um especialista.

O resultado é negativo. O detector não supera de forma consistente um controle que fixa só a
idade. Como *ranking* de atributos, o sinal é fraco e só fica acima do acaso no Adult e no
COMPAS. Com dados de um único momento, a mutabilidade não é identificável: O detector mede o
quanto os atributos estão ligados entre si e quanto custa mudá-los, não se eles podem mudar.

O artigo está em `docs/relatorio/relatorio.tex` (IEEE, 9 páginas) e o pôster em
`docs/poster/`. As decisões de método estão em `DECISOES.md`.

## Resultado principal

Clientes negados com ao menos um contrafactual acionável e plausível (%), média e
desvio-padrão de 5 sementes, método `genetic`, contra a lista de consenso das publicações:

| Condição | German Credit | Adult | COMPAS |
|---|---|---|---|
| Original (DiCE sem restrições) | 62,2 (5,2) | 62,6 (6,2) | 74,4 (2,4) |
| Manual (lista de consenso) | 100,0 (0,0) | 94,8 (0,8) | 65,4 (20,5) |
| `age_only` (fixa só a idade) | 87,6 (2,8) | 89,2 (2,8) | 70,8 (13,4) |
| Detector | 88,0 (6,4) | 71,2 (12,9) | 46,6 (17,4) |
| Detector + fundo | 88,6 (5,0) | 74,2 (10,9) | 67,0 (17,4) |

O detector empata com o `age_only` no German Credit (+0,4 ponto) e perde no Adult (−18) e no
COMPAS (−24). Na base de Taiwan, pela leitura de "janela móvel" da lista do grupo, ele fica em
62,2%, contra 91,8% do `age_only` e 100% do detector temporal, que usa os seis meses de
histórico.

## Como funciona

O DiCE não é modificado. O detector (`src/diceproj/detector`) calcula três pontuações por
atributo, só com os dados de treino:

1. Quantas ligações o atributo tem no grafo causal estimado pelo algoritmo PC.
2. Quanto os outros atributos o preveem (R² de uma floresta aleatória).
3. Quanto custa, em percentis, mudá-lo.

Quando a média dos postos das três pontuações é igual ou maior que 0,6, o detector marca o atributo como fixo. As restrições
entram no DiCE só pelos parâmetros públicos (`features_to_vary`, `feature_weights`,
`permitted_range`), por `diceproj.explain.Constraints`. Assim, o baseline continua sendo o
DiCE original, no mesmo protocolo.

O detector foi desenvolvido no Adult e congelado antes de rodar nas bases de teste (German
Credit, COMPAS e Taiwan). As listas de referência (`src/diceproj/reference.py`) entram só na
avaliação.

## Como rodar

Python 3.10 a 3.12, sem GPU.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_baseline.py --dataset german --conditions original manual   # cerca de 1 min
python scripts/run_detector.py --dataset adult                                  # cerca de 3 min
bash scripts/run_seeds.sh german                                                # 5 sementes
python -m pytest                                    # requer requirements-dev.txt
```

As condições do detector no German Credit e no COMPAS exigem `--final`, porque são bases de
teste. Rodadas longas gravam `progress.json`, e `python scripts/progress.py` mostra o
andamento. Se o `pip` travar baixando `xgboost` ou `nvidia-nccl`, que não são usados, instale
`pip install --no-deps dice-ml raiutils` e depois o resto. O backend PyTorch (método
`gradient`) é opcional: `pip install -r requirements-torch.txt` e `--backend torch`.

O resultado é reprodutível. O método `genetic` do DiCE não aceita semente, então
`explain.generate` fixa as sementes de `random` e `numpy` antes de cada cliente.

## Estrutura

```
data/raw/                   German Credit e Adult (UCI). COMPAS e Taiwan são baixados na primeira execução
src/diceproj/
  datasets/                 Uma descrição (`Dataset`) por base
  detector/                 Detector, PC paralelo, detector temporal e a versão corrigida (v3)
  explain.py                Chamada ao DiCE, restrições só por `Constraints`, teto de chamadas
  metrics.py                Métricas do artigo do DiCE e acionabilidade
  plausibility.py           Plausibilidade (pares raros e vizinho mais próximo)
  reference.py              Listas de referência por base, só para avaliação
scripts/                    Rodadas, agregação das sementes, tabelas e figuras do artigo
results/                    Resumos (JSON) de todas as rodadas usadas no artigo
docs/proposta.md            Proposta do projeto
docs/protocolo_*.md         Protocolos registrados antes de rodar na base de Taiwan
docs/lista_grupo/           Listas preenchidas por cada membro do grupo
docs/relatorio/             Artigo (LaTeX) e figuras
docs/poster/                Pôster (PPTX e PDF)
DECISOES.md                 Decisões de método (D1 a D63)
```

## Regras do projeto

- O DiCE (`dice-ml`) não é modificado. Toda a extensão entra pelos parâmetros públicos.
- Todas as condições usam o mesmo modelo, a mesma semente, os mesmos clientes negados e o
  mesmo número de contrafactuais. A condição `original` está sempre presente, porque mostra o
  sinal de viés.
- O detector é desenvolvido só no Adult. German Credit e COMPAS foram avaliados uma única
  vez na semente 42, e o detector não foi ajustado olhando para elas.
- As listas de referência nunca entram no detector.
- Novas listas de referência só entram depois de conferidas no PDF da publicação.
- Toda decisão de método entra em `DECISOES.md`, numerada.

## Limitações

- Mutabilidade não é identificável com dados de um único momento. O detector gera
  candidatos e não substitui uma lista conferida.
- No COMPAS, o teto de chamadas ao modelo corta também buscas lentas que teriam sucesso, e
  os resultados das condições com restrição dependem dele.
- Atributos com MAD zero recebem peso 1 no DiCE, e saltos grandes saem baratos na busca.
  Parte do ganho aparente do detector no Adult vem do `capital_gain`.
- A lista de referência não cobre histórico (por exemplo, as contagens juvenis do COMPAS).

## Uso de IA

Usamos o Claude Code (Anthropic) como assistente de programação e de redação.

O grupo definiu a pergunta, as bases, o protocolo experimental (condições, métrica, sementes
e a separação entre base de desenvolvimento e bases de teste), as listas do grupo e o que
cada seção do artigo deveria afirmar. Sob essa orientação, a ferramenta escreveu a maior parte
do código, rodou os experimentos e redigiu versões do texto.

Conferimos os resultados e revisamos o texto antes de cada entrega. O registro de decisões
indica de onde veio cada proposta, quando isso foi registrado.

## Referências

- Mothilal, Sharma e Tan (2020). Explaining Machine Learning Classifiers through Diverse
  Counterfactual Explanations. FAT* 2020.
- Ustun, Spangher e Liu (2019). Actionable Recourse in Linear Classification. FAT* 2019.
- Colombo e Maathuis (2014). Order-independent constraint-based causal structure learning.
  JMLR 15.
- Yeh e Lien (2009). The comparisons of data mining techniques for the predictive accuracy
  of probability of default of credit card clients. Expert Systems with Applications 36(2).
- As listas de referência publicadas e as demais citações estão no artigo.
- Dados: Hofmann (1994), Statlog (German Credit Data), e Becker e Kohavi (1996), Adult. UCI
  Machine Learning Repository, CC BY 4.0.
