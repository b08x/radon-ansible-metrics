from __future__ import annotations

import pytest

from ansiblemetrics.playbook.num_become import NumBecome

_PLAYBOOK_NONE = """
- hosts: localhost
  become: false
  tasks:
    - name: Ping
      ansible.builtin.ping:
"""

_PLAYBOOK_PLAY_AND_TASK_BECOME = """
- hosts: all
  become: true
  tasks:
    - name: Install package
      ansible.builtin.package:
        name: git
        state: present
    - name: Restart service as root
      ansible.builtin.service:
        name: nginx
        state: restarted
      become: yes
"""

_TASK_LIST_BECOME = """
- name: Task with become
  ansible.builtin.command: id
  become: true
"""


@pytest.mark.parametrize(
    ("script", "expected"),
    [
        (_PLAYBOOK_NONE, 0),
        (_PLAYBOOK_PLAY_AND_TASK_BECOME, 2),
        (_TASK_LIST_BECOME, 1),
    ],
)
def test_num_become_count(script: str, expected: int) -> None:
    assert NumBecome(script).count() == expected
