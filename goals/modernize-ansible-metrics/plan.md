# Execution Plan: Modernize AnsibleMetrics for Latest Ansible & Best Practices

## Solution Approach

Modernize **AnsibleMetrics** (`ansiblemetrics`) in place around a shared FQCN-aware module/keyword normalization layer targeting Ansible Core 2.18+, while upgrading Python packaging to PEP 621 (`pyproject.toml`, Python `>=3.10`). Existing playbook/general metrics will be updated to handle both FQCNs (`namespace.collection.module`) and legacy short names, obsolete/inaccurate metrics will be cleaned up or renamed, new best-practice metrics (FQCN compliance, security/robustness, AST-weighted readability scoring, and role-level structure) will be added, recursive playbook/role traversal will be supported, and `extract_all` / CLI will be fixed to avoid in-place dictionary mutation.

---

## Ordered Steps

### Step 1: Modernize Python Packaging & Test Tooling
- **Files**: `pyproject.toml` (new), `setup.py`, `requirements.txt`, `test-requirements.txt`
- **Changes**:
  - Add PEP 621 `pyproject.toml` targeting `requires-python = ">=3.10"`, updated `pyyaml` dependency, `pytest` configuration, and `ansible-metrics` console script entry point.
  - Align `setup.py` / `requirements.txt` / `test-requirements.txt` or delegate cleanly so modern `pip install -e .` and `pytest` work out of the box on Python 3.10+.
- **Verification**:
  - `python3 -m pytest -q`
  - `python3 -c "import ansiblemetrics; print(ansiblemetrics.__file__)"`

### Step 2: Update Ansible Core 2.18+ Keyword & Module Registries + FQCN Normalization Helper
- **Files**: `ansiblemetrics/ansible_keywords.py`, `ansiblemetrics/ansible_modules.py`, `ansiblemetrics/utils.py`, `ansiblemetrics/ansible_metric.py`
- **Changes**:
  - Update `ansible_keywords.py` with Ansible Core 2.18+ play/block/role/task keywords and current `DEPRECATED_KEYWORDS` (e.g., `include`, `sudo`, `sudo_user`, `with_*` loop forms where appropriate, `squash_actions`, `always_run`, etc.).
  - Update `ansible_modules.py` with Ansible Core 2.18+ `ansible.builtin` modules, common collection mappings, and current `DEPRECATED_MODULES_LIST`.
  - Add FQCN normalization helpers in `ansiblemetrics/utils.py` (e.g., `is_fqcn(name)`, `normalize_module_name(name)` stripping `ansible.builtin.` / `ansible.legacy.` / collection prefix when matching short names, and identifying task module keys).
  - Review `AnsibleMetric.tasks` in `ansiblemetrics/ansible_metric.py` so `pre_tasks`, `post_tasks`, `handlers`, and `block`/`rescue`/`always` nested tasks can be traversed cleanly without breaking existing expectations.
- **Verification**:
  - `python3 -m pytest tests/test_utils.py tests/test_ansible_metric_init.py -q`

### Step 3: Update Existing General & Playbook Metrics + Audit Obsolete Metrics
- **Files**: `ansiblemetrics/general/*.py`, `ansiblemetrics/playbook/*.py`, `ansiblemetrics/import_metrics.py`, `tests/general/*.py`, `tests/playbook/*.py`
- **Changes**:
  - Update module-aware playbook metrics (`num_commands`, `num_file_modules`, `num_fact_modules`, `num_file_exists`, `num_file_mode`, `num_authorized_key`, `num_uri`, `num_distinct_modules`, `num_external_modules`, `num_deprecated_modules`, `num_imported_tasks`, `num_included_tasks`, `num_imported_roles`, `num_included_roles`, `num_imported_playbooks`, `num_included_vars`, `num_loops`, etc.) to use the FQCN-aware helpers so both `ansible.builtin.*` / `community.general.*` and legacy short names are counted accurately.
  - Update `num_deprecated_keywords` and `num_deprecated_modules` for Ansible Core 2.18+.
  - Review all 46 existing metrics for obsolete/inaccurate Ansible 2.x assumptions (e.g., `num_includes` vs `include_tasks`/`import_tasks`, `args` deprecation vs valid usage) and update or remove/rename cleanly in `import_metrics.py` and tests.
- **Verification**:
  - `python3 -m pytest tests/general tests/playbook -q`

### Step 4: Add New Best-Practice & Security/Robustness Metrics
- **Files**: `ansiblemetrics/playbook/num_non_fqcn_modules.py`, `ansiblemetrics/playbook/num_no_log.py`, `ansiblemetrics/playbook/num_changed_when_failed_when.py`, `ansiblemetrics/playbook/num_become.py`, `ansiblemetrics/import_metrics.py`, `tests/playbook/test_*.py`
- **Changes**:
  - Implement `NumNonFqcnModules` (`num_non_fqcn_modules`): counts task invocations using non-FQCN short module names.
  - Implement `NumNoLog` (`num_no_log`): counts tasks defining `no_log`.
  - Implement `NumChangedWhenFailedWhen` (`num_changed_when_failed_when`): counts tasks defining `changed_when` or `failed_when`.
  - Implement `NumBecome` (`num_become`): counts plays or tasks using `become` privilege escalation.
  - Register all new metrics in `playbook_metrics` in `ansiblemetrics/import_metrics.py` and add unit tests for both legacy and FQCN playbooks.
