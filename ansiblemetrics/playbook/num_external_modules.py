"""Metric for counting non-core/external module invocations."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.ansible_modules import ANSIBLE_MODULES_LIST
from ansiblemetrics.utils import extract_task_module, normalize_module_name

__all__ = ["NumExternalModules"]

logger = logging.getLogger(__name__)

_KNOWN_MODULES = frozenset(ANSIBLE_MODULES_LIST)


class NumExternalModules(AnsibleMetric):
    """Count task invocations whose modules are not in ``ANSIBLE_MODULES_LIST``."""

    def count(self) -> int:
        """Return the number of external module invocations.

        Returns:
            Number of external modules.
        """
        external = 0
        for task in self.tasks:
            module_name = extract_task_module(task)
            if module_name is None:
                continue
            if normalize_module_name(module_name) not in _KNOWN_MODULES:
                external += 1
        return external
