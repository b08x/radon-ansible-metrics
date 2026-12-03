"""Utility helpers for YAML traversal and Ansible FQCN module normalization."""

from __future__ import annotations

import logging
import re
from typing import Any

from ansiblemetrics.ansible_keywords import (
    BLOCK_KEYWORDS,
    DEPRECATED_KEYWORDS,
    KEYWORDS,
    TASK_KEYWORDS,
)
from ansiblemetrics.ansible_modules import ANSIBLE_MODULES_LIST

__all__ = [
    "all_keys",
    "all_values",
    "extract_task_module",
    "is_fqcn",
    "key_value_list",
    "normalize_module_name",
    "split_fqcn",
]

logger = logging.getLogger(__name__)

_SEGMENT_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_-]*$")
_IGNORED_TASK_KEYS: frozenset[str] = frozenset(
    (*KEYWORDS, *TASK_KEYWORDS, *BLOCK_KEYWORDS, *DEPRECATED_KEYWORDS)
)
_KNOWN_MODULES: frozenset[str] = frozenset(ANSIBLE_MODULES_LIST)
_BLOCK_CONTAINER_KEYS: frozenset[str] = frozenset(("block", "rescue", "always"))


def _key_value_list_from_list(items: list[Any], key: Any) -> list[tuple[Any, Any]]:
    key_values: list[tuple[Any, Any]] = []
    for entry in items:
        if isinstance(entry, dict):
            key_values.extend(key_value_list(entry))
        else:
            key_values.append((key, entry))
    return key_values


def _key_value_list_from_dict(mapping: dict[Any, Any]) -> list[tuple[Any, Any]]:
    key_values: list[tuple[Any, Any]] = []
    for k, v in mapping.items():
        if k is None or v is None:
            continue
        if isinstance(v, list):
            key_values.extend(key_value_list(v, k))
        elif isinstance(v, dict):
            key_values.extend(key_value_list(v))
        else:
            key_values.append((k, v))
    return key_values


def key_value_list(
    d: dict[Any, Any] | list[Any], key: Any = None
) -> list[tuple[Any, Any]]:
    """Return ``(key, value)`` pairs for all primitive values in a nested structure.

    Args:
        d: Dictionary or list to traverse.
        key: Enclosing key when traversing a list of primitive values.

    Returns:
        List of ``(key, value)`` tuples for primitive leaf entries.
    """
    if not d:
        return []
    if isinstance(d, list):
        return _key_value_list_from_list(d, key)
    if isinstance(d, dict):
        return _key_value_list_from_dict(d)
    return []


def all_keys(d: dict[Any, Any] | list[Any]) -> list[Any]:
    """Return all dictionary keys in a nested structure, preserving duplicates.

    Args:
        d: Dictionary or list to traverse.

    Returns:
        List of all encountered dictionary keys.
    """
    if not d or not isinstance(d, (dict, list)):
        return []

    keys: list[Any] = []
    if isinstance(d, list):
        for entry in d:
            keys.extend(all_keys(entry))
        return keys

    for k, v in d.items():
        keys.append(k)
        keys.extend(all_keys(v))
    return keys


def all_values(d: dict[Any, Any] | list[Any]) -> list[Any]:
    """Return all primitive leaf values in a nested structure, preserving duplicates.

    Args:
        d: Dictionary or list to traverse.

    Returns:
        List of all primitive leaf values.
    """
    if not isinstance(d, (dict, list)):
        return [d]
    if not d:
        return []

    values: list[Any] = []
    entries = d if isinstance(d, list) else d.values()
    for entry in entries:
        values.extend(all_values(entry))
    return values


def is_fqcn(name: str) -> bool:
    """Return whether ``name`` is a valid Ansible Fully Qualified Collection Name.

    An FQCN has at least three dot-separated segments (``namespace.collection.module``
    or deeper sub-packages like ``namespace.collection.subdir.module``), where each
    segment is non-empty and contains only valid identifier/slug characters.

    Args:
        name: Candidate module or plugin name.

    Returns:
        ``True`` if ``name`` is a valid 3+ segment FQCN, otherwise ``False``.
    """
    if not isinstance(name, str) or not name:
        return False
    parts = name.split(".")
    if len(parts) < 3:
        return False
    return all(bool(_SEGMENT_RE.match(part)) for part in parts)


def split_fqcn(name: str) -> tuple[str | None, str | None, str]:
    """Split an FQCN into ``(namespace, collection, module_path)``.

    Non-FQCN names return ``(None, None, name)``.

    Args:
        name: Module name or FQCN.

    Returns:
        Tuple of ``(namespace, collection, module_path)``.
    """
    if not is_fqcn(name):
        return (None, None, name)
    namespace, collection, *rest = name.split(".")
    return (namespace, collection, ".".join(rest))


def normalize_module_name(name: str) -> str:
    """Normalize an Ansible module name to its short leaf module name.

    For any valid FQCN (``ansible.builtin.<mod>``, ``ansible.legacy.<mod>``, or
    ``<namespace>.<collection>.<mod>``), strips the collection prefix (and any
    intermediate sub-package segments) and returns the leaf short module name.
    Non-FQCN names are returned unchanged.

    Args:
        name: Module name or FQCN.

    Returns:
        Short module name when ``name`` is an FQCN, otherwise ``name`` unchanged.
    """
    if not is_fqcn(name):
        return name
    return name.rsplit(".", maxsplit=1)[-1]


def _is_candidate_module_key(key: Any) -> bool:
    """Return whether a task dictionary key can represent a module invocation."""
    if not isinstance(key, str) or not key:
        return False
    return key not in _IGNORED_TASK_KEYS and not key.startswith("with_")


def _is_recognized_module(key: str) -> bool:
    return (
        is_fqcn(key)
        or key in _KNOWN_MODULES
        or normalize_module_name(key) in _KNOWN_MODULES
    )


def _candidate_module_keys(task: dict[str, Any]) -> list[str]:
    return [k for k in task if _is_candidate_module_key(k)]


def extract_task_module(task: dict[str, Any]) -> str | None:
    """Identify the module key in an Ansible task dictionary.

    Ignores task/block keywords (including ``block``, ``rescue``, ``always``, and
    ``with_*`` loop keys). Supports both FQCNs and legacy short names, preferring
    recognized Ansible modules or FQCNs before falling back to the first
    non-keyword key for custom/external modules.

    Args:
        task: Parsed YAML mapping representing an Ansible task or block.

    Returns:
        The module key string as written in ``task``, or ``None`` if no module
        key is present (for example, on block containers or keyword-only dicts).
    """
    if not isinstance(task, dict) or _BLOCK_CONTAINER_KEYS.intersection(task):
        return None

    candidates = _candidate_module_keys(task)
    if not candidates:
        return None
    return next((k for k in candidates if _is_recognized_module(k)), candidates[0])
