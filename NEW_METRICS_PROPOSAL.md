# New Metrics Proposal for ansiblemetrics
## Aligned with ist-gray-iac-ansible (Dec 2026)

**Date:** 2024-12-03  
**Author:** Ansible Analysis Pipeline  
**Status:** Proposal  
**Related:** ist-gray-iac-ansible skill, ansible-patterns-anti-patterns v2.0

---

## Executive Summary

This document proposes **12 new metrics** for ansiblemetrics to measure compliance with current Ansible best practices (ist-gray-iac-ansible, Dec 2026). These metrics address gaps in the current 58-metric system, particularly around:

1. **Deprecation compliance** (ansible-core 2.19-2.24)
2. **Current best practices** (FQCN, fact access, etc.)
3. **Pattern compliance** (the 7 essential patterns from v2.0)
4. **Anti-pattern detection** (common mistakes to avoid)

---

## Current Metrics Overview

ansiblemetrics currently tracks **58 metrics**:
- **50 playbook/general source code metrics** (with FQCN awareness)
- **8 role-level structure and hygiene metrics**
- **Recursive playbook/task/role traversal with cycle detection**

**Strengths:**
- Comprehensive syntactic complexity measurement
- Good AST-based analysis
- Readability scoring

**Gaps:**
- ❌ No deprecation compliance metrics
- ❌ No current best practice compliance
- ❌ No pattern compliance metrics
- ❌ Limited anti-pattern detection

---

## Proposed New Metrics

### Category 1: Deprecation Compliance (Critical for ansible-core 2.24)

These metrics detect usage of deprecated features that will break in future Ansible versions.

| # | Metric Name | Description | Severity | ist-gray Reference | Implementation |
|---|-------------|-------------|----------|-------------------|----------------|
| **M1** | `num_injected_fact_access` | Count of injected fact variable accesses (`ansible_distribution`, `ansible_os_family`, etc.) | 🔴 BLOCKER | BP16 | Regex: `\bansible_(distribution|os_family|pkg_mgr|distribution_version|...)\b` |
| **M2** | `num_bare_include` | Count of bare `include:` statements | 🔴 BLOCKER | BP3 | AST: `include` keyword without `ansible.builtin.` |
| **M3** | `num_sudo_keywords` | Count of `sudo:` / `sudo_user:` usage | 🔴 BLOCKER | T10 | AST: `sudo` or `sudo_user` keys |
| **M4** | `num_state_latest` | Count of `state: latest` usage | ⚠️ HIGH | BP4, PB6 | AST: `state: latest` in package modules |

**Rationale:** These are **blockers** that will cause playbooks to fail after ansible-core upgrades. M1 is particularly critical as it will break in 2.24.

---

### Category 2: Current Best Practices

These metrics measure compliance with current, documentation-verified practices.

| # | Metric Name | Description | Severity | ist-gray Reference | Implementation |
|---|-------------|-------------|----------|-------------------|----------------|
| **M5** | `num_non_fqcn_modules` | Count of modules NOT using FQCN | ⚠️ HIGH | P5, M2 | AST: Module names without collection namespace |
| **M6** | `num_unquoted_modes` | Count of unquoted file modes | ⚠️ HIGH | T2 | Regex: `mode:\s*\d+` (no quotes) |
| **M7** | `num_inline_service_restarts` | Count of inline service restarts (not via handlers) | ⚠️ HIGH | T6, BP9 | AST: `systemd:`/`service:` modules in tasks (not handlers) |
| **M8** | `num_business_logic_in_playbooks` | Count of complex logic in playbook pre_tasks/post_tasks | ⚠️ HIGH | BP8 | Heuristic: >3 tasks in pre_tasks/post_tasks with `when:` |
| **M9** | `num_blanket_ignore_errors` | Count of `ignore_errors: yes` without `failed_when` | ⚠️ HIGH | T4, BP11 | AST: `ignore_errors: yes` without `failed_when` in same task |

**Rationale:** These measure compliance with current best practices that improve maintainability and prevent common issues.

---

### Category 3: Pattern Compliance (v2.0 Essential Patterns)

These metrics measure adherence to the 7 essential patterns from ansible-patterns-anti-patterns v2.0.

