"""Recursive playbook, task, and role metric extraction for Ansible projects."""

from __future__ import annotations

import configparser
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from ansiblemetrics.metrics_extractor import extract_all, extract_role

__all__ = ["extract_recursive"]

logger = logging.getLogger(__name__)

_YAML_EXTENSIONS = (".yml", ".yaml")
_PLAY_TASK_SECTIONS = ("pre_tasks", "tasks", "post_tasks", "handlers")
_BLOCK_SECTIONS = ("block", "rescue", "always")
_AVERAGE_INT_METRICS = frozenset({"avg_play_size", "avg_task_size"})
_AVERAGE_FLOAT_METRICS = frozenset({"text_entropy"})
_ROLE_AGGREGATED_INT_KEYS = (
    "role_unprefixed_vars",
    "role_total_vars",
    "role_structure_score",
)
_PLAYBOOK_IMPORT_KEYS = frozenset(
    {"import_playbook", "ansible.builtin.import_playbook"}
)
_TASK_INCLUDE_KEYS = frozenset(
    {
        "include_tasks",
        "import_tasks",
        "ansible.builtin.include_tasks",
        "ansible.builtin.import_tasks",
    }
)
_ROLE_INCLUDE_KEYS = frozenset(
    {
        "include_role",
        "import_role",
        "ansible.builtin.include_role",
        "ansible.builtin.import_role",
    }
)
_ROLE_SUBDIRS = ("tasks", "handlers", "meta", "defaults", "vars")


@dataclass
class _TraversalState:
    """Mutable state tracked during recursive playbook and role traversal."""

    files: dict[str, dict[str, Any]] = field(default_factory=dict)
    roles: dict[str, dict[str, Any]] = field(default_factory=dict)
    unresolved: list[str] = field(default_factory=list)
    visited_files: set[Path] = field(default_factory=set)
    visited_roles: set[Path] = field(default_factory=set)
    unresolved_seen: set[str] = field(default_factory=set)

    def add_unresolved(self, target: str) -> None:
        """Record an unresolved target once while preserving discovery order."""
        if target not in self.unresolved_seen:
            self.unresolved_seen.add(target)
            self.unresolved.append(target)


def _is_templated(target: str) -> bool:
    """Return whether ``target`` contains Jinja2 template delimiters."""
    return "{{" in target or "}}" in target


def _load_yaml_items(content: str, path: Path) -> list[Any]:
    """Parse YAML content into a list of top-level mapping/item entries."""
    try:
        parsed = yaml.safe_load(content)
    except yaml.YAMLError as exc:
        logger.warning("Skipping invalid YAML file %s: %s", path, exc)
        return []
    if isinstance(parsed, list):
        return parsed
    return [parsed] if isinstance(parsed, dict) else []


def _extract_file_target(value: Any) -> str | None:
    """Extract a file path string from a string or mapping include value."""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        file_val = value.get("file")
        return file_val if isinstance(file_val, str) else None
    return None


def _str_or_none(value: Any) -> str | None:
    return value if isinstance(value, str) else None


def _extract_role_spec(value: Any) -> tuple[str | None, str | None]:
    """Extract ``(role_name, tasks_from)`` from a role entry or include/import_role."""
    if isinstance(value, str):
        return value, None
    if not isinstance(value, dict):
        return None, None
    name = value.get("name") or value.get("role")
    return _str_or_none(name), _str_or_none(value.get("tasks_from"))


def _find_yaml_entry(directory: Path, stem: str) -> Path | None:
    """Find ``stem``, ``stem.yml``, or ``stem.yaml`` inside ``directory``."""
    direct = directory / stem
    if direct.is_file():
        return direct.resolve()
    for ext in _YAML_EXTENSIONS:
        candidate = directory / f"{stem}{ext}"
        if candidate.is_file():
            return candidate.resolve()
    return None


def _is_role_directory(candidate: Path) -> bool:
    """Return whether ``candidate`` is a directory containing standard role folders."""
    if not candidate.is_dir():
        return False
    return any((candidate / sub).is_dir() for sub in _ROLE_SUBDIRS)


