import subprocess

def fix_formatting(issue):
    try:
        subprocess.run(['black', issue['file']], check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        # Fallback to basic fixes
        file_path = issue['file']
        with open(file_path, 'r') as f:
            lines = f.readlines()

        if 'Trailing whitespace' in issue['message']:
            lines[issue['line'] - 1] = lines[issue['line'] - 1].rstrip() + '\n'
        elif 'Indentation not multiple of 4' in issue['message']:
            stripped = lines[issue['line'] - 1].lstrip()
            indent = len(lines[issue['line'] - 1]) - len(stripped)
            new_indent = (indent // 4) * 4
            lines[issue['line'] - 1] = ' ' * new_indent + stripped

        with open(file_path, 'w') as f:
            f.writelines(lines)