"""Metric for counting ``include_tasks`` invocations."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import all_keys, normalize_module_name

__all__ = ["NumIncludedTasks"]

logger = logging.getLogger(__name__)


class NumIncludedTasks(AnsibleMetric):
    """Count occurrences of ``include_tasks`` (short or FQCN) in a playbook."""

    def count(self) -> int:
        """Return the number of included task files.

        Returns:
            Number of ``include_tasks`` occurrences.
        """
        return sum(
            1
            for key in all_keys(self.playbook)
            if isinstance(key, str) and normalize_module_name(key) == "include_tasks"
        )
