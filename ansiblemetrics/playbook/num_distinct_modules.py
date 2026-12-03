"""Metric for counting distinct Ansible modules used in a playbook."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.ansible_modules import ANSIBLE_MODULES_LIST
from ansiblemetrics.utils import extract_task_module, is_fqcn, normalize_module_name

__all__ = ["NumDistinctModules"]

logger = logging.getLogger(__name__)

_KNOWN_MODULES = frozenset(ANSIBLE_MODULES_LIST)


class NumDistinctModules(AnsibleMetric):
    """Count the number of distinct recognized Ansible modules in a script."""

    def count(self) -> int:
        """Return the number of distinct recognized modules.

        Returns:
            Number of distinct recognized modules.
        """
        distinct: set[str] = set()
        for task in self.tasks:
            module_name = extract_task_module(task)
            if module_name is None:
                continue
            normalized = normalize_module_name(module_name)
            if is_fqcn(module_name) or normalized in _KNOWN_MODULES:
                distinct.add(normalized)
        return len(distinct)
