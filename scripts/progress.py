"""Mostra o andamento das rodadas do `run_baseline.py`: Porcentagem, tempo restante e travamentos.

Lê os `progress.json` gravados pelas rodadas (a cada cliente concluído). Uso:

    python scripts/progress.py                 # todas as rodadas em results/
    python scripts/progress.py --watch 60      # atualiza a cada 60 s (Ctrl+C sai)
    python scripts/progress.py --all           # inclui as rodadas já terminadas
    python scripts/progress.py caminho/da/saida ...

A estimativa de tempo usa o ritmo médio desde o início da rodada. Ela tende a ser
otimista no fim de cada condição, quando restam só os clientes mais lentos.

Avisos:
- "Processo encerrado": O processo não existe mais e a rodada não terminou (erro ou
  interrupção; ver o log).
- "Sem cliente concluído há N min": Nenhum cliente terminou nesse intervalo. Com o
  teto de chamadas (D32), um cliente não deve passar de alguns minutos.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from diceproj.progress import FILENAME  # noqa: E402


def fmt_duration(seconds: float | None) -> str:
    if seconds is None:
        return "?"
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}h{m:02d}" if h else f"{m}min{s:02d}" if m else f"{s}s"


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def describe(st: dict, now: float, stall_minutes: float) -> tuple[list[str], float | None]:
    # Rodada concluída: O tempo para de contar na última gravação.
    elapsed = (st["updated"] if st["status"] == "done" else now) - st["started"]
    done, total = st["done_total"], st["total"]
    pct = 100 * done / total if total else 100.0
    eta = None
    dead = st["status"] != "done" and not alive(st["pid"])
    if st["status"] == "done":
        status = "concluída"
    elif dead:
        status = "interrompida"
    elif done:
        eta = (total - done) * elapsed / done
        status = "rodando"
    else:
        status = "rodando (calculando)"
    k = st["condition_index"] + 1
    n_cond = len(st["conditions"])
    lines = [
        f"{st['label']}: {status}, {pct:.1f}% ({done}/{total} clientes x condições)",
        f"  Condição {k}/{n_cond}: {st['condition']} ({st['done_in_condition']}/{st['n_clients']}"
        f" clientes)",
        f"  Decorrido: {fmt_duration(elapsed)}. Restante estimado: "
        + ("-" if st["status"] == "done" or dead else fmt_duration(eta)),
        f"  Cliente mais lento: {fmt_duration(st['slowest_client_seconds'])}. "
        f"Clientes no teto de chamadas: {st['budget_exceeded']}",
    ]
    if st["status"] != "done":
        if dead:
            lines.append("  [aviso] Processo encerrado sem terminar a rodada (ver o log).")
        else:
            last = st["last_client_done"] or st["condition_started"]
            idle = now - max(last, st["condition_started"])
            if idle > stall_minutes * 60:
                lines.append(f"  [aviso] Sem cliente concluído há {fmt_duration(idle)}: "
                             "Possível travamento.")
    return lines, eta


def find_files(paths: list[str]) -> list[Path]:
    if paths:
        return [Path(p) / FILENAME if Path(p).is_dir() else Path(p) for p in paths]
    return sorted((ROOT / "results").glob(f"**/{FILENAME}"))


def report(files: list[Path], show_all: bool, stall_minutes: float) -> str:
    now = time.time()
    blocks, etas = [], []
    for f in files:
        try:
            st = json.loads(f.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        if st["status"] == "done" and not show_all:
            continue
        lines, eta = describe(st, now, stall_minutes)
        blocks.append("\n".join(lines))
        if st["status"] != "done":
            if alive(st["pid"]):
                etas.append(eta)
    if not blocks:
        return "Nenhuma rodada em andamento (use --all para ver as concluídas)."
    out = "\n\n".join(blocks)
    if len(etas) > 1:
        known = [e for e in etas if e is not None]
        final = fmt_duration(max(known)) if len(known) == len(etas) else "?"
        out += f"\n\n{len(etas)} rodadas em paralelo. Todas devem terminar em cerca de {final}."
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("paths", nargs="*", help="diretórios de saída (padrão: todos em results/)")
    p.add_argument("--watch", type=int, default=0, help="atualiza a cada N segundos")
    p.add_argument("--all", action="store_true", help="inclui rodadas concluídas")
    p.add_argument("--stall", type=float, default=15,
                   help="minutos sem cliente concluído para avisar travamento (padrão 15)")
    args = p.parse_args()
    while True:
        text = report(find_files(args.paths), args.all, args.stall)
        if args.watch:
            print("\033[2J\033[H" + time.strftime("%H:%M:%S") + "\n")
        print(text)
        if not args.watch:
            break
        try:
            time.sleep(args.watch)
        except KeyboardInterrupt:
            break


if __name__ == "__main__":
    main()
