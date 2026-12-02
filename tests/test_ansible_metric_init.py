from __future__ import annotations

import unittest
from typing import Any, cast

from ansiblemetrics.ansible_metric import AnsibleMetric


class TestAnsibleMetricInit(unittest.TestCase):
    emptyYmlStream: str
    invalidYmlStream: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.emptyYmlStream = ""
        cls.invalidYmlStream = "-\nHello world"

    def testNone(self) -> None:
        with self.assertRaises(TypeError):
            AnsibleMetric(script=cast(Any, None))

    def testNotPlaybookError1(self) -> None:
        with self.assertRaises(TypeError):
            AnsibleMetric(self.invalidYmlStream)

    def testNotPlaybookError2(self) -> None:
        with self.assertRaises(TypeError):
            AnsibleMetric(self.emptyYmlStream)

    def testValid1(self) -> None:
        script = """# Standards: 0.11\n---\n\n# 3.1.2 Ensure packet redirect sending is disabled\n\n- name: 3.1.2 - 
        Ensure packet redirect sending is disabled\n\tsysctl:\n\t\tignoreerrors: true\n\t\tname: "{{ item }}" 
        \n\t\tvalue: 0\n\t\tstate: present\n\twith_items:\n\t\t- "net.ipv4.conf.all.send_redirects"\n\t\t- 
        "net.ipv4.conf.default.send_redirects"\n\ttags:\n\t\t- level-1\n\t\t- section-3\n\t\t- "3.1.2"\n\t\t- 
        scored\n\n- name: 3.1.2 - Ensure packet redirect sending is disabled in active kernel parameters\n\tcommand: 
        "{{ item }}"\n\twith_items:\n\t\t- "sysctl -w net.ipv4.conf.all.send_redirects=0"\n\t\t- "sysctl -w 
        net.ipv4.conf.default.send_redirects=0"\n\t\t- "sysctl -w net.ipv4.route.flush=1"\n\ttags:\n\t\t- 
        level-1\n\t\t- section-3\n\t\t- "3.1.2"\n\t\t- scored """
        AnsibleMetric(script.expandtabs(2))


def test_tasks_traverses_play_sections_and_nested_blocks() -> None:
    playbook = """
---
- hosts: all
  pre_tasks:
    - name: pre task
      ansible.builtin.ping: {}
  tasks:
    - name: outer block
      block:
        - name: inner task
          ansible.builtin.debug:
            msg: inner
        - name: nested block
          block:
            - name: deeply nested task
              ansible.builtin.command: echo hi
      rescue:
        - name: rescue task
          ansible.builtin.debug:
            msg: rescued
      always:
        - name: always task
          ansible.builtin.debug:
            msg: always
  post_tasks:
    - name: post task
      ansible.builtin.debug:
        msg: post
  handlers:
    - name: restart app
      ansible.builtin.service:
        name: app
        state: restarted
"""
    tasks = AnsibleMetric(playbook).tasks
    names = [t.get("name") for t in tasks]
    assert names == [
        "pre task",
        "outer block",
        "inner task",
        "nested block",
        "deeply nested task",
        "rescue task",
        "always task",
        "post task",
        "restart app",
    ]


def test_tasks_traverses_task_list_with_blocks_and_null_entries() -> None:
    task_file = """
---
-
- name: block task
  block:
    - name: inside block
      ansible.builtin.copy:
        src: a
        dest: b
  always:
    - name: cleanup
      ansible.builtin.file:
        path: /tmp/a
        state: absent
"""
    tasks = AnsibleMetric(task_file).tasks
    names = [t.get("name") for t in tasks]
    assert names == ["block task", "inside block", "cleanup"]


def test_tasks_handles_null_play_sections() -> None:
    playbook = """
---
- hosts: localhost
  tasks:
  handlers:
"""
    assert AnsibleMetric(playbook).tasks == []


def test_tasks_handles_dict_play_section() -> None:
    playbook = """
---
- hosts: localhost
  tasks:
    name: single task dict
    block:
      - name: nested in dict section
        ansible.builtin.debug:
          msg: hi
"""
    tasks = AnsibleMetric(playbook).tasks
    assert [t.get("name") for t in tasks] == [
        "single task dict",
        "nested in dict section",
    ]
