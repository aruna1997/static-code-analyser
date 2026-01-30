# Zed - Static Code Analyzer

A Python CLI tool for static code analysis, detecting formatting, linting, import order, missing docstrings, and anti-pattern issues. Leverages standard tools like black, flake8, and isort for comprehensive analysis and fixing. Issues on the same line are grouped together for easier review and fixing.

## Features

- Detects coding issues: formatting (via black), linting (via flake8), import order (via isort), missing docstrings, anti-patterns
- Option to automatically fix fixable issues (formatting, import order, some linting)
- Support for custom rules via config file with exclusions and custom rules
- Integrates with pre-commit hooks
- Generates GitLab-compatible code quality reports for CI/CD integration

## Installation

Clone the repository and ensure Python 3.6+ is available. The tool uses standard libraries and can fall back to built-in checks if external tools (black, flake8, isort) are not installed.

```bash
git clone <repo>
cd zed-base
```

## Usage

```bash
python3 -m zed [options] paths...
```

### Options

- `paths`: Files or directories to analyze (supports glob patterns)
- `--fix`: Automatically fix issues where possible (shows proposed fixes first)
- `--dry-run`: Show what fixes would be applied without making changes
- `--config`: Path to custom rules config file (JSON)
- `--report-json`: Generate GitLab-compatible code quality report in JSON format
- `--format`: Output format (`default` for human-readable, `sarif` for SARIF format)

### Exit Codes

- 0: No issues found or dry-run completed
- 1: Issues found

## Examples

### Basic Analysis

Analyze a single file:

```bash
$ python3 -m zed myfile.py
myfile.py:1: Unused import: os; Imports not in alphabetical order
myfile.py:5: Missing docstring for function func
myfile.py:7: Use logging instead of print
```

### Analysis with Grouping

Notice how multiple issues on the same line are grouped:

```bash
$ python3 -m zed badfile.py
badfile.py:1: Line too long (over 79 characters); Trailing whitespace
badfile.py:3: Indentation not multiple of 4 spaces
```

### Dry Run

See what would be fixed without applying changes:

```bash
$ python3 -m zed myfile.py --dry-run
myfile.py:1: Unused import: os; Imports not in alphabetical order
myfile.py:5: Missing docstring for function func

Proposed fixes:
  myfile.py:1: Unused import: os; Imports not in alphabetical order

Dry run completed. No changes made.
```

### Automatic Fixing

Fix issues automatically (shows fixes first):

```bash
$ python3 -m zed myfile.py --fix
myfile.py:1: Unused import: os; Imports not in alphabetical order
myfile.py:5: Missing docstring for function func

Proposed fixes:
  myfile.py:1: Unused import: os; Imports not in alphabetical order
Applied fixes. Re-run to check.
```

### Custom Configuration

Use a custom config file for rules and exclusions:

```bash
$ python3 -m zed . --config custom_rules.json
```

### Generate Code Quality Report

For CI/CD integration:

```bash
$ python3 -m zed . --report-json code-quality-report.json
Code quality report generated: code-quality-report.json
```

### Generate SARIF Report

For IDE integration:

```bash
$ python3 -m zed . --format sarif > zed-results.sarif
```

Import the SARIF file into VSCode for highlighted issues.

## Configuration

Zed supports a comprehensive JSON configuration file. Example:

```json
{
  "$schema": "https://yourtool.com/schemas/v1/config.schema.json",
  "projectMetadata": {
    "name": "MyProject",
    "version": "1.0.0",
    "complianceLevel": "Standard"
  },
  "engineSettings": {
    "exclude": [
      "**/node_modules/*",
      "**/__pycache__/*",
      "tests/mocks/**",
      "dist/",
      "build/",
      "venv/*"
    ]
  },
  "ruleGroups": {
    "security": {
      "enabled": true,
      "level": "error"
    }
  },
  "customRules": [
    {
      "id": "CUST-001",
      "name": "NoUnsafeSubprocess",
      "description": "Prevents command injection by disabling shell execution in subprocesses.",
      "severity": "critical",
      "match": {
        "type": "CallExpression",
        "function": "subprocess.call",
        "argumentMatch": "shell=True"
      }
    },
    {
      "id": "CUST-002",
      "name": "UseLoggingInsteadOfPrint",
      "description": "Standardizes output to use the system logger for better observability.",
      "severity": "medium",
      "match": {
        "type": "CallExpression",
        "function": "print"
      }
    }
  ]
}
```

