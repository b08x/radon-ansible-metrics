"""Metric for counting ``include_vars`` invocations."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import all_keys, normalize_module_name

__all__ = ["NumIncludedVars"]

logger = logging.getLogger(__name__)


class NumIncludedVars(AnsibleMetric):
    """Count occurrences of ``include_vars`` (short or FQCN) in a playbook."""

    def count(self) -> int:
        """Return the number of ``include_vars`` occurrences.

        Returns:
            Number of ``include_vars`` occurrences.
        """
        return sum(
            1
            for key in all_keys(self.playbook)
            if isinstance(key, str) and normalize_module_name(key) == "include_vars"
        )
