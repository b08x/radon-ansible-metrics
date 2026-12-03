"""Metric for counting fact-gathering module invocations."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.ansible_modules import FACT_MODULES_LIST
from ansiblemetrics.utils import extract_task_module, normalize_module_name

__all__ = ["NumFactModules"]

logger = logging.getLogger(__name__)

_FACT_MODULES = frozenset((*FACT_MODULES_LIST, "setup", "gather_facts"))


class NumFactModules(AnsibleMetric):
    """Count occurrences of fact-gathering modules in a playbook."""

    def count(self) -> int:
        """Return the number of fact-gathering module invocations.

        Returns:
            Number of fact module occurrences.
        """
        facts_modules = 0
        for task in self.tasks:
            module_name = extract_task_module(task)
            if (
                module_name is not None
                and normalize_module_name(module_name) in _FACT_MODULES
            ):
                facts_modules += 1
        return facts_modules
