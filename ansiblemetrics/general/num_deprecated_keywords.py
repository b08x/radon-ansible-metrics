"""Metric for counting deprecated Ansible keywords."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_keywords import DEPRECATED_KEYWORDS
from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import all_keys

__all__ = ["NumDeprecatedKeywords"]

logger = logging.getLogger(__name__)

_DEPRECATED_KEYWORDS = frozenset(k for k in DEPRECATED_KEYWORDS if k != "args")


class NumDeprecatedKeywords(AnsibleMetric):
    """Count occurrences of deprecated Ansible keywords in a playbook."""

    def count(self) -> int:
        """Return the number of Ansible deprecated keywords.

        Returns:
            Number of deprecated keywords.
        """
        return sum(1 for key in all_keys(self.playbook) if key in _DEPRECATED_KEYWORDS)