def _is_explicit_path(role_name: str) -> bool:
    """Return whether ``role_name`` is an explicit filesystem path."""
    return Path(role_name).is_absolute() or "/" in role_name or "\\" in role_name


def _resolve_explicit_role_dir(
    role_name: str, current_dir: Path, entry_dir: Path
) -> Path | None:
    """Resolve an explicit role path relative to ``current_dir`` or ``entry_dir``."""
    raw_path = Path(role_name)
    candidates = (
        (raw_path,)
        if raw_path.is_absolute()
        else (current_dir / role_name, entry_dir / role_name)
    )
    for candidate in candidates:
        if _is_role_directory(candidate):
            return candidate.resolve()
    return None


def _read_ansible_cfg_roles_paths(cfg_dir: Path) -> list[Path]:
    """Read colon-separated ``roles_path`` directories from ``cfg_dir/ansible.cfg``."""
    cfg_file = cfg_dir / "ansible.cfg"
    if not cfg_file.is_file():
        return []
    parser = configparser.ConfigParser(interpolation=None)
    try:
        parser.read(cfg_file, encoding="utf-8")
    except (configparser.Error, OSError) as exc:
        logger.warning("Skipping invalid ansible.cfg %s: %s", cfg_file, exc)
        return []
    raw_paths = parser.get("defaults", "roles_path", fallback="")
    return [
        cfg_dir / Path(entry.strip()).expanduser()
        for entry in raw_paths.split(":")
        if entry.strip()
    ]


def _unique_dirs(dirs: tuple[Path, ...]) -> list[Path]:
    """Return directories deduplicated while preserving order."""
    seen: set[Path] = set()
    unique: list[Path] = []
    for directory in dirs:
        if directory not in seen:
            seen.add(directory)
            unique.append(directory)
    return unique


def _role_candidate_dirs(
    role_name: str, current_dir: Path, entry_dir: Path
) -> list[Path]:
    """Return ordered candidate directories for ``role_name``."""
    base_dirs = _unique_dirs(
        (current_dir, current_dir.parent, entry_dir, entry_dir.parent)
    )
    candidates = [base_dir / "roles" / role_name for base_dir in base_dirs]
    for cfg_dir in _unique_dirs((current_dir, entry_dir, entry_dir.parent)):
        candidates.extend(
            roles_dir / role_name
            for roles_dir in _read_ansible_cfg_roles_paths(cfg_dir)
        )
    return candidates


def _find_role_dir(role_name: str, current_dir: Path, entry_dir: Path) -> Path | None:
    """Resolve ``role_name`` to an on-disk role directory, if present."""
    if _is_templated(role_name):
        return None
    if _is_explicit_path(role_name):
        return _resolve_explicit_role_dir(role_name, current_dir, entry_dir)
    for candidate in _role_candidate_dirs(role_name, current_dir, entry_dir):
        if _is_role_directory(candidate):
            return candidate.resolve()
    return None


def _resolve_task_target(
    target: str, current_dir: Path, role_dir: Path | None
) -> Path | None:
    """Resolve a relative ``include_tasks``/``import_tasks`` path."""
    candidates = [current_dir / target]
    if role_dir is not None:
        candidates.append(role_dir / "tasks" / target)
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    return None


def _first_present_key(mapping: dict[str, Any], keys: frozenset[str]) -> str | None:
    """Return the first matching key from ``keys`` present in ``mapping``."""
    for key in keys:
        if key in mapping:
            return key
    return None


def _resolve_and_visit_file(
    target: str | None,
    candidate: Path | None,
    state: _TraversalState,
    entry_dir: Path,
    role_dir: Path | None,
) -> None:
    """Visit ``candidate`` if resolved, otherwise record ``target`` as unresolved."""
    if target is None:
        return
    if _is_templated(target) or candidate is None:
        state.add_unresolved(target)
        return
    _process_file(candidate, state, entry_dir, role_dir=role_dir)


