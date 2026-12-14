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

## 2026-12-14: Quarta revisão externa (D63)

Revisão da versão de 9 páginas. Cada ponto foi conferido no código ou nos dados antes de
mudar o texto. O artigo continua com 9 páginas, sem overfull nem referência indefinida.

- **Corrigido (texto contra dados):**
  - Tabela IV: Sem MAD zero, o original e o `age_only` também caem no COMPAS (54,8% e
    56,0%). O texto dizia que "quase não mudam" nas duas medidas.
  - Subgrupos do Adult: Todos os não brancos já recebem contrafactual que muda a raça no
    original e no `age_only`. A diferença de raça sobe com o `age_only` porque os brancos
    ganham mais (70,0% → 97,6%) que os não brancos (21,1% → 42,1%). Saiu "o DiCE passa a
    sugerir mudar a raça" (`*_per_person.csv`, `changed_features`).
  - Taiwan no ranking: Só sexo e escolaridade, dois dos três categóricos, estão na janela
    móvel. O estado civil não está.
  - P7 passa a "Em parte": A segunda parte não se aplica, porque não sobram saídas. A conta
    das previsões fica uma confirmada, uma em parte e seis não.
  - Raízes da Taiwan: São exatamente sexo e idade (`background_roots`), sem "como".
  - A busca `genetic` usa também a esparsidade. A frase da discussão citava só a perda e a
    distância.
- **Adicionado:**
  - Atributos que o detector fixa no German Credit e no Adult (summary.json das 5
    sementes) e o que sobra livre no Adult com o capital fixo.
  - Teto no COMPAS por condição: 173 (manual), 115 (detector), 48 (`age_only`, 45 na
    semente 4).
  - Uma frase sobre o detector + fundo na Tabela IV e o motivo da inversão do R² na versão
    corrigida (docstring de `detector/v3.py`).
  - Chamada à Tabela I na Seção III-D e símbolo $s^{\mathrm{r}}_j$ para o R².
- **Alterado (precisão):**
  - Bases "de crédito, renda e justiça".
  - "Ganhos aparentes sobre o original" na contribuição.
  - Outros pesos e a versão corrigida "não mudaram o quadro na ordenação".
  - Lista do grupo "sem consultar o detector" (em vez de "sem saber"), "referência adicional".
  - Também: "retêm até k = 4", "a instituição" em vez de "um banco", "sobretudo por separar
    os tipos", "igual ou quase igual", "podem pesar", "atributo restrito" e "semente 42".
- **Cortes para caber:** Trabalhos futuros, custo do grafo na discussão e o P2 repetido na
  Seção V-F, além de frases condensadas na validade interna e no Apêndice B. Nenhum número
  foi removido. Os que saíram do texto (o limiar de 0,10 e o grau 22) continuam em outras
  partes do artigo.
- **Revisão de estilo dos trechos novos (skill `revisao-artigo`):**
  - Frases longas divididas.
  - Sai "alavancas".
  - Concordância corrigida ("o limiar foi escolhido").
  - Voz ativa na lista do grupo ("preenchemos").
  - Raízes do detector + fundo reescritas por base.
  - O grau 9 e o grau 22 saem do Apêndice B porque estão na Tabela IX.
  - O artigo continua com 9 páginas.
- **Revisão de estilo do artigo inteiro (mesma skill):**
  - Passivas analíticas viram voz ativa em primeira pessoa: Definimos, escolhemos,
    recalculamos, avaliamos, percebemos, preenchemos.
  - Frases acima de 35 palavras divididas. Fica só a definição matemática do detector temporal.
  - Referências ambíguas corrigidas:
    - "Ele" virou "o consenso".
    - O teto de 115 e 48 clientes ficou separado dos 34,6%.
    - As raízes do German Credit não incluem mais a raça por engano de leitura.
  - Repetições cortadas: "nas três primeiras bases" três vezes seguidas, e "ganho" com
    "ganhos de capital".
  - Nenhum número mudou. O artigo continua com 9 páginas, sem overfull.

## 2026-12-14: Artigo de volta a 9 páginas

A versão longa (13 páginas, com a terceira revisão) fica na tag `artigo-versao-longa`
(7bcc1e2). As correções da D62 ficam na versão curta.

- **Saíram (estão no repositório ou na tag):**
  - as duas figuras;
  - a tabela de exemplos (fica o do Adult no texto) e a das listas das três primeiras bases;
  - os apêndices de fixos e subgrupos, do método de busca (os números do `gradient` vão para
    a Seção V-C), da versão corrigida (o acaso de 0,24 vai para o texto) e o PC por
    profundidade;
  - a fórmula do G², a do kappa, a do detector + fundo e a Eq. (1) do DiCE (vira texto);
  - os números do arXiv das referências já publicadas;
  - a referência do MACE, que deixou de ser citada.
- **Voltaram ao formato curto:** As tabelas de plausibilidade, da base de Taiwan e do ranking,
  com médias sem desvio e as colunas de antes (com o acaso exato).
- **Condensados:**
  - o resumo, a primeira contribuição e os trabalhos futuros;
  - a inicialização do `gradient` e os pesos do ranking;
  - os trechos da base de Taiwan, os subgrupos, a P2 e o PC paralelo;
  - as ameaças à validade, sem o teto e o valor da fatura, que já estão nos resultados.
- Nenhum número mudou. Os que saíram do texto estão na tag da versão longa.

## 2026-12-14: Terceira revisão externa aplicada ao artigo (D62)

Cada ponto foi conferido no código, nos resultados ou na fonte antes de mudar o texto.

- **D62. Acaso da precisão média:** O "acaso" era a fração de atributos da lista (m/p), que é a
  precisão média de uma ordem toda empatada. A de uma ordem sorteada é maior:
  (m−1)/(p−1) + (p−m)/(p(p−1))·H_p (conferida por simulação). Fica 0,39 no Adult, 0,27 no
  German Credit, 0,62 no COMPAS e 0,24 na base de Taiwan (janela móvel). O detector fica
  abaixo do acaso também no German Credit (0,24); o sinal como ranking passa a ser "bem acima
  no Adult (desenvolvimento), pouco acima no COMPAS, abaixo no German Credit e na Taiwan".
  As seções antigas do README que dizem "aleatório" usam m/p. `article_extra_tables.py`
  ganhou `chance_random`; a tabela da versão corrigida usa as médias sem arredondar
  (detector na lista do StEP: 0,13, não 0,12).
- **Discretização do PC:** `pd.qcut(..., duplicates="drop")` funde faixas repetidas. Os
  atributos de MAD zero do Adult e do COMPAS e `num_dependents` do German Credit viram uma
  única faixa e ficam sem ligações por construção (`existing_credits`, duas faixas). Entrou no
  método e no mecanismo da discussão.
- **Subgrupos:** `scripts/subgroups.py` calculava a diferença com as taxas já arredondadas
  (4 casas). Agora usa as taxas sem arredondar: German idade original −30,0 (era −29,9),
  Adult idade manual +15,8 (+15,7), COMPAS raça detector +12,1 (+12,0), German trabalhador
  estrangeiro original −62,4 (−62,5, fora do artigo). Ressalvas de MAD zero e do teto no texto.
- **Taiwan:** Vizinho mais próximo e "sem MAD zero" pela janela móvel (já gravados no
  `posthoc.json`); os atributos de MAD zero são PAY_2 a PAY_6. McNemar do detector contra o
  `age_only` pela janela móvel: p < 0,001 nas 5 sementes. Kappa com cada grupo mensal como
  um item: 0,74 (era 0,51 com as 23 colunas).
- **Apêndice D:** O teto explica 21 dos 43 pontos da queda do detector no COMPAS entre as
  redes (115 → 220 clientes no teto; 46,6% → 3,2%), não toda a diferença.
- **Texto:** Resumo e contribuições ("de forma consistente"; COMPAS separado do Adult); limiar
  de maior F1 na semente 42; Eq. (1) é a do `gradient` (o `genetic` usa validade, distância e
  esparsidade, conferido em `dice_genetic.compute_loss`); filtro de 0,1% mais rígido nas
  bases grandes; escala do R² e do McFadden por tipo; fontes do consenso por base e regra de
  empate; cegamento qualificado; legenda da lista do grupo do German (2 de 3 votos); pesos
  0,4/0,4/0,2 definidos; Eq. (5) é exata na versão estável (a causal-learn não interrompe os
  testes); validade externa separa ranking e geração; pré-processamento das bases; desvio
  do Adult na Tabela IV (12,9); figura com "native country".
- **Referências novas, conferidas no Crossref ou no DOI:** Wachter et al. (2018), Karimi et
  al. (2023, survey), Venkatasubramanian e Alfano (2020), Kasirzadeh e Smart (2021) e as
  fontes de Adult, German Credit e COMPAS. Bibliografia reordenada pela citação (39 itens).
- **Não aplicado:** arXiv de [6], [7] e [23] (conferidos: setembro e outubro de 2026, e a
  ElliCE está na NeurIPS 2025 pelo próprio arXiv); "Stępka" (renderiza certo, o defeito era
  da extração de texto); cortes para 9 páginas (ficam para a etapa de cortes). Subgrupos sem
  MAD zero exigem refazer a pós-geração com saída por cliente.
- O artigo passou de 12 para 13 páginas.

## 2026-12-14: Fonte das figuras do artigo

- `scripts/article_figures.py`: As figuras usavam DejaVu (parecia fonte de máquina de
  escrever ao lado do Times do artigo). Agora usam Liberation Serif, com as medidas do Times,
  inclusive nos rótulos do grafo. O eixo da Figura 1 usa vírgula decimal, e as duas figuras
  são salvas sem margem extra. Nenhum dado mudou; o artigo continua com 12 páginas.

## 2026-11-27: Versão longa do artigo (D61)

**Decisões**
- **D61. Versão longa antes do corte:** O Marcus pediu tudo o que cabe no artigo, para revisar
  e depois cortar até 9 páginas. A versão de 9 páginas está na tag `artigo-9-paginas`.

**Adicionado**
- `scripts/article_extra_tables.py`: Tabelas extras a partir de resultados já gravados
  (`results/article/extra.json`). `scripts/article_figures.py`: Figuras em
  `docs/relatorio/figuras/` (esqueleto do PC na semente 42; custo por tipo).
- Artigo (12 páginas): Desvios nas tabelas de plausibilidade, Taiwan e *ranking*; *ranking*
  com cada pontuação sozinha e o peso escolhido no Adult; listas das três primeiras bases;
  exemplos de contrafactuais (German e Adult, semente 42); explicação da diferença entre
  `genetic` (inicialização por vizinhos do treino, `kdtree`) e `gradient` (inicialização
  sorteada na faixa), conferida no código do DiCE; figuras; versão corrigida nas quatro
  listas; atributos fixados e taxas por subgrupo (novo apêndice); testes do PC por
  profundidade; limitações reorganizadas em validade interna, de construção e externa. Volta
  o que tinha sido cortado para caber (tabela do Apêndice C, G², P2 no texto, futuros).

**Pendências**
- Exigem rodar: Controle sorteado (`random_k`) nas cinco sementes; análise com o DiCE da
  condição `detector_pesos`.

## 2026-11-27: Segunda revisão externa aplicada ao artigo

**Corrigido**
- Medidas por contrafactual: 58% (Adult) e 60% (COMPAS) são contrafactuais retidos que *mudam*
  ganho ou perda de capital e as contagens juvenis (D41), não que "pedem ganho" ou "aumentam".
  No COMPAS, os outros 40% mudam sexo ou raça (conferido nos contrafactuais gravados).
- Taiwan: 55% são clientes com algum contrafactual que muda o estado civil (por
  contrafactual, 24%).
- Introdução: Protocolo registrado antes só na base de Taiwan; a regra foi fixada no Adult.
- Le et al.: vol. 16, n. 5, pp. 1483–1495, 2019 (Crossref).

**Adicionado**
- Tabela das bases com contínuos e categóricos; consenso de cada base; raízes do detector +
  fundo e fórmula da pontuação orientada; `features_to_vary` e `permitted_range`;
  escolaridade como categórico ordenado; λ no padrão; codificação da rede; atributos de MAD
  zero do German Credit; regra de blocos empatados na precisão média; por que a variante
  temporal repete o original; regra de empate (distância euclidiana) e critério do "Todas".

**Alterado (para caber em 9 páginas)**
- Tabela do Apêndice C virou uma frase com os mesmos números; fórmula do G² saiu do Apêndice
  D; trabalhos futuros mais curtos; nota de rodapé do repositório saiu; limitação que repetia
  a tese e ressalva repetida das análises exploratórias saíram; P2 fica só no Apêndice A.

## 2026-11-27: Revisão externa (relatório automático) aplicada ao artigo

**Corrigido**
- Frase cortada na base de Taiwan: `64\\%` (introduzido na troca de expressões coloquiais)
  virava quebra de linha e comentário.
- Teto no COMPAS: 301 e 220 são da rede PyTorch com o `genetic` (48 a 68 e 38 a 52 clientes por
  semente); 13 a 65 é a rede do scikit-learn. O texto misturava as duas.
- Apêndice do PC: Os 84% são da profundidade 10 da semente 42 (22·C(21,10) de 9,2 milhões),
  não "dos testes restantes"; a contagem é de pares ordenados, como a coluna "Testes".
- Detector temporal: $w_g$ usa variâncias populacionais e é a fração da soma de quadrados
  dentro da pessoa, não exatamente "um menos a correlação intraclasse".
- Lista do grupo no German Credit: 70,9% e 71,4% são sem MAD zero; COMPAS com números.
- Referências: H. Afrabandpey, I. Stępka, autores do CARLA; versões publicadas do CARLA,
  Stępka et al., ElliCE e Le et al. conferidas no arXiv. FRPD e MCCE ficam como preprint
  (sem versão publicada no arXiv).

**Adicionado**
- Referências dos métodos (PC original, floresta aleatória, McFadden, Gower, McNemar) e de
  posicionamento (Barocas et al. 2020; Karimi et al. 2020 e 2021). Bibliografia na ordem de
  citação. Sai a seção "O que falta".
- Método: Direção das pontuações, parâmetros da floresta, fórmula do custo categórico, passo
  de 1 com MAD zero, postos (média nos empates, mínimo e máximo), graus de liberdade do G²,
  detector + fundo (grafo orientado), P(c, x_n), kappa sobre todas as colunas, ordem de
  truncamento, Gower sobre todos os atributos, McNemar exato, escopo (só fixo ou livre).
