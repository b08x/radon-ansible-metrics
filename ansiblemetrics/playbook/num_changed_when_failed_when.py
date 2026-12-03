"""Metric for counting tasks defining ``changed_when`` or ``failed_when``."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric

__all__ = ["NumChangedWhenFailedWhen"]

logger = logging.getLogger(__name__)


class NumChangedWhenFailedWhen(AnsibleMetric):
    """Count tasks that define ``changed_when`` or ``failed_when``."""

    def count(self) -> int:
        """Return the number of tasks defining ``changed_when`` or ``failed_when``.

        Returns:
            Number of tasks with explicit change or failure conditions.
        """
        return sum(
            1 for task in self.tasks if "changed_when" in task or "failed_when" in task
        )
