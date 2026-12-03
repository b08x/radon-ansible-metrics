# Compliance Metrics Guide

**Version:** 1.0.0  
**Last Updated:** 2024-12-03  
**Status:** Active  

---

## 📋 Table of Contents

1. [Overview](#-overview)
2. [Why Compliance Metrics Matter](#-why-compliance-metrics-matter)
3. [Compliance Categories](#-compliance-categories)
4. [Metric Reference](#-metric-reference)
5. [Severity Levels](#-severity-levels)
6. [Remediation Guidance](#-remediation-guidance)
7. [Migration Guides](#-migration-guides)
8. [Best Practices](#-best-practices)
9. [FAQ](#-faq)

---

## 🎯 Overview

Compliance metrics in ansiblemetrics detect issues in your Ansible playbooks that fall into two categories:

1. **Deprecation Compliance** - Features that will break in future Ansible versions
2. **Best Practice Compliance** - Violations of current Ansible best practices

These metrics help you:
- ✅ Catch breaking changes before they affect production
- ✅ Enforce current Ansible best practices
- ✅ Improve code quality and maintainability
- ✅ Prepare for ansible-core upgrades
- ✅ Integrate compliance checking into CI/CD pipelines

---

## ⚠️ Why Compliance Metrics Matter

### The ansible-core 2.24 Problem

ansible-core 2.24 is removing **injected facts** - variables like `ansible_distribution`, `ansible_os_family`, `ansible_pkg_mgr` that were automatically injected into the variable namespace. Starting with 2.24, these must be accessed via `ansible_facts['distribution']`, `ansible_facts['os_family']`, etc.

**Impact:** Playbooks using injected facts will **FAIL** after upgrading to ansible-core 2.24.

### The Security Problem

Unquoted file modes (e.g., `mode: 0644`) can lead to security issues. When YAML parses `0644`, it's interpreted as an octal number, but without quotes, it can be misinterpreted. This is documented in **CVE-2020-1736**.

**Impact:** Potential security vulnerabilities in your playbooks.

### The Maintainability Problem

Inline service restarts, complex logic in playbooks, and blanket error suppression make playbooks harder to maintain, debug, and understand.

**Impact:** Increased technical debt, longer debugging times, higher maintenance costs.

---

## 📊 Compliance Categories

### Category 1: Deprecation Compliance (Critical)

These metrics detect usage of deprecated features that will break in ansible-core 2.24+.

| Metric | Severity | Description | Remediation |
|--------|----------|-------------|-------------|
| `num_injected_fact_access` | 🔴 BLOCKER | Injected fact variables (`ansible_distribution`, `ansible_os_family`, etc.) | Use `ansible_facts['fact_name']` |
| `num_bare_include` | 🔴 BLOCKER | Bare `include:` statements (removed syntax) | Use FQCN imports |
| `num_sudo_keywords` | 🔴 BLOCKER | Deprecated `sudo:` / `sudo_user:` keywords | Use `become:` / `become_user:` |
| `num_state_latest` | ⚠️ HIGH | `state: latest` in package modules | Pin package versions |

### Category 2: Best Practice Compliance (High Priority)

These metrics detect violations of current Ansible best practices.

| Metric | Severity | Description | Remediation |
|--------|----------|-------------|-------------|
| `num_unquoted_modes` | ⚠️ HIGH | Unquoted file modes (CVE-2020-1736) | Quote modes: `mode: '0644'` |
| `num_inline_service_restarts` | ⚠️ HIGH | Service restarts in tasks (not handlers) | Move to handlers, use `notify:` |
| `num_business_logic_in_playbooks` | ⚠️ HIGH | Complex logic in playbook pre_tasks/post_tasks | Move logic to roles |
| `num_blanket_ignore_errors` | ⚠️ HIGH | `ignore_errors: yes` without `failed_when` | Use `failed_when:` or `block`/`rescue`/`always` |

---

## 📈 Metric Reference

### num_injected_fact_access

**Purpose:** Detect usage of injected fact variables that will break in ansible-core 2.24.

**What It Detects:**
- `ansible_distribution`
- `ansible_os_family`
- `ansible_pkg_mgr`
- `ansible_distribution_version`
- `ansible_distribution_major_version`
- `ansible_distribution_release`
- `ansible_distribution_file_variety`
- `ansible_distribution_file_parsed`
- `ansible_python`
- `ansible_python_version`
- `ansible_fips`
- `ansible_interpreter`
- `ansible_playbook_python`
- `ansible_play_host`
- `ansible_play_hosts`
- `ansible_play_batch`
- `group_names`
- `inventory_hostname`
- `inventory_hostname_short`
- `inventory_dir`
- `inventory_file`
- `playbook_dir`
- `role_name`
- `role_names`
- `role_path`

**Example Violation:**
```yaml
- name: Check OS
  debug:
    msg: "Running on {{ ansible_distribution }}"
```

**Example Fix:**
```yaml
- name: Check OS
  debug:
    msg: "Running on {{ ansible_facts['distribution'] }}"
```

**Severity:** 🔴 BLOCKER

**Why It Matters:** Playbooks using injected facts will **FAIL** after upgrading to ansible-core 2.24.

---

### num_bare_include

**Purpose:** Detect bare `include:` statements (removed syntax).

**What It Detects:**
- `include:` at play level
- `include:` in tasks

**Example Violation:**
```yaml
- name: Include tasks
  include: tasks/setup.yml
```

**Example Fix:**
```yaml
- name: Include tasks
  ansible.builtin.import_tasks:
    file: tasks/setup.yml
```

**Severity:** 🔴 BLOCKER

**Why It Matters:** The bare `include:` statement was removed in ansible-core 2.13. Playbooks using it will **FAIL**.

---

### num_sudo_keywords

**Purpose:** Detect deprecated `sudo:` and `sudo_user:` keywords.

**What It Detects:**
- `sudo: yes` / `sudo: true`
- `sudo_user: username`

**Example Violation:**
```yaml
- name: Run command as root
  command: whoami
  sudo: yes
  sudo_user: root
```

**Example Fix:**
```yaml
- name: Run command as root
  command: whoami
  become: yes
  become_user: root
```

**Severity:** 🔴 BLOCKER

**Why It Matters:** The `sudo:` and `sudo_user:` keywords were deprecated in ansible-core 2.5 and removed in 2.11. Playbooks using them will **FAIL**.

---

### num_state_latest

**Purpose:** Detect `state: latest` usage in package management modules.

**What It Detects:**
- `state: latest` in apt, yum, dnf, pip, gem, npm, bower, etc.

**Example Violation:**
```yaml
- name: Install nginx
  apt:
    name: nginx
    state: latest
```

**Example Fix:**
```yaml
- name: Install nginx
  apt:
    name: nginx=1.18.0
    state: present
```

**Severity:** ⚠️ HIGH

**Why It Matters:** Using `state: latest` can lead to unexpected package upgrades, breaking your infrastructure. Always pin package versions.

---

### num_unquoted_modes

**Purpose:** Detect unquoted file modes (CVE-2020-1736).

**What It Detects:**
- `mode: 0644` (unquoted)
- `mode: 0755` (unquoted)
- `mode: 644` (unquoted)

**Example Violation:**
```yaml
- name: Create file
  file:
    path: /tmp/test
    mode: 0644
    state: touch
```

**Example Fix:**
```yaml
- name: Create file
  file:
    path: /tmp/test
    mode: '0644'
    state: touch
```

**Severity:** ⚠️ HIGH

**Why It Matters:** Unquoted modes can lead to security issues (CVE-2020-1736). Always quote file modes.

**Reference:** [CVE-2020-1736](https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2020-1736)

---

### num_inline_service_restarts

**Purpose:** Detect inline service restarts (should use handlers).

**What It Detects:**
- `systemd:` module in tasks (not handlers)
- `service:` module in tasks (not handlers)
- `win_service:` module in tasks (not handlers)

**Example Violation:**
```yaml
- name: Restart nginx
  systemd:
    name: nginx
    state: restarted
```

**Example Fix:**
```yaml
- name: Configure nginx
  template:
    src: nginx.conf.j2
    dest: /etc/nginx/nginx.conf
  notify: restart nginx

handlers:
  - name: restart nginx
    systemd:
      name: nginx
      state: restarted
```

**Severity:** ⚠️ HIGH

**Why It Matters:** Service restarts should be done via handlers to ensure they only run when necessary. Inline restarts are an anti-pattern.

---

### num_business_logic_in_playbooks

**Purpose:** Detect complex business logic in playbook pre_tasks/post_tasks.

**What It Detects:**
- Playbooks with >3 tasks with `when:` conditions in pre_tasks
- Playbooks with >3 tasks with `when:` conditions in post_tasks

**Example Violation:**
```yaml
- hosts: all
  pre_tasks:
    - name: Check if we should proceed
      set_fact:
        should_proceed: true
      when: inventory_hostname in groups['webservers']
    
    - name: Check if we have enough memory
      set_fact:
        has_enough_memory: true
      when: ansible_memtotal_mb > 1024
    
    - name: Check if we have enough disk
      set_fact:
        has_enough_disk: true
      when: ansible_devices.sda.size > '10G'
    
    - name: Check if we have enough CPU
      set_fact:
        has_enough_cpu: true
      when: ansible_processor_count > 2
```

**Example Fix:**
```yaml
- hosts: all
  pre_tasks:
    - name: Include pre-flight checks
      ansible.builtin.import_tasks: pre_flight.yml
```

Move the logic to a role:
```yaml
# roles/pre_flight/tasks/main.yml
- name: Check if we should proceed
  set_fact:
    should_proceed: true
  when: inventory_hostname in groups['webservers']

- name: Check if we have enough memory
  set_fact:
    has_enough_memory: true
  when: ansible_facts['memtotal_mb'] > 1024
```

**Severity:** ⚠️ HIGH

**Why It Matters:** Business logic should be in roles, not in playbook pre_tasks/post_tasks. This improves reusability and maintainability.

---

### num_blanket_ignore_errors

**Purpose:** Detect blanket `ignore_errors: yes` without `failed_when`.

**What It Detects:**
- Tasks with `ignore_errors: yes` or `ignore_errors: true`
- Without `failed_when:` in the same task

**Example Violation:**
```yaml
- name: Run command that might fail
  command: /bin/false
  ignore_errors: yes
```

**Example Fix (Option 1):**
```yaml
- name: Run command that might fail
  command: /bin/false
  failed_when: false
```

**Example Fix (Option 2):**
```yaml
- name: Run command that might fail
  block:
    - name: Try the command
      command: /bin/false
  rescue:
    - name: Handle failure
      debug:
        msg: "Command failed as expected"
```

**Example Fix (Option 3):**
```yaml
- name: Run command that might fail
  command: /bin/false
  ignore_errors: yes
  failed_when: "'ERROR' in result.stderr"
```

**Severity:** ⚠️ HIGH

**Why It Matters:** Blanket error suppression hides real problems. Use `failed_when:` to explicitly define when a task should fail, or use `block`/`rescue`/`always` for proper error handling.

---

## 🎯 Severity Levels

| Severity | Color | Description | Action Required |
|----------|-------|-------------|-----------------|
| **BLOCKER** | 🔴 | Will break in future Ansible versions | **Fix immediately** |
| **HIGH** | ⚠️ | Violates best practices, may cause issues | Fix before next release |
| **MEDIUM** | 🟡 | Minor issues, could be improved | Fix when convenient |
| **LOW** | 🔵 | Style issues, optional | Fix if time permits |

---

## 🛠️ Remediation Guidance

### Quick Fix Guide

| Issue | Quick Fix | Effort |
|-------|-----------|--------|
| Injected facts | Replace `ansible_*` with `ansible_facts['*']` | Low |
| Bare include | Replace `include:` with FQCN import | Low |
| Sudo keywords | Replace `sudo:` with `become:` | Low |
| State latest | Pin package versions | Medium |
| Unquoted modes | Add quotes around mode values | Low |
| Inline service restarts | Move to handlers, use `notify:` | Medium |
| Business logic in playbooks | Move to roles | High |
| Blanket ignore_errors | Add `failed_when:` or use block/rescue | Medium |

### Automated Remediation

You can use the [ist-gray-iac-ansible](https://github.com/radon-h2020/opengap-agents/tree/main/ansible-manager/skills/ist-gray-iac-ansible) skill to automatically remediate many of these issues.

---

## 🚀 Migration Guides

### Migrating from ansible-core 2.12 to 2.24

ansible-core 2.24 introduces several breaking changes. Use compliance metrics to identify and fix issues before upgrading.

#### Step 1: Check for Injected Facts
```bash
ansible-metrics --compliance --compliance-category deprecation playbooks/
```

Look for `num_injected_fact_access > 0`.

#### Step 2: Replace Injected Facts

**Before:**
```yaml
- name: Check distribution
  debug:
    msg: "Running on {{ ansible_distribution }} {{ ansible_distribution_version }}"
```

**After:**
```yaml
- name: Check distribution
  debug:
    msg: "Running on {{ ansible_facts['distribution'] }} {{ ansible_facts['distribution_version'] }}"
```

#### Step 3: Check for Bare Includes
```bash
ansible-metrics --compliance --compliance-category deprecation playbooks/ | grep num_bare_include
```

**Before:**
```yaml
- include: tasks/setup.yml
```

**After:**
```yaml
- ansible.builtin.import_tasks:
    file: tasks/setup.yml
```

#### Step 4: Check for Sudo Keywords
```bash
ansible-metrics --compliance --compliance-category deprecation playbooks/ | grep num_sudo_keywords
```

**Before:**
```yaml
- name: Run as root
  command: whoami
  sudo: yes
  sudo_user: root
```

**After:**
```yaml
- name: Run as root
  command: whoami
  become: yes
  become_user: root
```

#### Step 5: Verify All Deprecation Issues Fixed
```bash
ansible-metrics --compliance --compliance-category deprecation --fail-on-violation playbooks/
```

If this command exits with code 0, all deprecation issues are fixed.

---

## ✅ Best Practices

### 1. Always Use FQCN

**Bad:**
```yaml
- debug:
    msg: "Hello"
```

**Good:**
```yaml
- ansible.builtin.debug:
    msg: "Hello"
```

### 2. Always Quote File Modes

**Bad:**
```yaml
- file:
    path: /tmp/test
    mode: 0644
```

**Good:**
```yaml
- file:
    path: /tmp/test
    mode: '0644'
```

### 3. Use Handlers for Service Restarts

**Bad:**
```yaml
- name: Configure nginx
  template:
    src: nginx.conf.j2
    dest: /etc/nginx/nginx.conf

- name: Restart nginx
  systemd:
    name: nginx
    state: restarted
```

**Good:**
```yaml
- name: Configure nginx
  template:
    src: nginx.conf.j2
    dest: /etc/nginx/nginx.conf
  notify: restart nginx

handlers:
  - name: restart nginx
    systemd:
      name: nginx
      state: restarted
```

### 4. Use failed_when Instead of ignore_errors

**Bad:**
```yaml
- name: Run command
  command: /bin/false
  ignore_errors: yes
```

**Good:**
```yaml
- name: Run command
  command: /bin/false
  failed_when: false
```

### 5. Keep Business Logic in Roles

**Bad:**
```yaml
- hosts: all
  pre_tasks:
    - name: Check if we should proceed
      set_fact:
        should_proceed: true
      when: inventory_hostname in groups['webservers']
    
    - name: Check if we have enough memory
      set_fact:
        has_enough_memory: true
      when: ansible_memtotal_mb > 1024
```

**Good:**
```yaml
- hosts: all
  pre_tasks:
    - name: Include pre-flight checks
      ansible.builtin.import_tasks: pre_flight.yml
```

---

## ❓ FAQ

### Q: What's the difference between deprecation and best practice metrics?

**A:** Deprecation metrics detect features that will be removed in future Ansible versions (BLOCKER severity). Best practice metrics detect violations of current recommendations (HIGH severity). Both should be fixed, but deprecation issues are more urgent as they will cause your playbooks to fail.

### Q: How do I know which metrics to fix first?

**A:** Start with BLOCKER severity metrics (deprecation issues), then fix HIGH severity metrics (best practices). Use the `--fail-on-severity` flag to prioritize:
```bash
# Fix BLOCKER first
ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/

# Then fix HIGH
ansible-metrics --compliance --fail-on-severity HIGH playbooks/
```

### Q: Can I disable specific metrics?

**A:** Not currently. All compliance metrics are enabled by default. You can filter by category using `--compliance-category`.

### Q: How do I get more details about a violation?

**A:** Use the JSON output format and look at the `compliance_summary` section:
```bash
ansible-metrics --compliance playbook.yml
```

This will show you which metric was violated, how many times, the severity, and remediation guidance.

### Q: Can I use compliance metrics in pre-commit hooks?

**A:** Yes! See the [INTEGRATION.md](INTEGRATION.md) file for pre-commit hook examples.

### Q: How do I know if my playbooks are ready for ansible-core 2.24?

**A:** Run:
```bash
ansible-metrics --compliance --compliance-category deprecation --fail-on-violation playbooks/
```

If this command exits with code 0, your playbooks are ready for ansible-core 2.24.

### Q: What's the difference between ansible-lint and compliance metrics?

**A:** ansible-lint focuses on style and best practices. Compliance metrics focus on deprecation issues and specific best practices that can cause breaking changes. They complement each other - use both for comprehensive playbook quality checking.

---

## 📚 Related Documentation

- [README.md](README.md) - Main documentation
- [INTEGRATION.md](INTEGRATION.md) - Integration guides
- [EXAMPLES.md](EXAMPLES.md) - Real-world examples
- [NEW_METRICS_PROPOSAL.md](NEW_METRICS_PROPOSAL.md) - Original proposal
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Implementation details
- [ist-gray-iac-ansible](https://github.com/radon-h2020/opengap-agents/tree/main/ansible-manager/skills/ist-gray-iac-ansible) - Ansible best practices skill

---

## 🎯 Summary

Compliance metrics help you:
- ✅ **Catch breaking changes** before they affect production
- ✅ **Enforce best practices** across your team
- ✅ **Improve code quality** and maintainability
- ✅ **Prepare for upgrades** to newer Ansible versions
- ✅ **Integrate into CI/CD** for automated quality checking

Start using compliance metrics today to ensure your playbooks are future-proof and follow current best practices!
