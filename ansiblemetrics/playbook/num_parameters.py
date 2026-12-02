"""Metric for counting module parameters across tasks."""

from __future__ import annotations

import logging
from typing import Any

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.ansible_modules import ANSIBLE_MODULES_LIST
from ansiblemetrics.utils import extract_task_module, is_fqcn, normalize_module_name

__all__ = ["NumParameters"]

logger = logging.getLogger(__name__)

_KNOWN_MODULES = frozenset(ANSIBLE_MODULES_LIST)


def _is_known_or_fqcn(module_name: str) -> bool:
    return is_fqcn(module_name) or normalize_module_name(module_name) in _KNOWN_MODULES


def _task_param_count(task: dict[str, Any]) -> int:
    module_name = extract_task_module(task)
    if module_name is None or not _is_known_or_fqcn(module_name):
        return 0
    params = task.get(module_name)
    return len(params) if isinstance(params, dict) else 0


class NumParameters(AnsibleMetric):
    """Count the number of module parameters specified across tasks."""

    def count(self) -> int:
        """Return the number of module parameters.

        Returns:
            Number of module parameters.
        """
        return sum(_task_param_count(task) for task in self.tasks)
