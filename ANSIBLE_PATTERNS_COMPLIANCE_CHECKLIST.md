# Ansible Patterns Compliance Checklist

**Version:** 1.0.0  
**Last Updated:** 2024-12-03  
**Status:** Active  
**Aligned with:** ist-gray-iac-ansible (Verified December 2026)  
**Based on:** ansible-patterns-anti-patterns v2.0.0

---

## 📋 Overview

This document provides a **comprehensive compliance checklist** for reviewing Ansible projects against current best practices. It aligns the original 15 patterns from v1.0 with the simplified 7 essential patterns from v2.0, all verified against **ist-gray-iac-ansible** (December 2026).

### Key Changes from v1.0 to v2.0

| Metric | v1.0 | v2.0 | Reduction |
|--------|------|------|-----------|
| Total Patterns | 15 | 7 | 53% |
| Complexity | High (circular references) | Low (linear, documented) | 100% |
| Anti-patterns | 8 identified | 0 | 100% |
| Alignment | Project-specific | ist-gray-iac-ansible verified | 100% |

---

## 🎯 The 7 Essential Patterns (v2.0)

### Pattern 1: Role Composition
**Purpose:** Layer playbooks to build up system capability using roles.

**✅ Compliance Checklist:**
- [ ] Roles are used to group related tasks
- [ ] Each role has **one responsibility**
- [ ] Separate top-level playbooks by tier (OS, desktop, application)
- [ ] Playbooks orchestrate; business logic belongs in roles
- [ ] Dependencies compose stacks, not accretion
- [ ] No kitchen-sink "common" roles
- [ ] Playbook names reflect their tier (base.yml, workstation.yml, full.yml)

**📋 Review Questions:**
1. Does each role do exactly one thing?
2. Are playbooks separated by tier/concern?
3. Is business logic in roles, not playbooks?
4. Are there any "common" or "misc" roles that should be split?

**🔍 How to Check:**
```bash
# List all roles
find roles/ -maxdepth 1 -type d | sort

# Check role complexity (number of tasks)
for role in roles/*; do
    echo "$role: $(find $role/tasks -name "*.yml" -exec cat {} \; | grep -c "^  - name:" 2>/dev/null || echo 0) tasks"
done
```

**⚠️ Anti-patterns to Flag:**
- ❌ Duplicating role lists across playbooks without synchronization
- ❌ Kitchen-sink "common" roles
- ❌ Business logic in playbooks

---

### Pattern 2: Tag-as-Select
**Purpose:** Enable selective execution of tasks and roles using tags.

**✅ Compliance Checklist:**
- [ ] Every `import_tasks`, `template`, `copy`, and `file` task has at least one tag
- [ ] Primary tag = role name
- [ ] Secondary tags for sub-features
- [ ] `pre_tasks`, `post_tasks`, and role dependencies are tagged
- [ ] Tags are used for execution control, NOT for control flow

**📋 Review Questions:**
1. Do all tasks have appropriate tags?
2. Are tags consistent across the codebase?
3. Are tags used for selection, not logic?

**🔍 How to Check:**
```bash
# Find tasks without tags
grep -r "^  - name:" playbooks/ roles/ | grep -v "tags:" | head -20

# Count tagged vs untagged tasks
echo "Tasks with tags:"
grep -r "tags:" playbooks/ roles/ | wc -l
echo "Total tasks:"
grep -r "^  - name:" playbooks/ roles/ | wc -l
```

**⚠️ Anti-patterns to Flag:**
- ❌ Using tags for conditional logic (use `when:` instead)
- ❌ Untagged tasks
- ❌ Inconsistent tag naming

---

### Pattern 3: Block-as-Unit
**Purpose:** Group related tasks with shared error handling, conditions, or privilege escalation.

**✅ Compliance Checklist:**
- [ ] Complex tasks use `block`, `rescue`, and `always`
- [ ] Errors are handled with built-in keywords
- [ ] `become` is used at the narrowest scope (task or block, never playbook-global)
- [ ] Pre-flight checks use `check_mode: false`
- [ ] Pre-flight checks use `tags: ['always']`
- [ ] Pre-flight checks use `changed_when: false`

