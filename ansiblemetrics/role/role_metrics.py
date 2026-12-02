"""Role-level structure and hygiene metrics for Ansible roles."""

from __future__ import annotations

import logging
from pathlib import Path

import yaml

__all__ = ["RoleMetrics", "extract_role_metrics"]

logger = logging.getLogger(__name__)

_YAML_EXTENSIONS = (".yml", ".yaml")
_VAR_DIRS = ("defaults", "vars")


def _validate_role_dir(role_path: str | Path) -> Path:
    """Validate that ``role_path`` exists and refers to a directory."""
    path = Path(role_path)
    if not path.exists():
        raise FileNotFoundError(f"Role path does not exist: {path}")
    if not path.is_dir():
        raise NotADirectoryError(f"Role path is not a directory: {path}")
    return path


def _has_yaml_file(role_dir: Path, subdir: str, stem: str) -> bool:
    """Return whether ``<subdir>/<stem>.yml`` or ``.yaml`` exists as a file."""
    return any(
        (role_dir / subdir / f"{stem}{ext}").is_file() for ext in _YAML_EXTENSIONS
    )


def _load_var_names(var_file: Path) -> list[str]:
    """Load top-level variable names from a single YAML variable file."""
    try:
        content = var_file.read_text(encoding="utf-8")
        parsed = yaml.safe_load(content)
    except (OSError, yaml.YAMLError) as exc:
        logger.warning("Skipping unreadable or invalid YAML file %s: %s", var_file, exc)
        return []
    if not isinstance(parsed, dict):
        return []
    return [str(key) for key in parsed]


def _collect_role_var_files(role_dir: Path) -> list[Path]:
    """Collect all YAML files under ``defaults/`` and ``vars/``."""
    files: list[Path] = []
    for subdir in _VAR_DIRS:
        var_dir = role_dir / subdir
        if not var_dir.is_dir():
            continue
        for ext in _YAML_EXTENSIONS:
            files.extend(sorted(var_dir.rglob(f"*{ext}")))
    return files


def _count_var_hygiene(role_dir: Path) -> tuple[int, int]:
    """Return ``(total_vars, unprefixed_vars)`` across ``defaults/`` and ``vars/``."""
    prefix = f"{role_dir.name}_"
    total = 0
    unprefixed = 0
    for var_file in _collect_role_var_files(role_dir):
        names = _load_var_names(var_file)
        total += len(names)
        unprefixed += sum(1 for name in names if not name.startswith(prefix))
    return total, unprefixed


def _structure_flags(role_dir: Path) -> dict[str, bool]:
    """Evaluate boolean presence flags for standard role entrypoints."""
    return {
        "role_has_argument_specs": _has_yaml_file(role_dir, "meta", "argument_specs"),
        "role_has_defaults": _has_yaml_file(role_dir, "defaults", "main"),
        "role_has_handlers": _has_yaml_file(role_dir, "handlers", "main"),
        "role_has_tasks": _has_yaml_file(role_dir, "tasks", "main"),
        "role_has_meta": _has_yaml_file(role_dir, "meta", "main"),
    }


def _structure_score(role_dir: Path, flags: dict[str, bool]) -> int:
    """Compute the count of present standard best-practice role items."""
    extra_checks = (
        _has_yaml_file(role_dir, "vars", "main"),
        (role_dir / "templates").is_dir(),
        (role_dir / "files").is_dir(),
        (role_dir / "README.md").is_file(),
    )
    return sum(int(value) for value in flags.values()) + sum(
        int(item) for item in extra_checks
    )


class RoleMetrics:
    """Extractor for Ansible role directory structure and variable hygiene metrics."""

    def __init__(self, role_path: str | Path) -> None:
        """Initialize the role metric extractor for a role directory.

        Args:
            role_path: Filesystem path to an Ansible role directory.

        Raises:
            FileNotFoundError: If ``role_path`` does not exist.
            NotADirectoryError: If ``role_path`` is not a directory.
        """
        self._role_dir = _validate_role_dir(role_path)

    def count(self) -> dict[str, int | float | bool]:
        """Compute and return all role structure and variable hygiene metrics.

        Returns:
            Dictionary of role structure flags, variable counts, and score.
        """
        flags = _structure_flags(self._role_dir)
        total_vars, unprefixed_vars = _count_var_hygiene(self._role_dir)
        score = _structure_score(self._role_dir, flags)
        return {
            **flags,
            "role_unprefixed_vars": unprefixed_vars,
            "role_total_vars": total_vars,
            "role_structure_score": score,
        }


def extract_role_metrics(role_path: str | Path) -> dict[str, int | float | bool]:
    """Evaluate an Ansible role directory and return structure and hygiene metrics.

    Args:
        role_path: Filesystem path to an Ansible role directory.

    Returns:
        Dictionary containing role structure flags, variable hygiene counts,
        and overall structure score.

    Raises:
        FileNotFoundError: If ``role_path`` does not exist.
        NotADirectoryError: If ``role_path`` is not a directory.
    """
    return RoleMetrics(role_path).count()
