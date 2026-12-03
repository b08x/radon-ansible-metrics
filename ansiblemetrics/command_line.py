"""Command-line interface for AnsibleMetrics."""

from __future__ import annotations

import argparse
import csv
import json
import logging
from io import StringIO
from pathlib import Path
from typing import Any

import yaml

from ansiblemetrics.metrics_extractor import extract_all, extract_compliance, extract_role
from ansiblemetrics.recursive_extractor import extract_recursive

__all__ = [
    "VERSION",
    "cli",
    "get_parser",
    "load_dir",
    "load_file",
    "load_source",
    "save_output",
]

logger = logging.getLogger(__name__)

VERSION = "0.6.0"
_ROLE_SUBDIRS = ("tasks", "handlers", "meta", "defaults", "vars")
_YAML_EXTENSIONS = (".yml", ".yaml")

# Severity levels for compliance metrics
COMPLIANCE_SEVERITY = {
    "num_injected_fact_access": "BLOCKER",
    "num_bare_include": "BLOCKER",
    "num_sudo_keywords": "BLOCKER",
    "num_state_latest": "HIGH",
    "num_unquoted_modes": "HIGH",
    "num_inline_service_restarts": "HIGH",
    "num_business_logic_in_playbooks": "HIGH",
    "num_blanket_ignore_errors": "HIGH",
}

# Remediation guidance for compliance metrics
COMPLIANCE_REMEDIATION = {
    "num_injected_fact_access": "Replace with ansible_facts['fact_name']",
    "num_bare_include": "Replace with ansible.builtin.import_playbook, import_tasks, or include_tasks",
    "num_sudo_keywords": "Replace with become: and become_user:",
    "num_state_latest": "Pin package versions explicitly",
    "num_unquoted_modes": "Quote file modes: mode: '0644'",
    "num_inline_service_restarts": "Move to handlers and use notify:",
    "num_business_logic_in_playbooks": "Move logic to roles",
    "num_blanket_ignore_errors": "Use failed_when: or block/rescue/always instead",
}

# Known compliance metric names
COMPLIANCE_METRIC_NAMES = set(COMPLIANCE_SEVERITY.keys())


def get_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Extract metrics from Ansible scripts."
    )
    parser.add_argument(
        action="store",
        dest="src",
        help="source file (playbook or tasks file) or directory",
    )
    parser.add_argument(
        "--omit-zero-metrics",
        dest="omit_zero_metrics",
        action="store_true",
        help="omit metrics with value equal 0",
    )
    parser.add_argument("-d", "--dest", help="destination path to save results")
    parser.add_argument("-o", "--output", action="store_true", help="shows output")
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="recursively analyze imported playbooks, included/imported tasks, and local roles",
    )
    parser.add_argument(
        "--role",
        action="store_true",
        help="analyze src as an Ansible role directory",
    )
    parser.add_argument(
        "--format",
        choices=("json", "csv"),
        default="json",
        help="output format (json or csv)",
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"%(prog)s {VERSION}",
    )
    
    # Compliance checking flags
    parser.add_argument(
        "--compliance",
        action="store_true",
        help="run compliance metrics only (deprecation and best practices)",
    )
    parser.add_argument(
        "--compliance-category",
        choices=["deprecation", "best-practices", "all"],
        default="all",
        help="filter compliance metrics by category (default: all)",
    )
    parser.add_argument(
        "--fail-on-violation",
        action="store_true",
        help="exit with code 1 if any compliance violations are found",
    )
    parser.add_argument(
        "--fail-on-severity",
        choices=["BLOCKER", "HIGH", "MEDIUM", "LOW"],
        default=None,
        help="exit with code 1 if violations of this severity or higher are found",
    )
    
    return parser


def load_file(path: str) -> str | None:
    """Return file contents at ``path`` if it exists as a file, otherwise ``None``."""
    file_path = Path(path)
    if not file_path.is_file():
        return None
    return file_path.read_text(encoding="utf-8")


def load_dir(input_dir: str) -> dict[str, str]:
    """Find all YAML files in ``input_dir`` recursively and return ``{path: content}``."""
    root = Path(input_dir)
    scripts: dict[str, str] = {}
    for ext in _YAML_EXTENSIONS:
        for file_path in sorted(root.rglob(f"*{ext}")):
            if file_path.is_file():
                scripts[str(file_path)] = file_path.read_text(encoding="utf-8")
    return scripts


def load_source(path: str) -> dict[str, str]:
    """Load a single YAML file or all YAML files under a directory."""
    source = Path(path)
    if source.is_file():
        content = load_file(path)
        return {path: content} if content is not None else {}
    if source.is_dir():
        return load_dir(path)
    return {}