- Resultados: Detector + fundo na tabela de plausibilidade; explicação dos 0% do detector
  no COMPAS sem MAD zero; rodada à parte com capital fixo distinguida do filtro; tamanhos
  dos subgrupos; empates na precisão média; regra de empate e junção do "uma por base";
  fórmulas da versão corrigida (Apêndice B); diferença entre as redes no COMPAS (Apêndice C).

**Não feito (registrado)**
- Desvios-padrão nas tabelas IV, VI e VII e taxas por subgrupo em todas as condições: Ficam
  no repositório; o artigo está no limite de 9 páginas.

## 2026-11-27: Revisão científica do artigo

**Alterado** (`docs/relatorio/relatorio.tex`, sem novas referências e sem mudar resultados)
- Método: Hipótese do detector explícita como hipótese; nível de significância (0,05) e
  quintis do PC; $p$ definido; sorteio de 100 clientes negados por semente; limiar do
  detector temporal declarado como fixado no protocolo, sem calibração; raízes do detector +
  fundo; positivos da precisão média (imutáveis e só aumenta).
- Controle sorteado (`random_k`): Só existe na análise da semente 42 (D29). O texto deixa de
  apresentá-lo como condição das tabelas e das contribuições.
- Resultados: McNemar reportado (detector contra `age_only`: `age_only` melhor com p < 0,05
  em 3 de 5 sementes do Adult e em 5 de 5 do COMPAS; nenhuma diferença no German Credit);
  subgrupos definidos; Adult identificado como base de desenvolvimento na Tabela.
- Interpretações marcadas como tal (subgrupos, mecanismo da discussão, recomendação da
  conclusão). Limitações novas: Autoria da lista do grupo, dependência da lista, um único
  modelo, poucos clientes no German Credit, análises exploratórias múltiplas.
- Estilo acadêmico: Expressões coloquiais trocadas; frases longas divididas.

## 2026-11-27: Revisão do texto do artigo (humanização)

**Alterado**
- `docs/relatorio/relatorio.tex`: Trechos R3 a R22 reescritos seção por seção (R1 e R2 pelo
  Marcus), com duas releituras completas e checagem automática (sem ponto e vírgula, sem
  dois-pontos encadeados, termos explicados antes do primeiro uso). Fórmula do custo do PC
  passa para o apêndice. Nenhum número mudou (comparado com a versão anterior).
- `docs/relatorio/revisao_texto.md`: Passa a listar o que conferir na revisão humana.

**Corrigido**
- Subgrupos no Adult: O texto dizia que o detector não reduz a diferença de raça; pela
  tabela, ela cai de 49,0 para 15,7 pontos.
- Ranking: "Acima do acaso nas três bases" não dizia que, na base de Taiwan, o detector fica
  abaixo do acaso.
- Pergunta da introdução (R2): "sem fixar" dizia o contrário do que o artigo faz.

## 2026-11-25: Detector treinado em cada base; P2; texto do Ricardo no artigo (D59, D60)

**Adicionado**
- `scripts/per_base_detector.py` (D59): Sugestão do professor, "treinar um detector para
  cada base". O único rótulo é a lista de referência, então cada atributo é pontuado com o
  peso escolhido (grade de 66) nos outros atributos da mesma base e semente. Saída em
  `results/weights/per_base.json`. Exploratório: Usa as listas para escolher pesos.

**Resultados** (AP média de 5 sementes, lista principal; na Taiwan, também a janela móvel)

| Base | Acaso | Congelado | Um para todas (deixa a base de fora) | Um por base (deixa o atributo de fora) | Oráculo |
|---|---|---|---|---|---|
| Adult | 0,25 | 0,73 | 0,31 | 0,73 | 0,95 |
| German | 0,15 | 0,24 | 0,36 | 0,13 | 0,47 |
| COMPAS | 0,50 | 0,68 | 0,68 | 0,68 | 1,00 |
| Taiwan, grupo | 0,91 | 0,90 | 0,87 | 0,88 | 0,99 |
| Taiwan, janela móvel | 0,13 | 0,10 | 0,09 | 0,80 | 0,85 |

- Treinar na própria base não generaliza para o atributo que ficou de fora no Adult, no
  German e no COMPAS: Empata com o congelado ou piora (German abaixo do acaso). A distância
  até o oráculo é o quanto ele depende de ver a resposta.
- A exceção é a janela móvel da Taiwan (0,80, melhor que o congelado em 5 de 5): O peso
  escolhido é quase todo no custo (0,8 a 0,9), e o custo põe no topo os três categóricos
  (EDUCATION 0,59, SEX 0,52, MARRIAGE 0,51; os contínuos ficam em 0,20 ou menos). O que o
  treino aprende é o tipo do atributo, o mesmo defeito de escala de D55.

**Decisões**
- **D60. P2 marcada como "não confirmada":** O critério registrado era "abaixo do
  `age_only` na média e em pelo menos 4 de 5 sementes". Pela lista principal os dois ficam
  em 0%, então o critério não se cumpre. O artigo diz que o empate é efeito de piso (nenhuma
  condição automática tem saída) e que, pela janela móvel, a previsão se cumpriria. Não usar
  "inconclusiva": O protocolo pede só confirmada ou não.
- Texto do Ricardo no artigo (decidido pelo Marcus): Limitação de escala do custo com a
  linha de base "categórico primeiro", argumento de não identificabilidade, análise dos
  pesos e o teste do v3 na base de Taiwan, com crédito ao Ricardo. Os trechos novos passaram
  pela mesma revisão de humanização (R19 em diante em `revisao_texto.md`).

## 2026-11-25: Arestas do grafo gravadas (D58)

**Adicionado**
- `scripts/save_graphs.py`: Refaz o PC e grava as arestas (esqueleto e orientação) em
  `results/graphs/<base>_seed<k>.json`, para testes que precisam saber quem liga a quem.
  `scripts/weights_analysis.py` passa a gravar as arestas junto com as pontuações.
- `max_depth` em `causal_graph` e no PC paralelo: Para o esqueleto numa profundidade. Padrão
  `None` (PC completo); o detector congelado não muda.

**Resultados**
- Adult, German e COMPAS (5 sementes, PC completo, segundos): Conectividade idêntica à
  gravada em todos os atributos; na semente 42, as arestas e a orientação são iguais às de
  `results/detector/<base>/graph_skeleton.json`.
- Taiwan (5 sementes, PC até a profundidade 5, cerca de 3 minutos cada): 5 a 8 arestas a
  mais que o PC completo (145 a 155 contra 138 a 147); grau difere em 6 a 9 atributos, no
  máximo 4; Spearman da conectividade entre 0,94 e 0,99. Com a conectividade aproximada, o
  detector fixaria o mesmo conjunto em 2 de 5 sementes; nas outras, perde um atributo de
  fronteira (BILL_AMT2, BILL_AMT5). Serve para testes exploratórios; resultados que dependam
  das arestas da Taiwan devem dizer que são aproximados.

## 2026-11-25: Resultado do teste do v3 na base de Taiwan (D57)

**Resultados** (`results/v3/taiwan.json`, 5 sementes; AP média, acaso entre parênteses)

| Ranking | Janela móvel (0,13) | StEP (0,17) | Ustun (0,39) | Grupo (0,91) |
|---|---|---|---|---|
| Congelado | 0,096 | 0,125 | 0,276 | 0,898 |
| v3 (pesos iguais) | 0,167 | 0,178 | 0,287 | 0,864 |
| v3 (0,4/0,4/0,2) | 0,133 | 0,151 | 0,278 | 0,867 |
| Categórico primeiro | 0,488 | 0,793 | 0,452 | 0,890 |

- Previsões: V1 confirmada (v3 vence o congelado na janela móvel em 5 de 5), V2 confirmada
  (StEP, 5 de 5), V3 refutada (Ustun: previsto no máximo 2 de 5, veio 5 de 5, mas com margem
  de 0,01 e os dois abaixo do acaso), V4 confirmada (diferença 0,034), V5 refutada (o v3 não
  fixa SEX em nenhuma semente e fixa PAY_0 em 4 de 5), V6 confirmada.
- Critério para rodar o DiCE: **Não passa** (média 0,167 na janela móvel, contra 0,49 da
  regra "categórico primeiro"). O v3 fica só como ranking; o DiCE não roda com ele.
- Leitura: As vitórias do v3 sobre o congelado são de poucos centésimos e perto do acaso; o
  congelado fica abaixo do acaso nas três listas informativas. Com a correção da escala, o
  custo deixa de empurrar os categóricos para cima, e o que sobra é o grafo, que põe no topo
  os valores financeiros (LIMIT_BAL, PAY_AMT). SEX, EDUCATION e MARRIAGE têm pouca
  conectividade no grafo e ficam no meio ou no fim. O ganho do v3 no Adult não se repete aqui.
- Pesos (D53) com a base de Taiwan: Na janela móvel, "só custo" chega a 0,85 e na StEP a
  0,94, mas é o defeito de escala (os 3 categóricos ficam no topo), igual à regra
  "categórico primeiro". O peso escolhido no Adult e o "deixa uma fora" ficam no nível do
  congelado (0,09 a 0,12), abaixo do acaso.

**Alterado**
- `scripts/run_taiwan_scores.sh`: Usa 8 núcleos sempre (`JOBS` para mudar). Em 24/11, a
  semente 1 rodou em duplicata durante a noite e, ao encerrar a cópia, as duas pararam; ela
  recomeçou às 8h19. Tempos por semente (8 núcleos): 3,9 a 7,5 horas; a 42, com 4 núcleos,
  7,4 horas.

## 2026-11-23: Teste registrado do v3 na base de Taiwan (D56)

- Protocolo em `docs/protocolo_v3_taiwan.md`, versionado (commit 4cfb8f2) antes de calcular
  qualquer pontuação do grafo ou do v3 nesta base.
- A lista principal do grupo não serve para comparar rankings (21 de 23 positivos, acaso
  0,91); o critério usa a janela móvel. A regra "categórico primeiro" entra como linha de
  base obrigatória (na base de Taiwan ela chega a 0,79 na StEP e 0,49 na janela móvel; no
  Adult e no German fica no acaso).
- Rodada: `scripts/run_taiwan_scores.sh` no tmux (`taiwan_scores`), uma semente por vez, com
  4 núcleos das 8h às 20h e 8 fora desse horário; ao fim, `scripts/v3_taiwan.py`. As mesmas
  pontuações servem para a análise dos pesos (D53).
- P2: Com o empate em 0% pela lista principal (efeito de piso), a leitura proposta ao grupo
  passa a ser "inconclusiva pela lista principal; confirmada pela janela móvel".

## 2026-11-23: Vale testar o v3? Ablação e sensibilidade (D55)

- `scripts/v3_sensitivity.py` (resultado em `results/v3/sensitivity.json`): As três
  correções do v3 uma a uma e juntas, o fator de escala de 1 a 10 e a grade de pesos, nas 5
  sementes de Adult, German e COMPAS. A Taiwan fica de fora para servir de teste limpo.
- Adult: As três juntas fixam exatamente idade, raça e sexo nas 5 sementes; nenhuma
  combinação parcial faz isso. Com fator de escala de 2,73 (o valor calculado,
  0,5/0,183) em diante, o resultado se mantém; abaixo, não. 11 das 66 combinações de pesos
  acertam os fixos nas 5 sementes.
- German e COMPAS: Nenhuma configuração fixa exatamente o consenso em nenhuma semente.
- Decisão do grupo: A ser tomada; recomendação em `docs/analise_sugestoes_ricardo.md`
  (seção 9).
- Também nesta data: Versão de revisão do artigo (`relatorio-revisao.pdf`, trechos para
  reescrever em vermelho, numerados como em `docs/relatorio/revisao_texto.md`); as
  referências da PNAD Contínua, do IPEA e da Home Credit saíram (o grupo decidiu não
  citá-las; os nomes ficam no texto dos trabalhos futuros); `checking_status` do German
  mantido como foi marcado (decisão do grupo com a informação disponível).

## 2026-11-23: Sugestões do Ricardo incorporadas como exploratórias (D54)

- Merge dos commits do Ricardo (20/11). Arquivos movidos de `relatorio/` para
  `docs/ricardo/` (`ricardo.tex` sem as marcas de conflito que vieram no commit;
  `relatorio_base.pdf` é a versão do artigo que ele usou).
- `src/diceproj/detector/v3.py` e `scripts/run_detector_v3.py` ficam como exploratórios: Não
  substituem o detector congelado (D26) e não entram nos resultados do artigo, porque as
  correções foram escolhidas olhando German e COMPAS.
- Correção no v3: Sem os dados de treino, o custo da raça no COMPAS era fixado à mão (0,456).
  Agora o v3 exige os dados. Com os dados reais, o v3 não fixa a raça no COMPAS.
- Análise completa e decisões pendentes: `docs/analise_sugestoes_ricardo.md`.

## 2026-11-23: Pesos das três pontuações, análise exploratória (D53)

- Motivo: Revisão prévia do professor; a média simples junta pontuações que medem coisas
  diferentes.
- `scripts/weights_analysis.py`: Grade de pesos (passo 0,1, 66 combinações) sobre os postos
  normalizados, AP do ranking contra cada lista, média de 5 sementes; sem rodar o DiCE.
  Pontuações recalculadas por semente em `results/weights/scores/` (os fixos batem com as
  rodadas do artigo). Taiwan fica de fora até calcular o grafo (horas por semente).
- Resultado (lista principal, AP do congelado / melhor pontuação sozinha / oráculo):
  Adult 0,73 / grafo 0,77 / 0,95; German 0,24 / custo 0,46 / 0,47; COMPAS 0,68 / custo
  1,00 / 1,00. O R² é a pontuação mais fraca nas três bases. O melhor peso muda de base
  para base: Escolhido no Adult (0,8; 0; 0,2) melhora o German (0,36) e o COMPAS (0,80);
  escolhido nas outras bases (deixa uma fora) piora o Adult (0,31). O 1,00 do custo no
  COMPAS é artefato: O custo separa contínuos de categóricos, e os três categóricos do COMPAS
  estão no consenso (ver D55).
- Correção (23/11): Empates exatos viravam desempates ao acaso por ruído de 1e-16 (raça e
  ocupação no Adult, semente 42). A AP agora arredonda a pontuação; o peso escolhido no
  Adult passou de (0,7; 0,1; 0,2) para (0,8; 0; 0,2), e `WEIGHTS_ADULT` acompanhou.
- Exploratório: Não altera o detector congelado (D26) nem os resultados do artigo.

## 2026-11-20: Detector na base de Taiwan, 5 sementes (D52)