def _visit_role_entrypoints(
    role_dir: Path, state: _TraversalState, entry_dir: Path
) -> None:
    """Evaluate a role directory once and visit its main tasks and handlers."""
    if role_dir in state.visited_roles:
        return
    state.visited_roles.add(role_dir)
    state.roles[str(role_dir)] = extract_role(role_dir)
    for subdir in ("tasks", "handlers"):
        entry = _find_yaml_entry(role_dir / subdir, "main")
        if entry is not None:
            _process_file(entry, state, entry_dir, role_dir=role_dir)


def _process_role(
    role_name: str | None,
    tasks_from: str | None,
    state: _TraversalState,
    current_dir: Path,
    entry_dir: Path,
) -> None:
    """Evaluate a role directory and traverse its task and handler entrypoints."""
    if role_name is None:
        return
    if _is_templated(role_name):
        state.add_unresolved(role_name)
        return
    role_dir = _find_role_dir(role_name, current_dir, entry_dir)
    if role_dir is None:
        state.add_unresolved(role_name)
        return
    _visit_role_entrypoints(role_dir, state, entry_dir)
    if tasks_from:
        extra = _find_yaml_entry(role_dir / "tasks", tasks_from)
        _resolve_and_visit_file(tasks_from, extra, state, entry_dir, role_dir)


def _visit_task_include(
    raw_value: Any,
    state: _TraversalState,
    current_dir: Path,
    entry_dir: Path,
    role_dir: Path | None,
) -> None:
    target = _extract_file_target(raw_value)
    resolved = (
        _resolve_task_target(target, current_dir, role_dir)
        if target and not _is_templated(target)
        else None
    )
    _resolve_and_visit_file(target, resolved, state, entry_dir, role_dir)


def _process_task_dict(
    task: dict[str, Any],
    state: _TraversalState,
    current_dir: Path,
    entry_dir: Path,
    role_dir: Path | None,
) -> None:
    """Inspect a task dictionary for task/role includes and nested blocks."""
    task_key = _first_present_key(task, _TASK_INCLUDE_KEYS)
    if task_key is not None:
        _visit_task_include(task[task_key], state, current_dir, entry_dir, role_dir)

    role_key = _first_present_key(task, _ROLE_INCLUDE_KEYS)
    if role_key is not None:
        role_name, tasks_from = _extract_role_spec(task[role_key])
        _process_role(role_name, tasks_from, state, current_dir, entry_dir)

    for section in _BLOCK_SECTIONS:
        nested = task.get(section)
        if isinstance(nested, list):
            _process_task_list(nested, state, current_dir, entry_dir, role_dir)


def _process_task_list(
    tasks: list[Any],
    state: _TraversalState,
    current_dir: Path,
    entry_dir: Path,
    role_dir: Path | None,
) -> None:
    """Traverse a list of task dictionaries."""
    for item in tasks:
        if isinstance(item, dict):
            _process_task_dict(item, state, current_dir, entry_dir, role_dir)


def _visit_playbook_import(
    raw_value: Any,
    state: _TraversalState,
    current_dir: Path,
    entry_dir: Path,
) -> None:
    target = _extract_file_target(raw_value)
    candidate = current_dir / target if target else None
    resolved = candidate.resolve() if candidate and candidate.is_file() else None
    _resolve_and_visit_file(target, resolved, state, entry_dir, role_dir=None)


def _visit_play_roles(
    roles_val: Any,
    state: _TraversalState,
    current_dir: Path,
    entry_dir: Path,
) -> None:
    if not isinstance(roles_val, list):
        return
    for role_entry in roles_val:
        role_name, _ = _extract_role_spec(role_entry)
        _process_role(role_name, None, state, current_dir, entry_dir)


def _process_play_item(
    item: dict[str, Any],
    state: _TraversalState,
    current_dir: Path,
    entry_dir: Path,
    role_dir: Path | None,
) -> None:
    """Inspect a top-level play or task item for imports, roles, and task lists."""
    playbook_key = _first_present_key(item, _PLAYBOOK_IMPORT_KEYS)
    if playbook_key is not None:
        _visit_playbook_import(item[playbook_key], state, current_dir, entry_dir)

    _visit_play_roles(item.get("roles"), state, current_dir, entry_dir)

    for section in _PLAY_TASK_SECTIONS:
        section_val = item.get(section)
        if isinstance(section_val, list):
            _process_task_list(section_val, state, current_dir, entry_dir, role_dir)

    _process_task_dict(item, state, current_dir, entry_dir, role_dir)


