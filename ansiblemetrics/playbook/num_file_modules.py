"""Metric for counting ``file`` module invocations."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import extract_task_module, normalize_module_name

__all__ = ["NumFileModules"]

logger = logging.getLogger(__name__)


class NumFileModules(AnsibleMetric):
    """Count occurrences of the ``file`` module in a playbook."""

    def count(self) -> int:
        """Return the number of ``file`` module invocations.

        Returns:
            Number of ``file`` module occurrences.
        """
        return sum(
            1
            for task in self.tasks
            if (mod := extract_task_module(task)) is not None
            and normalize_module_name(mod) == "file"
        )