**Resultados**
- Detector congelado e detector + fundo concluídos nas 5 sementes (fila única com 8 núcleos,
  de 18/11 20:15 a 20/11 02:50). Grafo causal: De 30,6 a 56,1 milhões de testes e de 3,7 a 7,1
  horas por semente. Tabela no README ("Base de Taiwan").
- Lista do grupo (principal): Só a manual dá saída (87,2%); todas as outras, inclusive o
  detector, ficam em 0%. Pelo vizinho mais próximo, a manual cai para 41,4%.
- Janela móvel: Detector 62,2% contra `age_only` 91,8% (−29,6; pior em 5 de 5) e original
  64,0%. O detector fixa sempre `LIMIT_BAL`, `PAY_AMT2`, `PAY_AMT3` e de 2 a 4 faturas; nunca
  um `PAY_*`.
- Previsões: **P1 não se confirma** (fixa no máximo 4 dos 12 atributos `PAY_*` e `BILL_AMT*`;
  a segunda parte, sexo e estado civil livres, se confirma). **P2:** Pela lista principal, há
  empate em 0% nas 5 sementes, então "abaixo do `age_only`" não se confirma; pela janela móvel,
  se confirma (5 de 5). O protocolo não previa empate; registrado como está, para o grupo
  decidir como reportar.

**Alterado**
- `scripts/subgroups.py`: `--metric` e `--bases` (saída em `subgroups_<métrica>.json`).

## 2026-11-19: Lista do grupo nas três primeiras bases (D50, D51)

**Corrigido**
- **D51. A lista do grupo é cega nas quatro bases:** O Marcus informou que os membros
  preencheram as listas sem conhecer quais atributos o detector fixava. A D44 e o README da
  lista diziam que nas três primeiras bases ela não era cega; era uma suposição do assistente.
  A referência principal de cada base não muda (consenso nas três primeiras, grupo na
  Taiwan), porque foi definida antes dos resultados.

**Alterado**
- `run_posthoc.py`: Também calcula a métrica principal e a do vizinho mais próximo com cada
  lista da base (`has_actionable_plausible_<lista>`, `has_actionable_knn_<lista>`), lê as
  condições da Taiwan e aceita `--jobs`. Os valores que já existiam não mudam.

**Resultados**
- Métrica principal, média de 5 sementes, consenso publicado → lista do grupo:
  - German: Original 62,2 → 53,7; manual 100,0 → 77,9; detector 88,0 → 74,3;
    `age_only` 87,6 → 79,0.
  - Adult: Original 62,6 → 32,0; manual 94,8 → 36,0; detector 71,2 → 63,6; `age_only`
    89,2 → 34,4. A lista do grupo fixa `relationship` e `native_country` e faz `education` só
    aumentar; o detector fixa `relationship`, e a manual e o `age_only` não.
  - COMPAS: Original 74,4 → 6,0; todas as condições com restrição vão a 0. A lista do grupo
    fixa as contagens juvenis e faz `priors_count` só aumentar.
- Leitura: Com a lista do grupo, o detector supera o `age_only` no Adult (+29 pontos; +19
  pelo vizinho mais próximo), mas é efeito do `capital_gain` (D41): Sem os contrafactuais que
  mudam atributos de MAD zero, o detector cai para 25,6%, abaixo do `age_only` (33,2%) e do
  original (31,4%). No German empatam (70,9 e 71,4). No COMPAS, quase ninguém tem saída. A
  conclusão central se mantém com uma lista independente e cega.

**Decisões**
- **D50. Lista do grupo como avaliação adicional nas três primeiras bases:** Só reavalia os
  contrafactuais já gerados; a referência principal continua o consenso publicado.

## 2026-11-18: Teste G² esparso (D49)

**Adicionado**
- `src/diceproj/detector/fast_gsq.py`: G² calculado só nas células não vazias da tabela de
  contagens (a biblioteca monta a tabela completa, quase toda zero quando |S| é grande). Usado
  pelo PC paralelo a partir de |S| = 7 (`SPARSE_FROM`); abaixo, a biblioteca é mais rápida.

**Resultados**
- Comparação teste a teste (200 testes por tamanho de S, quatro bases): Maior diferença de
  p-valor 2,3 × 10⁻¹⁵, decisões (p > 0,05) iguais em 100%. A diferença vem só da ordem da soma
  em ponto flutuante. Tempo por teste na Taiwan: 21,5 contra 6,9 ms com |S| = 10 (3,1x) e 58,8
  contra 12,7 ms com |S| = 21 (4,6x).
- Grafo orientado e conjuntos separadores idênticos aos da biblioteca no Adult, German,
  COMPAS e Taiwan com 1, 2 e 4 mil linhas (`results/fast_pc/check_sparse.json`). Taiwan, 4 mil
  linhas: 81 s contra 635 s (4 núcleos, máquina ocupada).

**Decisões**
- **D49. G² esparso no PC paralelo:** Não muda o detector; ao contrário da D48, o p-valor não
  é idêntico bit a bit, por isso a garantia é o grafo idêntico, conferido nas quatro bases. As
  duas filas da Taiwan foram reiniciadas em 18/11 às 19:35 (a semente 42 estava na
  profundidade 10, a 1 no começo); a estimativa cai de cerca de 28 para 10 a 12 horas por
  semente.

## 2026-11-18: PC paralelo com o mesmo resultado (D48)

**Contexto**
- O PC do detector congelado não terminou na Taiwan: 2h40 na primeira rodada, 12 horas na
  segunda (5 sementes, um núcleo cada, memória chegando a 2 GB por processo), além de um
  reinício da máquina no meio. A rodada foi interrompida em 18/11 às 11:23, sem resultado
  do detector. As 6 condições sem o PC estão completas nas 5 sementes.

**Adicionado**
- `src/diceproj/detector/fast_pc.py`: Esqueleto do PC estável em paralelo, plugado no `pc`
  da `causal-learn` (a orientação continua a da biblioteca). Três mudanças sem efeito no
  resultado: Cada teste roda uma vez (a biblioteca testa (x, y | S) e (y, x | S) e guarda
  todos os p-valores); os testes de cada profundidade são divididos entre núcleos (a versão
  estável só remove arestas no fim da profundidade; Colombo e Maathuis, 2014, p. 11); e o
  `detector_bk` reaproveita o esqueleto do `detector` (as raízes só proíbem direções).
- `scripts/check_fast_pc.py` (`results/fast_pc/check.json`): Grafo orientado e conjuntos
  separadores idênticos aos da biblioteca no Adult, German, COMPAS e na Taiwan com 1, 2 e 4
  mil linhas, sem e com conhecimento de fundo. Teste novo no German em `tests/`.
- `run_baseline.py --pc-jobs`: Núcleos do PC e da floresta do detector (não muda o
  resultado). `pc_stats` no `summary.json`: Testes, arestas e tempo por profundidade.
- `scripts/run_detector_queue.sh`: Fila do detector, uma semente por vez; várias filas
  podem rodar juntas (trava por semente).

**Resultados**
- Custo do PC na Taiwan (amostras do treino da semente 42; tempos com a máquina dividida):

  | Linhas | Maior grau | Testes (biblioteca) | Paralelo (10 núcleos) | Biblioteca |
  |---|---|---|---|---|
  | 1.000 | 9 | 51 mil | 2,8 s | 13 s |
  | 2.000 | 11 | 108 mil | 9 s | 51 s |
  | 4.000 | 13 | 366 mil | 45 s | 6,5 min |
  | 8.000 | 17 | 2,0 milhões | 17 min | mais de 1 h (não terminou) |

- Fórmula: Na profundidade d, a versão estável faz Σ_x grau(x) · C(grau(x) − 1, d) testes;
  no total, perto de Σ_x grau(x) · 2^(grau(x) − 1). O custo é exponencial no grau máximo,
  como o pior caso O(p^q) de Kalisch e Bühlmann (2007, p. 10). O grau sobe com o número de
  linhas, porque o G² passa a detectar dependências cada vez mais fracas. Com 8 mil linhas,
  nenhuma aresta é removida da profundidade 5 em diante, cerca de 90% do tempo.
- Estimativa para o treino inteiro (cerca de 24 mil linhas): Grau máximo de 20 a 22, de 30 a
  70 milhões de testes por semente; com o paralelo em 16 núcleos, de 8 a 18 horas por
  semente.

**Decisões**
- **D48. PC paralelo no detector congelado:** Passa a ser o padrão do `causal_graph`
  (`fast=False` volta à biblioteca). Não é uma mudança do detector: O resultado é o mesmo,
  conferido nas quatro bases.

## 2026-11-17: Ordem de execução das condições (D47)

**Alterado**
- **D47. Restrições calculadas na vez de cada condição, e as do grafo causal por último:**
  A primeira rodada da Taiwan (15:50) ficou 2h40 sem gerar nenhum contrafactual: O
  `run_baseline.py` calculava as restrições de todas as condições antes de começar, e o
  PC com 23 atributos não tinha terminado nas 4 sementes (um núcleo cada, sem erro). Ela foi
  interrompida às 18:25, sem nenhum resultado gravado. Agora cada condição calcula as
  restrições na sua vez; `detector`, `detector_bk` e `random_k` vão por último. Não muda
  nenhum resultado (mesmas restrições e mesmas sementes por cliente; conferido no Adult).
  O tempo do cálculo vai para `constraints_seconds` no `summary.json`, e o `run_seeds.sh`
  grava o log sem buffer. O detector congelado continua sem mudança; se o PC não terminar
  em tempo razoável, um limite de cálculo seria decisão nova do grupo.

## 2026-11-17: Base Taiwan e detector temporal (D46)

**Adicionado**
- `src/diceproj/datasets/taiwan.py`: Baixa o arquivo da UCI, confere o SHA-256 da D38 e
  guarda em `data/raw/taiwan/` (fora do git). Códigos conferidos ao carregar: Só os
  previstos no protocolo. Nova dependência `xlrd` (o arquivo é `.xls`).
- `src/diceproj/detector/temporal.py`: Detector temporal da D43, com teste em dados
  sintéticos (fração dentro da pessoa conhecida; regras de fixar e liberar).
- `run_baseline.py`: Condições `temporal` e `temporal_nobk` (exigem `--final` na Taiwan),
  `--extra-manual <lista>` (condição `manual_<lista>`) e, para cada lista da base, também
  a métrica principal (`has_actionable_plausible_<lista>`). `run_seeds.sh taiwan` usa a
  lista do grupo, a "janela móvel" e as oito condições; a Taiwan não entra no padrão.
- Teste de fumaça (3 clientes, só original e manuais, sem detector): Modelo com AUC 0,78;
  668 negados no teste da semente 42.

**Decisões**
- **D46. Detalhes de implementação da Taiwan, fixados antes da rodada:**
  - Ordem de `EDUCATION` para "só aumenta": Outros < ensino médio < universidade <
    pós-graduação. "Outros" no nível mais baixo, como no `EducationLevel` de Ustun et al.
    (códigos 0, 4, 5 e 6 viram o nível 0, conferido nos dados deles).
  - O detector temporal só fixa atributos; os pesos ficam os do DiCE (`inverse_mad`), como
    na condição manual.
  - `Dataset.age` diz qual é a idade da base (`AGE` na Taiwan) para o controle `age_only`.
  - `run_baseline.py --conditions` aceita lista vazia quando há `--extra-manual` (para a
    retomada não refazer a condição original).

## 2026-11-17: Lista do grupo e protocolo da Taiwan aprovado (D44)

**Adicionado**
- As três listas do grupo (`docs/lista_grupo/af.csv`, `mb.csv`, `rgc.csv`) entram no git,
  depois que os três terminaram.
- `reference.py`: Lista `group` (maioria, 2 de 3) nas quatro bases e `group_window` na
  Taiwan. `scripts/group_agreement.py` ganha `majority_lists`, e um teste confere que
  `reference.py` continua igual aos CSVs.

**Resultados**
- Kappa de Fleiss: Adult 0,82; German 0,57; Taiwan 0,51; COMPAS 0,16 (5 de 8 atributos
  com divergência, todos de histórico ou da acusação).
- Diferença para o `consensus` publicado: German fixa `checking_status` e
  `residence_since` (só aumenta), e libera `personal_status_sex`; Adult acrescenta
  `education`, `native_country` e `relationship`; COMPAS acrescenta as contagens juvenis e
  `priors_count` (só aumenta).
- Taiwan: A maioria fixa `SEX` e os 18 atributos mensais (`PAY_*`, `BILL_AMT*`,
  `PAY_AMT*`); só ficam livres `LIMIT_BAL` e `MARRIAGE`.

**Decisões**
- **D44 (aprovada pelo grupo em 17/11/2026). Uso da lista do grupo e protocolo da Taiwan:**
  1. Na Taiwan, a lista da maioria é a referência principal. Ela saiu do procedimento cego;
     trocá-la depois de ver o que ela implica seria ajustar o padrão-ouro.
  2. A leitura "janela móvel" (atributos mensais livres) entra como sensibilidade:
     Lista `group_window` e condição manual com ela. A D43 supunha que o grupo marcaria
     assim; a maioria leu as colunas com nome de mês fixo como passado encerrado, caso que
     o critério da D42 não previa.
  3. O kappa baixo do COMPAS vai para o relatório, como sinal de que o critério de
     histórico também teve leituras diferentes lá.
  - No German, Adult e COMPAS a lista do grupo não é cega e entra só no painel; a principal
    continua o `consensus`.
  - Protocolo da Taiwan (D43) aprovado com esses ajustes. P1 a P6 ficam como estavam (P3 e
    P4 supunham pagamentos livres); P7 e P8 acrescentadas antes de qualquer rodada.

- **D45. Listas publicadas da Taiwan:**
  - Ustun, Spangher e Liu (2019), arXiv 1809.06514v2, seção 4.1 (p. 10) e tabela 1 do
    apêndice C.1 (p. 25). A base processada deles usa atributos derivados; conferido nos
    dados deles que os três atributos de atraso imutáveis vêm só dos `PAY_*`
    (`TotalMonthsOverdue` = soma dos `PAY_*` positivos, `HistoryOfOverduePayments` = algum
    positivo, iguais em 100% das linhas) e que os mutáveis vêm de `BILL_AMT*` e `PAY_AMT*`.
    Lista: Imutáveis `AGE`, `MARRIAGE`, `PAY_*`; `EDUCATION` só aumenta; `SEX` e `LIMIT_BAL`
    não julgados.
  - Segunda lista: Hamer et al., "Simple Steps to Success" (StEP), TMLR 10/2024, arXiv
    2306.15557v3, apêndice C.1 (p. 21), colunas brutas: Imutáveis `MARRIAGE`, `AGE`, `SEX`;
    `EDUCATION` só aumenta (o artigo diz que isso vale só para o método deles).
  - Descartados: MACE (Karimi et al., 2020) usa a Taiwan com o pré-processamento de Ustun,
    mas só restringe a idade, e no Adult; Counterfactual Training (2601.16205) só fixa a
    idade, como ilustração. Nenhum dos dois define uma lista para a Taiwan.
  - `consensus` da Taiwan (regra da D15; com duas listas, a união): Imutáveis `AGE`,
    `MARRIAGE`, `SEX`, `PAY_*`; `EDUCATION` só aumenta. Fica como referência secundária.
