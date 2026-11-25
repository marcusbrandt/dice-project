"""Descoberta do esqueleto do PC em paralelo, com o mesmo resultado da `causal-learn` (D48).

O `causal_graph` do detector chama o `pc` da `causal-learn` (versão estável, teste G²). Na
Taiwan, com 23 atributos muito correlacionados, o PC não terminou em mais de 11 horas. Este
módulo troca só a etapa do esqueleto (`SkeletonDiscovery.skeleton_discovery`), que é onde
ficam todos os testes de independência; a orientação continua a da biblioteca.

O resultado (grafo e conjuntos separadores, `cg.sepset`) é o mesmo, porque:
- Na versão estável, as arestas só são removidas no fim de cada profundidade. Os testes de
  uma profundidade dependem só do grafo no início dela, e podem rodar em qualquer ordem.
- Cada teste usa a mesma função da biblioteca (`chisq_or_gsq_test`), com os mesmos
  argumentos que o `__call__` dela monta, então o p-valor é o mesmo.
- O laço da biblioteca é refeito na mesma ordem, para que as listas de `cg.sepset` e a
  ordem de inserção nos conjuntos sejam as mesmas.

O que muda é o custo:
1. **Teste uma vez só:** A biblioteca testa (x, y | S) e (y, x | S) e guarda todos os
   p-valores num dicionário (a memória cresce sem parar). Aqui cada teste roda uma vez, e
   só os que dão independência (p > alfa) são guardados, que é o que o laço usa.
2. **Paralelo:** Os testes de cada profundidade são divididos entre `n_jobs` processos.
3. **Esqueleto reaproveitado:** `detector` e `detector_bk` têm o mesmo esqueleto quando o
   conhecimento de fundo não proíbe uma aresta nos dois sentidos (caso das raízes).
   `skeleton_cache` guarda o esqueleto da primeira chamada para a segunda.

`stats` recebe, por profundidade, o número de testes, de arestas e o tempo: É o que permite
explicar o custo no relatório (ver `expected_tests`).
"""

from __future__ import annotations

import copy
import hashlib
import multiprocessing as mp
import time
from contextlib import contextmanager
from itertools import combinations
from math import comb

import numpy as np

_WORKER: dict = {}


def expected_tests(degrees: list[int], depth: int) -> int:
    """Testes que o laço da biblioteca faz numa profundidade (com repetições).

    Cada par ordenado (x, y) de vizinhos testa todos os subconjuntos de tamanho `depth`
    dos outros vizinhos de x: C(grau(x) − 1, depth). Somando sobre os pares, cada x
    contribui grau(x) · C(grau(x) − 1, depth).
    """
    return sum(d * comb(d - 1, depth) for d in degrees if d >= 1)


def worst_case_tests(p: int) -> int:
    """Pior caso (grafo completo do início ao fim): p(p − 1) · 2^(p − 2) testes."""
    return p * (p - 1) * 2 ** (p - 2)


def _init_worker(indep_test, alpha, sparse=False):
    _WORKER["test"] = indep_test
    _WORKER["alpha"] = alpha
    _WORKER["sparse"] = sparse


# D49: A partir deste tamanho de S, o G² esparso (`fast_gsq`) é mais rápido que o da
# biblioteca (medido na Taiwan e no Adult); abaixo, a biblioteca é mais rápida.
SPARSE_FROM = 7


def _run_chunk(chunk):
    """Roda os testes e devolve só os que deram independência (p > alfa)."""
    from .fast_gsq import gsq_pvalue

    test, alpha = _WORKER["test"], _WORKER["alpha"]
    sparse = _WORKER.get("sparse", False) and test.method == "gsq"
    found = []
    for x, y, S in chunk:
        Xs, Ys, cond, _ = test.get_formatted_XYZ_and_cachekey(x, y, S)
        idx = cond + Xs + Ys
        if sparse and len(cond) >= SPARSE_FROM:
            p = gsq_pvalue(test.data[:, idx].T, test.cardinalities[idx])
        else:
            p = test.chisq_or_gsq_test(test.data[:, idx].T, test.cardinalities[idx],
                                       G_sq=test.method == "gsq")
        if p > alpha:
            found.append((x, y, S))
    return found


