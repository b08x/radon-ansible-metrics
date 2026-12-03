# Documentation Improvements for ansiblemetrics

**Date:** 2024-12-03  
**Status:** Proposal  
**Related:** NEW_METRICS_PROPOSAL.md, ansible-patterns-anti-patterns v2.0

---

## Current Documentation Assessment

### Strengths ✅
- **README.md** is comprehensive and well-written
- Good examples and use cases
- Clear explanation of readability scoring
- Honest about limitations ("Gödelian Limitations")
- References to integration with skills

### Gaps ❌
- No **compliance metrics** documentation
- No **migration guides** for ansible-core upgrades
- No **integration examples** with CI/CD
- No **best practices** for using metrics
- No **remediation guidance**
- Limited **API documentation**

---

## Proposed Documentation Improvements

### 1. README.md Enhancements

#### Add: Compliance Metrics Section
```markdown
## 🎯 Compliance Metrics

ansiblemetrics now includes **compliance metrics** to detect deprecated features and anti-patterns that will break in future Ansible versions.

### Deprecation Compliance (Critical)
| Metric | Description | Severity | Fix |
|--------|-------------|----------|-----|
| `num_injected_fact_access` | Uses `ansible_distribution` instead of `ansible_facts['distribution']` | 🔴 BLOCKER | Use `ansible_facts['...']` |
| `num_bare_include` | Uses bare `include:` (removed syntax) | 🔴 BLOCKER | Use `import_playbook` |
| `num_sudo_keywords` | Uses `sudo:` / `sudo_user:` (deprecated) | 🔴 BLOCKER | Use `become:` |

### Best Practices
| Metric | Description | Severity | Fix |
|--------|-------------|----------|-----|
| `num_non_fqcn_modules` | Modules without FQCN | ⚠️ HIGH | Use `ansible.builtin.module` |
| `num_unquoted_modes` | Unquoted file modes | ⚠️ HIGH | Use `mode: '0644'` |
| `num_state_latest` | Unpinned package versions | ⚠️ HIGH | Pin versions |

### Usage
```bash
# Check compliance only
ansible-metrics --compliance playbook.yml

# Fail on BLOCKER violations (CI/CD)
ansible-metrics --compliance --fail-on-severity BLOCKER playbook.yml
```
```

#### Add: Migration Guides Section
```markdown
## 🚀 Migration Guides

### ansible-core 2.24 Migration
**Critical:** Injected fact variables will stop working in ansible-core 2.24.

**Check for issues:**
```bash
ansible-metrics --compliance playbook.yml | grep num_injected_fact_access
```

**Fix:**
```yaml
# Before (will break)
when: ansible_distribution == 'Fedora'

# After (works)
when: ansible_facts['distribution'] == 'Fedora'
```

**Full migration guide:** [ansible-core 2.24 Porting Guide](https://docs.ansible.com/projects/ansible-core/2.24/porting_guides/porting_guide_core_2.24.html)
```

#### Add: CI/CD Integration Section
```markdown
## 🔧 CI/CD Integration

### GitHub Actions
```yaml
name: Ansible Compliance Check

on: [push, pull_request]

