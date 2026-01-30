#!/usr/bin/env python3

import argparse
import sys
import os
import json
import hashlib
from pathlib import Path
from collections import defaultdict
from .analyzer.formatting import check_formatting
from .analyzer.linting import check_linting
from .analyzer.antipatterns import check_antipatterns
from .analyzer.import_order import check_import_order
from .fixer.formatting_fixer import fix_formatting
from .fixer.linting_fixer import fix_linting
from .fixer.antipatterns_fixer import fix_antipatterns
from .fixer.import_fixer import fix_import_order

def get_severity(issue_type):
    mapping = {
        'formatting': 'info',
        'linting': 'minor',
        'imports': 'info',
        'antipattern': 'major'
    }
    return mapping.get(issue_type, 'info')

def main():
    parser = argparse.ArgumentParser(description='Zed: Static Code Analyzer')
    parser.add_argument('paths', nargs='+', help='Files or directories to analyze')
    parser.add_argument('--fix', action='store_true', help='Automatically fix issues where possible')
    parser.add_argument('--dry-run', action='store_true', help='Show what fixes would be applied without making changes')
    parser.add_argument('--config', help='Path to custom rules config file')
    parser.add_argument('--report-json', help='Generate GitLab-compatible code quality report in JSON format')
    parser.add_argument('--format', choices=['default', 'sarif'], default='default', help='Output format (default: human-readable, sarif: SARIF for IDE integration)')
    args = parser.parse_args()

    # Load config
    exclude_patterns = []
    if args.config and os.path.exists(args.config):
        with open(args.config, 'r') as f:
            config = json.load(f)
        exclude_patterns = config.get('engineSettings', {}).get('exclude', [])

    # Collect all Python files, excluding based on patterns
    files = []
    for path in args.paths:
        if os.path.isfile(path):
            if path.endswith('.py') and not any(Path(path).match(pat) for pat in exclude_patterns):
                files.append(path)
        elif os.path.isdir(path):
            for root, dirs, filenames in os.walk(path):
                for filename in filenames:
                    if filename.endswith('.py'):
                        file_path = os.path.join(root, filename)
                        if not any(Path(file_path).match(pat) for pat in exclude_patterns):
                            files.append(file_path)

    issues = []
    for file in files:
        # Check formatting
        formatting_issues = check_formatting(file)
        issues.extend(formatting_issues)

        # Check linting
        linting_issues = check_linting(file)
        issues.extend(linting_issues)

        # Check import order
        import_issues = check_import_order(file)
        issues.extend(import_issues)

        # Check anti-patterns
        antipattern_issues = check_antipatterns(file, config=args.config)
        issues.extend(antipattern_issues)

    if args.format == 'sarif':
        sarif = {
            "version": "2.1.0",
            "$schema": "https://schemastore.azurewebsites.net/schemas/json/sarif-2.1.0-rtm.5.json",
            "runs": [
                {
                    "tool": {
                        "driver": {
                            "name": "Zed",
                            "version": "1.0.0",
                            "rules": [
                                {
                                    "id": "formatting",
                                    "name": "Formatting",
                                    "shortDescription": {"text": "Code formatting issues"}
                                },
                                {
                                    "id": "linting",
                                    "name": "Linting",
                                    "shortDescription": {"text": "Code quality issues"}
                                },
                                {
                                    "id": "imports",
                                    "name": "Import Order",
                                    "shortDescription": {"text": "Import organization issues"}
                                },
                                {
                                    "id": "antipattern",
                                    "name": "Anti-pattern",
                                    "shortDescription": {"text": "Code anti-patterns"}
                                }
                            ]
                        }
                    },
                    "results": []
                }
            ]
        }
        level_map = {'info': 'note', 'minor': 'warning', 'major': 'error'}
        for issue in issues:
            result = {
                "ruleId": issue['type'],
                "level": level_map.get(get_severity(issue['type']), 'note'),
                "message": {"text": issue['message']},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": issue['file']},
                            "region": {"startLine": issue['line']}
                        }
                    }
                ]
            }
            sarif['runs'][0]['results'].append(result)
        print(json.dumps(sarif, indent=2))
        sys.exit(0)

    # Generate report if requested
    if args.report_json:
        report = []
        for issue in issues:
            fingerprint = hashlib.md5(f"{issue['file']}:{issue['line']}:{issue['message']}".encode()).hexdigest()
            report.append({
                "description": issue['message'],
                "check_name": issue['type'],
                "fingerprint": fingerprint,
                "severity": get_severity(issue['type']),
                "location": {
                    "path": issue['file'],
                    "lines": {
                        "begin": issue['line']
                    }
                }
            })
        with open(args.report_json, 'w') as f:
            json.dump(report, f, indent=2)
        print(f"Code quality report generated: {args.report_json}")

    if issues:
        # Group issues by file and line
        issues_grouped = defaultdict(lambda: defaultdict(list))
        for issue in issues:
            issues_grouped[issue['file']][issue['line']].append(issue)
        
        # Print grouped issues
        for file, lines in issues_grouped.items():
            for line, iss_list in lines.items():
                msgs = [i['message'] for i in iss_list]
                print(f"{file}:{line}: {'; '.join(msgs)}")
        
        fixable_issues = [i for i in issues if i['fixable']]
        if fixable_issues and (args.fix or args.dry_run):
            # Group fixable issues
            fixable_grouped = defaultdict(lambda: defaultdict(list))
            for issue in fixable_issues:
                fixable_grouped[issue['file']][issue['line']].append(issue)
            
            print("\nProposed fixes:")
            for file, lines in fixable_grouped.items():
                for line, iss_list in lines.items():
                    msgs = [i['message'] for i in iss_list]
                    print(f"  {file}:{line}: {'; '.join(msgs)}")
        if args.dry_run:
            print("\nDry run completed. No changes made.")
            sys.exit(0)
        if args.fix:
            # Apply fixes
            for issue in fixable_issues:
                if issue['type'] == 'formatting':
                    fix_formatting(issue)
                elif issue['type'] == 'linting':
                    fix_linting(issue)
                elif issue['type'] == 'imports':
                    fix_import_order(issue)
                elif issue['type'] == 'antipattern':
                    fix_antipatterns(issue)
            print("Applied fixes. Re-run to check.")
        else:
            sys.exit(1)
    else:
        print("No issues found.")

if __name__ == '__main__':
    main()