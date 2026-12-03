# Welcome to the AnsibleMetrics documentation

## Purpose and Scope

**AnsibleMetrics** (`ansiblemetrics` **0.6.0**, requires **Python >=3.10**) is a Python-based static source code analyzer for Ansible blueprints. It inspects Ansible YAML playbooks, tasks files, and role directories to extract source-level, role-level, and recursive dependency metrics.

Version `0.6.0` provides:

- **50 source code metrics**: **11 general metrics** (language-agnostic YAML/text characteristics) and **39 playbook metrics** (Ansible-specific constructs and patterns).
- **8 role-level metrics**: structural and variable-hygiene metrics for Ansible role directories via `extract_role` (delegating to `RoleMetrics` / `extract_role_metrics`).
- **Recursive traversal**: recursive analysis across imported playbooks, included/imported tasks, and local roles via `extract_recursive` and the CLI `-r` / `--recursive` flag.

### Installation

Install from PyPI (requires Python `>=3.10`):

```bash
pip install ansiblemetrics
```

Alternatively, install from the source code project directory:

```bash
pip install -r requirements.txt
pip install .
```

*AnsibleMetrics* can then be used from both the command line (`ansible-metrics`) and Python code.

## Architecture / Component Inventory

AnsibleMetrics `0.6.0` organizes its measurement logic into 50 source-level metric classes (11 general and 39 playbook metrics), 8 role-level metrics, and three extraction and CLI entry-point modules.

### General Metrics (11)

These 11 general metrics are implemented in `ansiblemetrics.general`:

- `LinesBlank` (`ansiblemetrics.general.lines_blank.LinesBlank`)
- `LinesCode` (`ansiblemetrics.general.lines_code.LinesCode`)
- `LinesComment` (`ansiblemetrics.general.lines_comment.LinesComment`)
- `NumConditions` (`ansiblemetrics.general.num_conditions.NumConditions`)
- `NumDecisions` (`ansiblemetrics.general.num_decisions.NumDecisions`)
- `NumDeprecatedKeywords` (`ansiblemetrics.general.num_deprecated_keywords.NumDeprecatedKeywords`)
- `NumKeys` (`ansiblemetrics.general.num_keys.NumKeys`)
- `NumMathOperations` (`ansiblemetrics.general.num_math_operations.NumMathOperations`)
- `NumSuspiciousComments` (`ansiblemetrics.general.num_suspicious_comments.NumSuspiciousComments`)
- `NumTokens` (`ansiblemetrics.general.num_tokens.NumTokens`)
- `TextEntropy` (`ansiblemetrics.general.text_entropy.TextEntropy`)

### Playbook Metrics (39)

The 39 playbook metrics reside in `ansiblemetrics.playbook`:

- `AvgPlaySize` (`ansiblemetrics.playbook.avg_play_size.AvgPlaySize`)
- `AvgTaskSize` (`ansiblemetrics.playbook.avg_task_size.AvgTaskSize`)
- `NumAuthorizedKey` (`ansiblemetrics.playbook.num_authorized_key.NumAuthorizedKey`)
- `NumBecome` (`ansiblemetrics.playbook.num_become.NumBecome`)
- `NumBlocks` (`ansiblemetrics.playbook.num_blocks.NumBlocks`)
- `NumBlocksErrorHandling` (`ansiblemetrics.playbook.num_blocks_error_handling.NumBlocksErrorHandling`)
- `NumChangedWhenFailedWhen` (`ansiblemetrics.playbook.num_changed_when_failed_when.NumChangedWhenFailedWhen`)
- `NumCommands` (`ansiblemetrics.playbook.num_commands.NumCommands`)
- `NumDeprecatedModules` (`ansiblemetrics.playbook.num_deprecated_modules.NumDeprecatedModules`)
- `NumDistinctModules` (`ansiblemetrics.playbook.num_distinct_modules.NumDistinctModules`)
- `NumExternalModules` (`ansiblemetrics.playbook.num_external_modules.NumExternalModules`)
- `NumFactModules` (`ansiblemetrics.playbook.num_fact_modules.NumFactModules`)
- `NumFileExists` (`ansiblemetrics.playbook.num_file_exists.NumFileExists`)
- `NumFileMode` (`ansiblemetrics.playbook.num_file_mode.NumFileMode`)
- `NumFileModules` (`ansiblemetrics.playbook.num_file_modules.NumFileModules`)
- `NumFilters` (`ansiblemetrics.playbook.num_filters.NumFilters`)
- `NumIgnoreErrors` (`ansiblemetrics.playbook.num_ignore_errors.NumIgnoreErrors`)
- `NumImportedPlaybooks` (`ansiblemetrics.playbook.num_imported_playbooks.NumImportedPlaybooks`)
- `NumImportedRoles` (`ansiblemetrics.playbook.num_imported_roles.NumImportedRoles`)
- `NumImportedTasks` (`ansiblemetrics.playbook.num_imported_tasks.NumImportedTasks`)
- `NumIncludedRoles` (`ansiblemetrics.playbook.num_included_roles.NumIncludedRoles`)
- `NumIncludedTasks` (`ansiblemetrics.playbook.num_included_tasks.NumIncludedTasks`)
- `NumIncludedVars` (`ansiblemetrics.playbook.num_included_vars.NumIncludedVars`)
- `NumLookups` (`ansiblemetrics.playbook.num_lookups.NumLookups`)
- `NumLoops` (`ansiblemetrics.playbook.num_loops.NumLoops`)
- `NumNameWithVars` (`ansiblemetrics.playbook.num_name_with_vars.NumNameWithVars`)
- `NumNoLog` (`ansiblemetrics.playbook.num_no_log.NumNoLog`)
- `NumNonFqcnModules` (`ansiblemetrics.playbook.num_non_fqcn_modules.NumNonFqcnModules`)
- `NumParameters` (`ansiblemetrics.playbook.num_parameters.NumParameters`)
- `NumPaths` (`ansiblemetrics.playbook.num_paths.NumPaths`)
- `NumPlays` (`ansiblemetrics.playbook.num_plays.NumPlays`)
- `NumPrompts` (`ansiblemetrics.playbook.num_prompts.NumPrompts`)
- `NumRegex` (`ansiblemetrics.playbook.num_regex.NumRegex`)
- `NumRoles` (`ansiblemetrics.playbook.num_roles.NumRoles`)
- `NumTasks` (`ansiblemetrics.playbook.num_tasks.NumTasks`)
- `NumUniqueNames` (`ansiblemetrics.playbook.num_unique_names.NumUniqueNames`)
- `NumUri` (`ansiblemetrics.playbook.num_uri.NumUri`)
- `NumVars` (`ansiblemetrics.playbook.num_vars.NumVars`)
- `ReadabilityScore` (`ansiblemetrics.playbook.readability_score.ReadabilityScore`)

