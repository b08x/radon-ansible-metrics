"""Metric extraction entrypoints for Ansible scripts and roles."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from ansiblemetrics.import_metrics import compliance_metrics, general_metrics, playbook_metrics
from ansiblemetrics.role import extract_role_metrics

__all__ = ["extract_all", "extract_role", "extract_compliance"]

logger = logging.getLogger(__name__)


def extract_all(script: str) -> dict[str, Any]:
    """Extract all general and playbook metrics from an Ansible YAML script.

    Args:
        script: Plain Ansible YAML playbook or task-list content.

    Returns:
        Dictionary mapping metric names to computed values.

    Raises:
        TypeError: If ``script`` is ``None`` or not a string.
    """
    if not isinstance(script, str):
        raise TypeError("Expected a string")

    metrics = {**general_metrics, **playbook_metrics}
    return {name: metric_cls(script).count() for name, metric_cls in metrics.items()}


def extract_compliance(script: str) -> dict[str, Any]:
    """Extract compliance metrics from an Ansible YAML script.

    Args:
        script: Plain Ansible YAML playbook or task-list content.

    Returns:
        Dictionary mapping compliance metric names to computed values.

    Raises:
        TypeError: If ``script`` is ``None`` or not a string.
    """
    if not isinstance(script, str):
        raise TypeError("Expected a string")

    return {name: metric_cls(script).count() for name, metric_cls in compliance_metrics.items()}


def extract_role(role_path: str | Path) -> dict[str, int | float | bool]:
    """Evaluate an Ansible role directory and return structure and hygiene metrics.

    Args:
        role_path: Filesystem path to an Ansible role directory.

    Returns:
        Dictionary of role-level structure flags, variable counts,
        and structure score.

    Raises:
        FileNotFoundError: If ``role_path`` does not exist.
        NotADirectoryError: If ``role_path`` is not a directory.
    """
    return extract_role_metrics(role_path)
