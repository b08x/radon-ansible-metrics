"""Metric for counting shell/command module invocations."""

from __future__ import annotations

import logging

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.ansible_modules import COMMANDS_MODULES
from ansiblemetrics.utils import extract_task_module, normalize_module_name

__all__ = ["NumCommands"]

logger = logging.getLogger(__name__)

_COMMAND_MODULES = frozenset(COMMANDS_MODULES)


class NumCommands(AnsibleMetric):
    """Count occurrences of command-execution modules in a playbook."""

    def count(self) -> int:
        """Return the number of command-execution module invocations.

        Returns:
            Number of command tasks.
        """
        commands = 0
        for task in self.tasks:
            module_name = extract_task_module(task)
            if (
                module_name is not None
                and normalize_module_name(module_name) in _COMMAND_MODULES
            ):
                commands += 1
        return commands