- **Verification**:
  - `python3 -m pytest tests/playbook -q`

### Step 5: Add AST-Weighted Readability Stats Metrics
- **Files**: `ansiblemetrics/playbook/readability_score.py` (and/or breakdown metrics), `ansiblemetrics/import_metrics.py`, `tests/playbook/test_readability_score.py`
- **Changes**:
  - Implement YAML AST walker (using PyYAML `SafeLoader` / line-span metadata where needed for task line counts) that scores readability complexity with the following rules:
    - `block` / `rescue` / `always`: `+1` per block, plus `+1` per nesting level
    - `when` conditionals: `+1` per condition; `+1` extra for compound `and`/`or` lists or multiline strings
    - `loop` / `with_*`: `+1` per loop; `+1` if combined with `when` (loop filtering)
    - Inline Jinja2 (`{{ ... }}`): `+1` per ternary (`if`/`else`), filter chain (`| > 2`), or `lookup()` call
    - `shell` / `command` / `raw` (including FQCNs): `+2` per task; `+1` per pipe (`|`) or subshell (`$(...)` / backticks) inside the command string
    - Role / `include_tasks` / `import_tasks` / `include_role` / `import_role` signature: `+1` for every variable passed beyond threshold (`> 4` params)
    - Task density & unnamed tasks: `+1` if a task lacks a `name:` attribute or exceeds `15` lines
  - Expose total readability score (and per-category breakdown if useful) and register in `playbook_metrics`.
- **Verification**:
  - `python3 -m pytest tests/playbook/test_readability_score.py -q`

### Step 6: Add Role-Level Structure & Hygiene Metrics
- **Files**: `ansiblemetrics/role/` (`__init__.py` and role metric modules), `ansiblemetrics/metrics_extractor.py`, `tests/role/`
- **Changes**:
  - Add a `role` metric module/package evaluating role directory structure and best practices (e.g., presence of `meta/argument_specs.yml`, `defaults/main.yml`, `handlers/main.yml`, `tasks/main.yml`, and role variable prefixing/hygiene).
  - Expose `extract_role(role_path)` and add unit tests using temporary role directory fixtures (`tmp_path`).
- **Verification**:
  - `python3 -m pytest tests/role -q`

### Step 7: Add Recursive Playbook & Role Task Analysis
- **Files**: `ansiblemetrics/recursive_extractor.py` (or `ansiblemetrics/metrics_extractor.py`), `ansiblemetrics/command_line.py`, `tests/test_recursive_analysis.py`
- **Changes**:
  - Implement recursive traversal starting from an entry playbook file:
    - Resolve `import_playbook` / `ansible.builtin.import_playbook` targets relative to the playbook directory.
    - Resolve `include_tasks` / `import_tasks` (and `ansible.builtin.*` equivalents) targets relative to the current file/role `tasks/` directory.
    - Resolve `roles:` entries, `include_role`, and `import_role` (and `ansible.builtin.*` equivalents) to local role directories (`roles/<name>/tasks/main.yml`, `handlers/main.yml`, etc. when present on disk).
    - Track visited canonical paths to prevent infinite cycles, and handle missing/templated paths gracefully without crashing.
    - Produce per-file metrics plus aggregated recursive totals (including readability stats and role structure metrics when roles are resolved).
  - Expose recursive mode in `ansible-metrics` CLI (`--recursive` / `-r`).
- **Verification**:
  - `python3 -m pytest tests/test_recursive_analysis.py -q`

### Step 8: Fix `extract_all` Mutation Bug, Update CLI & Run Full Verification
- **Files**: `ansiblemetrics/metrics_extractor.py`, `ansiblemetrics/command_line.py`, `README.md`, `tests/test_metrics_extractor.py`, `tests/test_cli.py`
- **Changes**:
  - Fix `extract_all` in `ansiblemetrics/metrics_extractor.py` so it merges `general_metrics` and `playbook_metrics` into a fresh dict (`{**general_metrics, **playbook_metrics}`) rather than mutating `general_metrics` in place.
  - Update `command_line.py` to support updated metrics, `--recursive` traversal, role directory reporting, and clean version bump.
  - Update `README.md` metric summary to reflect the updated metric set.
- **Verification**:
  - `python3 -m pytest -q` (full suite)
  - `ansible-metrics --help` and smoke run against sample playbooks/roles

---

## Risks & Open Questions
- **Dynamic/templated include paths**: Playbooks with Jinja-templated `include_tasks: "{{ os }}.yml"` or external Galaxy roles not present on disk cannot be resolved statically; recursive traversal will record unresolved/skipped targets gracefully without failing.
- **Breaking metric renames/removals**: Since backward compatibility allows renaming/removing obsolete metrics if warranted, any renamed or removed metric will be documented clearly in `CHANGELOG.md` / `README.md`.
- **Static vs dynamic module registry**: Keeping a static Ansible Core 2.18+ list + FQCN pattern recognition avoids requiring `ansible-core` as a runtime dependency of `ansiblemetrics`, while remaining accurate offline.