| # | Metric Name | Description | Severity | Pattern | Implementation |
|---|-------------|-------------|----------|---------|----------------|
| **M10** | `num_untagged_tasks` | Count of tasks without tags | 🟡 MEDIUM | Pattern 2 | AST: Tasks missing `tags:` key |
| **M11** | `num_dead_handlers` | Count of handlers never notified | 🟡 MEDIUM | Pattern 5 | Cross-reference: handlers defined but no `notify:` |
| **M12** | `num_feature_flag_dialect_violations` | Count of inconsistent feature flag syntax | 🟡 MEDIUM | Pattern 4 | AST: Mixed `default(false)|bool`, `bool`, `is defined` in same role |

**Rationale:** These measure adherence to the essential patterns that improve code quality and maintainability.

---

## Detailed Metric Specifications

### M1: num_injected_fact_access

**Purpose:** Detect usage of injected fact variables that will break in ansible-core 2.24.

**Implementation:**
```python
import re

INJECTED_FACTS = [
    'ansible_distribution',
    'ansible_os_family', 
    'ansible_pkg_mgr',
    'ansible_distribution_version',
    'ansible_distribution_major_version',
    'ansible_distribution_release',
    'ansible_distribution_file_variety',
    'ansible_distribution_file_parsed',
    # Add more as needed
]

INJECTED_FACT_PATTERN = re.compile(
    r'\b(' + '|'.join(INJECTED_FACTS) + r')\b'
)

def count_injected_fact_access(script: str) -> int:
    return len(INJECTED_FACT_PATTERN.findall(script))
```

**Expected Output:**
```json
{
    "num_injected_fact_access": 5,
    "injected_facts_found": ["ansible_distribution", "ansible_os_family"]
}
```

**Remediation:** Replace with `ansible_facts['distribution']`, `ansible_facts['os_family']`, etc.

---

### M2: num_bare_include

**Purpose:** Detect bare `include:` statements (removed syntax).

**Implementation:**
```python
import yaml

def count_bare_include(root: yaml.Node) -> int:
    count = 0
    # Walk AST for 'include' keys without ansible.builtin prefix
    # This is a simplified version - actual implementation needs AST walking
    return count
```

**Expected Output:**
```json
{
    "num_bare_include": 3,
    "bare_includes": [
        {"line": 15, "file": "playbook.yml"},
        {"line": 23, "file": "playbook.yml"}
    ]
}
```

**Remediation:** Replace with `ansible.builtin.import_playbook`, `ansible.builtin.import_tasks`, or `ansible.builtin.include_tasks`.

---

### M3: num_sudo_keywords

**Purpose:** Detect deprecated `sudo:` / `sudo_user:` keywords.

**Implementation:**
```python
def count_sudo_keywords(root: yaml.Node) -> int:
    count = 0
    # Walk AST for 'sudo' or 'sudo_user' keys
    return count
```

**Expected Output:**
```json
{
    "num_sudo_keywords": 2,
    "sudo_keywords": [
        {"line": 10, "key": "sudo", "file": "playbook.yml"},
        {"line": 18, "key": "sudo_user", "file": "playbook.yml"}
    ]
}
```

**Remediation:** Replace with `become:` / `become_user:`.

---

### M4: num_state_latest

**Purpose:** Detect unpinned package versions (`state: latest`).

**Implementation:**
```python
PACKAGE_MODULES = ['dnf', 'yum', 'apt', 'pip', 'gem', 'npm', 'bower']

def count_state_latest(root: yaml.Node) -> int:
    count = 0
    # Walk AST for package modules with state: latest
    return count
```

**Expected Output:**
```json
{
    "num_state_latest": 4,
    "state_latest_modules": ["dnf", "pip", "npm"]
}
```

**Remediation:** Pin package versions. Use `state: present` with explicit version.

---

### M5: num_non_fqcn_modules

**Purpose:** Detect modules not using FQCN.

**Implementation:**
```python
FQCN_PATTERN = re.compile(r'^[a-z_]+\.[a-z_]+\.[a-z_]+$')

def count_non_fqcn_modules(root: yaml.Node) -> int:
    count = 0
    # Walk AST for module names
    # Count those not matching FQCN pattern
    return count
```

