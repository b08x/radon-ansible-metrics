"""Role-level metrics package for Ansible roles."""

from __future__ import annotations

from ansiblemetrics.role.role_metrics import RoleMetrics, extract_role_metrics

__all__ = ["RoleMetrics", "extract_role_metrics"]
