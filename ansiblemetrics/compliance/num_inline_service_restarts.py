"""Metric for counting inline service restarts (should use handlers)."""

from __future__ import annotations

from ansiblemetrics.ansible_metric import AnsibleMetric
from ansiblemetrics.utils import extract_task_module

__all__ = ["NumInlineServiceRestarts"]

# Service management modules
SERVICE_MODULES = {
    'systemd', 'service', 'win_service',
    'ansible.builtin.systemd', 'ansible.builtin.service',
    'ansible.windows.win_service',
}


class NumInlineServiceRestarts(AnsibleMetric):
    """Count occurrences of inline service restarts.
    
    Service restarts should be done via handlers, not inline in tasks.
    This allows for proper notification and ensures services are only
    restarted when necessary.
    
    This is a HIGH severity metric (anti-pattern).
    """

    def count(self) -> int:
        """Return the number of inline service restarts found.
        
        Returns:
            Number of service module invocations in tasks (not handlers).
        """
        count = 0
        
        # Check all tasks (excluding handlers)
        for item in self.playbook:
            if not isinstance(item, dict):
                continue
            
            # Check pre_tasks, tasks, post_tasks (not handlers)
            for section in ['pre_tasks', 'tasks', 'post_tasks']:
                tasks = item.get(section, [])
                if isinstance(tasks, list):
                    count += self._count_service_modules(tasks, is_handler=False)
            
            # Check handlers separately (these are OK)
            handlers = item.get('handlers', [])
            if isinstance(handlers, list):
                # We don't count handlers, but we need to check nested blocks
                self._count_service_modules(handlers, is_handler=True)
        
        return count
    
    def _count_service_modules(self, tasks: list[dict], is_handler: bool) -> int:
        """Count service module invocations in a list of tasks."""
        count = 0
        for task in tasks:
            if not isinstance(task, dict):
                continue
            
            module_name = extract_task_module(task)
            if module_name is None:
                # Check nested blocks
                for block_section in ['block', 'rescue', 'always']:
                    nested = task.get(block_section)
                    if isinstance(nested, list):
                        count += self._count_service_modules(nested, is_handler)
                continue
            
            # Normalize module name
            short_name = module_name.split('.')[-1] if '.' in module_name else module_name
            
            # Check if this is a service module
            if short_name in SERVICE_MODULES or module_name in SERVICE_MODULES:
                # Only count if not in handler
                if not is_handler:
                    count += 1
            
            # Check nested blocks
            for block_section in ['block', 'rescue', 'always']:
                nested = task.get(block_section)
                if isinstance(nested, list):
                    count += self._count_service_modules(nested, is_handler)
        
        return count
