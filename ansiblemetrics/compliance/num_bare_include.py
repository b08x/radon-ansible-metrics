"""Metric for counting bare include: statements (removed syntax)."""

from __future__ import annotations

from ansiblemetrics.ansible_metric import AnsibleMetric

__all__ = ["NumBareInclude"]


class NumBareInclude(AnsibleMetric):
    """Count occurrences of bare include: statements.
    
    The bare include: statement was removed in ansible-core 2.13.
    It should be replaced with ansible.builtin.import_playbook,
    ansible.builtin.import_tasks, or ansible.builtin.include_tasks.
    
    This is a BLOCKER metric - playbooks using bare include will fail.
    """

    def count(self) -> int:
        """Return the number of bare include: statements found.
        
        Returns:
            Number of bare include: statements in the playbook.
        """
        count = 0
        
        # Check all tasks and play-level includes
        for item in self.playbook:
            if isinstance(item, dict):
                # Check for bare include at play level
                if 'include' in item:
                    include_value = item['include']
                    # Check if it's a bare include (not FQCN)
                    if isinstance(include_value, str):
                        # This is a bare include statement
                        count += 1
                
                # Check tasks
                for section in ['pre_tasks', 'tasks', 'post_tasks', 'handlers']:
                    tasks = item.get(section, [])
                    if isinstance(tasks, list):
                        count += self._count_bare_includes_in_tasks(tasks)
        
        return count
    
    def _count_bare_includes_in_tasks(self, tasks: list[dict]) -> int:
        """Count bare include statements in a list of tasks."""
        count = 0
        for task in tasks:
            if not isinstance(task, dict):
                continue
            if 'include' in task:
                include_value = task['include']
                if isinstance(include_value, str):
                    count += 1
            # Check nested blocks
            for block_section in ['block', 'rescue', 'always']:
                nested = task.get(block_section)
                if isinstance(nested, list):
                    count += self._count_bare_includes_in_tasks(nested)
        return count
