"""Metric for counting complex business logic in playbook pre_tasks/post_tasks."""

from __future__ import annotations

from ansiblemetrics.ansible_metric import AnsibleMetric

__all__ = ["NumBusinessLogicInPlaybooks"]


class NumBusinessLogicInPlaybooks(AnsibleMetric):
    """Count occurrences of complex business logic in playbook pre_tasks/post_tasks.
    
    Business logic should be in roles, not in playbook pre_tasks/post_tasks.
    This metric counts playbooks that have more than 3 tasks with when:
    conditions in their pre_tasks or post_tasks.
    
    This is a HIGH severity metric (anti-pattern).
    """

    def count(self) -> int:
        """Return the number of playbooks with complex business logic.
        
        Returns:
            Number of playbooks with >3 conditional tasks in pre_tasks/post_tasks.
        """
        count = 0
        
        for item in self.playbook:
            if not isinstance(item, dict):
                continue
            
            # Check if this is a play (has hosts)
            if 'hosts' not in item:
                continue
            
            # Count conditional tasks in pre_tasks and post_tasks
            pre_tasks = item.get('pre_tasks', [])
            post_tasks = item.get('post_tasks', [])
            
            pre_conditional = self._count_conditional_tasks(pre_tasks)
            post_conditional = self._count_conditional_tasks(post_tasks)
            
            # If either has >3 conditional tasks, count this playbook
            if pre_conditional > 3 or post_conditional > 3:
                count += 1
        
        return count
    
    def _count_conditional_tasks(self, tasks: list[dict]) -> int:
        """Count tasks with when: conditions in a list of tasks."""
        count = 0
        for task in tasks:
            if not isinstance(task, dict):
                continue
            if 'when' in task:
                count += 1
            # Check nested blocks
            for block_section in ['block', 'rescue', 'always']:
                nested = task.get(block_section)
                if isinstance(nested, list):
                    count += self._count_conditional_tasks(nested)
        return count
