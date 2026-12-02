"""Unit tests for ansiblemetrics.command_line."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ansiblemetrics.command_line import VERSION, cli, load_source


def _write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def test_cli_single_file_json_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Single-file CLI invocation prints JSON metrics to stdout."""
    playbook = _write(
        tmp_path / "site.yml",
        """\
---
- name: Simple play
  hosts: all
  tasks:
    - name: Ping
      ansible.builtin.ping:
""",
    )
    monkeypatch.setattr(
        "sys.argv", ["ansible-metrics", "--omit-zero-metrics", str(playbook)]
    )

    cli()

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert payload["filepath"] == str(playbook)
    assert payload["num_plays"] == 1
    assert payload["num_tasks"] == 1


def test_cli_single_file_csv_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Single-file CLI invocation with --format csv prints CSV output."""
    playbook = _write(
        tmp_path / "site.yml",
        """\
---
- name: Simple play
  hosts: all
  tasks:
    - name: Ping
      ansible.builtin.ping:
""",
    )
    monkeypatch.setattr(
        "sys.argv", ["ansible-metrics", "--format", "csv", str(playbook)]
    )

    cli()

    captured = capsys.readouterr()
    lines = captured.out.strip().splitlines()
    assert len(lines) == 2
    assert "filepath" in lines[0]
    assert str(playbook) in lines[1]


def test_cli_recursive_mode(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """CLI --recursive analyzes entry playbook and included files/roles."""
    entry = _write(
        tmp_path / "site.yml",
        """\
---
- name: Main play
  hosts: all
  tasks:
    - name: Include tasks
      include_tasks: sub.yml
""",
    )
    _write(
        tmp_path / "sub.yml",
        """\
---
- name: Sub task
  ansible.builtin.debug:
    msg: ok
""",
    )
    monkeypatch.setattr("sys.argv", ["ansible-metrics", "-r", str(entry)])

    cli()

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert len(payload["files"]) == 2
    assert payload["aggregated"]["num_tasks"] == 2


def test_cli_role_directory_reporting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """CLI --role reports role structure and variable hygiene metrics."""
    role_dir = tmp_path / "myrole"
    _write(
        role_dir / "tasks" / "main.yml",
        "---\n- name: Ping\n  ansible.builtin.ping:\n",
    )
    _write(role_dir / "defaults" / "main.yml", "myrole_port: 8080\n")
    monkeypatch.setattr("sys.argv", ["ansible-metrics", "--role", str(role_dir)])

    cli()

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert payload["rolepath"] == str(role_dir)
    assert payload["role_has_tasks"] is True
    assert payload["role_has_defaults"] is True
    assert payload["role_unprefixed_vars"] == 0


def test_cli_version_is_bumped() -> None:
    """CLI VERSION reflects modernized release."""
    assert VERSION >= "0.5.0"


def test_cli_directory_and_dest_json_csv(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """CLI processes a directory of YAML files and writes JSON/CSV to --dest."""
    playbooks = tmp_path / "playbooks"
    _write(playbooks / "a.yml", "---\n- hosts: all\n  tasks:\n    - ping:\n")
    _write(playbooks / "b.yaml", "---\n- hosts: all\n  tasks:\n    - ping:\n")
    dest_json = tmp_path / "out.json"
    monkeypatch.setattr(
        "sys.argv", ["ansible-metrics", "-d", str(dest_json), str(playbooks)]
    )
    cli()
    saved = json.loads(dest_json.read_text(encoding="utf-8"))
    assert len(saved) == 2

    dest_csv = tmp_path / "out.csv"
    monkeypatch.setattr(
        "sys.argv",
        [
            "ansible-metrics",
            "--format",
            "csv",
            "-d",
            str(dest_csv),
            str(playbooks / "a.yml"),
        ],
    )
    cli()
    assert "num_tasks" in dest_csv.read_text(encoding="utf-8")


def test_cli_autodetects_role_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """CLI auto-detects a role directory without --role."""
    role_dir = tmp_path / "autorole"
    _write(
        role_dir / "tasks" / "main.yml", "---\n- name: Ping\n  ansible.builtin.ping:\n"
    )
    monkeypatch.setattr("sys.argv", ["ansible-metrics", str(role_dir)])
    cli()
    payload = json.loads(capsys.readouterr().out)
    assert payload["rolepath"] == str(role_dir)


def test_load_source_missing_path(tmp_path: Path) -> None:
    """load_source returns empty dict when path does not exist."""
    assert load_source(str(tmp_path / "missing.yml")) == {}
