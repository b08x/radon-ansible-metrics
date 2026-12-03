# Goal: Modernize AnsibleMetrics for Latest Ansible & Best Practices

Update **AnsibleMetrics** (`radon-ansible-metrics`) so its static source code analysis, module/keyword registries, and deprecation checks reflect Ansible Core 2.18+ and modern Ansible best practices (FQCNs, security/robustness metrics, AST-weighted readability scoring, role-level structure hygiene, and recursive playbook/role analysis), while modernizing Python packaging to PEP 621 (`pyproject.toml`, Python `>=3.10`) and fixing `extract_all` dictionary mutation.

- **Shared Understanding**: [facts.md](facts.md)
- **Execution Plan**: [plan.md](plan.md)

## Done Condition

All 11 accepted facts in `facts.md` are implemented according to `plan.md`, all `automatedVerification: true` checks pass (`python3 -m pytest -q` passes with zero failures), and `ansible-metrics` CLI smoke tests (including `--recursive` and readability scoring) succeed cleanly.