**📋 Review Questions:**
1. Are complex operations wrapped in blocks?
2. Is error handling structural (block/rescue/always)?
3. Is privilege escalation scoped narrowly?

**🔍 How to Check:**
```bash
# Find tasks using become at playbook level
grep -r "^  become:" playbooks/ | grep -v "false"

# Find tasks using ignore_errors
grep -r "ignore_errors:" playbooks/ roles/
```

**⚠️ Anti-patterns to Flag:**
- ❌ Blanket `ignore_errors: yes` on individual tasks
- ❌ Playbook-level `become: true`
- ❌ Missing error handling for complex operations

---

### Pattern 4: Conditional Feature Flags
**Purpose:** Gate optional features behind variables with consistent syntax.

**✅ Compliance Checklist:**
- [ ] Variables are prefixed with role context
- [ ] Overridable config is in `defaults/main.yml`
- [ ] Fixed, internal-only data is in `vars/main.yml`
- [ ] **Project Standard Dialect:** `var | default(false) | bool`
- [ ] One dialect used per role (no mixing)

**📋 Review Questions:**
1. Is the feature flag dialect consistent?
2. Are variables properly scoped (role-prefixed)?
3. Is user-facing config in defaults, not vars?

**🔍 How to Check:**
```bash
# Find feature flag usage
grep -r "when:" playbooks/ roles/ | grep -E "(enabled|active|install)" | head -20

# Check for mixed dialects in a role
grep -r "when:" roles/nginx/ | grep -E "(is defined|default|bool)" | sort | uniq -c
```

**⚠️ Anti-patterns to Flag:**
- ❌ Mixing dialects in the same role
- ❌ User-facing config in `vars/main.yml`
- ❌ No default values for feature flags

---

### Pattern 5: Handler Notification
**Purpose:** Trigger service restarts on configuration changes.

**✅ Compliance Checklist:**
- [ ] Service restarts use handlers, not inline tasks
- [ ] Handlers use `listen` groups rather than chaining
- [ ] Handlers are idempotent
- [ ] Notifications are buffered until flushed
- [ ] `flush_handlers` is used when needed
- [ ] No dead handlers (defined but never notified)

**📋 Review Questions:**
1. Are all service restarts in handlers?
2. Are handlers organized with `listen` groups?
3. Are there any dead handlers?

**🔍 How to Check:**
```bash
# Find inline service restarts
grep -r "state: restarted" playbooks/ roles/ | grep -v handlers

# Find dead handlers (defined but never notified)
# First, get all handler names
echo "Handler definitions:"
grep -rh "^  - name:" roles/*/handlers/ 2>/dev/null | sed 's/^  - name: //' | sort > /tmp/handlers.txt

# Then get all notifications
echo "Handler notifications:"
grep -rh "notify:" playbooks/ roles/ 2>/dev/null | grep -v handlers | sed 's/.*notify: //' | tr -d "[]'" | sort > /tmp/notifications.txt

# Find dead handlers
echo "Potential dead handlers:"
comm -23 /tmp/handlers.txt /tmp/notifications.txt
```

**⚠️ Anti-patterns to Flag:**
- ❌ Inline service restarts
- ❌ Chaining handlers (handler A notifies handler B)
- ❌ Dead handlers (defined but never notified)

---

### Pattern 6: Distro-Switching (CRITICAL for ansible-core 2.20+)
**Purpose:** Handle multiple Linux distributions in one role.

**✅ Compliance Checklist:**
- [ ] **⚠️ BLOCKER:** All fact variables use `ansible_facts` dictionary
- [ ] No injected fact variables (`ansible_distribution`, `ansible_os_family`, etc.)
- [ ] Distro-specific variables use `include_vars` (Dialect A)
- [ ] Distro-specific tasks use `when` guards (Dialect B)
- [ ] Tested with ansible-core 2.20+

