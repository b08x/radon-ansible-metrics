"""Metric for counting state: latest usage in package modules."""

from __future__ import annotations

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import extract_task_module, normalize_module_name

__all__ = ["NumStateLatest"]

# Package management modules that support state parameter
PACKAGE_MODULES = {
    'dnf', 'yum', 'apt', 'pip', 'gem', 'npm', 'bower',
    'zypper', 'pacman', 'emerge',
}


class NumStateLatest(AnsibleMetric):
    """Count occurrences of state: latest in package management modules.
    
    Using state: latest is discouraged because it can lead to unexpected
    package upgrades. It's better to pin versions explicitly.
    
    This is a HIGH severity metric.
    """

    def count(self) -> int:
        """Return the number of package modules using state: latest.
        
        Returns:
            Number of tasks using state: latest with package modules.
        """
        count = 0
        
        for task in self.tasks:
            if not isinstance(task, dict):
                continue
            
            module_name = extract_task_module(task)
            if module_name is None:
                continue
            
            # Normalize to short name for comparison
            short_name = normalize_module_name(module_name)
            
            # Check if this is a package module
            if short_name not in PACKAGE_MODULES:
                continue
            
            # Get the module parameters (everything except Ansible keywords)
            # The module parameters are all keys that are not Ansible keywords
            module_params = {k: v for k, v in task.items() 
                           if k != module_name and not k.startswith('ansible.builtin.')}
            
            # Check for state: latest in the module parameters
            # It could be directly in task or nested in the module dict
            state = task.get('state')
            if state == 'latest':
                count += 1
                continue
            
            # Check if module_name is a dict (FQCN style)
            if module_name in task and isinstance(task[module_name], dict):
                if task[module_name].get('state') == 'latest':
                    count += 1
        
        return count