**Expected Output:**
```json
{
    "num_non_fqcn_modules": 15,
    "non_fqcn_modules": ["copy", "template", "file", "shell", "command"]
}
```

**Remediation:** Use FQCN: `ansible.builtin.copy`, `ansible.builtin.template`, etc.

---

### M6: num_unquoted_modes

**Purpose:** Detect unquoted file modes (CVE-2020-1736).

**Implementation:**
```python
import re

UNQUOTED_MODE_PATTERN = re.compile(r'mode:\s*(\d{3,4})\s*($|\n|#)')

def count_unquoted_modes(script: str) -> int:
    return len(UNQUOTED_MODE_PATTERN.findall(script))
```

**Expected Output:**
```json
{
    "num_unquoted_modes": 8,
    "unquoted_modes": ["0644", "0755", "0600"]
}
```

**Remediation:** Quote modes: `mode: '0644'`.

---

### M7: num_inline_service_restarts

**Purpose:** Detect inline service restarts (should use handlers).

**Implementation:**
```python
SERVICE_MODULES = ['systemd', 'service', 'win_service']

def count_inline_service_restarts(root: yaml.Node, in_handler: bool = False) -> int:
    count = 0
    # Walk AST for service modules
    # Count those NOT in handlers/main.yml
    return count
```

**Expected Output:**
```json
{
    "num_inline_service_restarts": 6,
    "inline_restarts": [
        {"line": 45, "module": "systemd", "service": "nginx"},
        {"line": 52, "module": "systemd", "service": "apache2"}
    ]
}
```

**Remediation:** Move to handlers and use `notify:`.

---

### M8: num_business_logic_in_playbooks

**Purpose:** Detect complex logic in playbook pre_tasks/post_tasks.

**Implementation:**
```python
def count_business_logic_in_playbooks(root: yaml.Node) -> int:
    count = 0
    # Check pre_tasks and post_tasks
    # Count if >3 tasks with when: conditions
    return count
```

**Expected Output:**
```json
{
    "num_business_logic_in_playbooks": 2,
    "complex_playbooks": [
        {"file": "playbook1.yml", "pre_tasks": 5, "post_tasks": 8},
        {"file": "playbook2.yml", "pre_tasks": 4, "post_tasks": 6}
    ]
}
```

**Remediation:** Move logic to roles.

---

### M9: num_blanket_ignore_errors

**Purpose:** Detect blanket `ignore_errors: yes` without `failed_when`.

**Implementation:**
```python
def count_blanket_ignore_errors(root: yaml.Node) -> int:
    count = 0
    # Walk AST for tasks with ignore_errors: yes
    # Count those without failed_when in same task
    return count
```

**Expected Output:**
```json
{
    "num_blanket_ignore_errors": 3,
    "blanket_ignore_errors": [
        {"line": 22, "file": "playbook.yml"},
        {"line": 35, "file": "playbook.yml"}
    ]
}
```

**Remediation:** Use `failed_when:` / `changed_when:` instead, or `block`/`rescue`/`always`.

---

### M10: num_untagged_tasks

**Purpose:** Detect tasks without tags (Pattern 2 compliance).

**Implementation:**
```python
def count_untagged_tasks(root: yaml.Node) -> int:
    count = 0
    # Walk AST for tasks
    # Count those missing tags: key
    return count
```

**Expected Output:**
```json
{
    "num_untagged_tasks": 12,
    "untagged_tasks": [
        {"line": 15, "task": "Install package", "file": "playbook.yml"},
        {"line": 23, "task": "Configure service", "file": "playbook.yml"}
    ]
}
```

**Remediation:** Add `tags:` to all tasks.

---

### M11: num_dead_handlers

**Purpose:** Detect handlers never notified (Pattern 5 compliance).

**Implementation:**
```python
def count_dead_handlers(playbook: dict, handlers: dict) -> int:
    # Cross-reference handlers defined vs notified
    notified = set()
    # Walk all tasks for notify: references
    dead = set(handlers.keys()) - notified
    return len(dead)
```

