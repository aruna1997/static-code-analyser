import re
import json
import os

DEFAULT_PATTERNS = [
    {'pattern': r'print\(', 'message': 'Use logging instead of print'},
]

def match_to_pattern(match):
    if match.get('type') == 'CallExpression':
        func = match.get('function')
        if func:
            pat = r'\b' + re.escape(func) + r'\s*\('
            if 'argumentMatch' in match:
                arg = match['argumentMatch']
                pat += r'.*' + re.escape(arg)
            return pat
    return None

def check_antipatterns(file_path, config=None):
    issues = []
    patterns = DEFAULT_PATTERNS[:]
    if config and os.path.exists(config):
        with open(config, 'r') as f:
            custom = json.load(f)
            custom_rules = custom.get('customRules', [])
            for rule in custom_rules:
                pat = match_to_pattern(rule.get('match', {}))
                if pat:
                    patterns.append({'pattern': pat, 'message': rule.get('description', rule.get('name', 'Custom rule'))})

    with open(file_path, 'r') as f:
        content = f.read()

    lines = content.splitlines()
    for i, line in enumerate(lines, 1):
        for pat in patterns:
            if re.search(pat['pattern'], line):
                issues.append({
                    'file': file_path,
                    'line': i,
                    'message': pat['message'],
                    'type': 'antipattern',
                    'fixable': False  # For now, not fixable
                })

    return issues