def _process_file(
    file_path: Path,
    state: _TraversalState,
    entry_dir: Path,
    role_dir: Path | None = None,
) -> None:
    """Extract metrics for ``file_path`` and traverse any referenced targets."""
    canonical = file_path.resolve()
    if canonical in state.visited_files:
        return
    state.visited_files.add(canonical)

    try:
        content = canonical.read_text(encoding="utf-8")
        state.files[str(canonical)] = extract_all(content)
    except (OSError, yaml.YAMLError, TypeError) as exc:
        logger.warning("Skipping %s during recursive analysis: %s", canonical, exc)
        return

    for item in _load_yaml_items(content, canonical):
        if isinstance(item, dict):
            _process_play_item(item, state, canonical.parent, entry_dir, role_dir)


def _accumulate_file_metrics(
    totals: dict[str, int | float], file_metrics: dict[str, Any]
) -> None:
    """Add numeric non-boolean metrics from one file into ``totals``."""
    for key, value in file_metrics.items():
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            totals[key] = totals.get(key, 0) + value


def _apply_file_averages(totals: dict[str, int | float], file_count: int) -> None:
    """Convert summed average/entropy metrics into per-file means."""
    for key in _AVERAGE_INT_METRICS:
        if key in totals:
            totals[key] = round(totals[key] / file_count)
    for key in _AVERAGE_FLOAT_METRICS:
        if key in totals:
            totals[key] = round(totals[key] / file_count, 2)


def _add_role_totals(
    totals: dict[str, int | float], roles: dict[str, dict[str, Any]]
) -> None:
    """Add aggregated role structure and variable hygiene counts to ``totals``."""
    if not roles:
        return
    totals["roles_analyzed"] = len(roles)
    for key in _ROLE_AGGREGATED_INT_KEYS:
        totals[key] = sum(int(role_data.get(key, 0)) for role_data in roles.values())


def _aggregate_metrics(
    files: dict[str, dict[str, Any]],
    roles: dict[str, dict[str, Any]],
) -> dict[str, int | float]:
    """Aggregate per-file metrics and resolved role metrics into summary totals."""
    if not files:
        return {}

    totals: dict[str, int | float] = {}
    for file_metrics in files.values():
        _accumulate_file_metrics(totals, file_metrics)

    _apply_file_averages(totals, len(files))
    _add_role_totals(totals, roles)
    return totals


def extract_recursive(entry_path: str | Path) -> dict[str, Any]:
    """Recursively analyze an Ansible playbook and its imported/included targets.

    Traverses ``import_playbook``, ``include_tasks``, ``import_tasks``,
    ``roles``, ``include_role``, and ``import_role`` (including
    ``ansible.builtin.*`` FQCNs), preventing cycles and recording missing or
    Jinja-templated targets in ``unresolved``.

    Args:
        entry_path: Path to the entry Ansible playbook or task YAML file.

    Returns:
        Dictionary with keys ``"files"``, ``"roles"``, ``"aggregated"``, and
        ``"unresolved"``.

    Raises:
        FileNotFoundError: If ``entry_path`` does not exist.
        IsADirectoryError: If ``entry_path`` points to a directory instead of a file.
    """
    path = Path(entry_path)
    if not path.exists():
        raise FileNotFoundError(f"Entry playbook does not exist: {path}")
    if path.is_dir():
        raise IsADirectoryError(f"Expected a file path, got directory: {path}")

    state = _TraversalState()
    canonical = path.resolve()
    _process_file(canonical, state, canonical.parent)
    return {
        "files": state.files,
        "roles": state.roles,
        "aggregated": _aggregate_metrics(state.files, state.roles),
        "unresolved": state.unresolved,
    }
