"""Progresso de uma rodada, gravado em `progress.json` no diretório de saída.

`run_baseline.py` atualiza o arquivo a cada cliente concluído. `scripts/progress.py`
lê os arquivos de todas as rodadas e mostra porcentagem, tempo restante estimado e
sinais de travamento. O arquivo não é versionado (está no `.gitignore`).
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

FILENAME = "progress.json"


class ProgressFile:
    """Mantém o `progress.json` de uma rodada (condições x clientes)."""

    def __init__(self, out: Path, label: str, conditions: list[str], n_clients: int):
        self.path = Path(out) / FILENAME
        self.state = {
            "label": label,
            "pid": os.getpid(),
            "status": "running",
            "started": time.time(),
            "updated": time.time(),
            "last_client_done": None,
            "conditions": conditions,
            "n_clients": n_clients,
            "condition_index": 0,
            "condition": conditions[0] if conditions else None,
            "condition_started": time.time(),
            "done_in_condition": 0,
            "done_total": 0,
            "total": len(conditions) * n_clients,
            "budget_exceeded": 0,
            "slowest_client_seconds": 0.0,
        }
        self._write()

    def start_condition(self, index: int, name: str) -> None:
        self.state.update(condition_index=index, condition=name,
                          condition_started=time.time(), done_in_condition=0)
        self._write()

    def client_done(self, info: dict) -> None:
        now = time.time()
        st = self.state
        st["done_in_condition"] += 1
        st["done_total"] += 1
        st["last_client_done"] = now
        st["budget_exceeded"] += int(bool(info.get("budget_exceeded")))
        st["slowest_client_seconds"] = max(st["slowest_client_seconds"],
                                           float(info.get("client_seconds") or 0))
        self._write()

    def finish(self) -> None:
        self.state["status"] = "done"
        self._write()

    def _write(self) -> None:
        self.state["updated"] = time.time()
        # Grava num temporário e renomeia, para o leitor nunca ver um arquivo pela metade.
        tmp = self.path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(self.state, indent=2))
        tmp.replace(self.path)
