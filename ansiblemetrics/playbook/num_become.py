"""Metric for counting plays and tasks using ``become`` privilege escalation."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric

__all__ = ["NumBecome"]

logger = logging.getLogger(__name__)

_TRUTHY_BECOME = frozenset((True, "yes", "true", "True"))


class NumBecome(AnsibleMetric):
    """Count plays and tasks that enable ``become`` privilege escalation."""

    def count(self) -> int:
        """Return the number of plays and tasks with ``become`` enabled.

        Returns:
            Number of plays and tasks using ``become``.
        """
        play_count = sum(
            1 for play in self.plays if play.get("become") in _TRUTHY_BECOME
        )
        task_count = sum(
            1 for task in self.tasks if task.get("become") in _TRUTHY_BECOME
        )
        return play_count + task_count
