"""Metric for counting blanket ignore_errors: yes without failed_when."""

from __future__ import annotations

from ansiblemetrics.ansible_metric import AnsibleMetric

__all__ = ["NumBlanketIgnoreErrors"]


class NumBlanketIgnoreErrors(AnsibleMetric):
    """Count occurrences of blanket ignore_errors: yes without failed_when.
    
    Using ignore_errors: yes without failed_when is a blanket suppression
    of errors, which can hide real problems. It's better to use failed_when
    to explicitly define when a task should fail, or use block/rescue/always
    for proper error handling.
    
    This is a HIGH severity metric (anti-pattern).
    """

    def count(self) -> int:
        """Return the number of tasks with blanket ignore_errors.
        
        Returns:
            Number of tasks with ignore_errors: yes but no failed_when.
        """
        count = 0
        
        for task in self.tasks:
            if not isinstance(task, dict):
                continue
            
            # Check for ignore_errors: yes
            ignore_errors = task.get('ignore_errors')
            if ignore_errors is True or ignore_errors == 'yes':
                # Check if there's a failed_when in the same task
                if 'failed_when' not in task:
                    count += 1
        
        return count
