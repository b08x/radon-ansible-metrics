"""AST-weighted readability complexity scoring for Ansible playbooks."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Any

import yaml

from ansiblemetrics.ansible_keywords import (
    BLOCK_KEYWORDS,
    DEPRECATED_KEYWORDS,
    KEYWORDS,
    TASK_KEYWORDS,
)
from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import extract_task_module, normalize_module_name

__all__ = ["ReadabilityScore"]

logger = logging.getLogger(__name__)

_PLAY_TASK_SECTIONS = ("pre_tasks", "tasks", "post_tasks", "handlers")
_BLOCK_SECTIONS = frozenset(("block", "rescue", "always"))
_SHELL_MODULES = frozenset(("shell", "command", "raw"))
_INCLUDE_MODULES = frozenset(
    ("include_tasks", "import_tasks", "include_role", "import_role")
)
_ROLE_NON_VAR_KEYS = frozenset(
    (
        *KEYWORDS,
        *TASK_KEYWORDS,
        *BLOCK_KEYWORDS,
        *DEPRECATED_KEYWORDS,
        "role",
        "name",
        "vars",
    )
)

_JINJA_RE = re.compile(r"\{\{(.*?)\}\}", flags=re.DOTALL)
_TERNARY_RE = re.compile(r"\bif\b.*\belse\b", flags=re.DOTALL)
_PIPE_RE = re.compile(r"(?<!\|)\|(?!\|)")
_LOOKUP_RE = re.compile(r"\blookup\s*\(")
_COMPOUND_WHEN_RE = re.compile(r"\b(?:and|or)\b")
_SUBSHELL_RE = re.compile(r"\$\(")
_BACKTICK_RE = re.compile(r"`[^`]+`")


@dataclass
class _Scores:
    """Mutable internal accumulator for readability score categories."""

    blocks: int = 0
    conditionals: int = 0
    loops: int = 0
    jinja2: int = 0
    commands: int = 0
    signatures: int = 0
    task_density: int = 0

    def to_dict(self) -> dict[str, int]:
        """Return a dictionary snapshot of all readability categories."""
        return {
            "blocks": self.blocks,
            "conditionals": self.conditionals,
            "loops": self.loops,
            "jinja2": self.jinja2,
            "commands": self.commands,
            "signatures": self.signatures,
            "task_density": self.task_density,
        }


def _node_line_span(node: yaml.Node) -> int:
    """Return the number of source lines spanned by a YAML AST node."""
    extra = 1 if node.end_mark.column > 0 else 0
    return int(max(1, node.end_mark.line - node.start_mark.line + extra))


def _is_compound_when_str(text: str) -> bool:
    """Return whether a ``when`` string uses ``and``/``or`` or multiple lines."""
    return "\n" in text or bool(_COMPOUND_WHEN_RE.search(text))


def _score_when_list(items: list[Any]) -> int:
    compound = len(items) > 1 or any(_is_compound_when_str(str(item)) for item in items)
    return len(items) + int(compound)


def _score_when(when_val: Any, when_node: yaml.Node | None) -> int:
    """Score a ``when`` conditional value and its AST node."""
    if isinstance(when_val, list):
        return _score_when_list(when_val)
    is_multiline = isinstance(when_node, yaml.ScalarNode) and when_node.style in (
        "|",
        ">",
    )
    return 1 + int(is_multiline or _is_compound_when_str(str(when_val)))


def _score_loop(task: dict[str, Any]) -> int:
    """Score ``loop`` / ``with_*`` constructs and combined ``when`` filtering."""
    has_loop = "loop" in task or any(
        isinstance(k, str) and k.startswith("with_") for k in task
    )
    if not has_loop:
        return 0
    return 2 if "when" in task else 1


def _score_jinja_expr(expr: str) -> int:
    """Score a single ``{{ ... }}`` expression for ternary, filter chains, and lookups."""
    ternary = 1 if _TERNARY_RE.search(expr) else 0
    filter_chain = 1 if len(_PIPE_RE.findall(expr)) > 2 else 0
    lookups = len(_LOOKUP_RE.findall(expr))
    return ternary + filter_chain + lookups


def _score_jinja_in_value(value: Any) -> int:
    """Recursively score all inline Jinja2 expressions in a parsed YAML value."""
    if isinstance(value, str):
        return sum(_score_jinja_expr(match) for match in _JINJA_RE.findall(value))
    if isinstance(value, list):
        return sum(map(_score_jinja_in_value, value))
    if isinstance(value, dict):
        return sum(map(_score_jinja_in_value, value.values()))
    return 0


def _extract_command_text(task: dict[str, Any], module_key: str) -> str:
    """Extract the command string from a ``shell``, ``command``, or ``raw`` task."""
    raw_value = task.get(module_key)
    if isinstance(raw_value, str):
        return raw_value
    if isinstance(raw_value, dict):
        cmd = raw_value.get("cmd")
        if isinstance(cmd, str):
            return cmd
    return ""


def _score_command(task: dict[str, Any], module_key: str | None) -> int:
    """Score ``shell`` / ``command`` / ``raw`` tasks and embedded pipes/subshells."""
    if module_key is None or normalize_module_name(module_key) not in _SHELL_MODULES:
        return 0
    cmd = _JINJA_RE.sub("", _extract_command_text(task, module_key))
    pipes = len(_PIPE_RE.findall(cmd))
    subshells = len(_SUBSHELL_RE.findall(cmd)) + len(_BACKTICK_RE.findall(cmd))
    return 2 + pipes + subshells


def _score_signature(task: dict[str, Any], module_key: str | None) -> int:
    """Score ``include_tasks``/``import_tasks``/``include_role``/``import_role`` vars > 4."""
    if module_key is None or normalize_module_name(module_key) not in _INCLUDE_MODULES:
        return 0
    vars_dict = task.get("vars")
    var_count = len(vars_dict) if isinstance(vars_dict, dict) else 0
    return max(0, var_count - 4)


def _score_role_entry(role_entry: Any) -> int:
    """Score a play-level ``roles:`` entry with > 4 passed variables."""
    if not isinstance(role_entry, dict):
        return 0
    vars_dict = role_entry.get("vars")
    var_count = len(vars_dict) if isinstance(vars_dict, dict) else 0
    direct_vars = sum(
        1 for k in role_entry if isinstance(k, str) and k not in _ROLE_NON_VAR_KEYS
    )
    return max(0, (var_count + direct_vars) - 4)


def _score_task_density(
    task: dict[str, Any], node: yaml.MappingNode, module_key: str | None
) -> int:
    """Score +1 if a leaf task lacks ``name:`` or spans more than 15 lines."""
    if module_key is None:
        return 0
    has_name = bool(task.get("name"))
    return 1 if (not has_name or _node_line_span(node) > 15) else 0


def _find_mapping_value_node(node: yaml.MappingNode, key: str) -> yaml.Node | None:
    """Return the child value node for ``key`` in a ``MappingNode``, if present."""
    for key_node, value_node in node.value:
        if (
            isinstance(key_node, yaml.ScalarNode)
            and key_node.value == key
            and isinstance(value_node, yaml.Node)
        ):
            return value_node
    return None


def _score_task_attributes(
    task: dict[str, Any], node: yaml.MappingNode, scores: _Scores
) -> None:
    """Accumulate non-block readability scores for a single task mapping."""
    module_key = extract_task_module(task)
    if "when" in task:
        scores.conditionals += _score_when(
            task["when"], _find_mapping_value_node(node, "when")
        )
    scores.loops += _score_loop(task)
    scores.commands += _score_command(task, module_key)
    scores.signatures += _score_signature(task, module_key)
    scores.task_density += _score_task_density(task, node, module_key)
    _score_task_jinja(task, scores)


def _score_task_jinja(task: dict[str, Any], scores: _Scores) -> None:
    """Score inline Jinja2 across non-block keys of a task."""
    for key, value in task.items():
        if key not in _BLOCK_SECTIONS:
            scores.jinja2 += _score_jinja_in_value(value)


def _walk_block_sections(
    node: yaml.MappingNode, loader: yaml.SafeLoader, nesting: int, scores: _Scores
) -> None:
    """Score ``block`` / ``rescue`` / ``always`` sections and recurse into subtasks."""
    for key_node, value_node in node.value:
        if (
            isinstance(key_node, yaml.ScalarNode)
            and key_node.value in _BLOCK_SECTIONS
            and isinstance(value_node, yaml.SequenceNode)
        ):
            scores.blocks += 1 + nesting
            _walk_task_list(value_node, loader, nesting + 1, scores)


def _walk_task_node(
    node: yaml.MappingNode, loader: yaml.SafeLoader, nesting: int, scores: _Scores
) -> None:
    """Score a task mapping node and any nested block sections."""
    raw_task = loader.construct_mapping(node, deep=True)
    task: dict[str, Any] = {k: v for k, v in raw_task.items() if isinstance(k, str)}
    _score_task_attributes(task, node, scores)
    _walk_block_sections(node, loader, nesting, scores)


def _walk_task_list(
    seq_node: yaml.SequenceNode, loader: yaml.SafeLoader, nesting: int, scores: _Scores
) -> None:
    """Walk a YAML sequence of tasks."""
    for item_node in seq_node.value:
        if isinstance(item_node, yaml.MappingNode):
            _walk_task_node(item_node, loader, nesting, scores)


def _score_play_node(
    play_node: yaml.MappingNode, loader: yaml.SafeLoader, scores: _Scores
) -> None:
    """Score a play mapping node (``roles`` and task sections)."""
    play_map = loader.construct_mapping(play_node, deep=True)
    roles = play_map.get("roles")
    if isinstance(roles, list):
        scores.signatures += sum(_score_role_entry(entry) for entry in roles)
    for section in _PLAY_TASK_SECTIONS:
        section_node = _find_mapping_value_node(play_node, section)
        if isinstance(section_node, yaml.SequenceNode):
            _walk_task_list(section_node, loader, 0, scores)


def _top_mapping_nodes(root: yaml.Node) -> list[yaml.MappingNode]:
    top_nodes = list(root.value) if isinstance(root, yaml.SequenceNode) else [root]
    return [n for n in top_nodes if isinstance(n, yaml.MappingNode)]


def _compute_scores(script: str) -> _Scores:
    """Parse ``script`` into a YAML AST and compute readability scores."""
    scores = _Scores()
    root = yaml.compose(script, Loader=yaml.SafeLoader)
    if root is None:
        return scores
    loader = yaml.SafeLoader("")
    mapping_nodes = _top_mapping_nodes(root)
    is_playbook = any(
        _find_mapping_value_node(n, "hosts") is not None for n in mapping_nodes
    )
    for node in mapping_nodes:
        if is_playbook:
            _score_play_node(node, loader, scores)
        else:
            _walk_task_node(node, loader, 0, scores)
    return scores


class ReadabilityScore(AnsibleMetric):
    """Compute an AST-weighted readability complexity score for an Ansible playbook."""

    def __init__(self, script: str) -> None:
        """Initialize the metric and compute AST-weighted readability scores.

        Args:
            script: Plain Ansible YAML playbook or task-list content.
        """
        super().__init__(script)
        self._scores = _compute_scores(script)

    def breakdown(self) -> dict[str, int]:
        """Return per-category readability complexity scores.

        Returns:
            Dictionary mapping category names (``blocks``, ``conditionals``,
            ``loops``, ``jinja2``, ``commands``, ``signatures``, ``task_density``)
            to their integer scores.
        """
        return self._scores.to_dict()

    def count(self) -> int:
        """Return the total AST-weighted readability complexity score.

        Returns:
            Sum of all readability category scores.
        """
        return sum(self._scores.to_dict().values())
