from __future__ import annotations

import pytest

from ansiblemetrics.playbook.num_non_fqcn_modules import NumNonFqcnModules

_PLAYBOOK_ALL_FQCN = """
- hosts: localhost
  tasks:
    - name: Ensure directory exists
      ansible.builtin.file:
        path: /tmp/demo
        state: directory
    - name: Manage authorized key
      ansible.posix.authorized_key:
        user: deploy
        key: ssh-rsa AAAA
"""

_PLAYBOOK_MIXED = """
- hosts: localhost
  tasks:
    - name: Legacy file task
      file:
        path: /tmp/a
        state: touch
    - name: FQCN debug task
      ansible.builtin.debug:
        msg: ok
    - name: Legacy custom module
      my_custom_mod:
        arg: 1
"""

_TASK_LIST_BLOCK = """
- name: Block container should not count as non-FQCN module
  block:
    - name: Legacy command inside block
      command: echo hi
    - name: FQCN command inside block
      ansible.builtin.command: echo bye
"""


@pytest.mark.parametrize(
    ("script", "expected"),
    [
        (_PLAYBOOK_ALL_FQCN, 0),
        (_PLAYBOOK_MIXED, 2),
        (_TASK_LIST_BLOCK, 1),
    ],
)
def test_num_non_fqcn_modules_count(script: str, expected: int) -> None:
    assert NumNonFqcnModules(script).count() == expected