- O André confirmou que não viu as marcações do Ricardo, que ficaram no `modelo.csv` entre
  16:27 e 16:34 de 15/11/2026 (commits `3c453d5` e `ab10130`). As três listas são
  independentes.

## 2026-11-14: Protocolo da Taiwan (proposta, D43)

**Decisões**
- **D43 (proposta; aguarda o grupo). Protocolo da rodada na Taiwan:** Em
  `docs/protocolo_taiwan.md`, escrito antes de carregar a base no projeto. Pontos principais:
  - Mesmo protocolo das outras bases, mais um **detector temporal** (fração da variância
    dentro da pessoa nos 6 meses; mudável se ≥ 0,10; atributos sem repetição ficam fixos) e
    uma variante sem essa última regra.
  - Referência principal: A lista do grupo (cega na Taiwan). A de Ustun et al. (2019) é a
    secundária e trata o histórico de atraso como imutável, ao contrário do critério de
    histórico do grupo (D42). A divergência entra no relatório.
  - Seis previsões registradas antes de rodar (P1 a P6), a marcar no relatório como
    confirmadas ou não.
  - Ressalva: Fixar "o que a base não repete" usa conhecimento de quem montou a base, não
    imutabilidade descoberta.
- As instruções da lista do grupo passam a pedir que ninguém leia o protocolo da Taiwan
  antes de preencher (ele cita a lista de Ustun).

## 2026-11-14: Análise por subgrupo nas 5 sementes

**Adicionado**
- `scripts/subgroups.py`: Taxa da métrica principal por subgrupo (sexo, idade, raça ou
  trabalhador estrangeiro), clientes das 5 sementes somados, com faixa entre sementes e
  diferença entre grupos (em quantas sementes tem o mesmo sinal). Saída em
  `results/seeds/subgroups.json`. Tabelas no README e no relatório.

- `group_agreement.py` aceita os rótulos com acento ("imutável", "só aumenta"). A lista do
  Marcus (`mb.csv`, 63 de 63 linhas) foi conferida só quanto ao preenchimento, sem ler as
  marcações. As listas preenchidas ficam fora do git até os três terminarem, para ninguém
  ver a dos outros antes (`.gitignore`).

**Resultados** (rodada principal, original; referência / outro grupo)
- Adult: Homens 68,5 / mulheres 53,1; 25+ 72,6 / <25 15,9; brancos 70,0 / não brancos 21,1
  (diferenças com o mesmo sinal nas 5 sementes).
- COMPAS: Homens 72,8 / mulheres 91,1; 25+ 85,2 / <25 52,1; brancos 80,4 / não brancos
  72,8 (raça: Mesmo sinal em só 3 de 5).
- German: Homens 63,9 / mulheres 59,3 (3 de 5); 25+ 55,5 / <25 85,5 (4 de 5). Conferido o
  mecanismo da idade: O DiCE diminui a idade em 56% dos contrafactuais dos clientes com 25
  anos ou mais e em 22% dos mais jovens.
- `age_only` no Adult fecha a diferença de idade (+4,8) mas não a de raça (+55,5): Não
  brancos 42,1%, brancos 97,6%. O detector reduz idade (+2,3) e sexo (+1,4), não raça
  (+15,7). Manual reduz as três.
- Trabalhador estrangeiro (German) sem análise: 1 cliente negado não estrangeiro em 246.
- COMPAS: As condições com restrição dependem do teto de chamadas, que não foi separado por
  subgrupo.

## 2026-11-14: Critério para atributos de histórico na lista do grupo (D42)

**Decisões**
- **D42 (proposta do assistente; Marcus concordou em 14/11/2026). Histórico na lista do
  grupo (D15):** A recomendação pode pedir para o cliente esperar. Passado encerrado e
  contagens acumuladas são `imutavel`; atributos de janela móvel (últimos meses) são
  `mutavel`, com o comentário "janela móvel". O critério está em
  `docs/lista_grupo/README.md`, com exemplos de fora das bases para não adiantar a resposta
  de cada membro. Motivo: As listas publicadas não tratam histórico, e a métrica contava como
  acionável aumentar as contagens juvenis do COMPAS. Consequência para a Taiwan: Os meses de
  pagamento passam a ser mutáveis com espera, o que é um teste que as outras bases não têm.
  *Atenção:* O critério deve ser apresentado ao Ricardo e ao André antes do preenchimento.

## 2026-11-14: Rascunho do relatório (IEEE)

**Revisão do Marcus (14/11/2026)**
- D39 fechada: Resumo, introdução e conclusão seguem o enquadramento A + B sem marca de
  pendente.
- Os códigos de decisão (D31, D33, D40, D41...) não entram no texto do relatório; ficam só
  no comentário do início do `.tex`, para rastrear a origem de cada tabela.
- Tabela II refeita: Uma coluna por critério (principal, vizinho mais próximo, sem MAD zero)
  e uma linha por base e condição, com legenda explicando cada critério. Ficaram só original,
  detector e `age_only`.
- Autores: UFAM, Manaus, Amazonas; e-mails no padrão `nome.sobrenome@ufam.edu.br`.
- Referência de Kothari et al. (ICLR 2024) identificada pelo título na API do arXiv
  (arXiv:2308.12820); conferir se é o trabalho citado na proposta.

**Adicionado**
- `docs/relatorio/relatorio.tex`: Rascunho em português com a classe `IEEEtran` (modo
  conferência; template indicado pelo grupo). Segue o enquadramento A + B da D39; trechos
  que dependem do grupo ou de conferência estão marcados "PENDENTE" (em vermelho no PDF).
- Template oficial em `docs/relatorio/template/` (zips do IEEE); preâmbulo e formato dos
  autores seguem o template. Compila com `latexmk -pdf` (4 páginas, sem erros).
- Referências conferidas na API do arXiv (títulos e autores). Faltam: Kothari et al.
  (ICLR 2024), a análise por subgrupo entre sementes (pedida na pergunta da proposta) e a
  lista do grupo (D15).

## 2026-11-12: Enquadramento do relatório e métricas pós-geração (D39 a D41)

**Decisões** (registradas antes de calcular qualquer número novo)
- **D39 (fechada em 14/11/2026 pelo Marcus, que entende que o grupo concorda). Enquadramento do
  relatório:**
  - Espinha (A + B): Manter a pergunta original e reportar o resultado negativo (o detector
    não supera o controle `age_only` de forma confiável), e mostrar o que o detector mede de
    fato: Atributos acoplados entre si e caros de mudar, não imutabilidade.
  - Fonte semântica com LLM (C): Fica como trabalho futuro proposto, ou como indicativo,
    conforme a análise desejada ou a necessidade de dispensar especialistas. Não roda agora.
  - Dados longitudinais (D): Ficam para a base Taiwan, a última (D38).
  - Próximas tarefas: Medida de plausibilidade independente (D40), efeito da MAD zero
    (D41) e lista do grupo (D15). O relatório é feito em conjunto.
  - *Atenção:* A mensagem enviada ao grupo dizia que, com o `gradient`, "a história se
    inverte". Isso só vale no Adult: Nas bases de teste o detector perde do `age_only`
    também com o `gradient` (D31).
- **D40. Plausibilidade independente do filtro (vizinho mais próximo):** Calculada depois
  da geração, sobre os contrafactuais já gravados, em todas as rodadas de várias sementes
  (`results/seeds*/`). Não muda o detector nem as rodadas.
  - Distância de Gower ao vizinho mais próximo no treino: Contínuos divididos pela faixa do
    treino; categóricos 0 ou 1; média entre os atributos.
  - Limiar: Percentil 95 da mesma distância para 1.000 pessoas reais do teste (semente da
    rodada). Um contrafactual acima do limiar está "fora da distribuição": Mais longe dos
    dados do que 95% das pessoas reais.
  - Métricas: `knn_out_frac` (fração dos contrafactuais válidos fora da distribuição) e
    `has_actionable_knn` (cliente com ao menos um contrafactual válido, acionável e dentro
    da distribuição, sem usar a regra de pares). Secundária; a principal continua a D23.
- **D41. Efeito da MAD zero:** Atributos contínuos com MAD zero no treino (o DiCE usa peso
  1 em vez de 1/MAD) aparecem nas três bases, não só no Adult. Diagnóstico pós-geração,
  sem rodar de novo:
  - `madzero_change_frac`: Fração dos contrafactuais válidos que mudam um atributo de MAD
    zero.
  - `has_actionable_plausible_no_madzero`: A métrica principal contando só contrafactuais
    que não mudam atributo de MAD zero. A diferença para a principal mostra quanto do
    resultado depende desses atributos.
  - Tamanho da mudança: Salto mediano em percentis do treino.
  - Só depois do diagnóstico decidir se vale uma rodada de sensibilidade (no Adult, base de
    desenvolvimento).

**Adicionado**
- `scripts/run_posthoc.py`: Métricas da D40 e da D41 sobre rodadas já gravadas
  (`posthoc.json` em cada diretório; `--aggregate` junta por base). Conferido: A métrica
  principal recalculada pelo script bate com o `summary.json` (German, semente 42).
- Lista do grupo (D15): `docs/lista_grupo/modelo.csv` (63 atributos: German, Adult, COMPAS
  e Taiwan, com descrição e valores), instruções em `docs/lista_grupo/README.md` e
  `scripts/group_agreement.py` (kappa de Fleiss, conferido no exemplo clássico, 0,210;
  divergências; lista da maioria no formato de `reference.py`; diferença para o consenso).
  A Taiwan entra porque é a única base em que a lista do grupo pode ser feita sem ter visto
  o detector.

**Resultados (D40 e D41; `posthoc.json` nas 45 rodadas de `results/seeds*/`)**
- Média de 5 sementes, % de clientes. Colunas: Métrica principal (D23) / vizinho mais
  próximo (D40, `has_actionable_knn`) / sem mudar atributo de MAD zero (D41,
  `has_actionable_plausible_no_madzero`). Rodada principal (scikit-learn + `genetic`):

  | Condição | German | Adult | COMPAS |
  |---|---|---|---|
  | Original | 62,2 / 61,1 / 59,2 | 62,6 / 62,6 / 61,2 | 74,4 / 74,4 / 54,8 |
  | Manual | 100,0 / 98,4 / 99,2 | 94,8 / 94,2 / 90,4 | 65,4 / 62,8 / 58,8 |
  | Detector | 88,0 / 86,4 / 83,6 | 71,2 / 59,6 / 26,6 | 46,6 / 3,4 / 0,0 |
  | Detector + fundo | 88,6 / 86,1 / 86,1 | 74,2 / 65,4 / 39,6 | 67,0 / 65,0 / 58,0 |
  | `age_only` | 87,6 / 85,1 / 83,9 | 89,2 / 89,0 / 84,8 | 70,8 / 67,4 / 56,0 |

- **D40:** Nas condições original, manual e `age_only`, a medida independente concorda com
  a regra de pares (diferença de até 3,4 pontos). O detector é a exceção: Contrafactuais
  fora da distribuição em 23,5% no Adult e 61,1% no COMPAS (original: 0,1% e 2,5%). No
  German, 6% a 9% em todas as condições. A distância ao detector cresce com a medida
  independente: Detector − `age_only` vai de −18,0 para −29,4 no Adult e de −24,2 para −64,0
  no COMPAS; no German fica em +1,3.
- **D41, Adult:** 58% dos contrafactuais do detector mudam `capital_gain` ou `capital_loss`
  (original e `age_only`: 5%), com salto mediano de US$ 28 mil (original: US$ 285). Sem
  esses contrafactuais, o detector cai de 71,2% para 26,6%.
- **D41, COMPAS:** O detector fixa `age`, `priors_count` e `c_charge_degree`, e 60% dos
  seus contrafactuais mudam as contagens juvenis, quase sempre para cima (918 aumentos e
  163 reduções; mediana de 8 ocorrências). Contagem juvenil é histórico e não muda, mas
  nenhuma lista de referência a marca, então esses contrafactuais contaram como acionáveis.
  Sem eles, o detector fica em 0%. Ponto para a lista do grupo (D15) e para o relatório.
- **D41, `gradient` no Adult (D31):** 98% a 100% dos contrafactuais de todas as condições
  mudam `capital_gain` ou `capital_loss` (salto mediano de US$ 31 mil a 41 mil), e 39% a
  80% ficam fora da distribuição. Sem esses atributos, todas as condições ficam entre 0% e
  2%. A vantagem do detector com o `gradient` no Adult é um efeito desses atributos, não
  saída real.
- **German com o `gradient`:** 45% a 54% dos contrafactuais fora da distribuição em todas
  as condições (com o `genetic`, 6% a 9%).
- O salto em percentis do treino (`madzero_change_frac` à parte) é pouco informativo
  nesses atributos: Com 92% de zeros, ir de 0 a US$ 28 mil move só uns 8 percentis. O
  relatório usa o valor absoluto.
- O corte "sem MAD zero" é um limite inferior: O DiCE não teve a chance de buscar outra
  saída. Para o valor real, rodada de sensibilidade no Adult com `capital_gain` e
  `capital_loss` fixos em todas as condições (`--freeze`, `results/seeds-freeze/adult/`;
  base de desenvolvimento, as bases de teste não rodam).
- **Sensibilidade no Adult (`results/seeds-freeze/`, 5 sementes, 12/11/2026, 16h09 às
  22h20):** `has_actionable_plausible`, média (desvio): Original 63,8 (4,7); manual 93,2
  (1,9); detector 31,2 (5,2); detector + fundo 41,2 (27,1); `age_only` 87,8 (2,9).
  Detector − original −32,6 (pior em 5 de 5); detector − `age_only` −56,6 (pior em 5 de 5).
  Clientes no teto: Detector 40, 63, 58, 59, 65 (sementes 42, 1, 2, 3, 4); detector + fundo
  14, 29, 38, 0, 43; manual 1 nas sementes 2 e 4; original e `age_only`, nenhum. A semente
  3 do detector + fundo (87%) fixa só 4 atributos (idade, raça, sexo, país) e deixa livres
  ocupação, estado civil e relação familiar; nas outras, fixa 5 ou 6. A plausibilidade
  independente concorda (detector 29,6).