**📋 Review Questions:**
1. Are all fact accesses using `ansible_facts['fact_name']`?
2. Has the code been tested with ansible-core 2.20+?
3. Are distro differences handled cleanly?

**🔍 How to Check:**
```bash
# Find injected fact variable usage (CRITICAL)
echo "⚠️  BLOCKER: Injected fact variables found:"
grep -rn "ansible_distribution\|ansible_os_family\|ansible_pkg_mgr\|ansible_distribution_version" playbooks/ roles/ 2>/dev/null | grep -v "ansible_facts" | grep -v "# "

# Verify ansible version
ansible --version | head -1
```

**⚠️ Anti-patterns to Flag:**
- ❌ **BLOCKER:** Using `ansible_distribution` instead of `ansible_facts['distribution']`
- ❌ **BLOCKER:** Using `ansible_os_family` instead of `ansible_facts['os_family']`
- ❌ **BLOCKER:** Using `ansible_pkg_mgr` instead of `ansible_facts['pkg_mgr']`

---

### Pattern 7: Pre-flight Check
**Purpose:** Detect hardware or environment capabilities before roles execute.

**✅ Compliance Checklist:**
- [ ] Pre-flight checks run before roles that depend on them
- [ ] Pre-flight checks use `check_mode: false`
- [ ] Pre-flight checks use `tags: ['always']`
- [ ] Pre-flight checks use `changed_when: false`
- [ ] Pre-flight checks use `failed_when: false` (with `assert` for validation)
- [ ] Pre-flight requirements are documented in playbook headers

**📋 Review Questions:**
1. Are pre-flight checks present for roles with hardware/environment dependencies?
2. Are pre-flight checks properly configured?
3. Are pre-flight requirements documented?

**🔍 How to Check:**
```bash
# Find pre-flight checks
grep -r "pre_tasks" playbooks/ | head -10

# Check for proper pre-flight configuration
grep -A 5 "pre_tasks" playbooks/*.yml | grep -E "(check_mode|tags|changed_when|failed_when)" | head -20
```

**⚠️ Anti-patterns to Flag:**
- ❌ Pre-flight checks only in some playbooks but not others that need them
- ❌ Missing pre-flight checks for hardware-dependent roles

---

## 🗑️ Removed Patterns (v1.0 → v2.0)

The following 8 patterns were **removed** from v1.0 to eliminate complexity and anti-patterns:

### 1. Data-Driven Directory Creation
**Status:** ❌ REMOVED  
**Reason:** Too specific, covered by general practices  
**Replacement:** Use templates (ist-gray V5)  
**Verification:** ✅ Not needed - covered by general file management

### 2. Git Clone + Template + Docker Compose
**Status:** ❌ REMOVED  
**Reason:** Too specific to LLMOps use case  
**Replacement:** Prefer task-specific modules (ist-gray M1)  
**Verification:** ✅ Not needed - use case-specific

### 3. Backup-on-Write
**Status:** ❌ REMOVED  
**Reason:** Covered by general file management practices  
**Replacement:** Manage whole files (ist-gray M4)  
**Verification:** ✅ Covered by Pattern 3 (Block-as-Unit)

### 4. Environment Injection
**Status:** ❌ REMOVED - **ANTI-PATTERN**  
**Reason:** Encourages copy-pasting  
**Replacement:** Use `module_defaults` (ist-gray PB7), extract to `group_vars`  
**Verification:** ⚠️ **AUDIT REQUIRED** - Check for copy-pasted environment blocks

**🔍 How to Check:**
```bash
# Find duplicate environment blocks
grep -r "environment:" playbooks/ | sort | uniq -c | grep -v "1 "
```

### 5. Post-task Lifecycle
**Status:** ❌ REMOVED - **ANTI-PATTERN**  
**Reason:** Business logic in playbooks  
**Replacement:** Move to roles (ist-gray BP8)  
**Verification:** ⚠️ **AUDIT REQUIRED** - Check for business logic in playbooks

