"""Metric for counting task invocations using non-FQCN module names."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import extract_task_module, is_fqcn

__all__ = ["NumNonFqcnModules"]

logger = logging.getLogger(__name__)


class NumNonFqcnModules(AnsibleMetric):
    """Count task invocations that use non-FQCN short module names."""

    def count(self) -> int:
        """Return the number of tasks invoking a module without an FQCN.

        Returns:
            Number of tasks using non-FQCN module names.
        """
        non_fqcn = 0
        for task in self.tasks:
            module_name = extract_task_module(task)
            if module_name is not None and not is_fqcn(module_name):
                non_fqcn += 1
        return non_fqcn
