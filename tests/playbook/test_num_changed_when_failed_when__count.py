from __future__ import annotations

import pytest

from ansiblemetrics.playbook.num_changed_when_failed_when import (
    NumChangedWhenFailedWhen,
)

_PLAYBOOK_NONE = """
- hosts: localhost
  tasks:
    - name: Run command without guards
      ansible.builtin.command: ls /tmp
"""

_PLAYBOOK_GUARDS = """
- hosts: localhost
  tasks:
    - name: Read-only command
      ansible.builtin.command: cat /etc/hostname
      changed_when: false
    - name: Check output
      ansible.builtin.shell: check_status.sh
      failed_when: result.rc not in [0, 2]
    - name: Both guards on same task
      ansible.builtin.command: verify.sh
      changed_when: false
      failed_when: "'ERR' in out.stdout"
"""


@pytest.mark.parametrize(
    ("script", "expected"),
    [
        (_PLAYBOOK_NONE, 0),
        (_PLAYBOOK_GUARDS, 3),
    ],
)
def test_num_changed_when_failed_when_count(script: str, expected: int) -> None:
    assert NumChangedWhenFailedWhen(script).count() == expected