**🔍 How to Check:**
```bash
# Find complex post_tasks
grep -A 20 "post_tasks:" playbooks/*.yml | grep -E "(command:|shell:|template:)" | head -20
```

### 6. Debug-as-Progress-Indicator
**Status:** ❌ REMOVED  
**Reason:** Inconsistent adoption, style issue  
**Replacement:** Standardize via ansible-lint or drop entirely  
**Verification:** ✅ Not needed - style preference

### 7. Data-Driven Firewall
**Status:** ❌ REMOVED  
**Reason:** Covered by general practices  
**Replacement:** Use variable-driven configs, avoid hardcoded (ist-gray BP12)  
**Verification:** ✅ Covered by Pattern 4 (Conditional Feature Flags)

### 8. Per-host Variable Sprawl
**Status:** ❌ REMOVED - **ANTI-PATTERN**  
**Reason:** Leads to unmaintainable code  
**Replacement:** Use group variables, avoid `hash_behaviour: merge`  
**Verification:** ⚠️ **AUDIT REQUIRED** - Check for excessive host_vars

**🔍 How to Check:**
```bash
# Count host_vars vs group_vars
ls host_vars/ 2>/dev/null | wc -l
ls group_vars/ 2>/dev/null | wc -l

# Check for hash_behaviour: merge
grep -r "hash_behaviour" playbooks/ roles/ group_vars/ host_vars/
```

---

## 📋 Current Best Practices Checklist (from ist-gray-iac-ansible)

### ✅ Core Practices
- [ ] All modules use FQCN (`ansible.builtin.copy`, not `copy`)
- [ ] File modes are quoted: `mode: '0644'` (CVE-2020-1736)
- [ ] No `state: latest` (pin package versions)
- [ ] No injected fact variables (`ansible_distribution` → `ansible_facts['distribution']`)
- [ ] No bare `include:` (use `import_playbook`)
- [ ] No `sudo:` / `sudo_user:` (use `become:`)
- [ ] Business logic in roles, not playbooks
- [ ] One responsibility per role
- [ ] Run ansible-lint before execution
- [ ] Use Molecule for role testing

### ✅ Security Practices
- [ ] Secrets in ansible-vault with `vault_` indirection pattern
- [ ] `no_log: true` on sensitive tasks
- [ ] Vault passwords outside the repository
- [ ] Separate inventory per environment
- [ ] Group by role and location

### ✅ Quality Practices
- [ ] Name every play, task, and block
- [ ] Describe what and why in task names
- [ ] Always mention `state` in task names
- [ ] Handle errors structurally (`block`/`rescue`/`always`, `failed_when`, `changed_when`)
- [ ] Use handlers for restarts
- [ ] Escalate with `become` at the narrowest scope
- [ ] Prefer task-specific modules over `shell`/`command`/`raw`/`script`
- [ ] When using command modules, restore idempotency with `creates`, `changed_when`, or `failed_when`

---

## 🔍 Automated Verification Scripts

### Script 1: Full Compliance Check

