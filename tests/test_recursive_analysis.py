"""Unit tests for recursive playbook and role traversal."""

from __future__ import annotations

from pathlib import Path

import pytest

from ansiblemetrics.recursive_extractor import extract_recursive


def _write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def test_extract_recursive_follows_imports_includes_and_roles(tmp_path: Path) -> None:
    """Recursive traversal resolves import_playbook, include_tasks, and local roles."""
    entry = _write(
        tmp_path / "site.yml",
        """\
---
- name: Main play
  hosts: all
  roles:
    - common
  tasks:
    - name: Include extra tasks
      ansible.builtin.include_tasks: tasks/extra.yml

- name: Secondary play
  ansible.builtin.import_playbook: web.yml
""",
    )
    _write(
        tmp_path / "tasks" / "extra.yml",
        """\
---
- name: Extra debug
  ansible.builtin.debug:
    msg: hello
""",
    )
    _write(
        tmp_path / "web.yml",
        """\
---
- name: Web play
  hosts: web
  tasks:
    - name: Import role
      ansible.builtin.import_role:
        name: nginx
""",
    )
    _write(
        tmp_path / "roles" / "common" / "tasks" / "main.yml",
        """\
---
- name: Include os tasks
  import_tasks: setup.yml
""",
    )
    _write(
        tmp_path / "roles" / "common" / "tasks" / "setup.yml",
        """\
---
- name: Install git
  ansible.builtin.package:
    name: git
    state: present
""",
    )
    _write(
        tmp_path / "roles" / "common" / "handlers" / "main.yml",
        """\
---
- name: Restart common
  ansible.builtin.debug:
    msg: restarted
""",
    )
    _write(
        tmp_path / "roles" / "common" / "defaults" / "main.yml",
        "common_enabled: true\n",
    )
    _write(
        tmp_path / "roles" / "nginx" / "tasks" / "main.yml",
        """\
---
- name: Ensure nginx
  ansible.builtin.service:
    name: nginx
    state: started
""",
    )

    result = extract_recursive(entry)

    assert len(result["files"]) == 7
    assert len(result["roles"]) == 2
    assert result["unresolved"] == []
    agg = result["aggregated"]
    assert agg["num_tasks"] >= 6
    assert agg["num_plays"] == 3
    assert agg["roles_analyzed"] == 2
    assert agg["role_total_vars"] == 1
    assert agg["role_unprefixed_vars"] == 0
    assert "readability_score" in agg


def test_extract_recursive_prevents_cycles(tmp_path: Path) -> None:
    """Cyclic include_tasks / import_playbook references do not loop infinitely."""
    a_yml = _write(
        tmp_path / "a.yml",
        """\
---
- name: Task A
  include_tasks: b.yml
""",
    )
    _write(
        tmp_path / "b.yml",
        """\
---
- name: Task B
  ansible.builtin.import_tasks:
    file: a.yml
""",
    )

    result = extract_recursive(a_yml)

    assert len(result["files"]) == 2
    assert result["aggregated"]["num_tasks"] == 2
    assert result["unresolved"] == []


def test_extract_recursive_records_missing_and_templated_targets(
    tmp_path: Path,
) -> None:
    """Missing files and Jinja-templated paths are recorded in unresolved."""
    entry = _write(
        tmp_path / "site.yml",
        """\
---
- name: Play with dynamic and missing targets
  hosts: all
  roles:
    - missing_role
  tasks:
    - name: Dynamic tasks
      include_tasks: "{{ ansible_os_family }}.yml"
    - name: Missing tasks
      import_tasks: does_not_exist.yml
    - name: Dynamic role
      include_role:
        name: "{{ target_role }}"
""",
    )

    result = extract_recursive(entry)

    assert len(result["files"]) == 1
    assert result["roles"] == {}
    assert set(result["unresolved"]) == {
        "missing_role",
        "{{ ansible_os_family }}.yml",
        "does_not_exist.yml",
        "{{ target_role }}",
    }


def test_extract_recursive_missing_entry_raises(tmp_path: Path) -> None:
    """Non-existent entry path raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        extract_recursive(tmp_path / "nonexistent.yml")


def test_extract_recursive_resolves_sibling_roles_from_playbooks_subdir(
    tmp_path: Path,
) -> None:
    """Playbook in playbooks/ resolves sibling ../roles/<role_name> directories."""
    entry = _write(
        tmp_path / "playbooks" / "workstation.yml",
        """\
---
- name: Workstation play
  hosts: localhost
  roles:
    - common
  tasks:
    - name: Import web role
      ansible.builtin.import_role:
        name: web
