# Lista do grupo (D15)

Cada membro do grupo marca, sozinho e sem conversar com os outros antes, quais atributos
de cada base uma pessoa negada **não pode ou não deveria ser orientada a mudar**. Depois
juntamos as três marcações, medimos a concordância e a lista do grupo vira mais uma
entrada do painel em `src/diceproj/reference.py`.

## Como preencher

1. Copie `modelo.csv` para `docs/lista_grupo/<suas iniciais>.csv` (ex.: `mb.csv`).
2. Preencha a coluna `marcacao` de **todas** as linhas com um destes valores:
   - `imutavel`: A pessoa não consegue mudar, ou não seria ético recomendar a mudança
     (ex.: sexo, raça).
   - `so_aumenta`: Pode mudar, mas só para cima (ex.: idade, escolaridade concluída).
   - `mutavel`: A pessoa consegue mudar nos dois sentidos, mesmo que com custo.
3. Use `comentario` para dúvidas ou justificativas curtas. Elas entram no relatório.
4. Não olhe a marcação dos colegas nem as listas de `reference.py` antes de terminar.

## Perguntas para guiar

- **Horizonte:** Pense em uma recomendação para os próximos meses ou poucos anos.
- **Ética:** Mesmo que seja possível mudar (ex.: estado civil), faz sentido um banco
  recomendar isso? Se não, marque `imutavel` e explique no comentário.
- **Histórico (Taiwan, e `credit_history` no German):** O passado não muda. Um atributo que
  descreve meses que já passaram é `imutavel`, mesmo que o comportamento futuro possa
  mudar.

## Cuidados que vão para o relatório

- **German, Adult e COMPAS:** O grupo já viu o que o detector escolhe nessas bases, então a
  lista delas não é cega. Isso precisa constar no relatório.
- **Taiwan:** Ninguém rodou o detector nela. É a única base em que a lista do grupo é
  independente da saída do detector; por isso vale preencher antes de qualquer rodada.

## Depois de preencher

```
python scripts/group_agreement.py
```

Mostra, por base, a concordância (kappa de Fleiss), os atributos em que houve
divergência e a lista da maioria no formato de `reference.py`. A lista só entra em
`reference.py` depois que o grupo conferir as divergências.
