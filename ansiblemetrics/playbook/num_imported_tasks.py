"""Metric for counting ``import_tasks`` invocations."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import all_keys, normalize_module_name

__all__ = ["NumImportedTasks"]

logger = logging.getLogger(__name__)


class NumImportedTasks(AnsibleMetric):
    """Count occurrences of ``import_tasks`` (short or FQCN) in a playbook."""

    def count(self) -> int:
        """Return the number of imported task files.

        Returns:
            Number of ``import_tasks`` occurrences.
        """
        return sum(
            1
            for key in all_keys(self.playbook)
            if isinstance(key, str) and normalize_module_name(key) == "import_tasks"
        )
