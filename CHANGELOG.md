
### 0.6.0


- 🔧 chore: modernize Python packaging to PEP 621 with uv lockfile

- ✨ feat: update Ansible Core 2.18+ registries and FQCN helpers

- ✨ feat: support FQCNs in existing metrics and drop obsolete num_includes

- ✨ feat: add FQCN, security, and AST readability metrics

- ✨ feat: add role hygiene metrics, recursive traversal, and CLI updates

- 📝 docs: update README, CHANGELOG, and modernization goal artifacts

- 📝 docs: update README, Sphinx docs, and .gitignore for v0.5.0
### 0.5.0
- Modernized for Python >= 3.10 (PEP 621 `pyproject.toml`) and Ansible Core 2.18+:
  * Added FQCN-aware module/keyword normalization (`ansible.builtin.*`, collection FQCNs, legacy short names).
  * Added best-practice & security metrics: `num_non_fqcn_modules`, `num_no_log`, `num_changed_when_failed_when`, `num_become`.
  * Added AST-weighted `readability_score` metric.
  * Added role-level structure and variable hygiene metrics (`extract_role`).
  * Added recursive playbook, task, and role traversal (`extract_recursive`) with cycle detection and unresolved target tracking.
  * Fixed `extract_all` in-place mutation of `general_metrics`.
  * Updated `ansible-metrics` CLI with `--recursive` / `-r`, `--role`, `--format {json,csv}`, and role directory auto-detection.

### 0.3.9
- Refactoring:
  * **StringIO no more required**. Now, the metrics take a **string as input**. 
  * num_import_playbook -> num_imported_playbooks and NumImportPlaybook -> NumImportedPlaybooks
  * num_import_role -> num_imported_roles and NumImportRole -> NumImportedRoles
  * num_import_tasks -> num_imported_tasks and NumImportTasks -> NumImportedTasks
  * num_include -> num_includes and NumInclude -> NumImportedRoles
  * num_include_role -> num_included_roles and NumIncludeRole -> NumIncludedRoles
  * num_include_tasks -> num_included_tasks and NumIncludeTasks -> NumIncludedTasks
  * num_include_vars -> num_included_vars and NumIncludeVars -> NumIncludedVars


### **0.3.7**, **0.3.8**
- Fixed cli usage. Refactoring

### **0.3.6**
- Bugfix: division-by-zero in avg_task_size.py

### **0.3.5**

- Fixed missing include in MANIFEST.in

### **0.3.4**

- Added parameter ***--omit-zero-metrics*** to omit metrics equal to 0.
- Metrics *NumUserInteraction* renamed to *NumPrompts*.
