"""Metric for counting deprecated sudo: and sudo_user: keywords."""

from __future__ import annotations

from ansiblemetrics.ansible_metric import AnsibleMetric

__all__ = ["NumSudoKeywords"]


class NumSudoKeywords(AnsibleMetric):
    """Count occurrences of deprecated sudo: and sudo_user: keywords.
    
    The sudo: and sudo_user: keywords were deprecated in favor of
    become: and become_user: in ansible-core 2.5 and removed in 2.11.
    
    This is a BLOCKER metric - playbooks using sudo keywords will fail.
    """

    def count(self) -> int:
        """Return the number of deprecated sudo keywords found.
        
        Returns:
            Number of sudo: and sudo_user: keywords in the playbook.
        """
        count = 0
        
        for item in self.playbook:
            if isinstance(item, dict):
                # Check play-level keywords
                if 'sudo' in item or 'sudo_user' in item:
                    count += 1
                
                # Check tasks
                for section in ['pre_tasks', 'tasks', 'post_tasks', 'handlers']:
                    tasks = item.get(section, [])
                    if isinstance(tasks, list):
                        count += self._count_sudo_in_tasks(tasks)
        
        return count
    
    def _count_sudo_in_tasks(self, tasks: list[dict]) -> int:
        """Count sudo keywords in a list of tasks."""
        count = 0
        for task in tasks:
            if not isinstance(task, dict):
                continue
            if 'sudo' in task or 'sudo_user' in task:
                count += 1
            # Check nested blocks
            for block_section in ['block', 'rescue', 'always']:
                nested = task.get(block_section)
                if isinstance(nested, list):
                    count += self._count_sudo_in_tasks(nested)
        return count
