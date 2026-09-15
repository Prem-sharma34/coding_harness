from pathlib import Path


def inside(working_directory, path):
    root = Path(working_directory).resolve()
    target = (root / path).resolve()
    if not target.is_relative_to(root):
        return None, f'Error: "{path}" is outside the working directory'
    return target, None
