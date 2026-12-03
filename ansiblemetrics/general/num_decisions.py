from __future__ import annotations

import re
from typing import Any

from ansiblemetrics.ansible_metric import AnsibleMetric

__all__ = ["NumDecisions"]

regex = re.compile(r"\band\b | \bor\b | \bnot\b", flags=re.VERBOSE)
_WHEN_KEYS = frozenset({"when", "changed_when", "failed_when"})


def _count_when_decisions(key: Any, value: Any, stack: list[Any]) -> int:
    """Count decisions in a single ``when``/``changed_when``/``failed_when`` value."""
    if type(value) is str:
        return len(regex.findall(value))
    if type(value) is list:
        stack.extend({key: item} for item in value)
        return len(value) - 1
    return 0


def _enqueue_nested_dicts(value: Any, stack: list[Any]) -> None:
    """Enqueue nested mappings from a dict or list value."""
    if isinstance(value, dict):
        stack.append(value)
    elif isinstance(value, list):
        for item in value:
            if type(item) is dict:
                stack.append(item)


def _count_decisions_in_dict(mapping: dict[Any, Any], stack: list[Any]) -> int:
    """Count decisions in a mapping and enqueue nested mappings."""
    decisions = 0
    for key, value in mapping.items():
        if key in _WHEN_KEYS:
            decisions += _count_when_decisions(key, value, stack)
        else:
            _enqueue_nested_dicts(value, stack)
    return decisions


class NumDecisions(AnsibleMetric):
    """This class implements the metric 'Number of decisions' in an Ansible script.

    A decision is a Boolean expression composed of conditions and one or more Boolean operators.
    Decisions are identified by the following logical operators: ```and, or, not```.
    """

    def count(self) -> int:
        """Return the number of decisions.

        Example
        -------
        .. highlight:: python
        .. code-block:: python

            from ansiblemetrics.general.num_decisions import NumDecisions

            playbook = '''
            - hosts: all
              vars:
              - hello_msg: "Hello World"

              tasks:
              - debug:
                  msg: "{{ hello_msg }}"
                when: "Hello" in hello_msg and "World" in hello_msg   # 1st decision

              - debug:
                  msg: "Goodbye World"
                when:
                    - "World" in hello_msg and not "Hello" in hello_msg    # 2nd (and) and 3rd (not) decision
            '''

            NumDecisions(playbook).count()

            >> 3

        Returns
        -------
        int
            Number of decisions
        """

        decisions = 0

        stack: list[Any] = self.playbook

        while stack:
            d = stack.pop(0)

            if not d or type(d) is not dict:
                continue

            decisions += _count_decisions_in_dict(d, stack)

        return decisions
