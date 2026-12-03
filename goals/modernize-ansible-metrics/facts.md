# Accepted Facts

- Module-aware metrics recognize both Fully Qualified Collection Names (e.g., ansible.builtin.copy, ansible.builtin.command, community.general.ufw) and legacy short module names.
- ansible_keywords.py and ansible_modules.py are updated to reflect Ansible Core 2.18+ keywords, built-in modules, and current deprecated keywords/modules (e.g., include, sudo, sudo_user, deprecated with_* patterns).
- Existing playbook and general metrics (including num_commands, num_file_modules, num_fact_modules, num_file_exists, num_file_mode, num_authorized_key, num_uri, num_distinct_modules, num_external_modules, num_loops, num_include_tasks, num_import_tasks, num_deprecated_keywords, and num_deprecated_modules) accurately count both FQCN and legacy forms.
- A new metric (num_non_fqcn_modules) counts tasks that invoke modules using non-FQCN short names instead of collection-qualified names.
- New security and robustness metrics are added and registered: num_no_log (tasks using no_log), num_changed_when_failed_when (tasks defining changed_when or failed_when), and num_become (tasks or plays using become privilege escalation).
- Role-level structure and hygiene metrics are added to evaluate Ansible role best practices (e.g., presence of meta/argument_specs.yml, defaults/main.yml, handlers/main.yml, and tasks/main.yml).
- Obsolete or inaccurate metrics from earlier Ansible versions are reviewed and either updated or removed/renamed cleanly in import_metrics.py and tests.
- extract_all and the ansible-metrics CLI return all updated and newly added metrics without mutating module-level metric dictionaries in place.
- A PEP 621 pyproject.toml is added targeting Python >=3.10 with updated dependencies and pytest configuration, and the full pytest suite passes cleanly.
- Readability scoring metrics walk the play/task YAML AST and compute weighted readability complexity across block/rescue/always nesting, when conditionals, loop+when combinations, inline Jinja2 (ternaries, filter chains > 2, lookup()), shell/command/raw pipes/subshells, role/include_tasks parameter coupling (> 4 vars), and unnamed or >15-line tasks.
- Recursive playbook analysis resolves and traverses imported/included playbooks, imported/included task files, and referenced role task trees from an entry playbook (with cycle detection) to compute aggregated playbook/role metrics.