**Expected Output:**
```json
{
    "num_dead_handlers": 4,
    "dead_handlers": [
        "restart firewalld",
        "reload nginx",
        "restart docker"
    ]
}
```

**Remediation:** Remove dead handlers or add `notify:` to appropriate tasks.

---

### M12: num_feature_flag_dialect_violations

**Purpose:** Detect inconsistent feature flag syntax (Pattern 4 compliance).

**Implementation:**
```python
FEATURE_FLAG_PATTERNS = [
    r'\|\s*default\([^)]+\)\s*\|\s*bool',  # explicit bool
    r'\|\s*bool',                           # bare boolean
    r'\s+is defined',                       # defined check
]

def count_feature_flag_dialect_violations(role: dict) -> int:
    # Count different dialects in same role
    dialects = set()
    for task in role_tasks:
        if 'when' in task:
            for pattern in FEATURE_FLAG_PATTERNS:
                if re.search(pattern, task['when']):
                    dialects.add(pattern)
    return max(0, len(dialects) - 1)  # 0 if consistent, >0 if mixed
```

**Expected Output:**
```json
{
    "num_feature_flag_dialect_violations": 3,
    "roles_with_mixed_dialects": ["role1", "role2", "role3"]
}
```

**Remediation:** Standardize on one dialect: `var | default(false) | bool`.

---

## Implementation Priority

### Phase 1: Critical (BLOCKER for ansible-core 2.24)
1. **M1: num_injected_fact_access** - Will break in 2.24
2. **M2: num_bare_include** - Removed syntax
3. **M3: num_sudo_keywords** - Deprecated

### Phase 2: High Priority (Current Best Practices)
4. **M4: num_state_latest** - Unpinned versions
5. **M5: num_non_fqcn_modules** - FQCN requirement
6. **M6: num_unquoted_modes** - Security (CVE-2020-1736)
7. **M7: num_inline_service_restarts** - Anti-pattern
8. **M8: num_business_logic_in_playbooks** - Anti-pattern
9. **M9: num_blanket_ignore_errors** - Anti-pattern

### Phase 3: Medium Priority (Pattern Compliance)
10. **M10: num_untagged_tasks** - Pattern 2
11. **M11: num_dead_handlers** - Pattern 5
12. **M12: num_feature_flag_dialect_violations** - Pattern 4

---

## Integration with ansiblemetrics

### Option A: Add as New Metrics
Add these 12 metrics to the existing 58, creating a **70-metric system**:
- 50 existing playbook/general metrics
- 8 existing role-level metrics
- **12 new compliance metrics**

**Pros:**
- Backward compatible
- Comprehensive coverage
- Clear separation between complexity and compliance

**Cons:**
- Larger output
- More metrics to track

### Option B: Create Separate Compliance Module
Create a new `compliance` module with these 12 metrics:
```python
from ansiblemetrics.compliance import ComplianceMetrics

compliance = ComplianceMetrics(script)
compliance.check()  # Returns dict of violations
```

**Pros:**
- Clean separation
- Can be run independently
- Focused on compliance vs complexity

**Cons:**
- Two separate metric systems
- Need to maintain both

### Option C: Replace Readability with Compliance Score
Create a new **Compliance Score** that combines:
- Readability (existing)
- Deprecation compliance (new)
- Best practice compliance (new)
- Pattern compliance (new)

**Pros:**
- Single score
- Comprehensive
- Easy to understand

**Cons:**
- Loses granularity
- Harder to remediate

**Recommendation:** **Option A** (Add as new metrics) for maximum flexibility and backward compatibility.

---

## Output Format

### Current Output (Example)
```json
{
    "aggregated": {
        "readability_score": 88,
        "num_tasks": 38,
        "num_blocks": 5,
        "num_conditions": 47,
        ...
    },
    "files": { ... }
}
```

