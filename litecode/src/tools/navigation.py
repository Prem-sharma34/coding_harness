import shutil
import subprocess

from tools.paths import inside as _inside

LIMIT = 100
_TRUNCATED = (
    f"(Results truncated: showing first {LIMIT} results. "
    "Consider using a more specific path or pattern.)"
)


def _run_rg(rg_args, cwd):
    rg = shutil.which("rg")
    if not rg:
        return None, "Error: ripgrep (rg) is not installed"
    proc = subprocess.run(
        [rg, *rg_args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    return proc, None


def _bounded(lines):
    if not lines:
        return "No files found"
    if len(lines) <= LIMIT:
        return "\n".join(lines)
    return "\n".join([*lines[:LIMIT], "", _TRUNCATED])


def list_dir(working_directory, path="."):
    target, err = _inside(working_directory, path)
    if err:
        return err
    if not target.is_dir():
        return f'Error: "{path}" is not a directory'

    entries = sorted(target.iterdir(), key=lambda p: p.name)
    lines = []
    for item in entries[:LIMIT]:
        if item.is_dir():
            lines.append(f"- {item.name}: dir, size=0 bytes")
        else:
            lines.append(f"- {item.name}: file, size={item.stat().st_size} bytes")
    if len(entries) > LIMIT:
        lines.append(f"(Results truncated: showing first {LIMIT} entries.)")
    return "\n".join(lines) if lines else "(empty directory)"


def glob_search(working_directory, pattern, path="."):
    target, err = _inside(working_directory, path)
    if err:
        return err
    if not target.is_dir():
        return f'Error: "{path}" is not a directory'

    proc, err = _run_rg(
        ["--files", "--hidden", "--no-messages", "--glob", pattern, "--glob", "!**/.git/**", "."],
        cwd=target,
    )
    if err:
        return err
    files = [line for line in proc.stdout.splitlines() if line]
    return _bounded(files)


def grep_search(working_directory, pattern, path=".", include=None):
    target, err = _inside(working_directory, path)
    if err:
        return err
    if not target.exists():
        return f'Error: "{path}" does not exist'

    is_dir = target.is_dir()
    args = ["-nH", "--hidden", "--no-messages", "--regexp", pattern]
    if include:
        args.extend(["--glob", include])
    args.extend(["--glob", "!**/.git/**", "--", "." if is_dir else target.name])

    proc, err = _run_rg(args, cwd=target if is_dir else target.parent)
    if err:
        return err
    if proc.returncode == 2 and not proc.stdout.strip():
        return f"Error: {proc.stderr.strip() or 'ripgrep failed'}"

    hits = [line for line in proc.stdout.splitlines() if line]
    return _bounded(hits)