- **Clientes do detector no teto têm saída?** (`scripts/exhaust_budget.py`, busca
  exaustiva nos atributos livres): Dos 285, só 15 têm alguma combinação aprovada pelo modelo
  e só 1 tem uma também plausível. A queda do detector aqui é falta de saída, não busca que
  não terminou (ao contrário do manual no COMPAS, D31).
- **Leitura:** Sem ganho e perda de capital, as condições original, manual e `age_only`
  mudam menos de 2 pontos; o detector perde 40. O resultado do detector no Adult vinha em
  boa parte de pedir ganhos de capital grandes, que a busca acha baratos por causa da MAD
  zero. A rodada levou cerca de 4h por semente (contra 15 min na principal) por causa dos
  clientes no teto.

**Adicionado (sensibilidade)**
- `run_baseline.py --freeze <atributos>` e `FREEZE=... bash scripts/run_seeds.sh`: Fixa os
  atributos em todas as condições, inclusive a original. Saída em `results/seeds-freeze/`.

## 2026-11-12: Seção de limitações no README

**Adicionado**
- Seção "Limitações" no README: Espaço de busca pequeno depois das restrições (o teto de
  chamadas não distingue "sem saída" de "saída rara"; números da comparação cliente a
  cliente no COMPAS), mutabilidade não identificável com dados de um único momento,
  dependência do método de busca e do filtro, MAD zero no Adult.

## 2026-11-11: Rodada com o gradient (D31)

**Decisões**
- **D31. Plano da rodada com o `gradient` (registrado antes de rodar as bases de teste;
  aprovado pelo grupo em 11/11/2026):**
  - **Arranjos:** (a) Rede PyTorch + `gradient`, o método do artigo, em
    `results/seeds-torch/`; (b) rede PyTorch + `genetic`, em `results/seeds-torch-genetic/`,
    como controle. A rede PyTorch não é a mesma do scikit-learn (outros clientes negados),
    então a comparação cliente a cliente do método de busca é (a) contra (b). As rodadas da
    D33 (scikit-learn + `genetic`) entram só lado a lado, por médias.
  - **Condições, filtro e sementes:** As mesmas da D33: `original`, `manual`, `detector`,
    `detector_bk` e `age_only`; com filtro (`--oversample 3`); sementes 42, 1, 2, 3 e 4.
  - **Ordem:** Adult primeiro (base de desenvolvimento). German Credit e COMPAS (`--final`)
    só depois de conferir o Adult. A Taiwan (D38) fica por último, depois de tudo.
  - **Detector:** Congelado (D26). Ele só usa os dados de treino e a semente, então fixa os
    mesmos atributos da D33; muda só o método de busca. Nenhuma escolha do detector será
    feita a partir destas rodadas.
  - **Hiperparâmetros do `gradient`:** Os padrões do DiCE 0.12 (proximidade 0,5,
    diversidade 1,0, limiar 0,5), sem ajuste. O teto de chamadas (D32) não se aplica ao
    `gradient`; no controle (b) vale o mesmo teto da D33.
  - **Métricas:** Principal `has_actionable_plausible` contra o consenso; secundárias as do
    artigo (validade, proximidade, esparsidade, diversidade) e a robustez (D36).
  - **Sem filtro:** Só no Adult, semente 42 (`results/baseline/adult-torch/`), para ter os
    números na forma do artigo, que não usa filtro. Nas bases de teste, só com pedido.
  - **Relato:** Descritivo, como na D33. As bases de teste já foram vistas.

**Adicionado**
- `run_baseline.py --backend torch --method genetic`: O `genetic` sobre a rede PyTorch
  (controle da D31). Sem `--method`, o backend torch continua usando o `gradient`.
- `run_seeds.sh`: `BACKEND` e `METHOD` (saída em `results/seeds-torch[-genetic]/`).
- `run_robustness.py` aceita rodadas do backend torch (treina de novo a mesma rede).
- Teste do backend PyTorch em `tests/test_core.py` (treino reprodutível, atributo fixo,
  idade que só aumenta, faixa de um cliente que não vaza para o seguinte).

**Corrigido (antes de afetar resultados)**
- **`gradient` fora da faixa permitida:** O `DicePyTorch` (0.12) pode devolver um contínuo
  1 unidade abaixo do piso do `permitted_range` (arredondamento na borda). Medido no German
  Credit, condição `manual`, semente 42: 8 de 233 contrafactuais com idade igual à do
  cliente menos 1, nunca mais que isso. Sem modificar a biblioteca, `explain._run_dice`
  descarta o contrafactual fora da faixa (só no backend torch com `gradient`). Hoje só a
  condição `manual` do German usa faixa. O `genetic` não é afetado.
- **Categoria só no teste:** A semente 2 do Adult falhou no treino da rede PyTorch
  (`native_country = Holand-Netherlands` tem 1 linha, que caiu no teste; a codificação do
  DiCE criava uma coluna a mais). `TorchClassifier.encode` passa a usar as colunas do
  treino, e a categoria nova vira tudo zero, como no `handle_unknown="ignore"` do Pipeline.
  Nas outras sementes as colunas já eram as mesmas, então nada muda nelas. A semente 2 foi
  relançada (sessão `d31b` do tmux).
- **Controle (b) inviável no COMPAS por lentidão:** Cada consulta de uma linha à rede
  PyTorch levava cerca de 17 ms (a codificação do DiCE refaz o one-hot a cada chamada), e o
  `genetic` faz até 150 mil por cliente no teto. Em 2h30 as sementes do COMPAS concluíram
  uns 15 clientes da condição `manual`. As rodadas foram interrompidas (12/11, 10h07; a
  condição `original`, já gravada, foi mantida). `TorchClassifier.enable_fast_path`
  codifica a linha direto num vetor (0,2 ms) e só é ligada se as probabilidades forem
  iguais bit a bit em 300 linhas, como o `SingleRowPredictor`. As previsões não mudam,
  então as rodadas já concluídas (Adult e German) continuam válidas.
- Com a rede PyTorch e o `genetic`, o PyTorch passa a usar 1 thread por cliente (antes só
  com o `gradient`), para não disputar núcleos com os clientes em paralelo.

**Verificações (antes das rodadas; nenhum resultado para o relatório)**
- Adult, 16 clientes, `gradient`, 5 condições com filtro: Todas rodam. O `gradient` devolve
  12 contrafactuais válidos para todos os clientes, com ou sem a idade fixa, mas muda em
  média 3 a 4 dos 8 categóricos de cada um, e o filtro de plausibilidade descarta quase
  todos: Sobram 1 a 4 de 12 sem restrição e 0 a 2 de 12 com a idade fixa. Por isso muitos
  clientes ficam sem saída plausível com o `gradient` no Adult. Conferido chamando o DiCE
  direto: Não é erro da nossa chamada.
- Adult, 16 clientes, rede PyTorch + `genetic`, `original` e `manual`: Roda, sem cliente no
  teto.
- German Credit, semente 42, `gradient`, só `original` e `manual` (permitidas sem
  `--final`), para medir o desvio da faixa acima.
- Tempo do `gradient` com filtro (12 contrafactuais): 40 a 60 s por cliente com todos os
  núcleos ocupados, cerca de 4 a 5 min por condição. Não é mais rápido que o `genetic`.

**Resultados no Adult (D31)**
- `has_actionable_plausible`, 5 sementes, com filtro, média (desvio):

  | Condição | (a) PyTorch + `gradient` | (b) PyTorch + `genetic` | scikit-learn + `genetic` (D33) |
  |---|---|---|---|
  | Original | 31,4 (3,6) | 65,0 (5,3) | 62,6 (6,2) |
  | Manual | 71,0 (4,7) | 95,4 (2,9) | 94,8 (0,8) |
  | Detector | 86,2 (10,7) | 70,6 (12,1) | 71,2 (13,0) |
  | Detector + fundo | 89,4 (9,0) | 68,0 (17,1) | 74,2 (10,9) |
  | `age_only` | 63,2 (6,7) | 89,0 (1,6) | 89,2 (2,8) |

- **O controle (b) repete a D33:** Com o `genetic`, trocar a rede do scikit-learn pela do
  PyTorch quase não muda nada (AUC 0,90 a 0,91 nas duas). A diferença de (a) vem do método
  de busca, não do modelo.
- **Com o `gradient` a ordem se inverte:** O detector supera o `age_only` nas 5 sementes
  (+23,0 pontos, faixa +11 a +33) e o original nas 5 (+54,8). Com o `genetic` (b), perde do
  `age_only` nas 5 (−18,4).
- **(a) contra (b), mesmos clientes e mesma rede** (clientes com saída só no `gradient` /
  só no `genetic`, sementes 42, 1, 2, 3 e 4): Original 12/57, 13/52, 9/40, 19/44, 13/41;
  manual 6/22, 4/21, 2/30, 1/34, 3/31; detector 25/9, 23/8, 27/6, 12/2, 24/8; detector +
  fundo 34/0, 39/1, 26/1, 2/15, 24/1; `age_only` 4/36, 9/25, 7/39, 7/26, 7/37.
- **Mecanismo:** O `gradient` acha contrafactuais válidos para todos, mas muda muitos
  categóricos e o filtro descarta a maioria (sem filtro, semente 42: 55% a 59% dos
  contrafactuais implausíveis no original, no manual e no `age_only`). O detector fixa
  `relationship`, `occupation` e `marital_status`, e o que sobra são mudanças só nos
  contínuos (distância categórica 0,01; no original, 0,12). Ressalva: Essas mudanças são
  grandes em `capital_gain` (MAD zero, pendência conhecida), então "acionável e plausível"
  aqui não quer dizer "fácil".
- Sem filtro, semente 42, `gradient` (`results/baseline/adult-torch/`): Validade 100% em
  todas as condições; `has_actionable` 94% (original) e 100% (demais);
  `has_actionable_plausible` 64% (original), 99% (manual), 31% (detector), 70% (detector +
  fundo), 100% (`age_only`). Sem filtro o detector é o pior (92% dos contrafactuais
  implausíveis); com filtro, o melhor. O resultado do detector com o `gradient` depende do
  filtro.
- Nenhum cliente no teto de chamadas no Adult, em nenhum arranjo.

**Resultados no German Credit e no COMPAS (D31, 12/11/2026)**
- Rodadas concluídas nas 5 sementes, sem falhas; detector congelado, nada ajustado. A rede
  PyTorch nega mais clientes que a do scikit-learn (COMPAS: 526 contra 477 no teste;
  German: 59 contra 48), então os clientes de (a) e (b) são os mesmos entre si, mas não os
  mesmos da D33.
- `has_actionable_plausible`, com filtro, média (desvio):

  | Base | Condição | (a) PyTorch + `gradient` | (b) PyTorch + `genetic` | scikit-learn + `genetic` (D33) |
  |---|---|---|---|---|
  | German | Original | 88,9 (4,7) | 59,6 (4,6) | 62,2 (5,2) |
  | German | Manual | 100,0 (0,0) | 100,0 (0,0) | 100,0 (0,0) |
  | German | Detector | 78,5 (5,0) | 86,2 (5,0) | 88,0 (6,4) |
  | German | Detector + fundo | 92,7 (3,7) | 85,6 (3,6) | 88,6 (5,0) |
  | German | `age_only` | 95,8 (0,7) | 84,4 (4,4) | 87,6 (2,8) |
  | COMPAS | Original | 0,4 (0,9) | 65,0 (8,5) | 74,4 (2,4) |
  | COMPAS | Manual | 83,6 (9,2) | 39,8 (7,4) | 65,4 (20,5) |
  | COMPAS | Detector | 0,0 (0,0) | 3,2 (1,1) | 46,6 (17,4) |
  | COMPAS | Detector + fundo | 30,4 (7,4) | 71,4 (8,8) | 67,0 (17,4) |
  | COMPAS | `age_only` | 6,4 (6,2) | 68,4 (10,7) | 70,8 (13,4) |

- **German:** O controle (b) repete a D33 (detector − `age_only` +1,8; detector − original
  +26,6, melhor em 5 de 5). Com o `gradient`, o detector é o pior: −10,4 contra o original
  e −17,3 contra o `age_only`, pior nas 5 sementes nos dois casos. Com 6 ou 7 atributos
  fixos, a validade do `gradient` cai (78% dos contrafactuais pedidos, contra 93% a 96% nas
  outras condições). O resultado do Adult com o `gradient` (detector melhor que o
  `age_only`) não se repete nas bases de teste.
- **COMPAS com o `gradient`:** O zero do original e do detector não é erro. O `gradient`
  troca a raça em 44% a 82% dos contrafactuais do original, 62% a 94% do `age_only` e 93% a
  100% do detector (quase sempre para "Asian"), e a idade em 95% a 98% do original. Com o
  `genetic` na mesma rede, a raça muda em 23% a 39% (original). O detector fixa `age`,
  `priors_count` e `c_charge_degree` nas 5 sementes e deixa a raça livre: Sobra ao método
  praticamente só a raça. A condição manual, que fixa raça, sexo e idade, chega a 83,6%.
- **COMPAS, controle (b):** Não repete a D33 nas condições com restrição (manual 39,8
  contra 65,4; detector 3,2 contra 46,6). Clientes no teto de chamadas, sementes 42, 1, 2,
  3 e 4: Manual 68, 62, 61, 48, 62; detector 38, 43, 46, 52, 41; detector + fundo só na
  semente 2 (20); original e `age_only`, nenhum. No detector, 81% a 86% dos contrafactuais
  achados trocam a raça. No COMPAS a troca de rede muda o resultado, ao contrário do Adult
  e do German.
- **O teto esconde saídas que existem:** Na condição manual, o `gradient` (sem teto) acha
  saída acionável para 83,6% dos clientes, e o `genetic` na mesma rede e nos mesmos
  clientes, para 39,8%, com 48 a 68 no teto. Na rede PyTorch, a queda do manual com o `genetic`
  é em boa parte busca que não terminou, não falta de saída. Para a rede do scikit-learn
  (D33) isso é só um indício, porque a rede e os clientes são outros.
- **Comparação cliente a cliente no COMPAS** (`scripts/compare_budget.py`, 5 sementes
  somadas, 500 clientes por condição): No manual, 301 clientes bateram no teto com o
  `genetic` e 219 deles (73%) têm saída acionável pelo `gradient`; nenhum cliente fora do
  teto ficou sem saída. No detector, 220 bateram no teto e nenhum tem saída acionável pelo
  `gradient` (só 17 têm algum contrafactual válido); outros 264 terminaram a busca sem
  saída acionável. No detector + fundo, 20 no teto (semente 2), nenhum com saída pelo
  `gradient`. Conclusão: O teto explica a queda do manual, não a do detector. O detector
  falha no COMPAS porque deixa a raça livre e fixa o que o cliente poderia mudar.