Note that `NumIncludes` (`num_includes`) was removed in `0.5.0` (commit `e9fc296`) and is omitted from `CHANGELOG.md`.

### Role-Level Metrics (8)

Those 8 role-level metrics are implemented in `ansiblemetrics.role.role_metrics` (`RoleMetrics`, re-exported in `ansiblemetrics.role`, and `extract_role_metrics(role_path)`):

- `role_has_argument_specs` (`bool`)
- `role_has_defaults` (`bool`)
- `role_has_handlers` (`bool`)
- `role_has_tasks` (`bool`)
- `role_has_meta` (`bool`)
- `role_unprefixed_vars` (`int`)
- `role_total_vars` (`int`)
- `role_structure_score` (`int`, `0..9`)

### Extraction and CLI Modules

- `ansiblemetrics.metrics_extractor`: exports `extract_all` and `extract_role` (`__all__ = ["extract_all", "extract_role"]`).
- `ansiblemetrics.recursive_extractor`: exports `extract_recursive`.
- `ansiblemetrics.command_line`: implements the `ansible-metrics` CLI (`VERSION = "0.6.0"`).

## Interfaces (CLI and Python API)

AnsibleMetrics exposes both a command-line interface (`ansible-metrics`) and a Python API for single-file, individual-metric, role-level, and recursive extraction.

### Command-Line Interface

Run `ansible-metrics --help` for usage instructions:

```text
usage: ansible-metrics [-h] [--omit-zero-metrics] [-d DEST] [-o] [-r] [--role]
                       [--format {json,csv}] [-v]
                       src

Extract metrics from Ansible scripts.

positional arguments:
  src                   source file (playbook or tasks file) or directory

options:
  -h, --help            show this help message and exit
  --omit-zero-metrics   omit metrics with value equal 0
  -d DEST, --dest DEST  destination path to save results
  -o, --output          shows output
  -r, --recursive       recursively analyze imported playbooks,
                        included/imported tasks, and local roles
  --role                analyze src as an Ansible role directory
  --format {json,csv}   output format (json or csv)
  -v, --version         show program's version number and exit
```

Key CLI behaviors:

- **Default format**: `--format` defaults to `'json'`.
- **Output destination vs. stdout**: when neither `-o`/`--output` nor `-d`/`--dest` is passed, results print to stdout; when `--dest` is passed without `-o`, stdout is suppressed.
- **Recursive CSV output**: when `-r`/`--recursive` is combined with `--format csv`, only `result["aggregated"]` is written or printed (`files`, `roles`, and `unresolved` are omitted from CSV).
- **Error handling**: `cli()` catches `FileNotFoundError`, `IsADirectoryError`, `NotADirectoryError`, `yaml.YAMLError`, and `TypeError`, prints `'An error has occurred: <exc>'`, and returns exit code `0`. In default single-script mode, a nonexistent `src` returns `{}` with exit code `0`.

#### CLI Examples

Extract non-zero metrics from a playbook and save as JSON:

```bash
ansible-metrics --omit-zero-metrics playbook1.yml --dest report.json
```

Analyze an Ansible role directory and print JSON output:

```bash
ansible-metrics --role path/to/role --format json -o
```

Recursively analyze a playbook and its local imports/includes/roles, saving as CSV (writes `result["aggregated"]` only):

```bash
ansible-metrics -r path/to/playbook.yml --format csv --dest report.csv
```