jobs:
  compliance:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      
      - name: Install ansiblemetrics
        run: pip install ansiblemetrics
      
      - name: Check compliance
        run: |
          ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/*.yml
          ansible-metrics --compliance --fail-on-severity HIGH playbooks/*.yml
```

### GitLab CI
```yaml
compliance:
  image: python:3.12
  script:
    - pip install ansiblemetrics
    - ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/*.yml
    - ansible-metrics --compliance --fail-on-severity HIGH playbooks/*.yml
```

### Pre-commit Hook
```yaml
repos:
  - repo: local
    hooks:
      - id: ansible-compliance
        name: Ansible Compliance Check
        entry: ansible-metrics --compliance --fail-on-severity HIGH
        language: system
        files: \.(yml|yaml)$
```
```

#### Add: Best Practices Section
```markdown
## ✅ Best Practices for Using ansiblemetrics

### 1. Start with Compliance
Before measuring complexity, ensure compliance:
```bash
ansible-metrics --compliance playbook.yml
```

### 2. Fix BLOCKER Issues First
BLOCKER violations will cause playbooks to fail in future Ansible versions:
```bash
ansible-metrics --compliance --fail-on-severity BLOCKER playbook.yml
```

### 3. Track Metrics Over Time
Use ansiblemetrics in CI/CD to track:
- Readability score trends
- Compliance violation counts
- Complexity metrics

### 4. Set Team Thresholds
Define acceptable thresholds for your team:
```yaml
# .ansiblemetrics.yml
thresholds:
  readability_score: 100
  num_injected_fact_access: 0
  num_non_fqcn_modules: 0
  num_state_latest: 0
```

### 5. Combine with Other Tools
```bash
# Full quality pipeline
ansible-lint playbook.yml
ansible-metrics --compliance playbook.yml
yamllint playbook.yml
molecule test
```
```

#### Add: Remediation Guidance Section
```markdown
## 🛠️ Remediation Guidance

### Common Violations and Fixes

#### 🔴 BLOCKER: Injected Fact Variables
**Violation:** `num_injected_fact_access: 5`

**Why it matters:** Will break in ansible-core 2.24

**How to fix:**
```yaml
# Before
when: ansible_distribution == 'Fedora'
when: ansible_os_family == 'RedHat'

# After  
when: ansible_facts['distribution'] == 'Fedora'
when: ansible_facts['os_family'] == 'RedHat'
```

**Automated fix:**
```bash
sed -i 's/ansible_distribution/ansible_facts["distribution"]/g' playbooks/*.yml
```

#### 🔴 BLOCKER: Bare Include
**Violation:** `num_bare_include: 3`

**Why it matters:** `include:` syntax removed

**How to fix:**
```yaml
# Before
- include: playbook.yml

# After
- ansible.builtin.import_playbook: playbook.yml
```

#### ⚠️ HIGH: Non-FQCN Modules
**Violation:** `num_non_fqcn_modules: 15`

**Why it matters:** Ambiguity, conflicts, future-proofing

**How to fix:**
```yaml
# Before
- copy:
    src: file
    dest: /tmp/file

# After
- ansible.builtin.copy:
    src: file
    dest: /tmp/file
```

**Automated fix:**
```bash
# Use ansible-lint auto-fix
ansible-lint --fix playbook.yml
```

#### ⚠️ HIGH: Unquoted Modes
**Violation:** `num_unquoted_modes: 8`

**Why it matters:** Security (CVE-2020-1736), unreliable in loops

**How to fix:**
```yaml
# Before
mode: 0644

# After
mode: '0644'
```

#### ⚠️ HIGH: State Latest
**Violation:** `num_state_latest: 4`

**Why it matters:** Non-reproducible, ansible-lint rule 403

**How to fix:**
```yaml
# Before
- dnf:
    name: package
    state: latest

# After
- dnf:
    name: package-1.2.3
    state: present
```
```

---

### 2. Create COMPLIANCE.md Document

Create a new standalone compliance guide:

```markdown
# Ansible Compliance Guide
## Using ansiblemetrics for Best Practice Validation

### Quick Start
```bash
# Install
pip install ansiblemetrics

# Check a playbook
ansible-metrics --compliance playbook.yml

# Check all playbooks
find playbooks -name "*.yml" -exec ansible-metrics --compliance {} \;
```

### Severity Levels
| Level | Color | Meaning | Action |
|-------|-------|---------|--------|
| BLOCKER | 🔴 | Will break in future Ansible version | Fix immediately |
| HIGH | ⚠️ | Violates current best practices | Fix in next sprint |
| MEDIUM | 🟡 | Pattern compliance issue | Fix as time permits |
| LOW | 🟢 | Style/consistency issue | Fix opportunistically |

### Compliance Categories

#### Category 1: Deprecation (BLOCKER)
These will cause playbooks to fail after ansible-core upgrades.

| Metric | Description | ansible-core | Fix |
|--------|-------------|--------------|-----|
| num_injected_fact_access | Injected fact variables | 2.24 | Use ansible_facts['...'] |
| num_bare_include | Bare include: syntax | 2.19 | Use import_playbook |
| num_sudo_keywords | sudo:/sudo_user: keywords | 2.19 | Use become:/become_user: |

#### Category 2: Best Practices (HIGH)
These violate current Ansible best practices.

| Metric | Description | Reference | Fix |
|--------|-------------|-----------|-----|
| num_non_fqcn_modules | Non-FQCN modules | ist-gray P5 | Use FQCN |
| num_unquoted_modes | Unquoted file modes | ist-gray T2 | Quote modes |
| num_state_latest | state: latest | ist-gray PB6 | Pin versions |
| num_inline_service_restarts | Inline service restarts | ist-gray T6 | Use handlers |
| num_business_logic_in_playbooks | Logic in playbooks | ist-gray BP8 | Move to roles |
| num_blanket_ignore_errors | ignore_errors without failed_when | ist-gray T4 | Use failed_when |

#### Category 3: Pattern Compliance (MEDIUM)
These measure adherence to essential patterns.

| Metric | Description | Pattern | Fix |
|--------|-------------|---------|-----|
| num_untagged_tasks | Tasks without tags | Pattern 2 | Add tags |
| num_dead_handlers | Handlers never notified | Pattern 5 | Remove or notify |
| num_feature_flag_dialect_violations | Mixed feature flag syntax | Pattern 4 | Standardize dialect |
```

---

### 3. Update Metrics Reference

Add a new section to the existing metrics reference:

```markdown
## Metrics Reference

### Complexity Metrics (Existing)
| Metric | Description | Type |
|--------|-------------|------|
| readability_score | AST-weighted complexity | Playbook |
| num_tasks | Number of tasks | Playbook |
| num_blocks | Number of block/rescue/always | Playbook |
| ... | ... | ... |

### Compliance Metrics (New)
| Metric | Description | Severity | Type | Reference |
|--------|-------------|----------|------|-----------|
| num_injected_fact_access | Injected fact variable usage | BLOCKER | Playbook | ist-gray BP16 |
| num_bare_include | Bare include: statements | BLOCKER | Playbook | ist-gray BP3 |
| num_sudo_keywords | sudo:/sudo_user: usage | BLOCKER | Playbook | ist-gray T10 |
| num_state_latest | state: latest usage | HIGH | Playbook | ist-gray PB6 |
| num_non_fqcn_modules | Non-FQCN modules | HIGH | Playbook | ist-gray P5 |
| num_unquoted_modes | Unquoted file modes | HIGH | Playbook | ist-gray T2 |
| num_inline_service_restarts | Inline service restarts | HIGH | Playbook | ist-gray T6 |
| num_business_logic_in_playbooks | Complex logic in playbooks | HIGH | Playbook | ist-gray BP8 |
| num_blanket_ignore_errors | ignore_errors without failed_when | HIGH | Playbook | ist-gray T4 |
| num_untagged_tasks | Tasks without tags | MEDIUM | Playbook | Pattern 2 |
| num_dead_handlers | Handlers never notified | MEDIUM | Role | Pattern 5 |
| num_feature_flag_dialect_violations | Mixed feature flag syntax | MEDIUM | Role | Pattern 4 |
```

---

### 4. Create INTEGRATION.md Document

```markdown
# Integration Guide
## Using ansiblemetrics with Other Tools

### ansible-lint Integration
```bash
# Run both tools
ansible-lint playbook.yml
ansible-metrics --compliance playbook.yml

# Or use ansible-lint's fqcn rule
ansible-lint --enable-list fqcn playbook.yml
```

### Molecule Integration
```yaml
# molecule/default/molecule.yml
platforms:
  - name: instance

provisioner:
  name: ansible
  playbooks:
    converge: playbook.yml

verifier:
  name: ansible
  options:
    playbook: verify.yml

# Add compliance check
scenario:
  name: default
  test_sequence:
    - lint
    - cleanup
    - destroy
    - syntax
    - create
    - prepare
    - converge
    - compliance  # New step
    - side_effect
    - verify
    - cleanup
    - destroy
```

### Pre-commit Integration
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/ansible/ansible-lint
    rev: stable
    hooks:
      - id: ansible-lint
        args: [--force-color]

  - repo: local
    hooks:
      - id: ansiblemetrics-compliance
        name: Ansible Compliance Check
        entry: ansible-metrics --compliance --fail-on-severity HIGH
        language: system
        files: \.(yml|yaml)$
        require_serial: true

  - repo: https://github.com/adrienverge/yamllint
    rev: stable
    hooks:
      - id: yamllint
```

### VS Code Integration
```json
// .vscode/settings.json
{
  "ansible.lint.enabled": true,
  "ansible.metrics.enabled": true,
  "ansible.metrics.compliance.enabled": true,
  "ansible.metrics.compliance.failOnSeverity": "HIGH"
}
```

### Custom Script Integration
```python
#!/usr/bin/env python3
"""Custom compliance check script."""

from ansiblemetrics.metrics_extractor import extract_all
from ansiblemetrics.compliance import ComplianceMetrics
import sys

def check_compliance(filepath):
    with open(filepath) as f:
        script = f.read()
    
    # Extract all metrics
    metrics = extract_all(script)
    
    # Check compliance
    compliance = ComplianceMetrics(script)
    violations = compliance.check()
    
    if violations:
        print(f"❌ {filepath}: {len(violations)} compliance violations")
        for v in violations:
            print(f"  - {v['metric']}: {v['count']} ({v['severity']})")
        return False
    else:
        print(f"✅ {filepath}: No compliance violations")
        return True

if __name__ == "__main__":
    import glob
    success = True
    for filepath in glob.glob("playbooks/**/*.yml", recursive=True):
        if not check_compliance(filepath):
            success = False
    sys.exit(0 if success else 1)
