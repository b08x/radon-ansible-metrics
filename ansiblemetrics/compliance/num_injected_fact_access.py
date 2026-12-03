"""Metric for counting injected fact variable accesses (deprecated in ansible-core 2.24)."""

from __future__ import annotations

import re

from ansiblemetrics.ansible_metric import AnsibleMetric

__all__ = ["NumInjectedFactAccess"]

# List of injected facts that will be removed in ansible-core 2.24
# Reference: https://docs.ansible.com/ansible-core/2.24/porting_guides/porting_guide_core_2.24.html
INJECTED_FACTS = [
    "ansible_distribution",
    "ansible_os_family",
    "ansible_pkg_mgr",
    "ansible_distribution_version",
    "ansible_distribution_major_version",
    "ansible_distribution_release",
    "ansible_distribution_file_variety",
    "ansible_distribution_file_parsed",
    "ansible_python",
    "ansible_python_version",
    "ansible_fips",
    "ansible_interpreter",
    "ansible_playbook_python",
    "ansible_play_host",
    "ansible_play_hosts",
    "ansible_play_batch",
    "group_names",
    "inventory_hostname",
    "inventory_hostname_short",
    "inventory_dir",
    "inventory_file",
    "playbook_dir",
    "role_name",
    "role_names",
    "role_path",
]

# Build regex pattern for matching injected facts
_INJECTED_FACT_PATTERN = re.compile(
    r"\b("
    + "|".join(re.escape(fact) for fact in INJECTED_FACTS)
    + r")\b"
)


class NumInjectedFactAccess(AnsibleMetric):
    """Count occurrences of injected fact variable accesses.
    
    Injected facts are variables that were automatically injected into the
    variable namespace in older Ansible versions. Starting with ansible-core 2.24,
    these are no longer automatically injected and must be accessed via
    ansible_facts['fact_name'] instead.
    
    This is a BLOCKER metric - playbooks using injected facts will break in 2.24.
    """

    def count(self) -> int:
        """Return the number of injected fact variable accesses found.
        
        Returns:
            Number of injected fact variable accesses in the playbook.
        """
        # Get the raw script content
        import yaml
        script_content = yaml.dump(self.playbook, default_flow_style=False)
        
        # Find all matches
        matches = _INJECTED_FACT_PATTERN.findall(script_content)
        return len(matches)
