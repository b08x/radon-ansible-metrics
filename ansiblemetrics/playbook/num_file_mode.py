"""Metric for counting file permission ``mode`` parameters."""

from __future__ import annotations

import logging
from typing import Any

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.ansible_modules import FILE_MODULES
from ansiblemetrics.utils import extract_task_module, normalize_module_name

__all__ = ["NumFileMode"]

logger = logging.getLogger(__name__)

_FILE_MODULES = frozenset(FILE_MODULES)


def _has_file_mode(task: dict[str, Any]) -> bool:
    module_name = extract_task_module(task)
    if module_name is None or normalize_module_name(module_name) not in _FILE_MODULES:
        return False
    params = task.get(module_name)
    return isinstance(params, dict) and "mode" in params


class NumFileMode(AnsibleMetric):
    """Count tasks that specify a ``mode`` parameter on file-related modules."""

    def count(self) -> int:
        """Return the number of file ``mode`` occurrences.

        Returns:
            Number of file ``mode`` syntax occurrences.
        """
        return sum(1 for task in self.tasks if _has_file_mode(task))
