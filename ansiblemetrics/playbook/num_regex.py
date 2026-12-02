"""Metric for counting ``regexp`` parameters on ``lineinfile`` tasks."""

from __future__ import annotations

import logging
from typing import Any

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import extract_task_module, normalize_module_name

__all__ = ["NumRegex"]

logger = logging.getLogger(__name__)


def _has_regexp(task: dict[str, Any]) -> bool:
    module_name = extract_task_module(task)
    if module_name is None or normalize_module_name(module_name) != "lineinfile":
        return False
    params = task.get(module_name)
    return isinstance(params, dict) and "regexp" in params


class NumRegex(AnsibleMetric):
    """Count ``regexp`` usages in ``lineinfile`` tasks."""

    def count(self) -> int:
        """Return the number of regular expression usages.

        Returns:
            Number of regular expressions.
        """
        return sum(1 for task in self.tasks if _has_regexp(task))