def save_output(json_data: dict[str, Any], out_path: str) -> None:
    """Append ``json_data`` to a JSON array file at ``out_path``."""
    out_file = Path(out_path)
    data: list[dict[str, Any]] = []
    if out_file.is_file():
        with out_file.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    data.append(json_data)
    with out_file.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, sort_keys=True)


def _is_role_directory(path: Path) -> bool:
    """Return whether ``path`` looks like an Ansible role directory."""
    if not path.is_dir():
        return False
    return any((path / sub).is_dir() for sub in _ROLE_SUBDIRS)


def _filter_zero_metrics(metrics: dict[str, Any]) -> dict[str, Any]:
    """Remove entries whose value equals 0 (preserving booleans)."""
    return {
        key: value
        for key, value in metrics.items()
        if isinstance(value, bool) or value != 0
    }


def _format_csv(record: dict[str, Any]) -> str:
    """Serialize a flat metric dictionary as a CSV header + row string."""
    buffer = StringIO()
    fieldnames = sorted(record.keys())
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerow(record)
    return buffer.getvalue().rstrip("\r\n")


def _write_dest(
    payload: dict[str, Any],
    dest: str,
    fmt: str,
    csv_record: dict[str, Any] | None = None,
) -> None:
    if fmt == "csv":
        Path(dest).write_text(
            _format_csv(csv_record or payload) + "\n", encoding="utf-8"
        )
        return
    save_output(payload, dest)


def _print_result(
    payload: dict[str, Any],
    fmt: str,
    csv_record: dict[str, Any] | None = None,
) -> None:
    if fmt == "csv":
        print(_format_csv(csv_record or payload))
        return
    print(json.dumps(payload, indent=4, sort_keys=True))


def _emit_result(
    payload: dict[str, Any],
    args: argparse.Namespace,
    csv_record: dict[str, Any] | None = None,
) -> None:
    """Persist and/or print a metric payload according to CLI flags."""
    if args.dest:
        _write_dest(payload, args.dest, args.format, csv_record)
    if args.output or not args.dest:
        _print_result(payload, args.format, csv_record)


def _get_compliance_category_metrics(category: str) -> list[str]:
    """Get list of compliance metrics for a given category."""
    deprecation_metrics = [
        "num_injected_fact_access",
        "num_bare_include",
        "num_sudo_keywords",
        "num_state_latest",
    ]
    best_practices_metrics = [
        "num_unquoted_modes",
        "num_inline_service_restarts",
        "num_business_logic_in_playbooks",
        "num_blanket_ignore_errors",
    ]
    
    if category == "deprecation":
        return deprecation_metrics
    elif category == "best-practices":
        return best_practices_metrics
    else:
        return deprecation_metrics + best_practices_metrics


def _filter_compliance_metrics(metrics: dict[str, Any], category: str) -> dict[str, Any]:
    """Filter compliance metrics by category."""
    allowed_metrics = _get_compliance_category_metrics(category)
    return {k: v for k, v in metrics.items() if k in allowed_metrics}


def _get_compliance_metric_values(metrics: dict[str, Any]) -> dict[str, int]:
    """Extract only compliance metric values from a dict that may contain other keys."""
    return {k: v for k, v in metrics.items() if k in COMPLIANCE_METRIC_NAMES}