def _chunks(gen, size):
    chunk = []
    for item in gen:
        chunk.append(item)
        if len(chunk) == size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk


def _banned(bk, cg, x, y) -> bool:
    return bk is not None and (bk.is_forbidden(cg.G.nodes[x], cg.G.nodes[y])
                               and bk.is_forbidden(cg.G.nodes[y], cg.G.nodes[x]))


def remaining_tests(degrees: list[int], depth: int) -> int:
    """Testes da profundidade `depth` em diante se nenhuma aresta sair (com repetições)."""
    return sum(d * sum(comb(d - 1, k) for k in range(depth, d)) for d in degrees if d >= 1)


def make_skeleton_discovery(n_jobs: int, stats: list | None = None,
                            skeleton_cache: dict | None = None, chunk_size: int = 2000,
                            log_every: float = 300.0, sparse: bool = True,
                            max_depth: int | None = None):
    """Substituto de `SkeletonDiscovery.skeleton_discovery` (mesma assinatura).

    Com `stats`, também escreve no log, a cada profundidade, os graus e quantos testes
    faltam se nenhuma aresta sair mais (limite superior, que vira exato quando o grafo
    para de mudar), e o ritmo dentro da profundidade a cada `log_every` segundos.

    `max_depth` (D58): Para depois da profundidade `max_depth` (tamanho máximo do conjunto
    condicionante). O esqueleto é uma aproximação, com arestas a mais que o completo; o
    padrão (`None`) é o PC completo, igual ao da biblioteca.
    """
    from causallearn.graph.GraphClass import CausalGraph
    from causallearn.utils.PCUtils.Helper import append_value

    def skeleton_discovery(data, alpha, indep_test, stable=True, background_knowledge=None,
                           verbose=False, show_progress=True, node_names=None, max_k=None):
        if not stable or max_k is not None or indep_test.method not in ("gsq", "chisq"):
            raise ValueError("fast_pc só cobre o PC estável, sem max_k, com G² ou qui-quadrado")
        p = data.shape[1]
        cg = CausalGraph(p, node_names)
        cg.set_ind_test(indep_test)
        bk = background_knowledge
        any_ban = any(_banned(bk, cg, x, y) for x in range(p) for y in range(p) if x != y)
        key = None
        if skeleton_cache is not None and not any_ban:
            key = (hashlib.sha256(np.ascontiguousarray(data).tobytes()).hexdigest(), alpha,
                   indep_test.method, tuple(node_names or []), max_depth)
            if key in skeleton_cache:
                cached = copy.deepcopy(skeleton_cache[key])
                cached.set_ind_test(indep_test)
                return cached

        ctx = mp.get_context("fork")
        pool = ctx.Pool(n_jobs, initializer=_init_worker, initargs=(indep_test, alpha, sparse)) \
            if n_jobs > 1 else None
        try:
            depth = -1
            while cg.max_degree() - 1 > depth and (max_depth is None or depth < max_depth):
                depth += 1
                t0 = time.time()
                adj = {x: cg.neighbors(x) for x in range(p)}
                adj_set = {x: set(map(int, adj[x])) for x in range(p)}
                degrees = [len(adj[x]) for x in range(p)]
                this_depth = expected_tests(degrees, depth)
                if stats is not None:
                    print(f"[PC] profundidade {depth}: arestas {sum(degrees) // 2}, graus "
                          f"{sorted(degrees, reverse=True)}; testes nesta profundidade "
                          f"{this_depth}; restantes se nenhuma aresta sair "
                          f"{remaining_tests(degrees, depth)}", flush=True)

                counter = [0]

                def tasks():
                    # Cada teste uma vez: (x, y | S) com x > y já foi gerado a partir de y
                    # se y percorreu os vizinhos e S também está entre os vizinhos de y.
                    for x in range(p):
                        if degrees[x] < depth - 1:
                            continue
                        for y in adj[x]:
                            y = int(y)
                            rest = np.delete(adj[x], np.where(adj[x] == y))
                            y_runs = degrees[y] >= depth - 1
                            for S in combinations(rest, depth):
                                if x > y and y_runs and set(map(int, S)) <= adj_set[y] - {x}:
                                    continue
                                counter[0] += 1
                                yield (x, y, S)

                found: dict[tuple[int, int], list[tuple[int, ...]]] = {}
                results = (pool.imap_unordered(_run_chunk, _chunks(tasks(), chunk_size))
                           if pool else map(_run_chunk, _chunks(tasks(), chunk_size)))
                if pool is None:
                    _init_worker(indep_test, alpha, sparse)
                last_log = time.time()
                for n_chunks, chunk_found in enumerate(results, start=1):
                    if stats is not None and time.time() - last_log > log_every:
                        done = n_chunks * chunk_size
                        rate = done / (time.time() - t0)
                        print(f"[PC] profundidade {depth}: cerca de {done} testes em "
                              f"{time.time() - t0:.0f} s ({rate:.1f}/s; até {this_depth} "
                              f"nesta profundidade)", flush=True)
                        last_log = time.time()
                    for x, y, S in chunk_found:
                        a, b = min(x, int(y)), max(x, int(y))
                        found.setdefault((a, b), []).append(tuple(sorted(map(int, S))))
                n_tests = counter[0]

                # Refaz o laço da biblioteca, na mesma ordem, só com os testes independentes.
                edge_removal = []
                for x in range(p):
                    Neigh_x = adj[x]
                    if len(Neigh_x) < depth - 1:
                        continue
                    for y in Neigh_x:
                        sepsets = set()
                        if _banned(bk, cg, x, y):
                            edge_removal.append((x, y))
                            edge_removal.append((y, x))
                        Neigh_x_noy = np.delete(Neigh_x, np.where(Neigh_x == y))
                        pos = {int(v): i for i, v in enumerate(Neigh_x_noy)}
                        # Na ordem de `combinations` (posições em Neigh_x_noy), como na biblioteca
                        indep = sorted(tuple(sorted(pos[s] for s in S))
                                       for S in found.get((min(x, int(y)), max(x, int(y))), [])
                                       if all(s in pos for s in S))
                        if indep:
                            for S in indep:
                                edge_removal.append((x, y))
                                edge_removal.append((y, x))
                                for i in S:
                                    sepsets.add(Neigh_x_noy[i])
                        if (x, y) in edge_removal or not cg.G.get_edge(cg.G.nodes[x], cg.G.nodes[y]):
                            append_value(cg.sepset, x, y, tuple(sepsets))
                            append_value(cg.sepset, y, x, tuple(sepsets))
                for (x, y) in list(set(edge_removal)):
                    edge1 = cg.G.get_edge(cg.G.nodes[x], cg.G.nodes[y])
                    if edge1 is not None:
                        cg.G.remove_edge(edge1)
                if stats is not None:
                    stats.append({
                        "depth": depth, "max_degree": int(max(degrees)),
                        "edges_before": int(sum(degrees) // 2),
                        "edges_after": int(sum(len(cg.neighbors(x)) for x in range(p)) // 2),
                        "tests_library": int(expected_tests(degrees, depth)),
                        "tests_unique": int(n_tests),
                        "independent": int(sum(len(v) for v in found.values())),
                        "seconds": round(time.time() - t0, 2),
                    })
        finally:
            if pool is not None:
                pool.close()
                pool.join()
        if key is not None:
            skeleton_cache[key] = copy.deepcopy(cg)
        return cg

    return skeleton_discovery


@contextmanager
def patched_skeleton(n_jobs: int, stats: list | None = None, skeleton_cache: dict | None = None,
                     sparse: bool = True, max_depth: int | None = None):
    """Usa o esqueleto paralelo dentro do `pc` da `causal-learn`.

    `sparse` (D49): G² esparso a partir de |S| = `SPARSE_FROM`."""
    from causallearn.utils.PCUtils import SkeletonDiscovery

    original = SkeletonDiscovery.skeleton_discovery
    SkeletonDiscovery.skeleton_discovery = make_skeleton_discovery(n_jobs, stats, skeleton_cache,
                                                                   sparse=sparse,
                                                                   max_depth=max_depth)
    try:
        yield
    finally:
        SkeletonDiscovery.skeleton_discovery = original