- **Robustez (D36):** Com o `gradient`, `noise_validity` de 0,97 a 1,00 e até 7% de
  contrafactuais frágeis em todas as bases e condições (ele para longe da fronteira). Com o
  `genetic` na rede PyTorch: German 0,99 a 1,00 / 1% a 2%; Adult 0,96 a 0,97 / 9% a 11%;
  COMPAS 0,94 a 0,98 / 7% a 23%.
- Caminho rápido de uma linha na rede PyTorch (`TorchClassifier.enable_fast_path`): Cada
  consulta levava 17 ms e o controle do COMPAS não terminaria (150 mil consultas por
  cliente no teto). O caminho rápido (0,2 ms) só é ligado se as probabilidades forem
  idênticas bit a bit em 300 linhas; conferido nas três bases.

## 2026-11-11: Leitura do DiCE-Extended e métrica de robustez

**Adicionado**
- `metrics.noise_validity` e `scripts/run_robustness.py`: Robustez dos contrafactuais a
  pequenos desvios, calculada depois da geração a partir dos `<condição>_cfs.csv`.

**Alterado**
- `scripts/run_seeds.sh` roda várias sementes ao mesmo tempo (`PARALLEL`, padrão 4, com
  `JOBS` clientes por rodada, padrão 8). Medido nas rodadas em série: A geração usou 27%
  dos 16 núcleos no German e 78% no Adult, porque cada condição espera os últimos clientes
  lentos com os outros núcleos parados. As sementes 1 a 4 do COMPAS já rodaram em paralelo
  (a fila em série foi interrompida depois do Adult). O resultado não depende disso.
- `scripts/run_seeds.sh` retoma rodadas interrompidas: Roda só as condições que ainda não
  estão no `summary.json` (gravado a cada condição) e acrescenta ao `run.log`. O computador
  reiniciou às 18h56 de 11/11/2026 com as sementes 1 a 4 do COMPAS em andamento; as
  condições já gravadas (original, manual e, nas sementes 1 e 2, detector) foram mantidas e
  só as restantes foram refeitas, dentro do `tmux` (sessão `seeds`). Cada condição é
  independente (mesma semente por cliente), então o resultado é o de uma rodada contínua. O
  campo `seconds` e o `progress.json` dessas rodadas contam só o trecho retomado.

**Decisões**
- **D36. Robustez como métrica secundária (definição registrada antes de qualquer
  número):** O DiCE-Extended (Bakir, Goktas e Akyuz, arXiv 2504.19027) põe um termo de
  robustez na perda do DiCE. Não adotamos o método: Exige alterar a perda dentro do
  `dice-ml` (regra do projeto), só vale para o `gradient`, e no próprio artigo a robustez
  medida varia cerca de 0,0003 na grade. Aproveitamos a ideia como métrica. Definição: Para
  cada contrafactual válido, 100 cópias com ruído Normal de desvio 0,05 × desvio-padrão do
  treino em cada atributo contínuo (corte na faixa do treino; categóricos intactos);
  `noise_validity` é a fração de cópias que continuam aprovadas, em média por cliente.
  Também `fragile_frac` (contrafactuais com menos de 95% das cópias aprovadas) e `margin`
  (probabilidade média de aprovação). Pergunta: Restringir atributos empurra os
  contrafactuais para perto da fronteira? É descritiva, vale igual para todas as condições,
  não entra na métrica principal e não será usada para ajustar o detector. Os valores 0,05
  e 100 ficam fixos; não serão escolhidos olhando o resultado.
- **D37. DiCE-Extended nos trabalhos relacionados:** O artigo trata os imutáveis como
  entrada manual e deixa "integrar restrições do domínio" como trabalho futuro, que é o que
  o detector tenta automatizar. Citado em `docs/proposta.md`.

- **D38. Taiwan como nova base de teste:** Escolha do grupo (11/11/2026). Dados idênticos
  aos do artigo de referência, licença CC BY 4.0 e atributos para a auditoria por subgrupo
  (sexo, idade, escolaridade, estado civil). As outras candidatas ficam guardadas em
  `data/candidates/` para testes futuros. Antes de rodar o detector nela: Procurar uma
  segunda lista publicada, fechar as listas e registrar o protocolo (como na D28).

**Resultados**
- Robustez (D36) nas rodadas com filtro da semente 42 (`robustness.json` em cada
  diretório). `noise_validity` / contrafactuais frágeis:
  - German: Original 0,98 / 5%; manual 0,98 / 6%; detector 0,98 / 6%; `age_only` 0,99 / 4%.
  - Adult: Original 0,99 / 8%; manual 0,99 / 7%; detector 0,98 / 11%; `age_only` 0,99 / 8%.
  - COMPAS: Original 0,87 / 42%; manual 0,92 / 32%; detector 0,88 / 42%; `age_only`
    0,90 / 37%.
- Leitura: Restringir atributos não deixa os contrafactuais mais frágeis em nenhuma base
  (diferenças de 1 a 2 pontos entre condições, sem direção consistente). A diferença está
  entre bases: No COMPAS, cerca de 4 em 10 contrafactuais ficam colados na fronteira
  (probabilidade média de 0,55), em todas as condições, o que combina com o modelo fraco
  de lá (AUC 0,73).
- Várias sementes (D33), 5 por base, com filtro (`results/seeds/summary.json`; tabela no
  README). `has_actionable_plausible`, média (desvio):
  - German: Original 62,2 (5,2); manual 100,0 (0,0); detector 88,0 (6,4); detector + fundo
    88,6 (5,0); `age_only` 87,6 (2,8).
  - Adult: Original 62,6 (6,2); manual 94,8 (0,8); detector 71,2 (13,0); detector + fundo
    74,2 (10,9); `age_only` 89,2 (2,8).
  - COMPAS: Original 74,4 (2,4); manual 65,4 (20,5); detector 46,6 (17,4); detector + fundo
    67,0 (17,4); `age_only` 70,8 (13,4).
  - Detector − `age_only`: German +0,4 (melhor em 3 de 5 sementes); Adult −18,0 (pior em 5
    de 5); COMPAS −24,2 (pior em 5 de 5). O resultado central se mantém.
  - Detector − original: German +25,8 (melhor em 5 de 5); Adult +8,6 (melhor em 4 de 5; a
    semente 42 era a pior, 54% contra 63%); COMPAS −27,8 (pior em 5 de 5). A frase do README
    "o detector ainda fica abaixo do DiCE original no Adult" foi corrigida.
  - COMPAS, clientes no teto de chamadas (D32) por semente (manual / detector / detector +
    fundo / `age_only`): 42: 20 / 7 / 4 / 0; 1: 32 / 12 / 16 / 2; 2: 13 / 9 / 5 / 0;
    3: 43 / 26 / 18 / 1; 4: 65 / 61 / 62 / 45. O original não bate no teto. A semente 4
    puxa as médias e os desvios do COMPAS para baixo e para cima.
- Robustez (D36) nas 5 sementes (`robustness.json` em cada diretório de semente), média de
  `noise_validity` / frágeis: German 0,99 / 3% a 4% em todas as condições; Adult 0,98 / 7%
  a 11%; COMPAS original 0,88 / 44%, manual 0,94 / 23%, detector 0,87 / 45%, detector +
  fundo 0,90 / 36%, `age_only` 0,90 / 33%.

**Pendências**
- **Teto de chamadas no COMPAS:** Nas condições com restrição, separar "não existe saída" de
  "a busca não terminou dentro do teto" (a semente 4 tem 45 a 65 clientes no teto).
- **Base nova para teste, candidatas comparadas com os artigos**
  (`scripts/compare_candidates.py`, só estatísticas descritivas; arquivos em
  `data/candidates/`, fora do git; nenhum modelo nem detector rodado nelas):
  - **Lending Club** (github.com/Rohini2505/Lending-Club-Loan-Analysis, `loan.csv` por
    LFS, sha256 429fd8fa..., cópia do Kaggle 2007-2015, sem licença): 887.379 linhas;
    42.535 de 2007 a 2011, 37.725 encerrados, 14,8% inadimplentes. O DiCE relata treino de
    8.133 (cerca de 10.166 no total) e cerca de 20% inadimplentes: Nenhum filtro simples
    reproduz esse recorte (o mais perto, só 60 meses, dá 8.430 e 27%). Sem sexo, raça ou
    idade, e sem lista publicada de imutáveis.
  - **Taiwan, default of credit card clients** (UCI, CC BY 4.0): 30.000 x 23 atributos,
    22,1% inadimplentes, com sexo, idade, escolaridade e estado civil. A cópia de Ustun,
    Spangher e Liu (2019, github.com/ustunb/actionable-recourse, BSD-3) é idêntica ao
    arquivo da UCI, célula a célula. Lista publicada (tabela 1 do apêndice, conferida no
    PDF): Imutáveis estado civil, idade e histórico de atraso; escolaridade só aumenta. A
    versão processada deles (17 atributos derivados) não inclui o sexo.
  - **Give Me Some Credit** (Kaggle 2011; cópias em ustunb/actionable-recourse e
    carla-recourse/cf-data, MIT): 150.000 x 10, 6,7% com problema; 120.269 sem faltantes
    (a versão processada do CARLA tem 115.527). Duas listas publicadas, conferidas nos
    PDFs: Ustun (imutáveis `age` e `NumberOfDependents`) e CARLA (`age`). Só idade como
    atributo protegido; todos os atributos são numéricos.
  - **Lending Club, o que os artigos dizem:** O DiCE (seção 4.3) e o DiCE-Extended (v1 e
    v2) descrevem 2007 a 2011, não 2007 a 2015. O DiCE cita o pré-processamento de JFdarre
    (2015) e Davenport (2015), sem código publicado. A v2 do DiCE-Extended cita como fonte
    o `loans_full_schema` do OpenIntro, que baixamos: 10.000 empréstimos de janeiro a
    março de 2018, 94% ainda em andamento. Não bate com o texto do próprio artigo. Nenhum
    dos dois artigos publica código para o Lending Club.
  - **Os dois tutoriais de 2015 citados pelo DiCE, lidos:** JFdarre (rpubs.com/jfdarre/119147)
    usa 2007 a 2015, tira pontuação FICO abaixo de 660 e fica com os empréstimos "maduros"
    (36 meses emitidos até junho de 2012, 60 meses até junho de 2010; cerca de 46,5 mil);
    inadimplente = "Charged Off"; histórico de crédito = anos entre a primeira linha de
    crédito e a emissão. Davenport (gist kevindavenport/998c9ec12706ab9a2ef0) usa 2013 e
    2014 e prevê a taxa de juros, descartando a situação do empréstimo; `emp_length` vira
    inteiro (sem informação = 0). Nenhum dos dois leva às 10.166 linhas do DiCE: Eles dão
    as transformações dos atributos, não o recorte. O arquivo do Kaggle não tem as colunas
    FICO, então o filtro do JFdarre não pode ser repetido nele.
  - Somas sha256 (início): `lc_repo/loan.csv` 429fd8fa; `lc_openintro/loans_full_schema.csv`
    9c8d2c64; `taiwan_uci/taiwan.zip` 56c885f8; `taiwan_ustun/credit_raw.csv` de869733;
    `gmc_ustun/cs-training.csv` e333eb80; `gmc_carla/raw_givemecredit.csv` 1bd46da4.

## 2026-11-11: Revisão geral do código e dos resultados

**Corrigido**
- **Teto de chamadas penalizava as rodadas com filtro (D34):** As chamadas que o `genetic`
  precisa crescem com a população, que é 10 × o número de contrafactuais pedidos. Com o
  filtro (12 pedidos em vez de 4) o mesmo teto de 50.000 era três vezes mais apertado. No
  COMPAS, clientes que terminam com sucesso usam até 49,8 mil chamadas, então o teto cortava
  buscas que teriam resultado, e não só o laço sem fim (a entrada da D32 dizia o contrário).
  Agora o teto efetivo é `--call-budget` × `--oversample`, e o `summary.json` registra o
  valor em `call_budget.limit`. As rodadas sem filtro e o German Credit não mudam.
- **Leitura do filtro (D35):** O README dizia que o filtro melhora o baseline nas duas
  bases. Pedindo 12 contrafactuais e ficando com os 4 primeiros, sem descartar nada, a
  condição `original` dá 67% no German, 63% no Adult e 73% no COMPAS: Os mesmos números da
  coluna "com filtro". Nessa condição o ganho vem da busca maior, não do descarte.

**Adicionado**
- `model.SingleRowPredictor`: O DiCE chama o modelo uma linha por vez, e 82% do tempo de
  cada chamada era o `ColumnTransformer` do scikit-learn montando a linha. O caminho rápido
  codifica a linha com os parâmetros já ajustados e chama o mesmo classificador. Só é usado
  se `check_single_row_predictor` confirmar, a cada execução, que as probabilidades são
  idênticas bit a bit às do Pipeline em 200 linhas do treino; senão volta ao Pipeline.
  Conferido no German (200 linhas), Adult (2.000) e COMPAS (1.235). A rodada completa do
  German (20 resumos e 20 arquivos de contrafactuais, com e sem filtro) saiu idêntica.
- `tests/test_core.py` (12 testes: Métricas, listas, filtro, teto de chamadas, caminho
  rápido) e `requirements-dev.txt`. Rodar com `python -m pytest`.
- `scripts/aggregate_seeds.py`: Junta as rodadas de várias sementes (D33).

**Alterado**
- `score_features` aceita um `cache` e o `run_baseline.py` reaproveita a previsibilidade e
  o custo por percentil entre `detector` e `detector_bk` (mesmos valores, metade do tempo).

**Resultados**
- COMPAS com filtro, refeito com o teto de 150.000 (D34), antes → depois, clientes com
  saída acionável e plausível: Original 73% → 73%; manual 61% → 80%; detector 58% → 58%;
  detector + fundo 70% → 73%; `age_only` 69% → 72%; `random_k` média 37% → 39%. Clientes
  no teto: Manual 39 → 20; detector 9 → 7; detector + fundo 19 → 4; `age_only` 8 → 0.
  Detector contra `age_only`: 7 / 18 (p = 0,04) → 4 / 18 (p = 0,004). A queda da manual de
  78% para 61% com o filtro era efeito do teto. A posição do detector não muda: Continua
  abaixo do original e do `age_only`.
