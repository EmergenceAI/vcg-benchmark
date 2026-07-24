"""Dataset loading for SpecGen benchmarks.

The bundled datasets live under `datasets/` and are included in the Python
wheel. Callers may also point `--dataset-root` at a compatible directory with a
`train.csv` file.
"""

from __future__ import annotations

import csv
from pathlib import Path
import random

from .tasks import SpecGenTask, task_from_row


def repo_root() -> Path:
    """Return the repository root for an editable or source checkout."""
    return Path(__file__).resolve().parents[2]


def default_dataset_root(backend: str = "dafny", stage: str = "specgen") -> Path:
    """Return the bundled dataset directory for a backend and stage."""
    if stage == "proofgen":
        if backend != "lean":
            raise ValueError("proofgen currently supports only the Lean backend")
        return repo_root() / "datasets" / "proofgen_lean"
    if backend == "lean":
        return repo_root() / "datasets" / "specgen_lean"
    if backend == "dafny":
        return repo_root() / "datasets" / "specgen_dafny"
    raise ValueError(f"unsupported backend {backend!r}")


def load_rows(
    dataset_root: Path | None = None, *, backend: str = "dafny", stage: str = "specgen"
) -> list[dict[str, str]]:
    """Load `train.csv` rows from a SpecGen dataset root."""
    root = dataset_root or default_dataset_root(backend, stage)
    csv_path = root / "train.csv"
    if not csv_path.is_file():
        raise FileNotFoundError(csv_path)
    with csv_path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_tasks(
    dataset_root: Path | None = None,
    *,
    backend: str = "dafny",
    stage: str = "specgen",
    max_cases: int | None = None,
    sample_cases: int | None = None,
    random_seed: int = 0,
    source_datasets: set[str] | None = None,
) -> list[SpecGenTask]:
    """Load validated SpecGen tasks.

    Filtering happens after row validation so malformed rows are caught even
    when a later filter would otherwise skip them.
    """
    tasks: list[SpecGenTask] = []
    for index, row in enumerate(load_rows(dataset_root, backend=backend, stage=stage)):
        task = task_from_row(row, index)
        if task.backend != backend:
            continue
        if task.stage != stage:
            continue
        if source_datasets and task.source_dataset not in source_datasets:
            continue
        tasks.append(task)
    if sample_cases is not None:
        if sample_cases < 0:
            raise ValueError("sample_cases must be non-negative")
        if sample_cases > len(tasks):
            raise ValueError(
                f"cannot sample {sample_cases} cases from {len(tasks)} matching tasks"
            )
        tasks = random.Random(random_seed).sample(tasks, sample_cases)
    if max_cases is not None:
        tasks = tasks[:max_cases]
    return tasks
