# Lista do grupo (D15)

Cada membro do grupo marca, sozinho e sem conversar com os outros antes, quais atributos
de cada base uma pessoa negada **não pode ou não deveria ser orientada a mudar**. Depois
juntamos as três marcações, medimos a concordância e a lista do grupo vira mais uma
entrada do painel em `src/diceproj/reference.py`.

## Como preencher

1. Copie `modelo.csv` para `docs/lista_grupo/<suas iniciais>.csv` (ex.: `mb.csv`).
2. Preencha a coluna `marcacao` de **todas** as linhas com um destes valores (com ou sem
   acento):
   - `imutavel`: A pessoa não consegue mudar, ou não seria ético recomendar a mudança
     (ex.: sexo, raça).
   - `so_aumenta`: Pode mudar, mas só para cima (ex.: idade, escolaridade concluída).
   - `mutavel`: A pessoa consegue mudar nos dois sentidos, mesmo que com custo.
3. Use `comentario` para dúvidas ou justificativas curtas. Elas entram no relatório.
4. Não olhe a marcação dos colegas, as listas de `reference.py` nem o
   `docs/protocolo_taiwan.md` (que cita uma lista publicada) antes de terminar.

## Perguntas para guiar

- **Horizonte:** Pense em uma recomendação para os próximos meses ou poucos anos.
- **Ética:** Mesmo que seja possível mudar (ex.: estado civil), faz sentido um banco
  recomendar isso? Se não, marque `imutavel` e explique no comentário.
- **Histórico:** Seguir o critério combinado abaixo.

## Critério combinado para atributos de histórico

Combinado antes do preenchimento (14/11/2026). A recomendação **pode pedir para o cliente
esperar**: Ele pode mudar o comportamento daqui para frente, mas não o que já fez. Antes de
marcar um atributo que descreve o passado, decida de qual tipo ele é:

| Tipo | O que é | Exemplo genérico | Marcação |
|---|---|---|---|
| Passado encerrado | Período que já terminou e não volta | Multas recebidas antes dos 18 anos, para um adulto | `imutavel` |
| Acumulado | Contagem de toda a vida, que só cresce | Total de multas já recebidas | `imutavel` (ter menos não é uma saída possível) |
| Janela móvel | Últimos meses; os antigos saem e entram novos | Atrasos nos últimos 3 meses | `mutavel`, com o comentário "janela móvel" |

Casos mistos (parte do valor pode melhorar com o tempo, parte não): Marque como achar mais
correto e explique no comentário. Os exemplos acima são de propósito de fora das bases, para
que cada um classifique os atributos reais sozinho.

## Cuidados que vão para o relatório

- **Cegueira (corrigido em 19/11/2026, D51):** Os três membros preencheram as listas sem
  conhecer quais atributos o detector fixava, em nenhuma das bases. A lista é cega nas quatro.
- **German, Adult e COMPAS:** A referência principal, definida antes, continua o consenso
  publicado; a lista do grupo é uma avaliação adicional.
- **Taiwan:** A lista do grupo é a referência principal (D44).

## Situação (17/11/2026)

As três listas estão preenchidas (`af.csv`, `mb.csv`, `rgc.csv`). A maioria está em
`reference.py` como `group` (D44).

## Depois de preencher

```
python scripts/group_agreement.py
```

Mostra, por base, a concordância (kappa de Fleiss), os atributos em que houve
divergência e a lista da maioria no formato de `reference.py`. A lista só entra em
`reference.py` depois que o grupo conferir as divergências.