### Configuration Options

- `engineSettings.exclude`: Array of glob patterns for files/directories to exclude
- `customRules`: Array of custom rules with `match` objects for detection

## Pre-commit Hook Integration

Integrate with Git pre-commit hooks for automatic analysis on commits:

```bash
cp zed/hooks/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

The hook will analyze staged Python files and prevent commits if issues are found.

## IDE Integration

### Visual Studio Code

Zed can be integrated with VSCode to show highlighted issues directly in the editor using SARIF format, which VSCode natively supports.

#### Using SARIF Import

1. Run Zed with SARIF output:

```bash
python3 -m zed . --format sarif > zed-results.sarif
```

2. In VSCode, open the Command Palette (Ctrl+Shift+P) and select **SARIF: Show Panel**.

3. Click **Import SARIF** and select `zed-results.sarif`.

4. Issues will appear in the **Problems** panel with file and line highlighting.

#### Automated Integration with Tasks

Configure VSCode to run Zed automatically:

1. Create `.vscode/tasks.json` in your project:

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Run Zed Analyzer",
      "type": "shell",
      "command": "python3",
      "args": ["-m", "zed", ".", "--format", "sarif"],
      "group": "build",
      "presentation": {
        "echo": true,
        "reveal": "never",
        "focus": false,
        "panel": "shared"
      },
      "problemMatcher": "$sarif"
    }
  ]
}
```

2. Run via **Terminal > Run Task > Run Zed Analyzer**.

This uses VSCode's built-in SARIF problem matcher to display issues.

#### Manual Terminal Integration

Run Zed in VSCode's integrated terminal and click on file:line links:

```bash
python3 -m zed .
```

For advanced IDE features, consider developing a VSCode extension that integrates Zed via Language Server Protocol.

#### Option 3: Manual Terminal Integration

Run Zed in VSCode's integrated terminal:

```bash
python3 -m zed .
```

Click on file:line links in the output to jump to issues.

### Cursor IDE

Cursor IDE, being based on VSCode, supports the same integration methods:

#### Using SARIF Import

1. Run Zed with SARIF output:

```bash
python3 -m zed . --format sarif > zed-results.sarif
```

2. In Cursor, open the Command Palette (Cmd+Shift+P on Mac, Ctrl+Shift+P on Windows/Linux).

3. Search for **SARIF: Show Panel** and select it.

4. Click **Import SARIF** and select `zed-results.sarif`.

5. Issues will appear highlighted in the editor and listed in the Problems panel.

#### Automated Integration with Tasks

1. Create `.cursor/tasks.json` (or `.vscode/tasks.json` if you prefer VSCode compatibility) in your project:

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Run Zed Analyzer",
      "type": "shell",
      "command": "python3",
      "args": ["-m", "zed", ".", "--format", "sarif"],
      "group": "build",
      "presentation": {
        "echo": true,
        "reveal": "never",
        "focus": false,
        "panel": "shared"
      },
      "problemMatcher": "$sarif"
    }
  ]
}
```

2. Run the task via **Terminal > Run Task > Run Zed Analyzer**.

This uses Cursor's built-in SARIF problem matcher to display and highlight issues.

#### Manual Terminal Integration

Run Zed in Cursor's integrated terminal:

```bash
python3 -m zed .
```

Click on the file:line links in the output to jump to issues.

### Other IDEs

- **PyCharm/IntelliJ**: Configure as an external tool under **Settings > Tools > External Tools**
- **Sublime Text**: Use the SublimeLinter plugin with custom linter configuration
- **Emacs**: Configure flycheck or similar linters

For IDEs supporting LSP, a Zed language server could be implemented (future enhancement).

## Contributing

- Report issues or suggest features via GitHub issues
- Submit pull requests for improvements
- Ensure code follows the standards enforced by Zed itself!