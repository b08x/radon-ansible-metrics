"""Metric for counting ``path``, ``src``, and ``dest`` parameters."""

from __future__ import annotations

import logging
from typing import Any

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.ansible_modules import ANSIBLE_MODULES_LIST
from ansiblemetrics.utils import extract_task_module, is_fqcn, normalize_module_name

__all__ = ["NumPaths"]

logger = logging.getLogger(__name__)

_KNOWN_MODULES = frozenset(ANSIBLE_MODULES_LIST)
_PATH_KEYS = frozenset(("path", "src", "dest"))


def _is_known_or_fqcn(module_name: str) -> bool:
    return is_fqcn(module_name) or normalize_module_name(module_name) in _KNOWN_MODULES


def _task_path_count(task: dict[str, Any]) -> int:
    module_name = extract_task_module(task)
    if module_name is None or not _is_known_or_fqcn(module_name):
        return 0
    params = task.get(module_name)
    if not isinstance(params, dict):
        return 0
    return len(_PATH_KEYS.intersection(params))


class NumPaths(AnsibleMetric):
    """Count ``path``, ``src``, and ``dest`` parameters across module tasks."""

    def count(self) -> int:
        """Return the number of path parameters.

        Returns:
            Number of paths.
        """
        return sum(_task_path_count(task) for task in self.tasks)
