from tools.paths import inside


def _line_endings(text, crlf):
    text = text.replace("\r\n", "\n")
    if crlf:
        return text.replace("\n", "\r\n")
    return text


def edit_file(working_directory, path, old_string, new_string, replace_all=False):
    if old_string == new_string:
        return "Error: old_string and new_string are the same"

    target, err = inside(working_directory, path)
    if err:
        return err
    if target.is_dir():
        return f'Error: "{path}" is a directory.'

    if old_string == "":
        if target.exists():
            return f'Error: "{path}" already exists'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(new_string)
        return f"created {path}"

    if not target.is_file():
        return f'Error: File not found: "{path}"'

    content = target.read_text()
    crlf = "\r\n" in content
    old_string = _line_endings(old_string, crlf)
    new_string = _line_endings(new_string, crlf)
    count = content.count(old_string)

    if count == 0:
        return "Error: old_string not found"
    if count > 1 and not replace_all:
        return (
            f"Error: old_string found {count} times; "
            "pass replace_all=true or use a unique string"
        )

    if replace_all:
        target.write_text(content.replace(old_string, new_string))
    else:
        target.write_text(content.replace(old_string, new_string, 1))
    return f"updated {path}"
