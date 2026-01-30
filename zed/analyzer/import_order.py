import subprocess

def check_import_order(file_path):
    issues = []
    try:
        result = subprocess.run(['isort', '--check-only', '--quiet', file_path], capture_output=True, text=True)
        if result.returncode != 0:
            issues.append({
                'file': file_path,
                'line': 1,
                'message': 'Import order issues (run isort to fix)',
                'type': 'imports',
                'fixable': True
            })
    except FileNotFoundError:
        # Fallback: basic check for sorted imports
        with open(file_path, 'r') as f:
            content = f.read()
        lines = content.splitlines()
        imports = []
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith('import ') or stripped.startswith('from '):
                imports.append((stripped, i))
            elif stripped and not stripped.startswith('#'):
                break  # stop at first non-import
        if imports:
            sorted_imports = sorted([imp[0] for imp in imports])
            original = [imp[0] for imp in imports]
            if original != sorted_imports:
                issues.append({
                    'file': file_path,
                    'line': imports[0][1],
                    'message': 'Imports not in alphabetical order',
                    'type': 'imports',
                    'fixable': True
                })
    return issues