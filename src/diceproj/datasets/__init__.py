"""Bases de dados disponíveis. Para adicionar uma, criar o módulo e registrar aqui."""

from __future__ import annotations

from . import adult, compas, german
from .base import Dataset

DATASETS: dict[str, Dataset] = {
    "german": german.DATASET, "adult": adult.DATASET, "compas": compas.DATASET,
}


def get_dataset(name: str) -> Dataset:
    if name not in DATASETS:
        raise ValueError(f"Base desconhecida: {name}. Opções: {list(DATASETS)}")
    return DATASETS[name]
