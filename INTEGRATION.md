# Integration Guide

**Version:** 1.0.0  
**Last Updated:** 2024-12-03  
**Status:** Active  

---

## 📋 Table of Contents

1. [Overview](#-overview)
2. [CI/CD Integration](#-cicd-integration)
3. [Pre-commit Hooks](#-pre-commit-hooks)
4. [GitHub Actions](#-github-actions)
5. [GitLab CI/CD](#-gitlab-cicd)
6. [Jenkins Integration](#-jenkins-integration)
7. [Integration with ansible-lint](#-integration-with-ansible-lint)
8. [Integration with Molecule](#-integration-with-molecule)
9. [Integration with Other Tools](#-integration-with-other-tools)
10. [Python API Integration](#-python-api-integration)
11. [Custom Integration](#-custom-integration)
12. [FAQ](#-faq)

---

## 🎯 Overview

ansiblemetrics can be integrated into various workflows to automate quality checking and compliance validation. This guide covers integration with:

- CI/CD pipelines (GitHub Actions, GitLab CI/CD, Jenkins)
- Pre-commit hooks
- Other Ansible tools (ansible-lint, Molecule)
- Custom scripts and workflows

---

## 🚀 CI/CD Integration

### Basic CI/CD Pattern

The basic pattern for CI/CD integration is:

1. Install ansiblemetrics
2. Run compliance check
3. Fail the build if violations are found

```yaml
# Generic CI/CD template
- name: Install ansiblemetrics
  run: pip install ansiblemetrics

- name: Run compliance check
  run: ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/
```

### Recommended CI/CD Strategy

**Phase 1: Audit Mode (Non-Blocking)**
```bash
ansible-metrics --compliance playbooks/ --dest compliance-report.json
```

**Phase 2: Warn Mode (Non-Blocking)**
```bash
ansible-metrics --compliance --fail-on-severity HIGH playbooks/ || echo "WARNING: Compliance issues found"
```

**Phase 3: Enforce Mode (Blocking)**
```bash
ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/
```

---

## 🔧 Pre-commit Hooks

### Using pre-commit Framework

Add ansiblemetrics to your `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/radon-h2020/radon-ansible-metrics
    rev: v0.7.0
    hooks:
      # Check all playbooks for compliance
      - id: ansible-metrics-compliance
        args: [--compliance, --fail-on-severity, BLOCKER]
        files: \.(yml|yaml)$
        types: [file, yaml]

      # Check specific directory
      - id: ansible-metrics-compliance
        args: [--compliance, --fail-on-severity, HIGH, playbooks/]
        files: playbooks/.*\.(yml|yaml)$
```

### Custom Pre-commit Hook

Create a custom pre-commit hook in `.git/hooks/pre-commit`:

```bash
#!/bin/bash

# Install ansiblemetrics if not available
if ! command -v ansible-metrics &> /dev/null; then
    pip install ansiblemetrics
fi

# Check all staged YAML files
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM | grep -E '\.(yml|yaml)$')

if [ -n "$STAGED_FILES" ]; then
    echo "Running ansiblemetrics compliance check on staged files..."
    
    # Check each staged file
    for file in $STAGED_FILES; do
        if ! ansible-metrics --compliance --fail-on-severity BLOCKER "$file" > /dev/null 2>&1; then
            echo "❌ Compliance check failed for: $file"
            ansible-metrics --compliance "$file"
            exit 1
        fi
    done
    
    echo "✅ All staged files passed compliance check"
fi

exit 0
```

Make it executable:
```bash
chmod +x .git/hooks/pre-commit
```

---

## 🤖 GitHub Actions

### Basic Workflow

```yaml
name: Ansible Compliance Check

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  compliance:
    name: Compliance Check
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
        
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
          
      - name: Install ansiblemetrics
        run: pip install ansiblemetrics
        
      - name: Run compliance check
        run: |
          ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/
```

### Advanced Workflow with Reporting

```yaml
name: Ansible Quality Gate

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  quality-gate:
    name: Quality Gate
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
        
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
          
      - name: Install ansiblemetrics
        run: pip install ansiblemetrics
        
      - name: Run full compliance check
        id: compliance
        run: |
          # Create reports directory
          mkdir -p reports
          
          # Run compliance check with JSON output
          ansible-metrics --compliance playbooks/ --dest reports/compliance.json --output
          
          # Run readability check
          ansible-metrics --omit-zero-metrics playbooks/ --dest reports/readability.json --output
          
          # Check for BLOCKER issues
          if ansible-metrics --compliance --compliance-category deprecation --fail-on-violation playbooks/; then
            echo "✅ No BLOCKER compliance issues found"
          else
            echo "❌ BLOCKER compliance issues found"
            exit 1
          fi
          
      - name: Upload reports
        uses: actions/upload-artifact@v3
        if: always()
        with:
          name: ansible-metrics-reports
          path: reports/
          
      - name: Comment on PR
        if: github.event_name == 'pull_request'
        uses: actions/github-script@v6
        with:
          script: |
            const fs = require('fs');
            const compliance = JSON.parse(fs.readFileSync('reports/compliance.json', 'utf8'));
            
            const violations = compliance.compliance_summary?.violations || [];
            if (violations.length > 0) {
              let comment = '## ⚠️ Ansible Compliance Issues Found\n\n';
              comment += '| Metric | Count | Severity | Remediation |\n';
              comment += '|--------|-------|----------|-------------|\n';
              
              violations.forEach(v => {
                comment += `| \`${v.metric}\` | ${v.count} | ${v.severity} | ${v.remediation} |\n`;
              });
              
              comment += '\nPlease fix these issues before merging.';
              
              await github.rest.issues.createComment({
                issue_number: context.issue.number,
                owner: context.repo.owner,
                repo: context.repo.repo,
                body: comment
              });
            }
```

### Matrix Testing with Multiple Ansible Versions

```yaml
name: Ansible Matrix Test

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    name: Test with Ansible ${{ matrix.ansible-version }}
    runs-on: ubuntu-latest
    strategy:
      matrix:
        ansible-version: ['2.14', '2.15', '2.16']
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
        
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
          
      - name: Install Ansible
        run: pip install ansible==${{ matrix.ansible-version }}.*
        
      - name: Install ansiblemetrics
        run: pip install ansiblemetrics
        
      - name: Run compliance check
        run: |
          ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/
```

---

## 🐙 GitLab CI/CD

### Basic Pipeline

```yaml
stages:
  - compliance

compliance:
  stage: compliance
  image: python:3.10
  
  before_script:
    - pip install ansiblemetrics
    
  script:
    - ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/
    
  artifacts:
    when: always
    paths:
      - compliance-report.json
    reports:
      dotenv: compliance-results.env
```

### Advanced Pipeline with Multiple Checks

```yaml
stages:
  - compliance
  - quality

variables:
  ANSIBLEMETRICS_VERSION: "0.7.0"

compliance-check:
  stage: compliance
  image: python:3.10
  
  before_script:
    - pip install ansiblemetrics==$ANSIBLEMETRICS_VERSION
    
  script:
    - echo "Running compliance check..."
    - ansible-metrics --compliance playbooks/ --dest compliance-report.json --output
    - ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/
    
  artifacts:
    paths:
      - compliance-report.json
    expire_in: 1 week

readability-check:
  stage: quality
  image: python:3.10
  
  before_script:
    - pip install ansiblemetrics==$ANSIBLEMETRICS_VERSION
    
  script:
    - echo "Running readability check..."
    - ansible-metrics --omit-zero-metrics playbooks/ --dest readability-report.json --output
    
    # Fail if readability score is too high
    - python -c "
        import json
        with open('readability-report.json') as f:
            data = json.load(f)
        if data.get('readability_score', 0) > 80:
            print('Readability score too high!')
            exit(1)
      "
    
  artifacts:
    paths:
      - readability-report.json
    expire_in: 1 week
```

---

## 🏗️ Jenkins Integration

### Freestyle Job

1. Add a build step: "Execute shell"
2. Enter the following script:

```bash
#!/bin/bash

# Install ansiblemetrics
pip install ansiblemetrics

# Run compliance check
ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/
```

### Pipeline Job

```groovy
pipeline {
    agent any
    
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        
        stage('Install') {
            steps {
                sh 'pip install ansiblemetrics'
            }
        }
        
        stage('Compliance Check') {
            steps {
                sh 'ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/'
            }
        }
        
        stage('Readability Check') {
            steps {
                sh 'ansible-metrics --omit-zero-metrics playbooks/ --dest reports/readability.json'
                
                script {
                    def report = readJSON file: 'reports/readability.json'
                    if (report.readability_score > 80) {
                        error "Readability score too high: ${report.readability_score}"
                    }
                }
            }
        }
    }
    
    post {
        always {
            archiveArtifacts artifacts: 'reports/**/*.json', fingerprint: true
        }
    }
}
```

### Jenkins Shared Library

Create a shared library for reusable compliance checking:

```groovy
// vars/ansibleCompliance.groovy
def call(Map config = [:]) {
    def defaults = [
        severity: 'BLOCKER',
        category: 'all',
        failOnViolation: true,
        outputFile: null
    ]
    
    config = defaults + config
    
    def command = "ansible-metrics --compliance"
    
    if (config.category != 'all') {
        command += " --compliance-category ${config.category}"
    }
    
    if (config.failOnViolation) {
        command += " --fail-on-severity ${config.severity}"
    }
    
    if (config.outputFile) {
        command += " --dest ${config.outputFile} --output"
    }
    
    command += " ${config.path || 'playbooks/'}"
    
    sh command
}
```

Use it in your pipeline:
```groovy
@Library('ansible-libs') _

pipeline {
    agent any
    
    stages {
        stage('Compliance') {
            steps {
                ansibleCompliance(
                    severity: 'BLOCKER',
                    path: 'playbooks/',
                    outputFile: 'reports/compliance.json'
                )
            }
        }
    }
}
```

---

## 🔍 Integration with ansible-lint

ansiblemetrics and ansible-lint complement each other:
- **ansible-lint**: Focuses on style, syntax, and best practices
- **ansiblemetrics**: Focuses on complexity, deprecation, and compliance

### Combined CI/CD Check

```yaml
# GitHub Actions example
- name: Install tools
  run: |
    pip install ansiblemetrics ansible-lint

- name: Run ansible-lint
  run: |
    ansible-lint playbooks/ --parseable-severity=error

- name: Run ansiblemetrics compliance
  run: |
    ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/
```

### Custom Script Combining Both

```python
#!/usr/bin/env python3
"""Combined Ansible quality checker."""

import subprocess
import sys
import json
from pathlib import Path

def run_command(cmd, description):
    """Run a command and print results."""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {' '.join(cmd)}")
    print('='*60)
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    return result.returncode == 0

def main():
    # Parse arguments
    path = sys.argv[1] if len(sys.argv) > 1 else 'playbooks/'
    
    # Run ansible-lint
    lint_success = run_command(
        ['ansible-lint', path, '--parseable-severity=error'],
        'ansible-lint'
    )
    
    # Run ansiblemetrics compliance
    compliance_success = run_command(
        ['ansible-metrics', '--compliance', '--fail-on-severity', 'BLOCKER', path],
        'ansiblemetrics compliance'
    )
    
    # Run ansiblemetrics readability
    readability_success = run_command(
        ['ansible-metrics', '--omit-zero-metrics', path],
        'ansiblemetrics readability'
    )
    
    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print('='*60)
    print(f"ansible-lint: {'✅ PASS' if lint_success else '❌ FAIL'}")
    print(f"compliance: {'✅ PASS' if compliance_success else '❌ FAIL'}")
    print(f"readability: {'✅ PASS' if readability_success else '❌ FAIL'}")
    
    if not (lint_success and compliance_success and readability_success):
        sys.exit(1)

if __name__ == '__main__':
    main()
```

---

## 🧪 Integration with Molecule

Molecule is a testing framework for Ansible roles. You can integrate ansiblemetrics into your Molecule tests.

### Custom Molecule Verifier

Create a custom verifier in your role's `molecule/default/verify.yml`:

```yaml
---
- name: Verify
  hosts: all
  tasks:
    - name: Install ansiblemetrics
      pip:
        name: ansiblemetrics
        state: present
      become: yes
      run_once: yes
      delegate_to: localhost
      
    - name: Run compliance check on role
      command: >
        ansible-metrics --compliance --fail-on-severity BLOCKER {{ lookup('env', 'MOLECULE_SCENARIO_DIRECTORY') }}/../
      register: compliance_result
      ignore_errors: yes
      changed_when: false
      run_once: yes
      delegate_to: localhost
      
    - name: Fail if compliance check failed
      fail:
        msg: "Compliance check failed: {{ compliance_result.stderr }}"
      when: compliance_result.rc != 0
      run_once: yes
      delegate_to: localhost
```

### Molecule with Compliance in CI

```yaml
# GitHub Actions with Molecule and ansiblemetrics
- name: Install dependencies
  run: |
    pip install ansible molecule ansiblemetrics
    
- name: Run Molecule tests
  run: |
    cd roles/my_role
    molecule test
    
- name: Run compliance check
  run: |
    ansible-metrics --compliance --fail-on-severity BLOCKER roles/
```

---

## 🔗 Integration with Other Tools

### Integration with pre-commit (with ansible-lint)

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/ansible/ansible-lint
    rev: stable
    hooks:
      - id: ansible-lint
        files: \.(yml|yaml)$
        types: [file, yaml]
        args: [--parseable-severity=error]

  - repo: https://github.com/radon-h2020/radon-ansible-metrics
    rev: v0.7.0
    hooks:
      - id: ansible-metrics-compliance
        args: [--compliance, --fail-on-severity, BLOCKER]
        files: \.(yml|yaml)$
        types: [file, yaml]
```

### Integration with Tox

```ini
# tox.ini
[tox]
envlist = py310,compliance

[testenv]
deps =
    pytest
    ansible
    ansible-lint
    ansiblemetrics

commands =
    pytest tests/

[testenv:compliance]
deps =
    ansiblemetrics

commands =
    ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/
```

### Integration with Makefile

```makefile
# Makefile
.PHONY: test lint compliance all

PYTHON ?= python3
PIP ?= pip3

install:
	$(PIP) install -r requirements.txt
	$(PIP) install ansible-lint ansiblemetrics

lint:
	ansible-lint playbooks/ --parseable-severity=error

compliance:
	ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/

readability:
	ansible-metrics --omit-zero-metrics playbooks/ --dest reports/readability.json

all: lint compliance readability

.PHONY: install lint compliance readability all
```

---

## 🐍 Python API Integration

### Basic Usage

```python
from ansiblemetrics.metrics_extractor import extract_compliance, extract_all

# Load playbook
with open('playbook.yml') as f:
    script = f.read()

# Get compliance metrics
compliance = extract_compliance(script)
print(f"Compliance: {compliance}")

# Get all metrics
all_metrics = extract_all(script)
print(f"All metrics: {all_metrics}")
```

### Custom Compliance Checker

```python
from ansiblemetrics.metrics_extractor import extract_compliance

def check_compliance(script, severity_threshold='BLOCKER'):
    """Check compliance and return results."""
    compliance = extract_compliance(script)
    
    # Define severity hierarchy
    severity_order = {
        'BLOCKER': 0,
        'HIGH': 1,
        'MEDIUM': 2,
        'LOW': 3
    }
    
    # Define metric severities
    metric_severities = {
        'num_injected_fact_access': 'BLOCKER',
        'num_bare_include': 'BLOCKER',
        'num_sudo_keywords': 'BLOCKER',
        'num_state_latest': 'HIGH',
        'num_unquoted_modes': 'HIGH',
        'num_inline_service_restarts': 'HIGH',
        'num_business_logic_in_playbooks': 'HIGH',
        'num_blanket_ignore_errors': 'HIGH'
    }
    
    # Check for violations
    violations = []
    for metric, count in compliance.items():
        if count > 0:
            severity = metric_severities.get(metric, 'MEDIUM')
            if severity_order.get(severity, 2) <= severity_order.get(severity_threshold, 2):
                violations.append({
                    'metric': metric,
                    'count': count,
                    'severity': severity
                })
    
    return {
        'passed': len(violations) == 0,
        'violations': violations,
        'compliance': compliance
    }

# Usage
with open('playbook.yml') as f:
    script = f.read()

result = check_compliance(script, severity_threshold='BLOCKER')
if not result['passed']:
    print(f"Compliance check failed with {len(result['violations'])} violations")
    for v in result['violations']:
        print(f"  - {v['metric']}: {v['count']} ({v['severity']})")
```

### Integration with Flask/Django

```python
from flask import Flask, request, jsonify
from ansiblemetrics.metrics_extractor import extract_compliance

app = Flask(__name__)

@app.route('/api/compliance', methods=['POST'])
def check_compliance():
    """API endpoint for compliance checking."""
    data = request.get_json()
    script = data.get('playbook', '')
    severity = data.get('severity', 'BLOCKER')
    
    compliance = extract_compliance(script)
    
    # Add summary
    violations = {k: v for k, v in compliance.items() if v > 0}
    
    return jsonify({
        'compliance': compliance,
        'violations': violations,
        'total_violations': len(violations),
        'passed': len(violations) == 0
    })

if __name__ == '__main__':
    app.run(debug=True)
```

---

## 🛠️ Custom Integration

### Custom Metric Aggregator

```python
from ansiblemetrics.metrics_extractor import extract_compliance, extract_all
import json
from pathlib import Path

def aggregate_metrics(directory):
    """Aggregate metrics across all playbooks in a directory."""
    results = {
        'files': {},
        'total_compliance': {},
        'total_readability': {}
    }
    
    for yaml_file in Path(directory).rglob('*.yml'):
        if yaml_file.is_file():
            script = yaml_file.read_text()
            
            # Get compliance metrics
            compliance = extract_compliance(script)
            results['files'][str(yaml_file)] = {
                'compliance': compliance
            }
            
            # Aggregate compliance
            for metric, count in compliance.items():
                results['total_compliance'][metric] = results['total_compliance'].get(metric, 0) + count
    
    return results

# Usage
results = aggregate_metrics('playbooks/')
with open('metrics-report.json', 'w') as f:
    json.dump(results, f, indent=2)
```

### Custom HTML Report Generator

```python
from ansiblemetrics.metrics_extractor import extract_compliance
import json
from pathlib import Path

def generate_html_report(directory, output_file='report.html'):
    """Generate HTML report for all playbooks."""
    
    # Collect data
    files_data = []
    for yaml_file in Path(directory).rglob('*.yml'):
        if yaml_file.is_file():
            script = yaml_file.read_text()
            compliance = extract_compliance(script)
            
            violations = {k: v for k, v in compliance.items() if v > 0}
            
            files_data.append({
                'file': str(yaml_file),
                'compliance': compliance,
                'violations': violations,
                'total_violations': len(violations)
            })
    
    # Generate HTML
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Ansible Compliance Report</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            h1 { color: #333; }
            .summary { background: #f5f5f5; padding: 15px; margin-bottom: 20px; border-radius: 5px; }
            .file { margin-bottom: 30px; border: 1px solid #ddd; padding: 15px; border-radius: 5px; }
            .violation { color: #d32f2f; margin-left: 20px; }
            .passed { color: #388e3c; }
            .severity-blocker { color: #d32f2f; font-weight: bold; }
            .severity-high { color: #f57c00; font-weight: bold; }
            table { border-collapse: collapse; width: 100%; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #f5f5f5; }
        </style>
    </head>
    <body>
        <h1>Ansible Compliance Report</h1>
        
        <div class="summary">
            <h2>Summary</h2>
            <p>Total files checked: {total_files}</p>
            <p>Total violations: {total_violations}</p>
        </div>
        
        <h2>File Details</h2>
        {file_details}
    </body>
    </html>
    """
    
    # Calculate totals
    total_files = len(files_data)
    total_violations = sum(f['total_violations'] for f in files_data)
    
    # Generate file details
    file_details = ''
    for file_data in files_data:
        file_details += f'<div class="file"><h3>{file_data["file"]}</h3>'
        
        if file_data['total_violations'] == 0:
            file_details += '<p class="passed">✅ No violations found</p>'
        else:
            file_details += f'<p class="violation">❌ {file_data["total_violations"]} violations found</p>'
            file_details += '<table><tr><th>Metric</th><th>Count</th><th>Severity</th><th>Remediation</th></tr>'
            
            # Define remediation guidance
            remediation = {
                'num_injected_fact_access': 'Use ansible_facts[\'fact_name\']',
                'num_bare_include': 'Use FQCN imports',
                'num_sudo_keywords': 'Use become: and become_user:',
                'num_state_latest': 'Pin package versions',
                'num_unquoted_modes': 'Quote file modes',
                'num_inline_service_restarts': 'Move to handlers',
                'num_business_logic_in_playbooks': 'Move logic to roles',
                'num_blanket_ignore_errors': 'Use failed_when: or block/rescue'
            }
            
            severity_map = {
                'num_injected_fact_access': 'BLOCKER',
                'num_bare_include': 'BLOCKER',
                'num_sudo_keywords': 'BLOCKER',
                'num_state_latest': 'HIGH',
                'num_unquoted_modes': 'HIGH',
                'num_inline_service_restarts': 'HIGH',
                'num_business_logic_in_playbooks': 'HIGH',
                'num_blanket_ignore_errors': 'HIGH'
            }
            
            for metric, count in file_data['violations'].items():
                severity = severity_map.get(metric, 'MEDIUM')
                severity_class = f'severity-{severity.lower()}'
                file_details += f'<tr><td>{metric}</td><td>{count}</td><td class="{severity_class}">{severity}</td><td>{remediation.get(metric, "")}</td></tr>'
            
            file_details += '</table>'
        
        file_details += '</div>'
    
    # Write HTML
    html = html.format(
        total_files=total_files,
        total_violations=total_violations,
        file_details=file_details
    )
    
    Path(output_file).write_text(html)
    print(f"Report generated: {output_file}")

# Usage
generate_html_report('playbooks/', 'compliance-report.html')
```

---

## ❓ FAQ

### Q: Can I integrate ansiblemetrics with my existing CI/CD?

**A:** Yes! ansiblemetrics can be integrated with any CI/CD system that can run shell commands. See the examples above for GitHub Actions, GitLab CI/CD, and Jenkins.

### Q: How do I handle false positives?

**A:** You can:
1. Use `--compliance-category` to filter specific categories
2. Use `--fail-on-severity` to control which severity levels cause failures
3. Review the violations manually and adjust your playbooks
4. Report false positives to the ansiblemetrics project

### Q: Can I customize the severity levels?

**A:** Currently, severity levels are hardcoded. You can filter by category or severity threshold, but cannot customize individual metric severities.

### Q: How do I run compliance checks on a subset of playbooks?

**A:** Use file path arguments:
```bash
# Single file
ansible-metrics --compliance playbook.yml

# Directory
ansible-metrics --compliance playbooks/web/

# Multiple files
ansible-metrics --compliance playbook1.yml playbook2.yml
```

### Q: Can I get JSON output for integration with other tools?

**A:** Yes! Use the `--dest` flag to save JSON output:
```bash
ansible-metrics --compliance playbooks/ --dest compliance.json
```

### Q: How do I exclude certain files from compliance checks?

**A:** You can use shell globbing or find to exclude files:
```bash
# Exclude test files
find playbooks/ -name "*.yml" ! -path "*/tests/*" -exec ansible-metrics --compliance {} \;

# Or use a script
for file in $(find playbooks/ -name "*.yml" ! -path "*/tests/*"); do
    ansible-metrics --compliance "$file"
done
```

### Q: Can I run compliance checks in parallel?

**A:** Yes! Use GNU parallel or xargs:
```bash
# Using GNU parallel
find playbooks/ -name "*.yml" | parallel -j 4 ansible-metrics --compliance {}

# Using xargs
find playbooks/ -name "*.yml" | xargs -P 4 -I {} ansible-metrics --compliance {}
```

---

## 📚 Related Documentation

- [README.md](README.md) - Main documentation
- [COMPLIANCE.md](COMPLIANCE.md) - Compliance metrics guide
- [EXAMPLES.md](EXAMPLES.md) - Real-world examples
- [NEW_METRICS_PROPOSAL.md](NEW_METRICS_PROPOSAL.md) - Original proposal
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Implementation details

---

## 🎯 Summary

ansiblemetrics can be integrated into:
- ✅ **CI/CD pipelines** (GitHub Actions, GitLab CI/CD, Jenkins)
- ✅ **Pre-commit hooks** for local development
- ✅ **Other Ansible tools** (ansible-lint, Molecule)
- ✅ **Custom scripts** and workflows
- ✅ **Python applications** via the API

Start integrating ansiblemetrics into your workflow today to catch issues early and enforce best practices!
