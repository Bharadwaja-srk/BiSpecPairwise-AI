"""Guardrails proving the legacy ``stage_rank`` target stays isolated from training.

Task 10D.104/10D.116 prohibit ``stage_rank`` as a supervised target because it
mixes development phase with program disposition. The legacy helpers remain only
for historical pilot analysis and must not be imported by any training,
readiness, splitting, or evaluation module.
"""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

from ml.data.pairwise import prohibit_stage_rank


TRAINING_SIDE_MODULES = (
    "ml/data/feature_contract.py",
    "ml/data/pairwise_loader.py",
    "ml/evaluation/splitting.py",
    "ml/evaluation/cross_validation.py",
    "ml/evaluation/evaluate.py",
    "ml/evaluation/metrics.py",
    "ml/evaluation/reporting.py",
    "ml/training/config.py",
    "ml/training/readiness.py",
    "ml/training/train_pairwise.py",
    "ml/training/train_xgboost.py",
)

LEGACY_MODULES = (
    "ml/evaluation/pilot.py",
    "ml/data/clinical_stages.py",
)

FORBIDDEN_IMPORT_TARGETS = (
    "pilot",
    "clinical_stages",
    "ml.evaluation.pilot",
    "ml.data.clinical_stages",
)


def _imported_modules(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                names.append(node.module)
            # ``from ml.evaluation import pilot`` style.
            names.extend(alias.name for alias in node.names)
    return names


@pytest.mark.parametrize("module_path", TRAINING_SIDE_MODULES)
def test_training_side_modules_do_not_import_legacy_stage_rank(module_path: str) -> None:
    path = Path(module_path)
    assert path.is_file(), module_path
    imported = _imported_modules(path)
    offenders = sorted(
        name
        for name in imported
        if any(name == target or name.endswith(f".{target}") or name.startswith(f"{target}.")
               for target in FORBIDDEN_IMPORT_TARGETS)
    )
    assert offenders == [], f"{module_path} imports legacy stage_rank modules: {offenders}"


@pytest.mark.parametrize("module_path", LEGACY_MODULES)
def test_legacy_modules_are_explicitly_marked(module_path: str) -> None:
    path = Path(module_path)
    assert path.is_file(), module_path
    source = path.read_text(encoding="utf-8")
    assert "LEGACY_STAGE_RANK_TARGET = True" in source
    assert "LEGACY ANALYSIS ONLY" in source


@pytest.mark.parametrize(
    "column", ["stage_rank", "Stage_Rank", " STAGE_RANK "]
)
def test_stage_rank_is_rejected_as_a_target(column: str) -> None:
    with pytest.raises(ValueError, match="stage_rank"):
        prohibit_stage_rank(column)


def test_non_stage_rank_targets_are_allowed() -> None:
    # The legitimate contracted target is accepted.
    prohibit_stage_rank("label_value")
    prohibit_stage_rank(None)