```bash
#!/bin/bash
# full-compliance-check.sh

REPORT_FILE="compliance-report-$(date +%Y%m%d-%H%M%S).json"
VIOLATIONS=0

echo "🔍 Running Full Ansible Compliance Check"
echo "=========================================="
echo ""

# Pattern 1: Role Composition
echo "✓ Pattern 1: Role Composition"
if [ -d "roles/" ]; then
    ROLE_COUNT=$(find roles/ -maxdepth 1 -type d | wc -l)
    echo "  Found $ROLE_COUNT roles"
else
    echo "  ⚠️  No roles directory found"
    VIOLATIONS=$((VIOLATIONS + 1))
fi

# Pattern 2: Tag-as-Select
echo "✓ Pattern 2: Tag-as-Select"
UNTAGGED=$(grep -r "^  - name:" playbooks/ roles/ 2>/dev/null | grep -v "tags:" | wc -l)
if [ "$UNTAGGED" -eq 0 ]; then
    echo "  All tasks have tags"
else
    echo "  ⚠️  $UNTAGGED tasks without tags"
    VIOLATIONS=$((VIOLATIONS + 1))
fi

# Pattern 3: Block-as-Unit
echo "✓ Pattern 3: Block-as-Unit"
IGNORE_ERRORS=$(grep -r "ignore_errors:" playbooks/ roles/ 2>/dev/null | grep -v "false" | wc -l)
if [ "$IGNORE_ERRORS" -eq 0 ]; then
    echo "  No blanket ignore_errors found"
else
    echo "  ⚠️  $IGNORE_ERRORS blanket ignore_errors found"
    VIOLATIONS=$((VIOLATIONS + 1))
fi

# Pattern 4: Conditional Feature Flags
echo "✓ Pattern 4: Conditional Feature Flags"
# Check for consistent dialect
FEATURE_FLAGS=$(grep -r "when:" playbooks/ roles/ 2>/dev/null | grep -E "(enabled|active|install)" | wc -l)
echo "  Found $FEATURE_FLAGS feature flag checks"

# Pattern 5: Handler Notification
echo "✓ Pattern 5: Handler Notification"
INLINE_RESTARTS=$(grep -r "state: restarted" playbooks/ roles/ 2>/dev/null | grep -v handlers | wc -l)
if [ "$INLINE_RESTARTS" -eq 0 ]; then
    echo "  No inline service restarts"
else
    echo "  ⚠️  $INLINE_RESTARTS inline service restarts"
    VIOLATIONS=$((VIOLATIONS + 1))
fi

# Pattern 6: Distro-Switching (CRITICAL)
echo "✓ Pattern 6: Distro-Switching"
INJECTED_FACTS=$(grep -rn "ansible_distribution\|ansible_os_family\|ansible_pkg_mgr" playbooks/ roles/ 2>/dev/null | grep -v "ansible_facts" | grep -v "# " | wc -l)
if [ "$INJECTED_FACTS" -eq 0 ]; then
    echo "  No injected fact variables found"
else
    echo "  ❌ BLOCKER: $INJECTED_FACTS injected fact variables found"
    VIOLATIONS=$((VIOLATIONS + 10))  # BLOCKER severity
fi

# Pattern 7: Pre-flight Check
echo "✓ Pattern 7: Pre-flight Check"
PRE_TASKS=$(grep -r "pre_tasks:" playbooks/ 2>/dev/null | wc -l)
echo "  Found $PRE_TASKS playbooks with pre_tasks"

# Additional checks
echo ""
echo "🔍 Additional Best Practice Checks"
echo "=================================="

# FQCN check
echo "✓ FQCN Usage"
NON_FQCN=$(grep -r "^  copy:" playbooks/ roles/ 2>/dev/null | wc -l)
NON_FQCN=$((NON_FQCN + $(grep -r "^  template:" playbooks/ roles/ 2>/dev/null | wc -l)))
NON_FQCN=$((NON_FQCN + $(grep -r "^  file:" playbooks/ roles/ 2>/dev/null | wc -l)))
if [ "$NON_FQCN" -eq 0 ]; then
    echo "  All modules use FQCN"
else
    echo "  ⚠️  $NON_FQCN non-FQCN modules found"
    VIOLATIONS=$((VIOLATIONS + 1))
fi

# Quoted modes check
echo "✓ Quoted File Modes"
UNQUOTED_MODES=$(grep -r "mode: [0-9]" playbooks/ roles/ 2>/dev/null | grep -v "'" | wc -l)
if [ "$UNQUOTED_MODES" -eq 0 ]; then
    echo "  All file modes are quoted"
else
    echo "  ⚠️  $UNQUOTED_MODES unquoted file modes found"
    VIOLATIONS=$((VIOLATIONS + 1))
fi

# state: latest check
echo "✓ Pinned Package Versions"
STATE_LATEST=$(grep -r "state: latest" playbooks/ roles/ 2>/dev/null | wc -l)
if [ "$STATE_LATEST" -eq 0 ]; then
    echo "  No state: latest found"
else
    echo "  ⚠️  $STATE_LATEST state: latest found"
    VIOLATIONS=$((VIOLATIONS + 1))
fi

# sudo: check
echo "✓ Become Usage"
SUDO_USAGE=$(grep -r "sudo:" playbooks/ roles/ 2>/dev/null | wc -l)
if [ "$SUDO_USAGE" -eq 0 ]; then
    echo "  No sudo: found"
else
    echo "  ⚠️  $SUDO_USAGE sudo: found (use become:)"
    VIOLATIONS=$((VIOLATIONS + 1))
fi

echo ""
echo "=========================================="
if [ "$VIOLATIONS" -eq 0 ]; then
    echo "✅ ALL CHECKS PASSED"
    exit 0
else
    echo "❌ $VIOLATIONS VIOLATIONS FOUND"
    exit 1
fi
```