""",
    )
    _write(
        tmp_path / "roles" / "common" / "tasks" / "main.yml",
        "---\n- name: Common task\n  ansible.builtin.debug:\n    msg: common\n",
    )
    _write(
        tmp_path / "roles" / "web" / "tasks" / "main.yml",
        "---\n- name: Web task\n  ansible.builtin.debug:\n    msg: web\n",
    )

    result = extract_recursive(entry)

    assert len(result["roles"]) == 2
    assert result["unresolved"] == []
    assert result["aggregated"]["roles_analyzed"] == 2


def test_extract_recursive_resolves_current_parent_and_entry_parent_roles(
    tmp_path: Path,
) -> None:
    """Role resolution checks current_file.parent.parent, entry_dir, and entry_dir.parent."""
    project_dir = tmp_path / "project"
    entry = _write(
        project_dir / "site.yml",
        """\
---
- name: Root play
  ansible.builtin.import_playbook: sub/playbooks/app.yml
""",
    )
    _write(
        project_dir / "sub" / "playbooks" / "app.yml",
        """\
---
- name: App play
  hosts: app
  roles:
    - db
  tasks:
    - name: Include entry-level role
      include_role:
        name: local_entry
    - name: Include parent-level role
      include_role:
        name: shared_parent
""",
    )
    _write(
        project_dir / "sub" / "roles" / "db" / "tasks" / "main.yml",
        "---\n- name: DB task\n  ansible.builtin.debug:\n    msg: db\n",
    )
    _write(
        project_dir / "roles" / "local_entry" / "tasks" / "main.yml",
        "---\n- name: Entry task\n  ansible.builtin.debug:\n    msg: entry\n",
    )
    _write(
        tmp_path / "roles" / "shared_parent" / "tasks" / "main.yml",
        "---\n- name: Shared task\n  ansible.builtin.debug:\n    msg: shared\n",
    )

    result = extract_recursive(entry)

    assert len(result["roles"]) == 3
    assert result["unresolved"] == []
    assert result["aggregated"]["roles_analyzed"] == 3


@pytest.mark.parametrize("cfg_rel_dir", ["sub", ".", ".."])
def test_extract_recursive_resolves_roles_path_from_ansible_cfg(
    tmp_path: Path, cfg_rel_dir: str
) -> None:
    """Role resolution reads colon-separated roles_path from ansible.cfg."""
    project_dir = tmp_path / "workspace" / "project"
    entry = _write(
        project_dir / "site.yml",
        """\
---
- name: Root play
  ansible.builtin.import_playbook: sub/app.yml
""",
    )
    _write(
        project_dir / "sub" / "app.yml",
        """\
---
- name: Configured roles play
  hosts: all
  roles:
    - alpha
    - beta
""",
    )
    cfg_dir = (project_dir / cfg_rel_dir).resolve()
    _write(
        cfg_dir / "ansible.cfg",
        """\
[defaults]
ansible_managed = Managed %Y-%m-%d
roles_path = ./custom_roles:../shared_roles
""",
    )
    _write(
        cfg_dir / "custom_roles" / "alpha" / "tasks" / "main.yml",
        "---\n- name: Alpha\n  ansible.builtin.debug:\n    msg: alpha\n",
    )
    _write(
        cfg_dir.parent / "shared_roles" / "beta" / "tasks" / "main.yml",
        "---\n- name: Beta\n  ansible.builtin.debug:\n    msg: beta\n",
    )

    result = extract_recursive(entry)

    assert len(result["roles"]) == 2
    assert result["unresolved"] == []


def test_extract_recursive_role_precedence_and_missing_explicit_path(
    tmp_path: Path,
) -> None:
    """First matching role directory wins and missing explicit paths are unresolved."""
    entry = _write(
        tmp_path / "playbooks" / "site.yml",
        """\
---
- name: Precedence play
  hosts: all
  roles:
    - common
    - ../roles/missing_explicit
    - /nonexistent/abs_role
""",
    )
    preferred = _write(
        tmp_path / "playbooks" / "roles" / "common" / "tasks" / "main.yml",
        "---\n- name: Preferred\n  ansible.builtin.debug:\n    msg: preferred\n",
    )
    _write(
        tmp_path / "roles" / "common" / "tasks" / "main.yml",
        "---\n- name: Fallback\n  ansible.builtin.debug:\n    msg: fallback\n",
    )

    result = extract_recursive(entry)

    expected_role_dir = str(preferred.parent.parent.resolve())
    assert list(result["roles"].keys()) == [expected_role_dir]
    assert result["unresolved"] == [
        "../roles/missing_explicit",
        "/nonexistent/abs_role",
    ]
