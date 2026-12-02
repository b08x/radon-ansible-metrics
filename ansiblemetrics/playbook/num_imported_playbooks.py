"""Metric for counting ``import_playbook`` invocations."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import all_keys, normalize_module_name

__all__ = ["NumImportedPlaybooks"]

logger = logging.getLogger(__name__)


class NumImportedPlaybooks(AnsibleMetric):
    """Count occurrences of ``import_playbook`` (short or FQCN) in a playbook."""

    def count(self) -> int:
        """Return the number of imported playbooks.

        Returns:
            Number of ``import_playbook`` occurrences.
        """
        return sum(
            1
            for key in all_keys(self.playbook)
            if isinstance(key, str) and normalize_module_name(key) == "import_playbook"
        )
