"""Metric for counting ``include_role`` invocations."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import all_keys, normalize_module_name

__all__ = ["NumIncludedRoles"]

logger = logging.getLogger(__name__)


class NumIncludedRoles(AnsibleMetric):
    """Count occurrences of ``include_role`` (short or FQCN) in a playbook."""

    def count(self) -> int:
        """Return the number of included roles.

        Returns:
            Number of ``include_role`` occurrences.
        """
        return sum(
            1
            for key in all_keys(self.playbook)
            if isinstance(key, str) and normalize_module_name(key) == "include_role"
        )
