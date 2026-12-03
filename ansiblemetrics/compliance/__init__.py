"""Compliance metrics for Ansible playbooks and roles.

This module provides metrics for detecting deprecation compliance,
current best practices, and pattern compliance issues in Ansible code.

Metrics are organized into three categories:
- Category 1: Deprecation Compliance (Critical for ansible-core 2.24)
- Category 2: Current Best Practices
- Category 3: Pattern Compliance (v2.0 Essential Patterns)

All metrics extend AnsibleMetric and follow the same interface.
"""

from __future__ import annotations

__all__ = [
    "compliance_metrics",
]

# Lazy imports to avoid circular dependencies
def _get_compliance_metrics() -> dict[str, type]:
    from ansiblemetrics.compliance.num_bare_include import NumBareInclude
    from ansiblemetrics.compliance.num_blanket_ignore_errors import NumBlanketIgnoreErrors
    from ansiblemetrics.compliance.num_business_logic_in_playbooks import (
        NumBusinessLogicInPlaybooks,
    )
    from ansiblemetrics.compliance.num_injected_fact_access import NumInjectedFactAccess
    from ansiblemetrics.compliance.num_inline_service_restarts import (
        NumInlineServiceRestarts,
    )
    from ansiblemetrics.compliance.num_state_latest import NumStateLatest
    from ansiblemetrics.compliance.num_sudo_keywords import NumSudoKeywords
    from ansiblemetrics.compliance.num_unquoted_modes import NumUnquotedModes
    
    return {
        # Category 1: Deprecation Compliance (Critical)
        "num_injected_fact_access": NumInjectedFactAccess,
        "num_bare_include": NumBareInclude,
        "num_sudo_keywords": NumSudoKeywords,
        "num_state_latest": NumStateLatest,
        # Category 2: Best Practices (HIGH)
        "num_unquoted_modes": NumUnquotedModes,
        "num_inline_service_restarts": NumInlineServiceRestarts,
        "num_business_logic_in_playbooks": NumBusinessLogicInPlaybooks,
        "num_blanket_ignore_errors": NumBlanketIgnoreErrors,
    }

# Cache the metrics
_compliance_metrics: dict[str, type] | None = None

def compliance_metrics() -> dict[str, type]:
    """Return the dictionary of compliance metric classes."""
    global _compliance_metrics
    if _compliance_metrics is None:
        _compliance_metrics = _get_compliance_metrics()
    return _compliance_metrics