```
```

---

### 5. Create EXAMPLES.md Document

```markdown
# Examples
## Real-World ansiblemetrics Usage

### Example 1: Simple Playbook Check
```bash
ansible-metrics playbook.yml
```

Output:
```json
{
  "aggregated": {
    "readability_score": 45,
    "num_tasks": 12,
    "num_blocks": 2,
    "num_conditions": 8,
    "compliance": {
      "deprecation": {
        "num_injected_fact_access": 0,
        "num_bare_include": 0,
        "num_sudo_keywords": 0
      },
      "best_practices": {
        "num_non_fqcn_modules": 0,
        "num_unquoted_modes": 0
      }
    }
  }
}
```

### Example 2: Compliance Check with Fail
```bash
ansible-metrics --compliance --fail-on-severity BLOCKER playbook.yml
```

Exit code 2 if BLOCKER violations found.

### Example 3: Check All Playbooks
```bash
find playbooks -name "*.yml" | xargs -I {} ansible-metrics --compliance {}
```

### Example 4: Generate Report
```bash
ansible-metrics --compliance --format json --dest compliance-report.json playbooks/*.yml
```

### Example 5: CI/CD Pipeline
```yaml
# .github/workflows/ansible.yml
name: Ansible Quality

on: [push, pull_request]

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      
      - name: Install dependencies
        run: |
          pip install ansiblemetrics ansible-lint yamllint
      
      - name: Run ansible-lint
        run: ansible-lint playbooks/*.yml
      
      - name: Run ansiblemetrics compliance
        run: |
          ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/*.yml
          ansible-metrics --compliance --fail-on-severity HIGH playbooks/*.yml
      
      - name: Run yamllint
        run: yamllint playbooks/*.yml
```

### Example 6: Pre-commit Hook
```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: ansible-compliance
        name: Ansible Compliance Check
        entry: ansible-metrics --compliance --fail-on-severity HIGH
        language: system
        files: \.(yml|yaml)$
```

### Example 7: Python API Usage
```python
from ansiblemetrics.metrics_extractor import extract_all
from ansiblemetrics.playbook.readability_score import ReadabilityScore

with open("playbook.yml") as f:
    script = f.read()

# Get all metrics
metrics = extract_all(script)
print(f"Readability: {metrics['readability_score']}")

# Get readability breakdown
readability = ReadabilityScore(script)
print(f"Breakdown: {readability.breakdown()}")

# Check compliance (when implemented)
from ansiblemetrics.compliance import ComplianceMetrics
compliance = ComplianceMetrics(script)
violations = compliance.check()
if violations:
    print(f"❌ {len(violations)} violations found")
else:
    print("✅ No violations")
```
```

---

## Implementation Plan

### Phase 1: Documentation Updates (This Week)
1. ✅ Create NEW_METRICS_PROPOSAL.md
2. [ ] Create DOCUMENTATION_IMPROVEMENTS.md (this document)
3. [ ] Update README.md with compliance section
4. [ ] Create COMPLIANCE.md
5. [ ] Create INTEGRATION.md
6. [ ] Create EXAMPLES.md

### Phase 2: Metric Implementation (Next 2 Weeks)
1. [ ] Implement M1-M4 (Critical deprecation metrics)
2. [ ] Implement M5-M9 (Best practice metrics)
3. [ ] Implement M10-M12 (Pattern compliance metrics)
4. [ ] Add unit tests for all new metrics

### Phase 3: Documentation Finalization (Next Week)
1. [ ] Update metrics reference
2. [ ] Add remediation guidance
3. [ ] Add migration guides
4. [ ] Review and polish all documentation

---

## Success Metrics

| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| Documentation completeness | 100% | 60% | ⚠️ In Progress |
| New metrics implemented | 12 | 0 | ❌ Not Started |
| Unit test coverage | 100% | 0% | ❌ Not Started |
| Integration examples | 5 | 0 | ❌ Not Started |
| User adoption | 1000 | 0 | ❌ Not Started |

---

## References

1. **[ist-gray-iac-ansible](https://github.com/radon-h2020/opengap-agents/tree/main/ansible-manager/skills/ist-gray-iac-ansible)** - Current Ansible IaC practices
2. **[ansible-patterns-anti-patterns v2.0](https://github.com/radon-h2020/opengap-agents/tree/main/ansible-manager/skills/ansible-patterns-anti-patterns)** - Essential patterns
3. **[NEW_METRICS_PROPOSAL.md](./NEW_METRICS_PROPOSAL.md)** - New metrics design

---

*Document Status: Proposal*  
*Last Updated: 2024-12-03*  
*Author: Ansible Analysis Pipeline*
