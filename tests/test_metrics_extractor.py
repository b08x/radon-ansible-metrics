"""Unit tests for ansiblemetrics.metrics_extractor."""

from __future__ import annotations

from pathlib import Path
from typing import Any, cast

import pytest

from ansiblemetrics.import_metrics import general_metrics, playbook_metrics
from ansiblemetrics.metrics_extractor import extract_all, extract_role

SAMPLE_PLAYBOOK = """\
---
- name: Configure web servers
  hosts: web
  become: true
  tasks:
    - name: Install nginx
      ansible.builtin.package:
        name: nginx
        state: present
"""


def test_extract_all_does_not_mutate_registries() -> None:
    """Calling extract_all must not mutate general_metrics or playbook_metrics."""
    general_before = dict(general_metrics)
    playbook_before = dict(playbook_metrics)

    result = extract_all(SAMPLE_PLAYBOOK)

    assert general_metrics == general_before
    assert playbook_metrics == playbook_before
    assert "num_tasks" not in general_metrics
    assert isinstance(result, dict)
    assert result["num_tasks"] == 1
    assert result["num_plays"] == 1
    assert result["num_become"] == 1
    assert "readability_score" in result


def test_extract_all_none_raises_type_error() -> None:
    """Passing None to extract_all must raise TypeError."""
    with pytest.raises(TypeError, match="Expected a string"):
        extract_all(cast(Any, None))


def test_extract_role_delegates_to_role_metrics(tmp_path: Path) -> None:
    """extract_role evaluates a role directory and returns structure metrics."""
    role_dir = tmp_path / "web"
    (role_dir / "tasks").mkdir(parents=True)
    (role_dir / "tasks" / "main.yml").write_text(
        "---\n- name: Ping\n  ansible.builtin.ping:\n", encoding="utf-8"
    )
    (role_dir / "defaults").mkdir()
    (role_dir / "defaults" / "main.yml").write_text("web_port: 80\n", encoding="utf-8")

    result = extract_role(role_dir)

    assert result["role_has_tasks"] is True
    assert result["role_has_defaults"] is True
    assert result["role_total_vars"] == 1
    assert result["role_unprefixed_vars"] == 0