Check the installed version (`0.6.0`):

```bash
ansible-metrics --version
```

### Python API

#### Source Metrics (`extract_all`)

`ansiblemetrics.metrics_extractor.extract_all(script: str) -> dict[str, Any]` computes all 50 source metrics from a YAML script string. It raises `TypeError` on non-`str`, empty, comment-only, or invalid YAML input:

```python
from ansiblemetrics.metrics_extractor import extract_all

script = """
---
- hosts: all

  tasks:
  - name: This is a task!
    debug:
      msg: "Hello World"
"""

metrics = extract_all(script)
print("Lines of executable code:", metrics["lines_code"])
print("Number of tasks:", metrics["num_tasks"])
```

#### Individual Metric Classes

To compute a single metric, instantiate its class from `ansiblemetrics.general.<module>` or `ansiblemetrics.playbook.<module>` and call `.count()`. The base classes `AnsibleMetric(script: str)` and `LinesMetric(script: str)` validate non-`None`, valid YAML, and non-empty input, raising `TypeError` otherwise:

```python
from ansiblemetrics.general.lines_code import LinesCode

script = """
---
- hosts: all

  tasks:
  - name: This is a task!
    debug:
      msg: "Hello World"
"""

metric = LinesCode(script)
print("Lines of executable code:", metric.count())
```

#### Role-Level Metrics (`extract_role`)

Building on `RoleMetrics` and `extract_role_metrics`, `ansiblemetrics.metrics_extractor.extract_role(role_path: str | Path) -> dict[str, int | float | bool]` delegates to `extract_role_metrics(role_path)` (`RoleMetrics(role_path).count()`). It returns 5 `bool`s (`role_has_argument_specs`, `role_has_defaults`, `role_has_handlers`, `role_has_tasks`, `role_has_meta`) and 3 `int`s (`role_unprefixed_vars`, `role_total_vars`, `role_structure_score`). `role_structure_score` (`0..9`) sums the 5 `bool`s plus `vars/main.yml|.yaml`, `templates/`, `files/`, and `README.md`. It raises `FileNotFoundError` if `role_path` is missing or `NotADirectoryError` if `role_path` is not a directory:

```python
from ansiblemetrics.metrics_extractor import extract_role

role_metrics = extract_role("path/to/role")
# Keys:
# - role_has_argument_specs
# - role_has_defaults
# - role_has_handlers
# - role_has_tasks
# - role_has_meta
# - role_unprefixed_vars
# - role_total_vars
# - role_structure_score
```

#### Recursive Traversal (`extract_recursive`)

`ansiblemetrics.recursive_extractor.extract_recursive(entry_path: str | Path) -> dict[str, Any]` accepts an entry playbook or tasks file path (not a directory—it raises `FileNotFoundError` if missing and `IsADirectoryError` if `entry_path` is a directory) and returns a dictionary with four top-level keys:

- `"files"` (`dict[str, dict]`): per-file metric dictionaries for analyzed playbooks and tasks files.
- `"roles"` (`dict[str, dict]`): per-role metric dictionaries for discovered local roles.
- `"aggregated"` (`dict[str, int | float]`): sums non-`bool` numeric file metrics, averages `avg_play_size` and `avg_task_size` as rounded `int` and `text_entropy` rounded to 2 decimals, and when `"roles"` is non-empty adds `roles_analyzed` plus sums of `role_unprefixed_vars`, `role_total_vars`, and `role_structure_score`.
- `"unresolved"` (`list[str]`): deduplicated missing or Jinja2-templated targets in discovery order.

```python
from ansiblemetrics.recursive_extractor import extract_recursive

results = extract_recursive("path/to/playbook.yml")
print("Analyzed files:", list(results["files"].keys()))
print("Unresolved paths:", results["unresolved"])
```

## Boundaries and Limitations

AnsibleMetrics operates within explicit static-analysis, input-path, output-format, and repository-documentation boundaries:

- **Static inspection only**: AnsibleMetrics performs static YAML and directory inspection; it does not execute playbooks, evaluate runtime inventory or facts, or connect to managed hosts.
- **`extract_recursive` directory rejection**: `extract_recursive` requires an entry playbook or tasks file path and raises `IsADirectoryError` if passed a directory (and `FileNotFoundError` if missing).
- **Unresolved paths and CSV omission**: When `extract_recursive` (or `ansible-metrics -r`) encounters missing or Jinja2-templated targets, they are recorded in `"unresolved"` in discovery order. When `-r`/`--recursive` is combined with `--format csv`, only `result["aggregated"]` is written or printed (`"files"`, `"roles"`, and `"unresolved"` are omitted).
- **CLI exit-0 error handling**: `cli()` catches `FileNotFoundError`, `IsADirectoryError`, `NotADirectoryError`, `yaml.YAMLError`, and `TypeError`, prints `'An error has occurred: <exc>'`, and returns exit code `0` (in default script mode, a nonexistent `src` returns `{}` with exit code `0`).
- **Documentation subpages**: Per-metric detail pages under `docs/general/*.md` and `docs/playbook/*.md` are not present on disk in this repository.