- Controles do Adult com filtro, refeitos: Nenhum número da métrica principal mudou (um
  sorteio passou de 6 para 5 clientes no teto).
- Tempo: A rodada completa do COMPAS com filtro levou 1h17 com 8 processos.

**Decisões**
- **D33. Plano das várias sementes (registrado antes de rodar):** Sementes 42, 1, 2, 3 e 4.
  A semente controla a divisão treino/teste, o modelo, a amostra de clientes, o detector e
  a geração. Bases: German Credit, Adult e COMPAS. Condições: `original`, `manual`,
  `detector`, `detector_bk` e `age_only` (sem `random_k`, pelo custo). Só com filtro
  (`--oversample 3`), métrica principal `has_actionable_plausible` contra o consenso.
  Detector congelado (D26), sem nenhum ajuste. Saída em `results/seeds/<base>/seed<k>/` e
  resumo em `results/seeds/summary.json`. Relato: Média, desvio e faixa por condição, e a
  diferença do detector para `original` e `age_only` em cada semente. É uma análise
  descritiva de robustez: As bases de teste já foram vistas na semente 42, então isto não é
  uma nova avaliação única, e nenhuma escolha do detector será feita a partir dela.
- **D34. Teto proporcional ao pedido:** Ver "Corrigido". As rodadas com filtro que tinham
  clientes no teto foram refeitas (COMPAS e controles do Adult); os números antigos ficam
  registrados abaixo. O detector não foi alterado.
- **D35. "Com filtro" são dois efeitos:** Busca maior (12 em vez de 4) e descarte dos
  implausíveis. A tabela continua igual, mas o texto passa a separar os dois. O descarte
  pesa onde há muitos implausíveis (Adult `manual` e detector).

**Pendências**
- **Pesos diferentes entre condições:** O detector passa pesos `1/MAD` exatos e as outras
  condições usam o `inverse_mad` do DiCE, arredondado a 2 casas (no German, `credit_amount`
  recebe 0,0 em vez de 0,00095). Medido: Com pesos iguais, os contrafactuais são idênticos
  em 47 de 48 clientes do German e 99 de 100 do Adult, e a métrica principal não muda.
  Mantido como está para os resultados congelados continuarem reproduzíveis.
- A rede do German não converge em 500 iterações (D2, mantida). O `age_only` usa o nome
  `age` direto, o que vale para as três bases atuais.

## 2026-11-11: Controles e avaliação única no COMPAS

**Resultados**
- Controles (D29) no German Credit (`results/baseline/german[-filter3]`) e no Adult
  (`results/dev/adult[-filter3]-controls`; o detector dessas rodadas reproduz os números
  anteriores). Clientes com saída acionável e plausível, sem / com filtro:
  - German: Detector 90% / 94%; `age_only` 79% / 90%; `random_k` média 70% / 74% (faixas
    52–85% / 60–92%).
  - Adult: Detector 41% / 54%; `age_only` 85% / 89%; `random_k` média 32% / 43%.
  - Detector contra `age_only` (McNemar, pares discordantes): German 7/2 (p = 0,18) e 4/2
    (p = 0,69); Adult com filtro 4/39 (p < 0,001).
- COMPAS, rodada única (`run_detector.py --final` e `run_baseline.py --final`, com e sem
  filtro). Detector como ranking: Precisão média 0,68 (`skeleton`), 0,75 (`directed`), 0,89
  (`background`), contra 0,50 do aleatório. Como restrição, sem / com filtro: Original 41% /
  73%; manual 78% / 61%; detector 44% / 58%; detector + fundo 75% / 70%; `age_only` 71% /
  69%; `random_k` média 38% / 37%.

**Leitura**
- O ganho do detector no German Credit vem principalmente de fixar a idade: O único
  sorteio que fixa a idade é o melhor, e a diferença para o `age_only` não é significativa.
- No COMPAS, o detector fixa `priors_count`, a principal alavanca do modelo, e fica perto do
  original. Muitos clientes atingem o teto de chamadas (D32) nas condições mais
  restritivas, que contam como sem contrafactual.
- O `detector_bk` foi a melhor variante no COMPAS, mas a configuração congelada (D26) é
  mantida: Trocar depois de ver o resultado invalidaria a avaliação.

## 2026-11-11: Acompanhamento do progresso das rodadas

**Adicionado**
- `run_baseline.py` grava `progress.json` no diretório de saída a cada cliente concluído
  (condição atual, clientes feitos, cliente mais lento, clientes no teto de chamadas, PID).
  O arquivo não é versionado.
- `scripts/progress.py`: Lê os `progress.json` e mostra porcentagem, tempo restante
  estimado e avisos de processo encerrado ou de nenhum cliente concluído há mais de 15
  minutos. `--watch N` atualiza a cada N segundos.

**Alterado**
- `explain.generate` recebe os clientes do joblib na ordem em que terminam
  (`return_as="generator_unordered"`) e os devolve ao lugar pelo índice, para o progresso
  contar cada cliente na hora. O resultado não muda: Um teste no German Credit deu
  contrafactuais idênticos byte a byte. O `per_person.csv` ganha `client_seconds`.
- As rodadas do COMPAS e dos controles do Adult foram reiniciadas com esse código, cerca de
  35 minutos após o início, para serem acompanhadas (cada cliente tem semente fixa, então
  reiniciar não muda o resultado).

## 2026-11-11: Teto de chamadas ao modelo por cliente (D32)

**Corrigido**
- Rodadas travadas no COMPAS e nos controles do Adult: Quatro processos ficaram de 3 a 10
  horas presos em 3 clientes cada. A causa está no DiCE 0.12 (`dice_genetic.py`,
  `do_random_init`): Quando a inicialização pela árvore KD não completa a população, o
  `genetic` sorteia candidatos na região permitida até achar um número fixo que mude a
  decisão do modelo, sem limite de tentativas. Se as restrições fecham demais a região
  (`random_k`, `detector_bk` no COMPAS, que tem só 9 atributos), o laço não termina e o
  DiCE não levanta erro. Os resultados dessas quatro rodadas não foram gravados e foram
  descartados; nenhum resultado do baseline do COMPAS tinha sido visto.
- `summary.json` passa a ser gravado ao fim de cada condição, para um travamento não
  apagar as condições já concluídas.

**Adicionado**
- `explain.BudgetedModel`: Envolve o classificador passado ao DiCE e conta as chamadas a
  `predict`/`predict_proba` (o DiCE continua sem modificação). Acima do teto, o cliente
  conta como "sem contrafactual", igual a quando o DiCE levanta erro.
- `--call-budget` em `run_baseline.py` (padrão 50.000; 0 desliga). O resumo de cada
  condição traz `call_budget` (clientes que atingiram o teto, máximo e mediana de
  chamadas), e o `per_person.csv` traz `model_calls` e `budget_exceeded`.

**Decisões**
- **D32. Teto por número de chamadas, não por tempo:** Um limite de tempo dependeria da
  carga da máquina, e o resultado deixaria de ser reprodutível. Um cliente normal faz
  cerca de 20 chamadas (o laço genético avalia a população em lote); o máximo observado
  no German Credit foi 1.015. O teto de 50.000 fica 50 vezes acima disso e só pega o laço
  de sorteio. Vale igual para todas as condições. Não se aplica ao backend PyTorch.
- **Verificação:** O German Credit foi rodado de novo inteiro (10 condições, com e sem
  filtro) com o teto. Nenhum cliente o atingiu, os 20 resumos são idênticos aos
  publicados e os 20 arquivos de contrafactuais são idênticos byte a byte. Os resumos
  publicados ganharam só o campo `call_budget`.
- **COMPAS:** Rodar de novo após a correção não é calibrar o detector: Nada nele mudou, e
  o baseline do COMPAS ainda não tinha sido visto. A avaliação do detector
  (`run_detector.py --final`) não usa o DiCE e não foi refeita.

## 2026-11-10: Backend PyTorch com o método gradient (código, validação pendente)

**Adicionado**
- `src/diceproj/model_torch.py`: Rede do artigo (1 camada oculta, 20 neurônios, saída
  sigmoide) em PyTorch, treinada na codificação do DiCE (one-hot e min-max do
  `data_interface`), e `TorchClassifier`, com `predict`/`predict_proba` sobre DataFrames
  brutos, para métricas e filtro funcionarem igual nos dois backends.
- `--backend torch` em `run_baseline.py`: Usa o método `gradient` do DiCE, com os
  hiperparâmetros padrão do artigo (proximidade 0,5, diversidade 1,0) e o pós-processamento
  de esparsidade. Os resultados vão para `results/baseline/<base>[-filterN]-torch/`.
- `requirements-torch.txt` (opcional, versão só para CPU).

**Corrigido (antes de afetar resultados)**
- O `DicePyTorch` grava o `permitted_range` no `data_interface` compartilhado, o que
  vazaria a faixa de idade de um cliente para os seguintes. No backend PyTorch, cada
  cliente usa uma cópia do explainer. O `genetic` não tem esse problema (o
  `get_features_range` só lê), então os resultados anteriores não são afetados.
- O `DicePyTorch` exige faixa para todos os contínuos no `permitted_range` (dava
  `KeyError: 'duration'`). As faixas padrão são completadas antes de sobrepor as do
  cliente.

**Verificações (só com poucos clientes; nenhum resultado novo)**
- Rede: AUC no teste de 0,90 no Adult (scikit-learn: 0,905) e 0,74 no German Credit
  (scikit-learn: 0,75).
- German Credit, condição `manual` (3 clientes): A idade nunca diminui, o sexo fica fixo
  e os outros contínuos continuam livres.
- Execução em paralelo idêntica à sequencial.
- Filtro de plausibilidade funcionando com o `gradient` (4 clientes do Adult em 25 s).

**Decisões**
- **D30. PyTorch só na CPU:** A RTX 5080 está visível no WSL, mas não ajuda. O DiCE não
  move tensores para a GPU no backend PyTorch, e a rede tem cerca de 1.200 pesos. O ganho
  de tempo vem de gerar clientes em paralelo nos núcleos da CPU.
- **D31 (pendente). Rodada com o gradient:** Antes de rodar as bases de teste com o
  `gradient`, registrar o plano (condições, filtro e sementes), como no COMPAS. O detector
  continua congelado (D26); só muda o método de busca.

## 2026-11-10: Condições de controle

**Adicionado**
- Condições `age_only` e `random_k` em `run_baseline.py` (D29). `random_k` gera uma
  condição por semente (`random_k_s0` a `random_k_s4`).
- `run_baseline.py` mescla as condições novas no `summary.json` existente quando a
  configuração é a mesma (antes, rodar um subconjunto de condições sobrescrevia o resumo).

**Decisões**
- **D29. Controles para separar "detectar" de "restringir":** `age_only` fixa só a idade.
  `random_k` fixa o mesmo número de atributos que o detector, sorteados uniformemente,
  com 5 sementes. Os controles são só de avaliação e não mudam o detector congelado.
  *Transparência:* No German Credit, eles foram adicionados depois de ver o resultado do
  detector. No COMPAS, entram desde a rodada única.

## 2026-11-10: Avaliação final no German Credit (base de teste)

Rodada única com o detector congelado (D26, commit `5d527a0`):
`run_detector.py --dataset german --final`, `run_baseline.py --dataset german --final`
e o mesmo com `--oversample 3`.

**Resultados**
- **Detector como ranking (fraco):** Fixa `credit_history`, `credit_amount`,
  `employment_since`, `property`, `age`, `housing` e `job`. Contra o consenso, acerta só
  `age` (precisão 1/7, recall 1/3). Precisão média de 0,23, contra 0,15 de uma ordem
  aleatória. `personal_status_sex` fica em 15º lugar e `foreign_worker` em 12º. A variante
  com fundo (especialista) fica em 0,41.
- **Detector como restrição (forte), clientes com saída acionável e plausível
  (consenso):**

  | Condição | Sem filtro | Com filtro |
  |---|---|---|
  | Original | 46% | 67% |
  | Manual (consenso) | 100% | 100% |
  | **Detector** | **90%** | **94%** |
  | Detector + fundo | 75% | 90% |

  O detector também melhora a proximidade contínua (0,36 contra 0,86) e a esparsidade
  (4,3 contra 8,6 atributos alterados).
- **Por que melhora sem detectar os imutáveis:** Dois efeitos. (1) Ele fixa `age`, e o
  DiCE original muda a idade de 100% dos clientes, muitas vezes para menos. (2) Ao fixar 7
  atributos, cada contrafactual muda menos atributos, e cresce a chance de que pelo menos
  um dos 4 não mexa no sexo. O sexo continua sendo alterado em algum contrafactual para
  75% dos clientes, como no original. A melhora vem da restrição da busca e da idade,
  não da identificação de `personal_status_sex` e `foreign_worker`.
- **Contraste com o Adult:** No desenvolvimento, o mesmo detector piorava o DiCE (54%
  contra 63%). O efeito no DiCE depende da base, o que reforça a necessidade de uma
  segunda base de teste (COMPAS).

**Pendências**
- **Condições de controle (proposta):** Para separar "detectar" de "restringir", faltam
  controles. Por exemplo, fixar 7 atributos sorteados (várias sementes) e fixar só a
  idade. Se o controle aleatório chegar perto de 90%, a contribuição do detector é a
  restrição em si, não a escolha dos atributos. Os controles são só de avaliação (não
  mudam o detector congelado) e devem entrar no COMPAS desde a rodada única.

## 2026-11-10: Detector congelado e COMPAS como base de teste

**Adicionado**
- Base **COMPAS** (`src/diceproj/datasets/compas.py`), segunda base de teste (D24
  confirmada). Os dados não são versionados (ver D27). Atributos: `age`, `sex`, `race`,
  `juv_fel_count`, `juv_misd_count`, `juv_other_count`, `priors_count` e
  `c_charge_degree`; 6.172 linhas após os filtros da ProPublica.
- Listas do COMPAS em `reference.py`: CARLA (apêndice, p. 21: age, sex, race; a tabela 3
  diz só "Sex, Race") e Ensemble (tabela 2, p. 8: age, sex, race, charge-degree).
- Opção `--components` em `run_baseline.py` e `run_detector.py`, e escolha automática do
  limiar pela regra de D18 (`best_f1_threshold` em `evaluation.json`).
- `FROZEN` em `src/diceproj/detector/__init__.py`, com a configuração congelada.

**Alterado**
- Padrões dos scripts passam para a configuração congelada: `--threshold 0.6` e
  `--weight-scale 0`. O filtro continua opcional (`--oversample 3`), e os dois resultados
  são reportados.
