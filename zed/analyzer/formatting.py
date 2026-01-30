import subprocess

def check_formatting(file_path):
    issues = []
    try:
        result = subprocess.run(['black', '--check', '--quiet', file_path], capture_output=True, text=True)
        if result.returncode != 0:
            issues.append({
                'file': file_path,
                'line': 1,
                'message': 'Formatting issues (run black to fix)',
                'type': 'formatting',
                'fixable': True
            })
    except FileNotFoundError:
        # Fallback to basic checks if black not available
        import ast
        import re
        with open(file_path, 'r') as f:
            lines = f.readlines()

        for i, line in enumerate(lines, 1):
            if len(line.rstrip()) > 79:
                issues.append({
                    'file': file_path,
                    'line': i,
                    'message': 'Line too long (over 79 characters)',
                    'type': 'formatting',
                    'fixable': True
                })
            if line.rstrip() != line.rstrip('\n'):
                issues.append({
                    'file': file_path,
                    'line': i,
                    'message': 'Trailing whitespace',
                    'type': 'formatting',
                    'fixable': True
                })
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            if stripped and indent % 4 != 0:
                issues.append({
                    'file': file_path,
                    'line': i,
                    'message': 'Indentation not multiple of 4 spaces',
                    'type': 'formatting',
                    'fixable': True
                })
    return issues