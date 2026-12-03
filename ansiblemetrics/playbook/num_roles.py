from __future__ import annotations

from typing import Any

from ansiblemetrics.ansible_metric import AnsibleMetric


def _enqueue_nested(value: Any, stack: list[Any]) -> None:
    """Push nested dict or list-of-dict values onto the traversal stack."""
    if type(value) is dict:
        stack.append(value)
    elif type(value) is list:
        stack.extend([item for item in value if type(item) is dict])


def _collect_roles(value: Any, stack: list[Any], roles: set[Any]) -> None:
    """Collect role names and enqueue role dicts from a ``roles`` entry."""
    for item in value:
        if type(item) is dict:
            stack.append(item)
        else:
            roles.add(item)


def _process_roles_dict(
    mapping: dict[Any, Any], stack: list[Any], roles: set[Any]
) -> None:
    """Extract roles from a mapping and enqueue nested structures."""
    for key, value in mapping.items():
        if key == "roles":
            _collect_roles(value, stack, roles)
        elif key == "role":
            roles.add(value)
        else:
            _enqueue_nested(value, stack)


class NumRoles(AnsibleMetric):
    """This class measures the number of roles in a playbook."""

    def count(self) -> int:
        """Return the number of roles.

        Example
        -------
        .. highlight:: python
        .. code-block:: python

            from ansiblemetrics.general.num_roles import NumRoles

            playbook = '''
            ---
            - hosts: all
              roles:
              - common  # 1st role

            - hosts: dbservers
              roles:
              - db  # 2nd role

            '''

            NumRoles(playbook).count()

            >> 2

        Returns
        -------
        int
            number of roles

        """

        stack: list[Any] = self.playbook
        roles: set[Any] = set()

        while stack:
            d = stack.pop(0)

            if not d or type(d) is not dict:
                continue

            _process_roles_dict(d, stack, roles)

        return len(roles)
