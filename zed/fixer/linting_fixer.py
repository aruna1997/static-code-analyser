import ast
import re

def fix_linting(issue):
    if 'Unused import' in issue['message']:
        file_path = issue['file']
        with open(file_path, 'r') as f:
            content = f.read()

        lines = content.splitlines()
        # Remove the line
        del lines[issue['line'] - 1]

        with open(file_path, 'w') as f:
            f.write('\n'.join(lines) + '\n')