### Proposed Enhanced Output
```json
{
    "aggregated": {
        "readability_score": 88,
        "num_tasks": 38,
        "num_blocks": 5,
        "num_conditions": 47,
        ...,
        "compliance": {
            "deprecation": {
                "num_injected_fact_access": 0,
                "num_bare_include": 0,
                "num_sudo_keywords": 0,
                "num_state_latest": 2
            },
            "best_practices": {
                "num_non_fqcn_modules": 5,
                "num_unquoted_modes": 0,
                "num_inline_service_restarts": 1,
                "num_business_logic_in_playbooks": 0,
                "num_blanket_ignore_errors": 0
            },
            "patterns": {
                "num_untagged_tasks": 3,
                "num_dead_handlers": 1,
                "num_feature_flag_dialect_violations": 0
            }
        }
    },
    "files": { ... },
    "compliance_violations": [
        {
            "metric": "num_non_fqcn_modules",
            "count": 5,
            "severity": "HIGH",
            "files": ["playbook1.yml", "playbook2.yml"],
            "remediation": "Use FQCN: ansible.builtin.module_name"
        },
        {
            "metric": "num_state_latest",
            "count": 2,
            "severity": "HIGH",
            "files": ["playbook1.yml"],
            "remediation": "Pin package versions"
        }
    ]
}
```

---

## CLI Integration

### New CLI Flags
```bash
# Check compliance only
ansible-metrics --compliance playbook.yml

# Check specific compliance categories
ansible-metrics --compliance --category deprecation playbook.yml
ansible-metrics --compliance --category best-practices playbook.yml
ansible-metrics --compliance --category patterns playbook.yml

# Fail on violations (CI/CD)
ansible-metrics --compliance --fail-on-violation playbook.yml
ansible-metrics --compliance --fail-on-severity HIGH playbook.yml
```

### Exit Codes
| Code | Meaning |
|------|---------|
| 0 | No violations |
| 1 | Violations found (default) |
| 2 | BLOCKER violations found |
| 3 | Error during analysis |

---

## Integration with Skills

### ansible-patterns-anti-patterns v2.0
The new metrics directly support the 7 essential patterns:

| Pattern | Supporting Metrics |
|---------|-------------------|
| Pattern 1: Role Composition | (Implicit in structure) |
| Pattern 2: Tag-as-Select | M10: num_untagged_tasks |
| Pattern 3: Block-as-Unit | (Existing block metrics) |
| Pattern 4: Conditional Feature Flags | M12: num_feature_flag_dialect_violations |
| Pattern 5: Handler Notification | M11: num_dead_handlers |
| Pattern 6: Distro-Switching | M1: num_injected_fact_access |
| Pattern 7: Pre-flight Check | (Implicit in structure) |

### ist-gray-iac-ansible
All new metrics are directly aligned with ist-gray-iac-ansible practices:

| Metric | ist-gray Reference |
|--------|-------------------|
| M1-M4 | Bad Practices (BP3, BP4, BP16, etc.) |
| M5-M9 | Current Practices (P5, T2, T6, T10, etc.) |
| M10-M12 | Pattern Compliance |

---

## Testing Strategy

### Unit Tests
Each new metric needs:
1. Test cases with known violations
2. Test cases without violations
3. Edge cases
4. Performance tests (large playbooks)

### Integration Tests
1. Test with real-world playbooks
2. Test with ansible-patterns-anti-patterns v2.0 examples
3. Test with ist-gray-iac-ansible examples

### Validation
1. Run against existing test suite
2. Verify backward compatibility
3. Performance benchmarking

---

## Documentation Updates

### README.md Updates
1. Add "Compliance Metrics" section
2. Document new CLI flags
3. Add examples of compliance checking
4. Update metric reference table

### Metrics Reference
Add new section:
```markdown
## Compliance Metrics

### Deprecation Compliance
| Metric | Description | Severity | Remediation |
|--------|-------------|----------|-------------|
| num_injected_fact_access | Injected fact variable usage | BLOCKER | Use ansible_facts['...'] |
| ...

### Best Practices
| Metric | Description | Severity | Remediation |
|--------|-------------|----------|-------------|
| num_non_fqcn_modules | Non-FQCN module usage | HIGH | Use FQCN |
| ...

### Pattern Compliance
| Metric | Description | Severity | Remediation |
|--------|-------------|----------|-------------|
| num_untagged_tasks | Tasks without tags | MEDIUM | Add tags |
| ...
```

---

## Performance Considerations

### AST Walking
- Most metrics require AST walking
- Existing infrastructure already does this
- Minimal performance impact expected

