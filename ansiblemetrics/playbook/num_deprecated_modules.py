"""Metric for counting deprecated Ansible module invocations."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.ansible_modules import DEPRECATED_MODULES_LIST
from ansiblemetrics.utils import extract_task_module, normalize_module_name

__all__ = ["NumDeprecatedModules"]

logger = logging.getLogger(__name__)

_DEPRECATED_MODULES = frozenset(DEPRECATED_MODULES_LIST)


class NumDeprecatedModules(AnsibleMetric):
    """Count occurrences of deprecated Ansible modules in a playbook."""

    def count(self) -> int:
        """Return the number of deprecated module invocations.

        Returns:
            Deprecated modules occurrence count.
        """
        total = 0
        for task in self.tasks:
            module_name = extract_task_module(task)
            if (
                module_name is not None
                and normalize_module_name(module_name) in _DEPRECATED_MODULES
            ):
                total += 1
        return total
