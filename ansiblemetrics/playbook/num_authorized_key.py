"""Metric for counting ``authorized_key`` module invocations."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import extract_task_module, normalize_module_name

__all__ = ["NumAuthorizedKey"]

logger = logging.getLogger(__name__)


class NumAuthorizedKey(AnsibleMetric):
    """Count occurrences of the ``authorized_key`` module in a playbook."""

    def count(self) -> int:
        """Return the number of ``authorized_key`` module invocations.

        Returns:
            Number of ``authorized_key`` occurrences.
        """
        return sum(
            1
            for task in self.tasks
            if (mod := extract_task_module(task)) is not None
            and normalize_module_name(mod) == "authorized_key"
        )
