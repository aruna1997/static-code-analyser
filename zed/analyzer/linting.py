import ast
import sys
import subprocess

def check_linting(file_path):
    issues = []
    # Use flake8 for linting
    try:
        result = subprocess.run(['flake8', file_path], capture_output=True, text=True)
        for line in result.stdout.strip().split('\n'):
            if line.strip():
                parts = line.split(':')
                if len(parts) >= 4:
                    file, ln, col, code_msg = parts[0], parts[1], parts[2], ':'.join(parts[3:])
                    issues.append({
                        'file': file,
                        'line': int(ln),
                        'message': code_msg.strip(),
                        'type': 'linting',
                        'fixable': False  # flake8 issues generally not auto-fixable
                    })
    except FileNotFoundError:
        # Fallback to basic checks
        try:
            with open(file_path, 'r') as f:
                content = f.read()
            tree = ast.parse(content, filename=file_path)
        except SyntaxError as e:
            issues.append({
                'file': file_path,
                'line': e.lineno,
                'message': f'Syntax error: {e.msg}',
                'type': 'linting',
                'fixable': False
            })
            return issues

        # Check for unused imports
        used_names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                used_names.add(node.id)
            elif isinstance(node, ast.Attribute):
                used_names.add(node.attr)

        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append((alias.name.split('.')[0], node.lineno))
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    imports.append((alias.name, node.lineno))

        for name, line in imports:
            if name not in used_names:
                issues.append({
                    'file': file_path,
                    'line': line,
                    'message': f'Unused import: {name}',
                    'type': 'linting',
                    'fixable': True
                })

    # Check for missing docstrings
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        tree = ast.parse(content, filename=file_path)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not ast.get_docstring(node):
                issues.append({
                    'file': file_path,
                    'line': node.lineno,
                    'message': f'Missing docstring for {type(node).__name__.lower()} {node.name}',
                    'type': 'linting',
                    'fixable': False
                })
    except SyntaxError:
        pass  # already handled

    return issues