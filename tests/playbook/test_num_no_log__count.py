from __future__ import annotations

import pytest

from ansiblemetrics.playbook.num_no_log import NumNoLog

_PLAYBOOK_NONE = """
- hosts: localhost
  tasks:
    - name: Print message
      ansible.builtin.debug:
        msg: hello
"""

_PLAYBOOK_WITH_NO_LOG = """
- hosts: localhost
  tasks:
    - name: Create user with secret
      ansible.builtin.user:
        name: app
        password: "{{ secret }}"
      no_log: true
    - name: Conditional no_log
      ansible.builtin.command: echo secret
      no_log: "{{ not debug_mode }}"
    - name: Explicitly disabled no_log
      ansible.builtin.debug:
        msg: public
      no_log: false
"""


@pytest.mark.parametrize(
    ("script", "expected"),
    [
        (_PLAYBOOK_NONE, 0),
        (_PLAYBOOK_WITH_NO_LOG, 2),
    ],
)
def test_num_no_log_count(script: str, expected: int) -> None:
    assert NumNoLog(script).count() == expected
