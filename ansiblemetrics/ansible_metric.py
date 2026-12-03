"""Base class for Ansible YAML playbook and task-file metrics."""

from __future__ import annotations

import logging
from typing import Any

import yaml

__all__ = ["AnsibleMetric"]

logger = logging.getLogger(__name__)

_PLAY_TASK_SECTIONS = ("pre_tasks", "tasks", "post_tasks", "handlers")
_BLOCK_SECTIONS = ("block", "rescue", "always")


def _flatten_tasks(items: list[Any]) -> list[dict[str, Any]]:
    """Flatten task lists while preserving block dicts and nested block/rescue/always tasks."""
    flattened: list[dict[str, Any]] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        flattened.append(item)
        for section in _BLOCK_SECTIONS:
            nested = item.get(section)
            if isinstance(nested, list):
                flattened.extend(_flatten_tasks(nested))
    return flattened


class AnsibleMetric:
    """Base metric class providing YAML parsing and play/task traversal."""

    def __init__(self, script: str) -> None:
        """Initialize the metric from a YAML Ansible script.

        Args:
            script: Plain Ansible YAML playbook or task-list content.

        Raises:
            TypeError: If ``script`` is ``None``, empty, or invalid YAML.
        """
        if script is None:
            raise TypeError("Parameter 'script' meant to be a string, not None.")

        try:
            parsed = yaml.safe_load(script)
        except yaml.YAMLError as exc:
            logger.debug("Failed to parse Ansible YAML: %s", exc)
            raise TypeError("Expected a valid Ansible script") from exc

        if parsed is None:
            raise TypeError("Expected a not empty Ansible script")

        self.__yml: list[Any] = parsed if isinstance(parsed, list) else [parsed]

    @property
    def playbook(self) -> list[Any]:
        """Return the top-level list of parsed plays or task items."""
        return self.__yml

    @property
    def plays(self) -> list[dict[str, Any]]:
        """Return the list of play dictionaries in the playbook, or an empty list."""
        if any("hosts" in d for d in self.__yml if isinstance(d, dict)):
            return [d for d in self.__yml if isinstance(d, dict)]
        return []

    @property
    def tasks(self) -> list[dict[str, Any]]:
        """Return all task dictionaries across plays, sections, and nested blocks."""
        if not self.plays:
            return _flatten_tasks(self.playbook)

        collected: list[dict[str, Any]] = []
        for play in self.plays:
            for section in _PLAY_TASK_SECTIONS:
                section_items = play.get(section)
                if isinstance(section_items, list):
                    collected.extend(_flatten_tasks(section_items))
                elif isinstance(section_items, dict):
                    collected.extend(_flatten_tasks([section_items]))
        return collected

    def count(self) -> Any:
        """Execute the metric computation."""
        return None
