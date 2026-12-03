"""Metric for counting tasks that enable ``no_log``."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric

__all__ = ["NumNoLog"]

logger = logging.getLogger(__name__)

_DISABLED_VALUES = frozenset((None, False, "no", "false", "False"))


class NumNoLog(AnsibleMetric):
    """Count tasks that define ``no_log`` without explicitly disabling it."""

    def count(self) -> int:
        """Return the number of tasks with ``no_log`` enabled or templated.

        Returns:
            Number of tasks defining ``no_log``.
        """
        total = 0
        for task in self.tasks:
            if "no_log" in task and task["no_log"] not in _DISABLED_VALUES:
                total += 1
        return total