### Cross-File Analysis
- M11 (dead handlers) requires cross-file analysis
- Need to track handlers across playbook and role files
- May require caching or two-pass analysis

### Memory Usage
- 12 new metrics = minimal memory overhead
- Cross-file analysis may increase memory usage
- Consider streaming for large codebases

---

## Backward Compatibility

### Existing Metrics
- No changes to existing 58 metrics
- All existing tests should pass
- No breaking changes to API

### New Metrics
- Added as new fields in output
- Optional CLI flags
- Can be ignored if not needed

### Migration Path
1. Release v2.0 with new metrics as opt-in
2. Gather feedback
3. Make default in v2.1
4. Deprecate old metrics if needed in v3.0

---

## Next Steps

### Immediate (This Sprint)
1. ✅ **Design complete** (this document)
2. [ ] Implement M1-M4 (Critical deprecation metrics)
3. [ ] Add unit tests for M1-M4
4. [ ] Update documentation

### Short-term (Next Sprint)
1. [ ] Implement M5-M9 (Best practice metrics)
2. [ ] Add unit tests for M5-M9
3. [ ] Add CLI flags for compliance checking
4. [ ] Integration with skills

### Long-term (Next Month)
1. [ ] Implement M10-M12 (Pattern compliance metrics)
2. [ ] Performance optimization
3. [ ] CI/CD integration examples
4. [ ] Community feedback incorporation

---

## Appendix: Metric Summary Table

| ID | Metric | Category | Severity | ist-gray Ref | Lines of Code | Complexity |
|----|--------|----------|----------|--------------|---------------|------------|
| M1 | num_injected_fact_access | Deprecation | 🔴 BLOCKER | BP16 | Low | Low |
| M2 | num_bare_include | Deprecation | 🔴 BLOCKER | BP3 | Low | Low |
| M3 | num_sudo_keywords | Deprecation | 🔴 BLOCKER | T10 | Low | Low |
| M4 | num_state_latest | Deprecation | ⚠️ HIGH | BP4, PB6 | Low | Low |
| M5 | num_non_fqcn_modules | Best Practices | ⚠️ HIGH | P5, M2 | Medium | Low |
| M6 | num_unquoted_modes | Best Practices | ⚠️ HIGH | T2 | Low | Low |
| M7 | num_inline_service_restarts | Best Practices | ⚠️ HIGH | T6, BP9 | Medium | Medium |
| M8 | num_business_logic_in_playbooks | Best Practices | ⚠️ HIGH | BP8 | Medium | Medium |
| M9 | num_blanket_ignore_errors | Best Practices | ⚠️ HIGH | T4, BP11 | Medium | Low |
| M10 | num_untagged_tasks | Pattern Compliance | 🟡 MEDIUM | Pattern 2 | Low | Low |
| M11 | num_dead_handlers | Pattern Compliance | 🟡 MEDIUM | Pattern 5 | High | High |
| M12 | num_feature_flag_dialect_violations | Pattern Compliance | 🟡 MEDIUM | Pattern 4 | Medium | Medium |

**Total:** 12 new metrics, ~500-800 lines of code, Low-Medium complexity

---

## References

1. **[ist-gray-iac-ansible](https://github.com/radon-h2020/opengap-agents/tree/main/ansible-manager/skills/ist-gray-iac-ansible)** - Current Ansible IaC practices (Dec 2026)
2. **[ansible-patterns-anti-patterns v2.0](https://github.com/radon-h2020/opengap-agents/tree/main/ansible-manager/skills/ansible-patterns-anti-patterns)** - Essential patterns (this skill)
3. **[ansible-core 2.19 Porting Guide](https://docs.ansible.com/projects/ansible-core/devel/porting_guides/porting_guide_core_2.19.html)**
4. **[ansible-core 2.20 Porting Guide](https://docs.ansible.com/projects/ansible-core/devel/porting_guides/porting_guide_core_2.20.html)**
5. **[ansible-core 2.24 Migration](https://docs.ansible.com/projects/ansible-core/2.24/porting_guides/porting_guide_core_2.24.html)**

---

*Document Status: Proposal*  
*Last Updated: 2024-12-03*  
*Author: Ansible Analysis Pipeline*
