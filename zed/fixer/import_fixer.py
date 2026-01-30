import subprocess

def fix_import_order(issue):
    try:
        subprocess.run(['isort', issue['file']], check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        # Fallback: sort imports manually
        file_path = issue['file']
        with open(file_path, 'r') as f:
            lines = f.readlines()
        
        # Find import block
        import_lines = []
        start = None
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith(('import ', 'from ')):
                if start is None:
                    start = i
                import_lines.append((stripped, line))
            elif start is not None and stripped and not stripped.startswith('#'):
                break
        
        if import_lines:
            # Sort by the stripped line
            import_lines.sort(key=lambda x: x[0])
            # Replace
            sorted_lines = [line for _, line in import_lines]
            lines[start:start + len(sorted_lines)] = sorted_lines
            
            with open(file_path, 'w') as f:
                f.writelines(lines)