# Relatório final (IEEE, conferência)

- `relatorio.tex`: Rascunho com a classe `IEEEtran` (modo `conference`), em português.
  Trechos em vermelho marcados "PENDENTE" dependem do grupo (D39) ou de conferência.
- `template/`: Template oficial do IEEE (https://www.ieee.org/conferences/publishing/templates),
  só como referência: `conference-latex-template.zip` (versão de 27/06/2024) e
  `IEEEtranBST2.zip`. As pastas extraídas ficam fora do git. O `IEEEtran.cls` do template é
  o mesmo do TeX Live (V1.8b), e o preâmbulo de `relatorio.tex` segue o do template.
- O PDF não é versionado: Compilar ou usar o Overleaf.
- Números: Vêm do `README.md` e do `CHANGELOG.md`; cada tabela cita a decisão (D33, D31,
  D40, D41). Mudou um resultado, mudar aqui também.

Compilar (requer `latexmk`, `texlive-publishers` e `texlive-lang-portuguese`):

```
cd docs/relatorio && latexmk -pdf relatorio.tex          # com apêndice
latexmk -pdf -jobname=relatorio-sem-apendice \
  -usepretex='\def\semapendice{}' relatorio.tex           # sem apêndice
```

As duas versões saem da mesma fonte (`\apx{com}{sem}` no texto), para o grupo escolher.

Ou subir `relatorio.tex` no Overleaf, que já tem o `IEEEtran`.