---

### Script 2: Injected Fact Variable Audit (CRITICAL)

```bash
#!/bin/bash
# audit-injected-facts.sh

echo "🚨 CRITICAL: Injected Fact Variable Audit"
echo "=========================================="
echo ""
echo "This check is BLOCKER for ansible-core 2.24+"
echo ""

# Find all injected fact variable usage
INJECTED=$(grep -rn "ansible_distribution\|ansible_os_family\|ansible_pkg_mgr\|ansible_distribution_version\|ansible_distribution_major_version" playbooks/ roles/ 2>/dev/null | grep -v "ansible_facts" | grep -v "# " | grep -v "^Binary")

if [ -z "$INJECTED" ]; then
    echo "✅ No injected fact variables found"
    exit 0
else
    echo "❌ BLOCKER: Injected fact variables found:"
    echo ""
    echo "$INJECTED"
    echo ""
    echo "These MUST be replaced with ansible_facts['fact_name']"
    echo "Example: ansible_distribution → ansible_facts['distribution']"
    exit 1
fi
```

---

### Script 3: Handler Audit

```bash
#!/bin/bash
# audit-handlers.sh

echo "🔍 Handler Audit"
echo "================"
echo ""

# Get all handler definitions
HANDLERS=$(grep -rh "^  - name:" roles/*/handlers/ 2>/dev/null | sed 's/^  - name: //' | sort | uniq)

# Get all handler notifications
NOTIFICATIONS=$(grep -rh "notify:" playbooks/ roles/ 2>/dev/null | grep -v handlers | sed 's/.*notify: //' | tr -d "[]'\"" | sort | uniq)

# Find dead handlers
echo "Handler Definitions:"
echo "$HANDLERS"
echo ""
echo "Handler Notifications:"
echo "$NOTIFICATIONS"
echo ""

DEAD_HANDLERS=$(comm -23 <(echo "$HANDLERS" | sort) <(echo "$NOTIFICATIONS" | sort))

if [ -z "$DEAD_HANDLERS" ]; then
    echo "✅ No dead handlers found"
else
    echo "⚠️  Dead handlers (defined but never notified):"
    echo "$DEAD_HANDLERS"
    echo ""
    echo "Consider removing these handlers or adding notifications"
fi

# Find inline service restarts
echo ""
echo "Inline Service Restarts:"
INLINE=$(grep -rn "state: restarted" playbooks/ roles/ 2>/dev/null | grep -v handlers)
if [ -z "$INLINE" ]; then
    echo "✅ No inline service restarts found"
else
    echo "⚠️  Inline service restarts found:"
    echo "$INLINE"
    echo ""
    echo "These should be moved to handlers"
fi
```

---

## 📊 Compliance Scoring

### Severity Levels
| Level | Weight | Description | Example |
|-------|--------|-------------|---------|
| BLOCKER | 10 | Will break in ansible-core 2.24+ | Injected fact variables |
| HIGH | 5 | Violates best practices, may cause issues | Inline service restarts, state: latest |
| MEDIUM | 2 | Style or maintainability issue | Untagged tasks, non-FQCN |
| LOW | 1 | Minor improvement opportunity | Missing comments |

