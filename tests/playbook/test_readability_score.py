"""Unit tests for AST-weighted readability scoring."""

from __future__ import annotations

from typing import Any

import pytest

from ansiblemetrics.import_metrics import playbook_metrics
from ansiblemetrics.playbook.readability_score import ReadabilityScore


def test_registered_in_playbook_metrics() -> None:
    """ReadabilityScore is registered under 'readability_score' in playbook_metrics."""
    assert "readability_score" in playbook_metrics
    assert playbook_metrics["readability_score"] is ReadabilityScore


@pytest.mark.parametrize("bad_input", [None, "", "   \n# just a comment\n", ":\n  - ["])
def test_invalid_inputs_raise_type_error(bad_input: Any) -> None:
    """Invalid, empty, or None inputs raise TypeError."""
    with pytest.raises(TypeError):
        ReadabilityScore(bad_input)


def test_clean_named_task_scores_zero() -> None:
    """A concise named task using an FQCN module has zero readability penalty."""
    script = """---
- hosts: all
  tasks:
    - name: Print greeting
      ansible.builtin.debug:
        msg: "Hello {{ user_name }}"
"""
    metric = ReadabilityScore(script)
    assert metric.count() == 0
    assert metric.breakdown() == {
        "blocks": 0,
        "conditionals": 0,
        "loops": 0,
        "jinja2": 0,
        "commands": 0,
        "signatures": 0,
        "task_density": 0,
    }


def test_block_rescue_always_and_nesting() -> None:
    """Blocks score +1 per block section plus +1 per nesting level."""
    script = """---
- hosts: all
  tasks:
    - name: Outer block
      block:
        - name: Inner task
          ansible.builtin.debug:
            msg: ok
        - name: Nested block
          block:
            - name: Deep task
              ansible.builtin.debug:
                msg: deep
      rescue:
        - name: Recover
          ansible.builtin.debug:
            msg: rescue
      always:
        - name: Cleanup
          ansible.builtin.debug:
            msg: always
"""
    metric = ReadabilityScore(script)
    # Outer block (1+0) + rescue (1+0) + always (1+0) + inner block (1+1) = 5
    assert metric.breakdown()["blocks"] == 5
    assert metric.count() == 5


@pytest.mark.parametrize(
    ("when_yaml", "expected"),
    [
        ('when: ansible_os_family == "Debian"', 1),
        ("when: a == 1 and b == 2", 2),
        ("when: a == 1 or b == 2", 2),
        ("when: |\n          a == 1\n          and b == 2", 2),
        ("when:\n          - a == 1\n          - b == 2", 3),
    ],
)
def test_when_conditionals_scoring(when_yaml: str, expected: int) -> None:
    """Conditionals score +1 per condition plus +1 for compound/multiline forms."""
    script = f"""---
- hosts: all
  tasks:
    - name: Conditional task
      ansible.builtin.debug:
        msg: hi
      {when_yaml}
"""
    metric = ReadabilityScore(script)
    assert metric.breakdown()["conditionals"] == expected


@pytest.mark.parametrize(
    ("task_body", "expected_loops", "expected_conditionals"),
    [
        (
            """      ansible.builtin.debug:
        msg: "{{ item }}"
      loop:
        - a
        - b""",
            1,
            0,
        ),
        (
            """      ansible.builtin.debug:
        msg: "{{ item }}"
      with_items:
        - a
        - b""",
            1,
            0,
        ),
        (
            """      ansible.builtin.debug:
        msg: "{{ item }}"
      loop:
        - a
        - b
      when: item != 'a'""",
            2,
            1,
        ),
    ],
)
def test_loops_and_loop_filtering(
    task_body: str, expected_loops: int, expected_conditionals: int
) -> None:
    """Loops score +1, and +1 extra when combined with when."""
    script = f"""---
- hosts: all
  tasks:
    - name: Looped task
{task_body}
"""
    metric = ReadabilityScore(script)
    assert metric.breakdown()["loops"] == expected_loops
    assert metric.breakdown()["conditionals"] == expected_conditionals


