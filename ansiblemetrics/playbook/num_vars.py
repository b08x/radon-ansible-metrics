from __future__ import annotations

from typing import Any

from ansiblemetrics.ansible_metric import AnsibleMetric


def _enqueue_nested(value: Any, stack: list[Any]) -> None:
    """Push nested dict or list-of-dict values onto the traversal stack."""
    if type(value) is dict:
        stack.append(value)
    elif type(value) is list:
        stack.extend([item for item in value if type(item) is dict])


def _count_vars_in_dict(mapping: dict[Any, Any], stack: list[Any]) -> int:
    """Count variables in a mapping and enqueue nested structures."""
    total = 0
    for key, value in mapping.items():
        if not value:
            continue
        if key == "vars":
            total += len(value)
        elif key == "register":
            total += 1
        else:
            _enqueue_nested(value, stack)
    return total


class NumVars(AnsibleMetric):
    """This class measures the number of variables in a playbook.

    TODO add support for included and imported variables
    """

    def count(self) -> int:
        """Return the number of variables.

        Example
        -------
        .. highlight:: python
        .. code-block:: python

            from ansiblemetrics.general.num_vars import NumVars

            playbook = '''
            - hosts: all
              remote_user: root
              vars:
                favcolor: blue                      # 1st variable
              vars_files:                           # vars_files is not supported by this version
              - /vars/external_vars.yml
            '''

            NumVars(playbook).count()

            >> 1

        Returns
        -------
        int
            number of variables.

        """
        stack: list[Any] = self.playbook
        vars_count = 0
        while stack:
            d = stack.pop(0)

            if not d or type(d) is not dict:
                continue

            vars_count += _count_vars_in_dict(d, stack)

        return vars_count
