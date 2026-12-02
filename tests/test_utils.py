from __future__ import annotations

import pytest

from ansiblemetrics import utils


def test_all_keys() -> None:
    d = {
        "keyA": {"keyB": "valueB"},
        "keyC": ["valueC1", "valueC2"],
        "keyD": "hello world",
    }
    keys = utils.all_keys(d)
    assert len(keys) == 4
    assert "keyA" in keys
    assert "keyB" in keys
    assert "keyC" in keys
    assert "keyD" in keys


def test_all_values() -> None:
    d = {
        "keyA": {"keyB": "valueB"},
        "keyC": ["valueC1", "valueC2"],
        "keyD": "hello world",
    }
    values = utils.all_values(d)
    assert len(values) == 4
    assert "valueB" in values
    assert "valueC1" in values
    assert "valueC2" in values
    assert "hello world" in values


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("ansible.builtin.copy", True),
        ("ansible.legacy.command", True),
        ("community.general.ufw", True),
        ("ns.col.sub.mod", True),
        ("my_ns.my_col.my-mod_1", True),
        ("copy", False),
        ("ansible.copy", False),
        ("", False),
        (".a.b", False),
        ("a..b", False),
        ("a.b.", False),
        ("a b.c.d", False),
    ],
)
def test_is_fqcn(name: str, expected: bool) -> None:
    assert utils.is_fqcn(name) is expected


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("ansible.builtin.copy", ("ansible", "builtin", "copy")),
        ("community.general.ufw", ("community", "general", "ufw")),
        ("ns.col.sub.mod", ("ns", "col", "sub.mod")),
        ("copy", (None, None, "copy")),
        ("", (None, None, "")),
    ],
)
def test_split_fqcn(name: str, expected: tuple[str | None, str | None, str]) -> None:
    assert utils.split_fqcn(name) == expected


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("ansible.builtin.copy", "copy"),
        ("ansible.legacy.shell", "shell"),
        ("community.general.ufw", "ufw"),
        ("ns.col.sub.mod", "mod"),
        ("copy", "copy"),
        ("", ""),
    ],
)
def test_normalize_module_name(name: str, expected: str) -> None:
    assert utils.normalize_module_name(name) == expected


@pytest.mark.parametrize(
    ("task", "expected"),
    [
        ({"name": "install git", "apt": {"name": "git"}}, "apt"),
        (
            {
                "name": "copy file",
                "ansible.builtin.copy": {"src": "a", "dest": "b"},
                "when": "true",
            },
            "ansible.builtin.copy",
        ),
        (
            {"name": "allow ssh", "community.general.ufw": {"rule": "allow"}},
            "community.general.ufw",
        ),
        ({"name": "custom", "my_custom_mod": {"x": 1}}, "my_custom_mod"),
        (
            {
                "name": "loop task",
                "with_items": ["a", "b"],
                "ansible.builtin.debug": {"msg": "{{ item }}"},
            },
            "ansible.builtin.debug",
        ),
        ({"name": "blk", "block": [{"debug": {"msg": "hi"}}], "rescue": []}, None),
        ({"name": "only name", "when": "true"}, None),
        ({}, None),
    ],
)
def test_extract_task_module(task: dict[str, object], expected: str | None) -> None:
    assert utils.extract_task_module(task) == expected