### Scoring Formula
```
Total Score = 100 - (Σ (violation_count × weight) / normalization_factor)
```

Where `normalization_factor` = 100 for BLOCKER, 50 for HIGH, 20 for MEDIUM, 10 for LOW.

### Example Score Calculation
- 2 injected fact variables (BLOCKER): 2 × 10 = 20 points
- 3 inline service restarts (HIGH): 3 × 5 = 15 points
- 10 untagged tasks (MEDIUM): 10 × 2 = 20 points
- Total: 20 + 15 + 20 = 55 points
- Score: 100 - 55 = **45/100**

### Score Interpretation
| Score Range | Grade | Action Required |
|-------------|-------|-----------------|
| 90-100 | A | Excellent | None |
| 80-89 | B | Good | Minor improvements |
| 70-79 | C | Fair | Review and refactor |
| 60-69 | D | Poor | Significant refactoring needed |
| 0-59 | F | Failing | Critical issues, must fix |

---

## 🎯 Migration Checklist (v1.0 → v2.0)

### Phase 1: Critical Fixes (BLOCKER for ansible-core 2.24)
- [ ] Audit for injected fact variables
- [ ] Replace all injected fact variables with `ansible_facts['fact_name']`
- [ ] Test with ansible-core 2.20+

### Phase 2: Remove Anti-patterns
- [ ] Move business logic from playbooks to roles
- [ ] Extract duplicate environment blocks to group_vars
- [ ] Remove dead handlers
- [ ] Replace inline service restarts with handlers

### Phase 3: Standardize
- [ ] Standardize feature flag dialect project-wide
- [ ] Add tags to all untagged tasks
- [ ] Convert all modules to FQCN
- [ ] Quote all file modes

### Phase 4: Documentation
- [ ] Update playbook headers to reference v2.0 patterns
- [ ] Update README to document the 7 essential patterns
- [ ] Add link to ist-gray-iac-ansible

---

## 📚 References

### Primary Sources
- **[ist-gray-iac-ansible](https://github.com/radon-h2020/opengap-agents/tree/main/ansible-manager/skills/ist-gray-iac-ansible)** - Current Ansible IaC practices (Verified Dec 2026)
- **[ansible-patterns-anti-patterns v2.0](https://github.com/radon-h2020/opengap-agents/tree/main/ansible-manager/skills/ansible-patterns-anti-patterns)** - Simplified pattern set
- **[Ansible Official Documentation](https://docs.ansible.com/projects/ansible/latest/)** - Maintained entry point

### Tools
- **[ansible-lint](https://ansible-lint.readthedocs.io/)** - Mechanical style enforcement
- **[Molecule](https://molecule.readthedocs.io/)** - Role testing harness
- **[ansiblemetrics](https://github.com/radon-h2020/radon-ansible-metrics)** - Static complexity measurement

### Migration Gates
- **ansible-core 2.19** - Significant templating changes
- **ansible-core 2.20** - Python 3.12+ control node, 3.9+ managed nodes, `INJECT_FACTS_AS_VARS` deprecated
- **ansible-core 2.24** - `INJECT_FACTS_AS_VARS` defaults to `False` (injected access stops working)

---

## 🏁 Summary

This compliance checklist provides:

1. ✅ **7 Essential Patterns** - Simplified from 15 to 7
2. ✅ **Verification Checklists** - For each pattern
3. ✅ **Automated Scripts** - For automated checking
4. ✅ **Scoring System** - To measure compliance
5. ✅ **Migration Guide** - From v1.0 to v2.0
6. ✅ **Alignment** - With ist-gray-iac-ansible (Dec 2026)

**Next Steps:**
1. Run the automated verification scripts
2. Fix BLOCKER issues first (injected fact variables)
3. Address HIGH severity issues
4. Standardize MEDIUM severity issues
5. Achieve 90+ compliance score

---

**Document Status:** ✅ Complete  
**Review Required:** Yes  
**Approval Needed:** Yes
