"""Metric for counting unquoted file modes (CVE-2020-1736)."""

from __future__ import annotations

import re

from ansiblemetrics.ansible_metric import AnsibleMetric

__all__ = ["NumUnquotedModes"]

# Pattern to match unquoted file modes (digits without quotes)
# Matches: mode: 0644, mode: 0755, mode: 644, mode: 755
# Does NOT match: mode: '0644', mode: "0644"
_UNQUOTED_MODE_PATTERN = re.compile(
    r'mode:\s*(\d{3,4})\s*($|\n|#|,|\])'
)


class NumUnquotedModes(AnsibleMetric):
    """Count occurrences of unquoted file modes.
    
    Unquoted file modes can lead to security issues (CVE-2020-1736).
    Modes should always be quoted to avoid interpretation as octal.
    
    This is a HIGH severity metric.
    
    Reference: https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2020-1736
    """

    def count(self) -> int:
        """Return the number of unquoted file modes found.
        
        Returns:
            Number of unquoted file mode values in the playbook.
        """
        import yaml
        
        # Convert playbook back to YAML string for regex matching
        script_content = yaml.dump(self.playbook, default_flow_style=False)
        
        # Find all unquoted mode patterns
        matches = _UNQUOTED_MODE_PATTERN.findall(script_content)
        return len(matches)
