"""Dataset loading for the Dafny SpecGen benchmark."""

from __future__ import annotations

import csv
from pathlib import Path

from .tasks import SpecGenTask, task_from_row


def repo_root() -> Path:
    """Return the repository root for an editable or source checkout."""
    return Path(__file__).resolve().parents[2]


def default_dataset_root() -> Path:
    """Return the bundled Dafny SpecGen dataset directory."""
    return repo_root() / "datasets" / "specgen_dafny"


def load_rows(dataset_root: Path | None = None) -> list[dict[str, str]]:
    """Load `train.csv` rows from a Dafny SpecGen dataset root."""
    root = dataset_root or default_dataset_root()
    csv_path = root / "train.csv"
    if not csv_path.is_file():
        raise FileNotFoundError(csv_path)
    with csv_path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_tasks(
    dataset_root: Path | None = None,
    *,
    max_cases: int | None = None,
    source_datasets: set[str] | None = None,
) -> list[SpecGenTask]:
    """Load validated Dafny SpecGen tasks."""
    tasks: list[SpecGenTask] = []
    for index, row in enumerate(load_rows(dataset_root)):
        task = task_from_row(row, index)
        if source_datasets and task.source_dataset not in source_datasets:
            continue
        tasks.append(task)
        if max_cases is not None and len(tasks) >= max_cases:
            break
    return tasks
