# Real-World Usage Examples

**Version:** 1.0.0  
**Last Updated:** 2024-12-03  
**Status:** Active  

---

## 📋 Table of Contents

1. [Quick Start Examples](#-quick-start-examples)
2. [Compliance Checking Examples](#-compliance-checking-examples)
3. [Readability Analysis Examples](#-readability-analysis-examples)
4. [CI/CD Pipeline Examples](#-cicd-pipeline-examples)
5. [Integration Examples](#-integration-examples)
6. [Advanced Usage Examples](#-advanced-usage-examples)
7. [Troubleshooting Examples](#-troubleshooting-examples)

---

## 🚀 Quick Start Examples

### Basic Usage

```bash
# Check a single playbook
ansible-metrics playbook.yml

# Check all playbooks in a directory
ansible-metrics playbooks/

# Check multiple specific files
ansible-metrics playbook1.yml playbook2.yml playbook3.yml
```

### Output Formats

```bash
# Default output (console)
ansible-metrics playbook.yml

# JSON output
ansible-metrics playbook.yml --output

# Save to file
ansible-metrics playbook.yml --dest metrics.json

# Pretty JSON output
ansible-metrics playbook.yml --output | jq .
```

### Omitting Zero Metrics

```bash
# Show only metrics with non-zero values
ansible-metrics --omit-zero-metrics playbook.yml

# Save non-zero metrics to file
ansible-metrics --omit-zero-metrics playbooks/ --dest metrics.json
```

---

## 🔍 Compliance Checking Examples

### Basic Compliance Check

```bash
# Run compliance check on a playbook
ansible-metrics --compliance playbook.yml

# Run compliance check on all playbooks
ansible-metrics --compliance playbooks/
```

### Compliance with Severity Filtering

```bash
# Fail only on BLOCKER severity violations
ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/

# Fail on BLOCKER and HIGH severity violations
ansible-metrics --compliance --fail-on-severity HIGH playbooks/

# Fail on any violation (MEDIUM and above)
ansible-metrics --compliance --fail-on-violation playbooks/
```

### Compliance by Category

```bash
# Check only deprecation metrics
ansible-metrics --compliance --compliance-category deprecation playbooks/

# Check only best practices metrics
ansible-metrics --compliance --compliance-category best_practices playbooks/

# Check all categories (default)
ansible-metrics --compliance playbooks/
```

### Compliance with JSON Output

```bash
# Get compliance results as JSON
ansible-metrics --compliance playbooks/ --output

# Save compliance results to file
ansible-metrics --compliance playbooks/ --dest compliance.json

# Pretty print compliance JSON
ansible-metrics --compliance playbooks/ --output | jq .
```

### Example Compliance Output

```json
{
  "compliance_summary": {
    "total_violations": 5,
    "violations": [
      {
        "metric": "num_injected_fact_access",
        "count": 2,
        "severity": "BLOCKER",
        "category": "deprecation",
        "remediation": "Use ansible_facts['fact_name'] instead of fact_name directly",
        "affected_files": ["playbooks/web.yml"]
      },
      {
        "metric": "num_bare_include",
        "count": 1,
        "severity": "BLOCKER",
        "category": "deprecation",
        "remediation": "Use FQCN imports (e.g., community.general.include) instead of bare include",
        "affected_files": ["playbooks/db.yml"]
      },
      {
        "metric": "num_state_latest",
        "count": 2,
        "severity": "HIGH",
        "category": "best_practices",
        "remediation": "Pin package versions instead of using 'latest'",
        "affected_files": ["playbooks/web.yml"]
      }
    ]
  },
  "compliance_metrics": {
    "num_injected_fact_access": 2,
    "num_bare_include": 1,
    "num_sudo_keywords": 0,
    "num_state_latest": 2,
    "num_unquoted_modes": 0,
    "num_inline_service_restarts": 0,
    "num_business_logic_in_playbooks": 0,
    "num_blanket_ignore_errors": 0
  }
}
```

### Real-World Compliance Check

```bash
# Check all production playbooks for BLOCKER violations
ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/production/

# Check development playbooks with all categories
ansible-metrics --compliance playbooks/development/ --dest dev-compliance.json

# Check specific role for compliance
ansible-metrics --compliance roles/nginx/
```

---

## 📊 Readability Analysis Examples

### Basic Readability Check

```bash
# Get readability metrics
ansible-metrics playbook.yml

# Get readability metrics with zero values omitted
ansible-metrics --omit-zero-metrics playbook.yml
```

### Readability Score Interpretation

```bash
# Check readability score
ansible-metrics playbook.yml --output | jq '.readability_score'

# Check if readability score is acceptable (< 80)
ansible-metrics playbook.yml --output | jq '.readability_score < 80'
```

### Example Readability Output

```json
{
  "readability_score": 72.5,
  "maintainability_index": 65.3,
  "cyclomatic_complexity": 15,
  "halstead_metrics": {
    "volume": 1250,
    "difficulty": 12.5,
    "effort": 15625
  },
  "line_counts": {
    "total_lines": 250,
    "code_lines": 180,
    "comment_lines": 45,
    "blank_lines": 25
  },
  "complexity_metrics": {
    "num_tasks": 25,
    "num_handlers": 5,
    "num_roles": 3,
    "num_includes": 8,
    "num_variables": 45,
    "num_templates": 2
  }
}
```

### Comparing Multiple Playbooks

```bash
# Create a comparison script
cat > compare-readability.sh << 'SCRIPT'
#!/bin/bash

echo "Comparing readability scores..."
echo "================================"

for playbook in playbooks/*.yml; do
    score=$(ansible-metrics "$playbook" --output | jq -r '.readability_score')
    echo "$playbook: $score"
done

# Sort by score (lower is better)
echo ""
echo "Sorted by readability (lower is better):"
echo "=========================================="
for playbook in playbooks/*.yml; do
    score=$(ansible-metrics "$playbook" --output | jq -r '.readability_score')
    echo "$score $playbook"
done | sort -n
SCRIPT

chmod +x compare-readability.sh
./compare-readability.sh
```

---

## 🏗️ CI/CD Pipeline Examples

### GitHub Actions - Basic Compliance Gate

```yaml
# .github/workflows/ansible-compliance.yml
name: Ansible Compliance Gate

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

### GitHub Actions - Full Quality Gate

```yaml
# .github/workflows/ansible-quality.yml
name: Ansible Quality Gate

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  quality:
    name: Quality Gate
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
        
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
          
      - name: Install dependencies
        run: |
          pip install ansiblemetrics ansible-lint
          
      - name: Run ansible-lint
        run: |
          ansible-lint playbooks/ --parseable-severity=error
          
      - name: Run compliance check
        run: |
          ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/
          
      - name: Run readability check
        run: |
          # Fail if any playbook has readability score > 80
          for playbook in playbooks/*.yml; do
            score=$(ansible-metrics "$playbook" --output | jq -r '.readability_score')
            if (( $(echo "$score > 80" | bc -l) )); then
              echo "Readability score too high for $playbook: $score"
              exit 1
            fi
          done
```

### GitLab CI/CD - Compliance Pipeline

```yaml
# .gitlab-ci.yml
stages:
  - compliance

compliance:
  stage: compliance
  image: python:3.10
  
  before_script:
    - pip install ansiblemetrics
    
  script:
    - echo "Running compliance check..."
    - ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/
    
  artifacts:
    when: always
    paths:
      - compliance-report.json
    expire_in: 1 week
```

### Jenkins - Compliance Job

```groovy
// Jenkinsfile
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

---

## 🔗 Integration Examples

### Integration with ansible-lint

```bash
# Run both ansible-lint and ansiblemetrics
ansible-lint playbooks/ --parseable-severity=error && \
ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/

# Or in a script
cat > check-quality.sh << 'SCRIPT'
#!/bin/bash

echo "Running ansible-lint..."
ansible-lint playbooks/ --parseable-severity=error
LINT_RESULT=$?

echo "Running ansiblemetrics compliance..."
ansible-metrics --compliance --fail-on-severity BLOCKER playbooks/
METRICS_RESULT=$?

if [ $LINT_RESULT -ne 0 ] || [ $METRICS_RESULT -ne 0 ]; then
    echo "Quality check failed!"
    exit 1
fi

echo "All quality checks passed!"
SCRIPT

chmod +x check-quality.sh
./check-quality.sh
```

### Integration with Molecule

```yaml
# molecule/default/verify.yml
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
      
    - name: Run compliance check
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

### Integration with pre-commit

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

---

## 🎯 Advanced Usage Examples

### Batch Processing Multiple Playbooks

```bash
# Process all playbooks in a directory
find playbooks/ -name "*.yml" -exec ansible-metrics --compliance {} \;

# Process and save results for each playbook
for playbook in playbooks/*.yml; do
    output_file="reports/$(basename $playbook .yml)-compliance.json"
    ansible-metrics --compliance "$playbook" --dest "$output_file"
done
```

### Parallel Processing

```bash
# Using GNU parallel
find playbooks/ -name "*.yml" | parallel -j 4 ansible-metrics --compliance {}

# Using xargs
find playbooks/ -name "*.yml" | xargs -P 4 -I {} ansible-metrics --compliance {}

# Process in parallel and aggregate results
find playbooks/ -name "*.yml" | parallel -j 4 ansible-metrics --compliance --output {} | jq -s 'add'
```

### Custom Severity Thresholds

```bash
# Create a script with custom thresholds
cat > check-compliance.sh << 'SCRIPT'
#!/bin/bash

# Define custom thresholds
BLOCKER_THRESHOLD=0
HIGH_THRESHOLD=5
MEDIUM_THRESHOLD=10

# Run compliance check
output=$(ansible-metrics --compliance playbooks/ --output)

# Extract violation counts
blocker_count=$(echo "$output" | jq '.compliance_summary.violations | map(select(.severity == "BLOCKER")) | length')
high_count=$(echo "$output" | jq '.compliance_summary.violations | map(select(.severity == "HIGH")) | length')
medium_count=$(echo "$output" | jq '.compliance_summary.violations | map(select(.severity == "MEDIUM")) | length')

# Check thresholds
echo "BLOCKER violations: $blocker_count (threshold: $BLOCKER_THRESHOLD)"
echo "HIGH violations: $high_count (threshold: $HIGH_THRESHOLD)"
echo "MEDIUM violations: $medium_count (threshold: $MEDIUM_THRESHOLD)"

if [ "$blocker_count" -gt "$BLOCKER_THRESHOLD" ]; then
    echo "❌ BLOCKER threshold exceeded"
    exit 1
fi

if [ "$high_count" -gt "$HIGH_THRESHOLD" ]; then
    echo "⚠️ HIGH threshold exceeded"
    exit 1
fi

if [ "$medium_count" -gt "$MEDIUM_THRESHOLD" ]; then
    echo "⚠️ MEDIUM threshold exceeded"
    exit 1
fi

echo "✅ All thresholds passed"
SCRIPT

chmod +x check-compliance.sh
./check-compliance.sh
```

### Generating HTML Reports

```bash
# Generate HTML report from JSON
cat > generate-report.py << 'SCRIPT'
#!/usr/bin/env python3
import json
from pathlib import Path

def generate_html_report(json_file, output_file):
    with open(json_file) as f:
        data = json.load(f)
    
    violations = data.get('compliance_summary', {}).get('violations', [])
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Ansible Compliance Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .violation {{ margin: 10px 0; padding: 10px; border-left: 4px solid #d32f2f; background: #ffebee; }}
            .severity-blocker {{ color: #d32f2f; }}
            .severity-high {{ color: #f57c00; }}
            .severity-medium {{ color: #fbc02d; }}
        </style>
    </head>
    <body>
        <h1>Ansible Compliance Report</h1>
        <p>Total violations: {len(violations)}</p>
        
        <h2>Violations</h2>
        {''.join(f'<div class="violation"><strong>{v["metric"]}</strong> ({v["severity"]}): {v["count"]} occurrences<br>{v["remediation"]}</div>' for v in violations)}
    </body>
    </html>
    """
    
    Path(output_file).write_text(html)
    print(f"Report generated: {output_file}")

if __name__ == '__main__':
    import sys
    generate_html_report(sys.argv[1], sys.argv[2])
SCRIPT

chmod +x generate-report.py
ansible-metrics --compliance playbooks/ --dest compliance.json
./generate-report.py compliance.json report.html
```

### Monitoring Compliance Over Time

```bash
# Create a compliance tracking script
cat > track-compliance.sh << 'SCRIPT'
#!/bin/bash

DATE=$(date +%Y-%m-%d)
REPORT_DIR="compliance-reports"

mkdir -p "$REPORT_DIR"

# Run compliance check
ansible-metrics --compliance playbooks/ --dest "$REPORT_DIR/$DATE.json"

# Extract summary
TOTAL_VIOLATIONS=$(jq '.compliance_summary.total_violations' "$REPORT_DIR/$DATE.json")
BLOCKER_VIOLATIONS=$(jq '.compliance_summary.violations | map(select(.severity == "BLOCKER")) | length' "$REPORT_DIR/$DATE.json")

# Log to CSV
echo "$DATE,$TOTAL_VIOLATIONS,$BLOCKER_VIOLATIONS" >> "$REPORT_DIR/history.csv"

# Show current status
echo "Date: $DATE"
echo "Total violations: $TOTAL_VIOLATIONS"
echo "BLOCKER violations: $BLOCKER_VIOLATIONS"

# Show trend
echo ""
echo "Last 5 days:"
tail -5 "$REPORT_DIR/history.csv"
SCRIPT

chmod +x track-compliance.sh
./track-compliance.sh
```

---

## 🐛 Troubleshooting Examples

### Debugging Compliance Issues

```bash
# Get detailed compliance output
ansible-metrics --compliance playbook.yml --output | jq .

# Check specific metric
ansible-metrics --compliance playbook.yml --output | jq '.compliance_metrics.num_injected_fact_access'

# List all violations with details
ansible-metrics --compliance playbook.yml --output | jq '.compliance_summary.violations[] | {metric, count, severity, remediation}'
```

### Finding Problematic Files

```bash
# Find files with BLOCKER violations
for playbook in playbooks/*.yml; do
    violations=$(ansible-metrics --compliance "$playbook" --output | jq '.compliance_summary.violations | map(select(.severity == "BLOCKER")) | length')
    if [ "$violations" -gt 0 ]; then
        echo "$playbook has BLOCKER violations"
    fi
done

# Find files with specific metric violations
for playbook in playbooks/*.yml; do
    count=$(ansible-metrics --compliance "$playbook" --output | jq '.compliance_metrics.num_injected_fact_access')
    if [ "$count" -gt 0 ]; then
        echo "$playbook has injected fact access: $count"
    fi
done
```

### Validating Fixes

```bash
# Before fix
ansible-metrics --compliance playbook.yml --dest before.json

# After fix
ansible-metrics --compliance playbook.yml --dest after.json

# Compare results
diff before.json after.json

# Or use jq to compare
echo "Before: $(jq '.compliance_metrics.num_injected_fact_access' before.json) violations"
echo "After: $(jq '.compliance_metrics.num_injected_fact_access' after.json) violations"
```

### Checking Specific Categories

```bash
# Check only deprecation metrics
ansible-metrics --compliance --compliance-category deprecation playbooks/

# Check only best practices metrics
ansible-metrics --compliance --compliance-category best_practices playbooks/

# Check both categories separately
ansible-metrics --compliance --compliance-category deprecation playbooks/ --dest deprecation.json
ansible-metrics --compliance --compliance-category best_practices playbooks/ --dest best_practices.json
```

---

## 📚 Related Documentation

- [README.md](README.md) - Main documentation
- [COMPLIANCE.md](COMPLIANCE.md) - Compliance metrics guide
- [INTEGRATION.md](INTEGRATION.md) - Integration guide
- [NEW_METRICS_PROPOSAL.md](NEW_METRICS_PROPOSAL.md) - Original proposal
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Implementation details

---

## 🎯 Summary

This document provides practical examples for using ansiblemetrics in various scenarios:

- ✅ **Quick Start**: Basic usage and output formats
- ✅ **Compliance Checking**: Various compliance check scenarios
- ✅ **Readability Analysis**: Understanding and using readability metrics
- ✅ **CI/CD Integration**: GitHub Actions, GitLab CI/CD, Jenkins examples
- ✅ **Tool Integration**: ansible-lint, Molecule, pre-commit, Tox
- ✅ **Advanced Usage**: Batch processing, parallel processing, custom thresholds
- ✅ **Troubleshooting**: Debugging and validation examples

Use these examples as templates for your own workflows and integrations!
