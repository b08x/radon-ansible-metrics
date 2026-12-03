"""Metric for counting ``loop`` and ``with_*`` constructs."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import all_keys

__all__ = ["NumLoops"]

logger = logging.getLogger(__name__)


class NumLoops(AnsibleMetric):
    """Count ``loop`` and ``with_*`` loop constructs in a playbook."""

    def count(self) -> int:
        """Return the number of loop constructs.

        Returns:
            Number of loops.
        """
        return sum(
            1
            for key in all_keys(self.playbook)
            if isinstance(key, str) and (key == "loop" or key.startswith("with_"))
        )
