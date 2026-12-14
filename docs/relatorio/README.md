# Artigo (IEEE, conferência)

- `relatorio.tex`: Artigo com a classe `IEEEtran` (modo `conference`), em português, até 9
  páginas. `relatorio.pdf` é a versão compilada.
- `figuras/`: Figuras do artigo, geradas por `scripts/article_figures.py`.
- `template/`: Template oficial do IEEE (https://www.ieee.org/conferences/publishing/templates),
  só como referência: `conference-latex-template.zip` (versão de 27/06/2024) e
  `IEEEtranBST2.zip`.
- Números: Vêm dos `summary.json` em `results/` e dos scripts em `scripts/`. O comentário no
  início do `.tex` diz a origem de cada tabela.

Compilar (requer `latexmk`, `texlive-publishers` e `texlive-lang-portuguese`):

```
cd docs/relatorio && latexmk -pdf relatorio.tex
```

Ou subir `relatorio.tex` e `figuras/` no Overleaf, que já tem o `IEEEtran`.