@pytest.mark.parametrize(
    ("expr", "expected_jinja"),
    [
        ("{{ simple_var }}", 0),
        ("{{ a | lower | trim }}", 0),
        ("{{ 'yes' if enabled else 'no' }}", 1),
        ("{{ a | default('') | lower | trim }}", 1),
        ("{{ lookup('env', 'HOME') }}", 1),
        ("{{ lookup('env', 'X') | default('a') | lower | trim if ok else 'none' }}", 3),
    ],
)
def test_inline_jinja2_scoring(expr: str, expected_jinja: int) -> None:
    """Inline Jinja2 scores +1 per ternary, >2 filter chain, or lookup() call."""
    script = f"""---
- hosts: all
  tasks:
    - name: Jinja task
      ansible.builtin.debug:
        msg: "{expr}"
"""
    metric = ReadabilityScore(script)
    assert metric.breakdown()["jinja2"] == expected_jinja


@pytest.mark.parametrize(
    ("module_block", "expected_commands"),
    [
        ("shell: echo hello", 2),
        ("ansible.builtin.command: ls -la", 2),
        ("ansible.builtin.raw: uname -a", 2),
        ("ansible.builtin.shell: cat /etc/passwd | grep root | wc -l", 4),
        ("ansible.builtin.shell: echo $(date)", 3),
        ("ansible.builtin.shell: echo `hostname`", 3),
        ("ansible.builtin.shell:\n        cmd: ps aux | grep $(whoami)", 4),
    ],
)
def test_shell_command_raw_scoring(module_block: str, expected_commands: int) -> None:
    """Shell/command/raw tasks score +2 plus +1 per pipe or subshell."""
    script = f"""---
- hosts: all
  tasks:
    - name: Run command
      {module_block}
"""
    metric = ReadabilityScore(script)
    assert metric.breakdown()["commands"] == expected_commands


def test_signature_parameter_threshold_scoring() -> None:
    """Role and include/import tasks score +1 per variable beyond 4."""
    script = """---
- hosts: all
  roles:
    - role: ok_role
      vars:
        a: 1
        b: 2
        c: 3
        d: 4
    - role: heavy_role
      v1: 1
      v2: 2
      v3: 3
      v4: 4
      v5: 5
      v6: 6
  tasks:
    - name: Include tasks with 5 vars
      ansible.builtin.include_tasks: extra.yml
      vars:
        a: 1
        b: 2
        c: 3
        d: 4
        e: 5
    - name: Import role with 6 vars
      import_role:
        name: other
      vars:
        a: 1
        b: 2
        c: 3
        d: 4
        e: 5
        f: 6
"""
    metric = ReadabilityScore(script)
    # heavy_role: 6 - 4 = 2; include_tasks: 5 - 4 = 1; import_role: 6 - 4 = 2 => 5
    assert metric.breakdown()["signatures"] == 5


def test_task_density_and_unnamed_tasks() -> None:
    """Tasks lacking name: or exceeding 15 lines score +1 in task_density."""
    long_lines = "\n".join(f"          k{i}: v{i}" for i in range(15))
    script = f"""---
- hosts: all
  tasks:
    - ansible.builtin.debug:
        msg: unnamed
    - name: Long named task
      ansible.builtin.template:
        src: foo.j2
        dest: /tmp/foo
        vars:
{long_lines}
"""
    metric = ReadabilityScore(script)
    assert metric.breakdown()["task_density"] == 2


def test_count_equals_sum_of_breakdown_across_sections() -> None:
    """Total count() equals sum(breakdown().values()) across pre_tasks, tasks, post_tasks, handlers."""
    script = """---
- hosts: all
  pre_tasks:
    - ansible.builtin.shell: echo $(date) | cat
  tasks:
    - name: Main task
      ansible.builtin.debug:
        msg: "{{ lookup('env', 'USER') }}"
      when: ansible_os_family == "Debian"
  post_tasks:
    - name: Post loop
      ansible.builtin.debug:
        msg: "{{ item }}"
      loop: [1, 2]
      when: item > 0
  handlers:
    - name: Restart service
      ansible.builtin.service:
        name: nginx
        state: restarted
"""
    metric = ReadabilityScore(script)
    bd = metric.breakdown()
    assert metric.count() == sum(bd.values())
    assert bd["commands"] == 4
    assert bd["task_density"] == 1
    assert bd["jinja2"] == 1
    assert bd["conditionals"] == 2
    assert bd["loops"] == 2
