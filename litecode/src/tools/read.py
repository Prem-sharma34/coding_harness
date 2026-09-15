from tools.paths import inside

DEFAULT_LIMIT = 200
MAX_LINE_LENGTH = 2000
MAX_BYTES = 50 * 1024


def read_file(working_directory, path, offset=1, limit=None):
    target, err = inside(working_directory, path)
    if err:
        return err
    if target.is_dir():
        return f'Error: "{path}" is a directory. Use list.'
    if not target.is_file():
        return f'Error: File not found: "{path}"'

    with target.open("rb") as f:
        sample = f.read(8000)
    if b"\x00" in sample:
        return "Error: Cannot read binary file"

    offset = 1 if offset is None else int(offset)
    limit = DEFAULT_LIMIT if limit is None else int(limit)
    if offset < 1:
        return "Error: offset must be >= 1"
    if limit < 1:
        return "Error: limit must be >= 1"

    text = target.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    total = len(lines)

    if total == 0:
        if offset > 1:
            return f"Error: Offset {offset} is out of range for this file (0 lines)"
        return "EOF"

    if offset > total:
        return f"Error: Offset {offset} is out of range for this file ({total} lines)"

    page = lines[offset - 1 : offset - 1 + limit]
    out = []
    nbytes = 0
    last = offset - 1
    for i, line in enumerate(page, start=offset):
        if len(line) > MAX_LINE_LENGTH:
            line = line[:MAX_LINE_LENGTH] + " (line truncated to 2000 chars)"
        prefixed = f"{i}: {line}"
        extra = len(prefixed.encode("utf-8")) + 1
        if out and nbytes + extra > MAX_BYTES:
            break
        out.append(prefixed)
        nbytes += extra
        last = i

    if last >= total:
        out.append("EOF")
    else:
        out.append(f"Use offset={last + 1} to continue reading.")
    return "\n".join(out)