- `german` e `compas` são bases de teste: Os scripts exigem `--final` para rodar o
  detector nelas.

**Resultados (Adult, desenvolvimento)**
- **Iteração do R² (D25), última iteração combinada:** A versão 3, sem R², ordena pior
  (precisão média contra o consenso de 0,56, contra 0,70 da v2). Com o limiar da regra
  D18 (0,65), ela fixa `occupation`, `race` e `sex` e chega a 43% de clientes com saída
  acionável e plausível, abaixo do original com filtro (63%). A v3 com conhecimento de
  fundo chega a 79%, mas usa especialista e não conta para a regra. Resultados em
  `results/dev/detector_v3_adult/` e `results/dev/adult-filter3_v3*`.

**Decisões**
- **D24 (confirmada). COMPAS como segunda base de teste.**
- **D25. Hipótese do R² como última iteração:** Regra combinada antes de rodar: Se o
  detector sem R² superasse o original com filtro no Adult (63%), essa versão seria
  congelada; senão, congelaríamos a versão atual. Ele não superou.
- **D26. Detector congelado:** v2, com pontuação causal `skeleton`, as três pontuações
  (causal, R² e custo por percentil), limiar 0,6, sem peso extra nos contínuos e filtro de
  plausibilidade com fator 3. No Adult (desenvolvimento), ele fica abaixo do DiCE original
  com filtro (54% contra 63%). O congelamento foi registrado em commit antes de qualquer
  execução do detector nas bases de teste.
- **D27. Dados do COMPAS fora do git:** O repositório da ProPublica não tem licença, e o
  arquivo traz nome e data de nascimento de pessoas reais. O loader baixa de um commit
  fixo (`c062fbb`) e confere o SHA-256. `data/raw/compas/` está no `.gitignore`.

- **D28. Listas do COMPAS fechadas antes da avaliação:** Procurei mais listas no MACE
  (Karimi et al., arXiv 1905.11190v5), no próprio artigo do DiCE (1905.07697v2) e no AReS
  (Rawal e Lakkaraju, 2009.07165v3). Nenhum define uma lista explícita para o COMPAS (o
  MACE descreve o mecanismo e dá a idade como exemplo). O COMPAS fica com duas listas,
  CARLA e Ensemble, e o consenso vira a união das duas (`age`, `sex`, `race`,
  `c_charge_degree`). Os resultados são reportados contra cada lista e contra o consenso.
  Registrado antes de qualquer resultado do COMPAS.

## 2026-11-10: Filtro de plausibilidade e geração em paralelo

**Adicionado**
- Filtro de plausibilidade (D22): `--oversample N` em `run_baseline.py` pede ao DiCE
  `k × N` contrafactuais por cliente, descarta os implausíveis e fica com os `k`
  primeiros. Vale para todas as condições. Os resultados vão para
  `results/baseline/<base>-filter<N>/`.
- `src/diceproj/plausibility.py` com a classe `PairPlausibility` (antes em `metrics.py`).
- Métrica `has_actionable_plausible`: Clientes com ao menos uma saída acionável **e**
  plausível (D23).
- Geração em paralelo: `--jobs` (padrão: todos os núcleos). Cada cliente fixa as próprias
  sementes, então o resultado é idêntico ao sequencial (verificado com 16 clientes do
  German Credit). Com o filtro, a geração sem paralelismo ficava cerca de 12 vezes mais
  lenta.

**Resultados**
- Clientes com saída acionável e plausível (consenso), sem filtro → com filtro (fator 3):
  - German Credit: Original 46% → 67%; manual 100% → 100%.
  - Adult: Original 61% → 63%; manual 88% → 96%; detector (limiar 0,6) 54% com filtro;
    detector + fundo (limiar 0,6) 70% com filtro. Experimento de desenvolvimento com o
    detector no limiar 0,7 e filtro: 36%.
- **O filtro ajuda o baseline, mas o detector continua abaixo do original no Adult**
  (54% contra 63%). Com o detector, o DiCE só encontra contrafactuais plausíveis para 54%
  dos clientes. Verificado caso a caso: O DiCE gera os candidatos, mas todos são
  implausíveis. Com `relationship` fixo, ele muda `marital_status` sozinho ("Married +
  Not-in-family"); com `occupation` fixa, muda `education` ou `workclass` de forma
  incompatível. Fixar atributos acoplados bloqueia os caminhos coerentes.
- Tempo com filtro e paralelismo (16 núcleos): German Credit cerca de 5 minutos; Adult
  com as 4 condições cerca de 27 minutos.

**Decisões**
- **D22 (decide a pendência dos atributos acoplados). Filtro de plausibilidade:** Em vez
  de mudar o que é fixado, os contrafactuais implausíveis são descartados depois da
  geração. O filtro usa só os dados (pares de categorias raros no treino), não modifica o
  DiCE e é aplicado igualmente em todas as condições, para a comparação continuar justa.
  A extensão do projeto passa a ser "detector + filtro", e as duas partes são avaliadas
  separadamente. Fator padrão: 3 (12 contrafactuais gerados para ficar com 4).
- **D23. Métrica principal com o filtro:** Como o filtro usa a mesma regra da métrica de
  plausibilidade, a implausibilidade das condições filtradas é 0% por construção e não
  prova nada. A métrica principal passa a ser `has_actionable_plausible`, que vale igual
  com e sem filtro e mostra o custo do filtro (clientes que ficam sem nenhuma saída).
  *Pendência:* Uma medida de plausibilidade independente do filtro (por exemplo,
  distância ao vizinho mais próximo no treino) fortaleceria a avaliação.
- **D24 (proposta). COMPAS como segunda base de teste:** Como as escolhas do detector
  estão sendo feitas no Adult, o German Credit é hoje a única base que não vimos. O COMPAS
  seria uma segunda base de teste, nunca olhada antes da avaliação final. Já há listas
  publicadas para ele nos PDFs conferidos (CARLA: age, sex, race; Ensemble: age, sex,
  race, charge-degree). O detector não usa o rótulo, então o teste relevante é em bases
  diferentes, não em rótulos diferentes da mesma base.

## 2026-11-10: Ajustes do detector no Adult e métrica de plausibilidade

**Corrigido**
- O padrão de `--n` em `run_baseline.py` era 50, e o protocolo usa 100. Uma rodada do
  Adult e os primeiros experimentos de desenvolvimento rodaram com 50 clientes por
  engano. O padrão agora é 100, e o Adult foi rodado de novo. O German Credit não muda,
  porque só tem 48 negados.

**Adicionado**
- Opção `--weight-scale` em `run_baseline.py` (peso dos contínuos no detector).
- Métrica `implausible_frac` (D21) e a classe `PairPlausibility` em `metrics.py`.
- Experimentos de desenvolvimento em `results/dev/` (só Adult, D11).

**Resultados (Adult, desenvolvimento)**
- **Limiar:** Contra o consenso, 0,6 é o melhor ponto da curva (precisão 0,6, recall 1,0).
  O detector fixa `age`, `occupation`, `relationship`, `race` e `sex`, e 100% dos clientes
  têm saída acionável (original 63%), com validade 0,93. Mas 58% dos clientes recebem
  mudança em `capital_gain` e 59% em `native_country`. Comando:
  `run_baseline.py --dataset adult --conditions detector --threshold 0.6 --weight-scale 0
  --out results/dev/adult_t0.6_w0`.
- **Pesos:** Com o limiar 0,6, `--weight-scale 2` e `0` deram praticamente o mesmo resultado
  (validade 0,92 e 0,90; `capital_gain` alterado para 54% e 52% dos clientes). Essa
  comparação rodou com 50 clientes (ver "Corrigido"). Os saltos em `capital_gain` vêm dos
  atributos fixados, não dos pesos.
- **Incoerência na condição manual:** O consenso fixa `sex`, mas deixa `relationship`
  livre, e o DiCE muda o sexo por esse caminho: 22% dos contrafactuais da condição manual
  são "Male + Wife" ou "Female + Husband" (38% dos clientes). O "teto" de 100% da condição
  manual é, em parte, ilusório. O detector fixa `relationship` porque ele é muito
  previsível a partir dos outros atributos, e nesse ponto está mais certo que as listas.
- **Atributos acoplados:** Fixar um atributo empurra a mudança para o atributo ligado a
  ele. Com o detector a 0,6, `relationship` fixo leva a "Married-civ-spouse +
  Not-in-family" (via `marital_status`), e aparecem trocas de `native_country` para países
  raros e de `education` sem a `occupation` correspondente.
- **Plausibilidade (D21), fração de contrafactuais implausíveis:** German Credit: Original
  20%, manual 14%. Adult: Original 11%, manual 31%, detector (0,7) 59%, detector + fundo
  16%, detector (0,6) 82%. Ou seja, as restrições, sejam elas da lista ou do detector,
  aumentam a implausibilidade no Adult.

**Decisões**
- **D18 (provisória). Limiar 0,6:** Escolhido no Adult pela curva contra o consenso. Só
  vale como congelado depois da decisão sobre os atributos acoplados.
- **D19 (provisória). Sem peso extra nos contínuos:** Como o peso não muda o resultado, a
  versão congelada deve usar `weight_scale=0` (o `inverse_mad` padrão do DiCE), que é mais
  simples. A ideia da proposta ("peso proporcional à dificuldade") não teve efeito
  mensurável no método `genetic`.
- **D20. "Só aumenta" não é inferido:** Com dados transversais, nada nos dados indica a
  direção em que um atributo pode mudar. O grafo diz quem influencia quem, não que a
  idade só cresce. Usar a idade como "relógio" exigiria saber qual atributo é a idade
  (conhecimento de especialista). Fica como limitação do método, comparada à literatura
  que usa dados longitudinais (Asemota e Hooker; DDAR).
- **D21. Métrica de plausibilidade:** Um contrafactual é implausível se cria um par de
  valores categóricos com frequência abaixo de 0,1% no treino que a pessoa original não
  tinha. Calculada só com os dados, nas duas bases e em todas as condições.

**Pendências**
- **Atributos acoplados (aguardando o grupo):** Como tratar atributos que andam juntos
  antes de congelar o detector. Opções: (a) Congelar o limiar 0,6 como está e reportar a
  implausibilidade; (b) Fixar em grupo, ou seja, ao fixar um atributo, fixar também os
  muito ligados a ele no grafo, com o risco de sobrar ainda menos alavancas; (c) Filtro de
  plausibilidade: Gerar mais contrafactuais e descartar os implausíveis, usando só os
  dados, sem modificar o DiCE, e aplicar o filtro em todas as condições para a comparação
  continuar justa.

## 2026-11-10: Padrão-ouro com painel de listas publicadas

**Adicionado**
- Painel de listas em `reference.py`, cada uma conferida no PDF (versão do arXiv,
  página e trecho literal no comentário):
  - German Credit: C-DiCE; CE-OCL (Maragno, Röber e Birbil, 2022, tabela 4, p. 15);
    Ensemble (Stępka, Lango e Stefanowski, 2024, tabela 2, p. 8); ElliCE (Turbal,
    Voitsitska e Semenova, 2026, apêndice B.7.1, p. 26).
  - Adult: C-DiCE; CARLA (Pawelczyk et al., 2021, tabela 3, p. 8); Ensemble (Stępka
    et al., 2024, tabela 2, p. 8); MCCE (Redelmeier et al., 2021, p. 10).
- Lista `consensus` por base, calculada pela função `consensus`.

**Alterado**
- `run_baseline.py` usa `consensus` como lista padrão (`--reference`). A acionabilidade
  é medida também contra cada lista do painel.

**Resultados**
- German Credit, consenso: `personal_status_sex` e `foreign_worker` imutáveis e `age` só
  aumenta. É idêntico à lista provisória que o grupo tinha escrito, então os números
  principais do German Credit não mudam.
- Adult, consenso: `age`, `race` e `sex` imutáveis. Difere da provisória, em que
  `native_country` era imutável e `age` só aumentava.
- Acionabilidade do DiCE original no German Credit, conforme a lista (contrafactuais /
  clientes): Consenso 18% / 46%; C-DiCE 35% / 71%; CE-OCL 5% / 12%; Ensemble 93% / 100%;
  ElliCE 3% / 10%. A divergência entre listas muda o resultado de 3% a 93%.
- Adult com o consenso (todas as condições rodadas de novo, 28 minutos): Original 46% /
  63%, manual 100% / 100%, detector 41% / 50%, detector + fundo 44% / 61%. Com a idade
  imutável, aparece viés também por sexo (mulheres 45%, homens 75%) e idade (menores de
  25 anos, 28%).
- Detector no Adult, precisão média contra o consenso (aleatório 0,25): `skeleton` 0,70,
  `background` 0,53, `directed` 0,26. O `skeleton` fica à frente do `background` no
  consenso, e o `background` só ganha nas listas que incluem `native_country`.

**Decisões**
- **D16. Regra do consenso:** Entra um atributo marcado (imutável ou "só aumenta") por pelo
  menos metade das listas publicadas. O tipo é o da maioria das listas que o marcam; no
  empate, "só aumenta". A lista `provisional` do grupo não vota.
- **D17. Ressalvas registradas, sem tirar listas do painel:** O ElliCE fixa os atributos
  num exemplo ilustrativo ("other features of choice"). O MCCE segue o código do CARLA e
  não é independente dele. O C-DiCE só julgou 8 atributos por base. O CARLA binariza os
  categóricos do Adult. Essas ressalvas vão para o relatório. Tirar listas agora, depois
  de ver o resultado do consenso, seria escolher o gabarito.
- **Achado para o relatório:** As listas divergem bastante. No German Credit, o CE-OCL
  fixa até `purpose` (finalidade do crédito), e o C-DiCE não fixa nada. No Adult, a
  idade é imutável para três listas e "só aumenta" para o C-DiCE.

**Decisões (decisão sobre o padrão-ouro)**
- **D15 (decide D14). Painel de listas publicadas:** O padrão-ouro passa a ser um painel
  com várias listas de restrições publicadas para o German Credit e o Adult, cada uma
  conferida no PDF e registrada em `reference.py` com fonte e página. O detector é
  avaliado contra cada lista e contra o consenso, e a divergência entre listas vira
  resultado. O C-DiCE é uma das listas. Uma lista do próprio grupo (cada membro marca os
  atributos separadamente, com medida de concordância) pode entrar depois, como
  complemento, informando no relatório que o grupo já tinha visto a saída do detector.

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
- **D14 (decidida em D15). Padrão-ouro:** A proposta previa usar o C-DiCE como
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
- ~~Decidir o padrão-ouro (D14).~~ Decidido em D15.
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