def _has_violations(metrics: dict[str, Any], severity_threshold: str | None = None) -> bool:
    """Check if there are any compliance violations above the threshold."""
    # Extract only compliance metrics
    compliance_metrics = _get_compliance_metric_values(metrics)
    
    if not compliance_metrics:
        return False
    
    # Define severity hierarchy (lower number = higher severity)
    severity_order = {"BLOCKER": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    
    for metric, value in compliance_metrics.items():
        if value and int(value) > 0:  # There's a violation
            metric_severity = COMPLIANCE_SEVERITY.get(metric, "MEDIUM")
            
            if severity_threshold is None:
                return True
            
            # Check if this violation meets the threshold
            metric_severity_val = severity_order.get(metric_severity, 2)
            threshold_val = severity_order.get(severity_threshold, 2)
            
            if metric_severity_val <= threshold_val:
                return True
    
    return False


def _add_compliance_summary(metrics: dict[str, Any]) -> dict[str, Any]:
    """Add summary information to compliance metrics."""
    # Extract only compliance metrics
    compliance_metrics = _get_compliance_metric_values(metrics)
    violations = {k: v for k, v in compliance_metrics.items() if v and int(v) > 0}
    
    summary = {
        "total_violations": len(violations),
        "violations_by_severity": {"BLOCKER": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0},
        "violations": [],
    }
    
    for metric, value in violations.items():
        severity = COMPLIANCE_SEVERITY.get(metric, "MEDIUM")
        summary["violations_by_severity"][severity] += int(value)
        summary["violations"].append({
            "metric": metric,
            "count": int(value),
            "severity": severity,
            "remediation": COMPLIANCE_REMEDIATION.get(metric, ""),
        })
    
    return {"compliance": compliance_metrics, "compliance_summary": summary}


def _run_role(args: argparse.Namespace) -> None:
    """Extract and emit role-level metrics."""
    metrics: dict[str, Any] = dict(extract_role(args.src))
    metrics["rolepath"] = args.src
    if args.omit_zero_metrics:
        metrics = _filter_zero_metrics(metrics)
    _emit_result(metrics, args)


def _run_recursive(args: argparse.Namespace) -> None:
    """Extract and emit recursive playbook/role metrics."""
    result = extract_recursive(args.src)
    if args.omit_zero_metrics:
        result["aggregated"] = _filter_zero_metrics(result["aggregated"])
        result["files"] = {
            path: _filter_zero_metrics(data) for path, data in result["files"].items()
        }
    _emit_result(result, args, csv_record=result["aggregated"])


def _run_compliance(args: argparse.Namespace) -> None:
    """Extract and emit compliance metrics."""
    scripts = load_source(args.src)
    
    all_results: list[dict[str, Any]] = []
    has_violations = False
    
    for file_path, script in scripts.items():
        try:
            metrics = extract_compliance(script)
            
            # Filter by category if specified
            if args.compliance_category != "all":
                metrics = _filter_compliance_metrics(metrics, args.compliance_category)
            
            # Add file path
            metrics["filepath"] = file_path
            
            # Check for violations
            if _has_violations(metrics, args.fail_on_severity):
                has_violations = True
            
            # Add summary
            result_with_summary = _add_compliance_summary(metrics)
            
            if args.omit_zero_metrics:
                # Filter out zero metrics but keep summary
                filtered_metrics = _filter_zero_metrics(metrics)
                result_with_summary["compliance"] = _get_compliance_metric_values(filtered_metrics)
            
            all_results.append(result_with_summary)
            
        except yaml.YAMLError:
            print(f"\033[91m{file_path} is not a valid YAML.\033[0m")
        except (OSError, TypeError, ValueError) as exc:
            logger.error("Failed processing %s: %s", file_path, exc)
            print(f"An error has occurred: {exc}")
    
    # Emit results
    if len(all_results) == 1:
        # Single file - emit directly
        _emit_result(all_results[0], args)
    else:
        # Multiple files - emit aggregated result
        aggregated = {
            "files": all_results,
            "total_violations": sum(
                r.get("compliance_summary", {}).get("total_violations", 0)
                for r in all_results
            ),
        }
        _emit_result(aggregated, args)
    
    # Exit with error code if violations found and flag is set
    if has_violations and (args.fail_on_violation or args.fail_on_severity):
        import sys
        sys.exit(1)


def _run_scripts(args: argparse.Namespace) -> None:
    """Extract and emit metrics for a single file or directory of YAML scripts."""
    scripts = load_source(args.src)
    for file_path, script in scripts.items():
        try:
            if args.compliance:
                # Handle compliance separately
                continue
            metrics = extract_all(script)
            metrics["filepath"] = file_path
            if args.omit_zero_metrics:
                metrics = _filter_zero_metrics(metrics)
            _emit_result(metrics, args)
        except yaml.YAMLError:
            print(f"\033[91m{file_path} is not a valid YAML.\033[0m")
        except (OSError, TypeError, ValueError) as exc:
            logger.error("Failed processing %s: %s", file_path, exc)
            print(f"An error has occurred: {exc}")


def cli() -> None:
    """Run the ``ansible-metrics`` command-line entrypoint."""
    args = get_parser().parse_args()
    src_path = Path(args.src)

    try:
        if args.recursive:
            _run_recursive(args)
        elif args.role or _is_role_directory(src_path):
            _run_role(args)
        elif args.compliance:
            _run_compliance(args)
        else:
            _run_scripts(args)
    except (
        FileNotFoundError,
        IsADirectoryError,
        NotADirectoryError,
        yaml.YAMLError,
    ) as exc:
        logger.error("CLI execution failed for %s: %s", args.src, exc)
        print(f"An error has occurred: {exc}")
