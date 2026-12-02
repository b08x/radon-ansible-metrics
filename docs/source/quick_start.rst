Quick Start
###########

Requirements
************

AnsibleMetrics ``0.5.0`` requires Python ``>=3.10``.

Installation
************

Install the package from PyPI using ``pip install ansiblemetrics``.


Python Usage
************

Run all source metrics
======================

Call ``extract_all(script: str)`` to compute all 50 source metrics from a YAML script string; it raises ``TypeError`` on non-``str``, empty, comment-only, or invalid YAML input.

.. code-block:: python

    from ansiblemetrics.metrics_extractor import extract_all

    script = '''
    ---
    - hosts: all

      tasks:
      - name: This is a task!
        debug:
          msg: "Hello World"
    '''

    metrics = extract_all(script)

    metrics['lines_code']
    >> 5

    metrics['num_tasks']
    >> 1


Run specific metrics
====================

Instantiate an individual metric class from ``ansiblemetrics.general`` or ``ansiblemetrics.playbook`` and call ``.count()``. Base classes ``AnsibleMetric`` and ``LinesMetric`` validate non-``None``, valid YAML, and non-empty input, raising ``TypeError`` otherwise.

.. code-block:: python

    from ansiblemetrics.general.lines_code import LinesCode
    from ansiblemetrics.playbook.num_tasks import NumTasks

    script = '''
    ---
    - hosts: all

      tasks:
      - name: This is a task!
        debug:
          msg: "Hello World"
    '''

    LinesCode(script).count()
    >> 5

    NumTasks(script).count()
    >> 1


Analyze an Ansible role
=======================

Call ``extract_role(role_path)`` to delegate to ``extract_role_metrics(role_path)`` (``RoleMetrics(role_path).count()``). It returns 5 booleans (``role_has_argument_specs``, ``role_has_defaults``, ``role_has_handlers``, ``role_has_tasks``, ``role_has_meta``) and 3 integers (``role_unprefixed_vars``, ``role_total_vars``, ``role_structure_score``), where ``role_structure_score`` (``0..9``) sums the 5 booleans plus ``vars/main.yml|.yaml``, ``templates/``, ``files/``, and ``README.md``. It raises ``FileNotFoundError`` if missing or ``NotADirectoryError`` if not a directory.

.. code-block:: python

    from ansiblemetrics.metrics_extractor import extract_role

    role_metrics = extract_role('path/to/role')


Recursive analysis
==================

Call ``extract_recursive(entry_path)`` with an entry playbook or tasks file path (not a directory—it raises ``FileNotFoundError`` if missing and ``IsADirectoryError`` if ``entry_path`` is a directory). It returns a dictionary with keys ``"files"``, ``"roles"``, ``"aggregated"``, and ``"unresolved"`` (deduplicated missing or Jinja2-templated targets in discovery order).

.. code-block:: python

    from ansiblemetrics.recursive_extractor import extract_recursive

    results = extract_recursive('path/to/playbook.yml')


Command-Line Usage
******************

Use the ``ansible-metrics`` command to extract metrics from playbooks, tasks files, or role directories. By default, ``--format`` is ``'json'``. When neither ``-o``/``--output`` nor ``-d``/``--dest`` is passed, results print to stdout; when ``--dest`` is passed without ``-o``, stdout is suppressed.

Extract non-zero metrics from a playbook and save them to a JSON file:

``ansible-metrics --omit-zero-metrics path/to/playbook.yml --dest path/to/report.json``

Analyze an Ansible role directory and print the JSON output to stdout:

``ansible-metrics --role path/to/role --format json -o``

Recursively analyze a playbook and its local includes, imports, and roles, saving as CSV (when ``-r``/``--recursive`` is combined with ``--format csv``, only ``result["aggregated"]`` is written or printed, and ``files``, ``roles``, and ``unresolved`` are omitted):

``ansible-metrics -r path/to/playbook.yml --format csv --dest report.csv``

The CLI entry point ``cli()`` catches ``FileNotFoundError``, ``IsADirectoryError``, ``NotADirectoryError``, ``yaml.YAMLError``, and ``TypeError``, prints ``'An error has occurred: <exc>'``, and returns exit code ``0`` (in default script mode, a nonexistent ``src`` returns ``{}`` with exit code ``0``).

.. code-block:: text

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
