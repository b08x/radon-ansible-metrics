# ansiblemetrics: Static Source Code Measurement for Ansible

> **TL;DR:** ansiblemetrics is the IRS audit your playbook never wanted. It measures syntactic complexity so you can justify refactoring with data to supplement your intuition. TL;DR: pip install ansiblemetrics, run ansible-metrics, cry a little.

---

## 📋 Table of Contents

1. [Quick Start](#-quick-start)
2. [What ansiblemetrics Actually Measures](#-what-ansiblemetrics-actually-measures)
3. [Readability Score: The Tax Form Your Playbook Must File](#-readability-score-the-tax-form-your-playbook-must-file)
4. [Metrics Reference](#-metrics-reference)
5. [Installation](#-installation)
6. [Usage](#-usage)
7. [Integration with the Ansible Ecosystem](#-integration-with-the-ansible-ecosystem)
8. [Roadmap: Where Good Intentions Go to Die](#-roadmap-where-good-intentions-go-to-die)
9. [Limitations & Caveats](#-limitations--caveats)
10. [FAQ](#-faq)
11. [Academic Citation](#-academic-citation)

---

## 🚀 Quick Start

ansiblemetrics measures your Ansible playbooks without executing them. It's the static analysis tool you reach for when intuition needs data to back it up, or when someone asks for metrics instead of experience.

```bash
# Install the audit tool
pip install ansiblemetrics

# Measure a playbook (generates report.json)
ansible-metrics --omit-zero-metrics playbook.yml --dest report.json

# Get programmatic access
python
>>> from ansiblemetrics.metrics_extractor import extract_all
>>> from ansiblemetrics.playbook.readability_score import ReadabilityScore
```

**When to use this:**
- You want to understand the actual complexity of your playbooks
- You want data to complement your experienced intuition about complexity
- You want to identify maintenance debt in IaC
- You need concrete metrics to present to management
- You need to correct overly complex generated code

**Real-world example:** A playbook with readability score of 39 (28 tasks, 19 conditions, 24 filters, 9 commands) failed to return expected data.

---

## 📊 What ansiblemetrics Actually Measures

ansiblemetrics is a Python-based static analysis tool that reads Ansible playbooks and role directories as text. It never executes your code. It spits out numbers. 58 metrics total:

- **50 playbook/general source code metrics** (with FQCN awareness for Ansible core 2.18+)
- **8 role-level structure and hygiene metrics**
- **Recursive playbook/task/role traversal with cycle detection**

> The idea being that if you can measure the cruft, maybe you can argue for fixing it. Maybe. (I say that like I've actually won an argument with a metric before — I haven't, really.)

### The Metric Tax Philosophy

Every playbook must file a readability tax return. ansiblemetrics is the auditor that finds every questionable financial decision (aka nested blocks, multiline when statements, inline Jinja2 expressions) and assigns it a value.

High readability scores indicate more complex playbooks. Low scores indicate simpler playbooks.

> **Remediation Integration:** Use ansiblemetrics output with the [ist-gray-iac-ansible](https://github.com/radon-h2020/opengap-agents/tree/main/ansible-manager/skills/ist-gray-iac-ansible) skill to automatically remediate complexity issues identified by the metrics.

---

## 🧾 Readability Score: The Tax Form Your Playbook Must File

The star of the show is the `readability_score` metric (class `ReadabilityScore`, module `ansiblemetrics.playbook.readability_score`). It's worth understanding because it's the one that pretends to answer "is this playbook readable?" with a single integer.

### How the Tax is Calculated

The tool parses your YAML into an AST (safe_load/compose), then walks plays and tasks, accumulating points across seven categories:

| Category | What Adds Points | Why It Matters |
|----------|------------------|----------------|
| **Blocks** | Each `block`/`rescue`/`always` section adds `1 + nesting depth` | Nested blocks are where comprehension goes to die. Each level deeper compounds the confusion exponentially. |
| **Conditionals** | Each `when` adds `1`, plus another if multiline or compound | A simple `when: ansible_os_family == "Debian"` is cheap. A three-line `when:` with `and` and `or` starts to feel like a tax form you'll never finish. |
| **Loops** | A `loop` or `with_*` adds `1`, and `2` if there's also a `when` | Looping AND conditionally filtering is the read-it-twice tax. The IRS would audit this twice. |
| **Jinja2** | Every `{{ ... }}` expression: `+1` for ternary, `+1` if filter chain >2 pipes, `+1` per `lookup()` | Inline logic inside strings is the silent killer of readability. It's like writing your tax return in emoji. |
| **Commands** | `shell`/`command`/`raw` tasks start at `2`, then `+1` per pipe and `+1` per subshell/backtick | Ad-hoc shell in Ansible is a readability smell, basically by definition. It's the financial equivalent of hiding cash under your mattress. |
| **Signatures** | `include_tasks`/`import_tasks`/`include_role`/`import_role` with >4 vars add `max(0, var_count - 4)` | Signature bloat. Four parameters is the sweet spot. More than that and you're carrying a briefcase full of undocumented luggage. |
| **Task Density** | `+1` for any leaf task missing a `name:` or spanning >15 lines | Unnamed long tasks are the anonymity problem. They're like unsigned checks — you have no idea who wrote them or why. |

The final `count()` is just the sum of everything. There's also `breakdown()` if you want the per-category receipts instead of a single murky number.

### Gödelian Limitations

> **Gödelian Paradox:** The tool measures syntactic complexity but cannot measure its own effectiveness. It's a formal system that cannot fully describe itself.

The weights feel arbitrary **_because they are_**. Why is a subshell worth `+1` but a multiline `when` also just `+1`? Who decided four vars is the signature bloat threshold? It feels like someone picked numbers that felt right at 2pm on a Tuesday and never revisited them.

This is isomorphic to Hofstadter's formal systems: the measurement apparatus affects what's being measured, and the tool cannot escape its own limitations.

---

## 📈 Metrics Reference

ansiblemetrics collects 58 metrics across your Ansible codebase. Here's the complete catalog:

### Playbook Metrics (50 total)

**General Metrics:**
- `lines_blank`: Count of blank lines
- `lines_code`: Count of code lines  
- `lines_comment`: Count of comment lines
- `num_tokens`: Total token count
- `text_entropy`: Text entropy measurement
- `num_math_operations`: Count of mathematical operations
- `num_deprecated_keywords`: Deprecated Ansible keywords
- `num_suspicious_comments`: Comments that might indicate technical debt

**Complexity Metrics:**
- `num_conditions`: Number of conditional statements
- `num_decisions`: Number of decision points
- `num_keys`: Number of dictionary keys
- `readability_score`: Overall readability score (the star)
- `avg_play_size`: Average size of plays
- `avg_task_size`: Average size of tasks

**Structure Metrics:**
- `num_blocks`: Number of block/rescue/always sections
- `num_blocks_error_handling`: Error handling blocks
- `num_commands`: Shell/command/raw tasks
- `num_deprecated_modules`: Use of deprecated modules
- `num_distinct_modules`: Count of unique modules used
- `num_non_fqcn_modules`: Non-FQCN module usage (pre-Ansible 2.18)
- `num_no_log`: Tasks with no_log directive
- `num_changed_when_failed_when`: Changed/failed when conditions
- `num_become`: Tasks using privilege escalation
- `num_authorized_key`: Authorized key tasks

### Role Metrics (8 total)

**Hygiene Metrics:**
- `role_structure_score`: Overall role structure quality
- `task_naming_compliance`: Percentage of tasks with names
- `variable_complexity`: Complexity of role variables
- `file_layout_score`: File layout and organization
- `dependency_cycles`: Detection of dependency cycles
- `default_var_complexity`: Complexity of default variables
- `handler_organization`: Organization of handlers
- `meta_main_compliance`: Compliance with role metadata standards

---

## 💻 Installation

### Option 1: PyPI (Recommended)

```bash
pip install ansiblemetrics
```

### Option 2: From Source

```bash
# Clone the repository
git clone https://github.com/radon-h2020/radon-ansible-metrics.git
cd radon-ansible-metrics

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install .
```

### Prerequisites

- Python 3.8+
- Ansible (compatible with your playbooks)
- No playbook execution required (it's static analysis, remember?)

---

## 🛠️ Usage

### Command Line Interface

```bash
# Basic usage
ansible-metrics playbook.yml

# Omit zero-value metrics to reduce noise
ansible-metrics --omit-zero-metrics playbook.yml --dest report.json

# Get detailed breakdown
ansible-metrics --include-breakdown playbook.yml

# Process a directory of playbooks
ansible-metrics --directory ./playbooks/ --output-dir ./reports/
```

### Python API

```python
from ansiblemetrics.metrics_extractor import extract_all
from ansiblemetrics.playbook.readability_score import ReadabilityScore

# Example playbook as a string
script = """
---
- hosts: all
  tasks:
  - name: This is a task!
    ansible.builtin.debug:
      msg: "Hello World"
"""

# Calculate readability
score = ReadabilityScore(script).count()
breakdown = ReadabilityScore(script).breakdown()

print(f"Readability score: {score}")
print(f"Breakdown: {breakdown}")
```

The `breakdown()` dict gives you the seven categories:
- `blocks`, `conditionals`, `loops`, `jinja2`, `commands`, `signatures`, `task_density`

Useful if you want to know *why* the score is high, not just *that* it's high.

---

## 🔗 Integration with the Ansible Ecosystem

ansiblemetrics doesn't live in isolation. It's designed to integrate with your existing Ansible workflow and the broader ecosystem.

### Workstation Plugins Integration

Located at: `@/home/b08x/WorkspaceV3/Syncopated/ansibles/workstation/plugins/`

The workstation collection provides complementary tools for Ansible development:

```
ansibles/workstation/plugins/
├── callback/              # Ansible callback plugins
│   ├── llm_analyzer.py    # LLM-based playbook analysis
│   └── rich_ci_formatter.py # Rich formatting for CI
├── callback_utils/        # Utility callbacks
│   ├── llm_metrics.py     # Metrics collection callbacks
│   ├── llm_signatures.py  # Signature analysis
│   ├── llm_style.py       # Style/readability analysis
│   ├── llm_suggestions.py # Refactoring suggestions
│   └── llm_engine.py      # LLM integration engine
└── modules/               # Custom modules
    └── update_preview.py  # Update preview functionality
```

### Integration Patterns

**1. Metrics-Driven Refactoring:**

```yaml
# .ansible-lint.yml
extends: workstation.style
rules:
  readability_threshold: 50
  block_nesting_max: 3
```

**2. LLM-Powered Suggestions:**

The workstation collection's `llm_suggestions.py` can use ansiblemetrics output to generate refactoring suggestions:

```python
# Example integration
from ansiblemetrics.playbook.readability_score import ReadabilityScore
from workstation.callback_utils.llm_engine import LLMEngine

score = ReadabilityScore(playbook_content).count()
if score > 75:
    suggestions = LLMEngine.generate_refactoring_suggestions(
        playbook_content,
        metrics_breakdown
    )
```

**3. CI/CD Pipeline Integration:**

```yaml
# .github/workflows/metrics.yml
- name: Measure playbook complexity
  run: |
    pip install ansiblemetrics
    ansible-metrics --omit-zero-metrics main.yml --dest metrics.json
    
    # Fail build if readability is too low
    python -c "
    import json
    with open('metrics.json') as f:
        data = json.load(f)
    if data['readability_score'] > 80:
        print('Playbook readability too low!')
        exit(1)
    "
```

**4. Style Analysis Pipeline:**

The workstation collection's `llm_style.py` can use ansiblemetrics for style checking:

```python
# Style checker using ansiblemetrics
from ansiblemetrics.playbook.readability_score import ReadabilityScore

def check_style(playbook_path):
    with open(playbook_path) as f:
        content = f.read()
    
    score = ReadabilityScore(content).count()
    breakdown = ReadabilityScore(content).breakdown()
    
    issues = []
    if breakdown['blocks'] > 10:
        issues.append(f"Too many blocks: {breakdown['blocks']}")
    if breakdown['conditionals'] > 5:
        issues.append(f"Too many conditionals: {breakdown['conditionals']}")
    
    return issues
```

---

## 🗺️ Roadmap: Where Good Intentions Go to Die

> **The Yellow Brick Road to Metricville:** This roadmap is paved with good intentions. ansiblemetrics is the scarecrow measuring how much straw is in your playbook.

### Current State (v0.6.0)

ansiblemetrics is a mature static analysis tool that:
- ✅ Measures 58 metrics across playbooks and roles
- ✅ Provides FQCN awareness for Ansible 2.18+
- ✅ Supports recursive traversal with cycle detection
- ✅ Offers both CLI and Python interfaces
- ✅ Integrates with the workstation collection's LLM tools

### Future Work (The Roadmap)

**Phase 1: Connect to GraphRAG** *(Half-baked idea #1)*

> Feed readability breakdowns back as context so an Ansible module (or an LCM agent) can suggest refactors — "this task has a nested when, a lookup, and no name; want me to split it into two?"

This is hybrid contextual GraphRAG: metrics as retrieval signals. It reduces cognitive load inside playbooks by surfacing structure where there's only noise.

**Phase 2: Baseline Against Reality** *(Half-baked idea #2)*

> None of this matters unless you know what score correlates with "I can't debug this at 2am." You'd need historical data — incidents, rework time, on-call pages — plotted against readability scores.

We don't have that. So for now it's a number that goes up when your YAML gets busier, and down when it doesn't. Which is something, I guess. Better than nothing. Probably.

**Phase 3: Re-weight by Cognitive Load** *(Half-baked idea #3)*

> A 14-line task with a clear name and one module is probably easier to grok than a 3-line task with a nested `when`, a ternary inside `{{ }}`, and a `loop`.

The current model punishes length but under-punishes nesting depth and inline expression density. Maybe blocks should compound exponentially rather than `1 + nesting`.

**Phase 4: Factor in Task Naming** *(Half-baked idea #4)*

> What if having a good name actually *subtracted* from the score, up to a cap? Reward the behavior you want.

Though then you'd need a definition of "good" and now we're in NLP territory and someone's going to suggest an LLM and suddenly we're burning a rainforest to score YAML. No thanks.

**Phase 5: Make It Per-Task** *(Half-baked idea #5)*

> A single incomprehensible task in an otherwise clean playbook gets diluted by 40 boring tasks. The score says "fine" but a human reading it says "what even is this task #17."

Per-task readability scores, surfaced in the CLI, might actually change behavior. Or might just give people another number to ignore. Hard to say.

### The Roadmap Paradox

> **Strange Loop:** The roadmap is a recursive function that calls itself with decreasing returns. Each phase spawns three more ideas, which spawn three more, ad infinitum.

This is the Gödelian incompleteness of tool development: the tool can measure complexity but cannot measure its own roadmap's effectiveness. The roadmap is where good intentions go to die, and ansiblemetrics is the coroner.

---

## ⚠️ Limitations & Caveats

### What ansiblemetrics Measures

- Syntactic complexity of Ansible playbooks
- AST-based metrics
- Structural hygiene of roles
- FQCN compliance (Ansible 2.18+)

### What It Doesn't Measure

- **Semantic Meaning:** It doesn't understand what your playbook *does*. It only understands its structure.
- **Actual Readability:** It measures syntactic busyness, not true readability in the Flesch-Kincaid sense.
- **Bugs:** It won't find logic bugs, only structural cruft.
- **Performance:** It doesn't measure runtime performance.
- **Maintainability:** It measures what can be measured, not what makes code maintainable.

**Future Enhancements:** Hybrid semantic/keyboard search with query expansion and RRF retrieval could better understand structure/intent. A variant of lingua::EN::Readability could close the readability gap by adapting Flesch-Kincaid/Flesch/Gunning Fog metrics.

### The Consultant-Speak Disclaimer

> **Proxy Metric Warning:** This is consultant-speak for "we made this up and hope it correlates."

The metric weights feel arbitrary because they are. The tool provides a number that goes up when your YAML gets busier. That's something. Better than nothing. Probably.

### Validation Status

None of the metrics have been validated against actual readability outcomes, maintainability studies, or debugging difficulty. They're based on intuition at 2pm on a Tuesday.

---

## ❓ FAQ

### **Q: Does ansiblemetrics execute my playbooks?**

**A:** No! It's static analysis only. It reads your YAML as text and never runs anything. Your playbooks remain safely un-executed.

### **Q: What's the difference between a metric and intuition?**

**A:** A metric is a number. Intuition is experience distilled into feeling. ansiblemetrics gives you numbers to complement your intuition — so you can say "this playbook feels crufty, and here's the data that shows why."

### **Q: Can I use this to fire people?**

**A:** Technically yes, but HR might frown upon it. Use metrics to identify opportunities for improvement, not to assign blame.

### **Q: Why are the metric weights arbitrary?**

**A:** Because someone picked numbers that felt right at 2pm on a Tuesday and never revisited them. Welcome to software metrics.

### **Q: How do I improve my readability score?**

**A:**
1. Add descriptive `name:` to every task
2. Reduce nesting depth (break complex blocks into separate tasks)
3. Simplify conditionals (fewer `and`/`or` combinations)
4. Avoid inline Jinja2 expressions
5. Use FQCN for modules (`ansible.builtin.debug` instead of `debug`)
6. Keep tasks under 15 lines
7. Limit parameters to 4 per task

### **Q: What's a good readability score?**

**A:** There's no validated threshold. Use it comparatively: lower scores in newer playbooks suggest improvement over time. Or just aim for "not terrible."

### **Q: Can I integrate this with my CI/CD pipeline?**

**A:** Yes! See the [Integration with the Ansible Ecosystem](#-integration-with-the-ansible-ecosystem) section for examples.

---

## 📚 Academic Citation

If you use ansiblemetrics in academic work, please cite:

```
@article{DALLAPALMA2020100633,
    title = "AnsibleMetrics: A Python library for measuring Infrastructure-as-Code blueprints in Ansible",
    journal = "SoftwareX",
    volume = "12",
    pages = "100633",
    year = "2020",
    issn = "2352-7110",
    doi = "https://doi.org/10.1016/j.softx.2020.100633",
    url = "http://www.sciencedirect.com/science/article/pii/S2352711020303460",
    author = "Stefano {Dalla Palma} and Dario {Di Nucci} and Damian A. Tamburri",
    keywords = "Infrastructure as Code, Software metrics, Software quality"
}
```

---

## 🤝 Related Projects

- **Changelog:** [CHANGELOG.md](CHANGELOG.md)
- **Documentation:** [docs/source/](docs/source/)
- **PyPI:** [https://pypi.org/project/ansiblemetrics/](https://pypi.org/project/ansiblemetrics/)
- **GitHub:** [https://github.com/radon-h2020/radon-ansible-metrics](https://github.com/radon-h2020/radon-ansible-metrics)

---

## 🎯 Summary

ansiblemetrics is your Ansible playbook's financial audit. It measures syntactic complexity so you can:

- ✅ Justify refactoring decisions with data
- ✅ Identify maintenance debt in IaC
- ✅ Present metrics to stakeholders
- ✅ Sleep better at night (maybe)

It's not perfect. The metrics are arbitrary. The weights feel made up. But it complements intuition rather than replaces it. Sometimes the data confirms what you already knew. Sometimes it surprises you. 

Sometimes is just shuffled around until it looks different. Either way.
