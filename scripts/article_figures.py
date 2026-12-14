"""Figuras da versão longa do artigo, a partir de resultados já gravados (D61).

- `grafos.pdf`: Esqueleto do PC na semente 42 das quatro bases (Taiwan: Aproximação até a
  profundidade 5, D58). Quadrado: Categórico; círculo: Contínuo; preenchido: Atributo da
  lista principal (Taiwan: Janela móvel); tamanho: Número de ligações.
- `custo.pdf`: Custo por percentil de cada atributo, por base e tipo, nas 5 sementes.

Saída em `docs/relatorio/figuras/`. Uso: python scripts/article_figures.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
import networkx as nx  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diceproj.datasets import get_dataset  # noqa: E402
from diceproj.reference import REFERENCES  # noqa: E402  (só avaliação)

OUT = ROOT / "docs" / "relatorio" / "figuras"
BASES = {"adult": ("Adult", "consensus"), "german": ("German Credit", "consensus"),
         "compas": ("COMPAS", "consensus"), "taiwan": ("Taiwan (aprox.)", "group_window")}
SEEDS = [42, 1, 2, 3, 4]
for _d in ("/usr/share/texmf/fonts/opentype/public/tex-gyre", "/usr/share/fonts/truetype/liberation"):
    for _f in Path(_d).glob("*.[ot]tf") if Path(_d).is_dir() else []:
        font_manager.fontManager.addfont(str(_f))
# Fonte do texto do artigo (Times): Liberation Serif, com as mesmas medidas.
plt.rcParams.update({"font.size": 7, "font.family": "serif",
                     "font.serif": ["Liberation Serif", "Nimbus Roman", "TeX Gyre Termes",
                                    "Times New Roman", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "pdf.fonttype": 42,
                     "axes.unicode_minus": False, "axes.formatter.use_locale": False})


def positives(base: str, lst: str) -> set[str]:
    ref = REFERENCES[base][lst]
    return set(ref["immutable"]) | set(ref.get("increase_only", []))


def graphs() -> None:
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 6.2))
    for ax, (base, (title, lst)) in zip(axes.flat, BASES.items()):
        ds = get_dataset(base)
        edges = json.loads((ROOT / "results" / "graphs" / f"{base}_seed42.json").read_text())
        g = nx.Graph()
        g.add_nodes_from(ds.features)
        g.add_edges_from(map(tuple, edges["edges"]["skeleton"]))
        # Atributos ligados no centro; isolados numa linha embaixo.
        linked = g.subgraph([f for f in g if g.degree(f) > 0])
        pos = nx.kamada_kawai_layout(linked) if len(linked) else {}
        iso = [f for f in g if g.degree(f) == 0]
        for k, f in enumerate(iso):
            pos[f] = (-1 + 2 * (k + 0.5) / len(iso), -1.35)
        pos_set = positives(base, lst)
        nx.draw_networkx_edges(g, pos, ax=ax, edge_color="0.75", width=0.5)
        for shape, keep in (("s", lambda f: f not in ds.continuous), ("o", lambda f: f in ds.continuous)):
            nodes = [f for f in g if keep(f)]
            nx.draw_networkx_nodes(
                g, pos, nodelist=nodes, ax=ax, node_shape=shape,
                node_size=[25 + 9 * g.degree(f) for f in nodes],
                node_color=["0.15" if f in pos_set else "white" for f in nodes],
                edgecolors="0.15", linewidths=0.6)
        labels = {f: f.removesuffix("_count").replace("_", " ") for f in g}
        nx.draw_networkx_labels(g, {k: (x, y + 0.11) for k, (x, y) in pos.items()}, labels,
                                ax=ax, font_size=4.5, font_family="serif")
        ax.set_ylim(-1.55, 1.3)
        ax.set_title(f"{title}: {g.number_of_edges()} ligações", fontsize=7)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(OUT / "grafos.pdf", bbox_inches="tight", pad_inches=0.02)


def cost() -> None:
    fig, ax = plt.subplots(figsize=(3.4, 1.9))
    for i, (base, (title, _)) in enumerate(BASES.items()):
        ds = get_dataset(base)
        for s in SEEDS:
            sc = json.loads((ROOT / "results" / "weights" / "scores" / f"{base}_seed{s}.json")
                            .read_text())["scores"]
            for f, v in sc.items():
                cat = f not in ds.continuous
                ax.scatter(i + (0.12 if cat else -0.12), v["percentile_cost"], s=6,
                           marker="s" if cat else "o", facecolors="0.15" if cat else "none",
                           edgecolors="0.15", linewidths=0.5)
    ax.axhline(0.5, color="0.6", lw=0.6, ls="--")
    ax.set_xticks(range(len(BASES)), [t.replace(" (aprox.)", "") for t, _ in BASES.values()])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ","))  # vírgula decimal
    ax.set_ylabel("Custo por percentil")
    ax.scatter([], [], marker="o", facecolors="none", edgecolors="0.15", s=6, label="Contínuo")
    ax.scatter([], [], marker="s", color="0.15", s=6, label="Categórico")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=6)
    fig.tight_layout()
    fig.savefig(OUT / "custo.pdf", bbox_inches="tight", pad_inches=0.02)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    graphs()
    cost()
    print(f"Figuras em {OUT}")
