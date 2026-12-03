"""Unit tests for role-level structure and hygiene metrics."""

from __future__ import annotations

from pathlib import Path

import pytest

from ansiblemetrics.metrics_extractor import extract_role
from ansiblemetrics.role import RoleMetrics, extract_role_metrics


def _write_file(path: Path, content: str = "") -> None:
    """Create parent directories and write text content to a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_extract_role_missing_path_raises_file_not_found(tmp_path: Path) -> None:
    """Raise FileNotFoundError when the role path does not exist."""
    missing = tmp_path / "nonexistent_role"
    with pytest.raises(FileNotFoundError):
        extract_role(missing)


def test_extract_role_file_path_raises_not_a_directory(tmp_path: Path) -> None:
    """Raise NotADirectoryError when the role path points to a regular file."""
    file_path = tmp_path / "not_a_dir.yml"
    file_path.write_text("---\n", encoding="utf-8")
    with pytest.raises(NotADirectoryError):
        extract_role(file_path)


def test_extract_role_empty_directory(tmp_path: Path) -> None:
    """Return zeroed structure and variable counts for an empty role directory."""
    role_dir = tmp_path / "empty_role"
    role_dir.mkdir()

    result = extract_role(role_dir)

    assert result["role_has_argument_specs"] is False
    assert result["role_has_defaults"] is False
    assert result["role_has_handlers"] is False
    assert result["role_has_tasks"] is False
    assert result["role_has_meta"] is False
    assert result["role_total_vars"] == 0
    assert result["role_unprefixed_vars"] == 0
    assert result["role_structure_score"] == 0


@pytest.mark.parametrize("ext", [".yml", ".yaml"])
def test_extract_role_full_best_practice_structure(tmp_path: Path, ext: str) -> None:
    """Detect all standard role files/directories with either .yml or .yaml."""
    role_dir = tmp_path / "webserver"
    _write_file(
        role_dir / "tasks" / f"main{ext}",
        "---\n- name: Ping\n  ansible.builtin.ping:\n",
    )
    _write_file(
        role_dir / "handlers" / f"main{ext}",
        "---\n- name: Restart\n  ansible.builtin.debug:\n",
    )
    _write_file(role_dir / "defaults" / f"main{ext}", "---\nwebserver_port: 80\n")
    _write_file(role_dir / "vars" / f"main{ext}", "---\nwebserver_pkg: nginx\n")
    _write_file(role_dir / "meta" / f"main{ext}", "---\ngalaxy_info:\n  author: test\n")
    _write_file(
        role_dir / "meta" / f"argument_specs{ext}", "---\nargument_specs:\n  main: {}\n"
    )
    (role_dir / "templates").mkdir()
    (role_dir / "files").mkdir()
    _write_file(role_dir / "README.md", "# webserver\n")

    result = extract_role(str(role_dir))

    assert result["role_has_argument_specs"] is True
    assert result["role_has_defaults"] is True
    assert result["role_has_handlers"] is True
    assert result["role_has_tasks"] is True
    assert result["role_has_meta"] is True
    assert result["role_total_vars"] == 2
    assert result["role_unprefixed_vars"] == 0
    assert result["role_structure_score"] == 9


def test_extract_role_variable_prefix_hygiene(tmp_path: Path) -> None:
    """Count total and unprefixed variables across defaults/ and vars/."""
    role_dir = tmp_path / "nginx"
    _write_file(
        role_dir / "defaults" / "main.yml",
        "---\nnginx_port: 80\nnginx_config:\n  nested_key: value\nlisten_addr: 0.0.0.0\n",
    )
    _write_file(
        role_dir / "vars" / "Debian.yaml",
        "---\nnginx_user: www-data\nworker_processes: 4\n",
    )

    result = extract_role(role_dir)

    assert result["role_total_vars"] == 5
    assert result["role_unprefixed_vars"] == 2


def test_extract_role_handles_empty_and_invalid_var_files(tmp_path: Path) -> None:
    """Ignore empty or malformed YAML files in defaults/ and vars/ gracefully."""
    role_dir = tmp_path / "db"
    _write_file(role_dir / "defaults" / "main.yml", "---\n")
    _write_file(role_dir / "vars" / "broken.yml", ":\n  - [unclosed\n")
    _write_file(role_dir / "vars" / "list.yml", "- just_a_list_item\n")
    _write_file(role_dir / "vars" / "valid.yml", "db_name: app\nunprefixed: 1\n")

    result = extract_role(role_dir)

    assert result["role_has_defaults"] is True
    assert result["role_total_vars"] == 2
    assert result["role_unprefixed_vars"] == 1


def test_role_metrics_class_matches_extract_role(tmp_path: Path) -> None:
    """RoleMetrics and extract_role_metrics return identical results to extract_role."""
    role_dir = tmp_path / "cache"
    _write_file(role_dir / "tasks" / "main.yml", "---\n")
    _write_file(role_dir / "defaults" / "main.yml", "cache_size: 128\nttl: 60\n")

    expected = extract_role(role_dir)
    assert RoleMetrics(role_dir).count() == expected
    assert extract_role_metrics(role_dir) == expected
