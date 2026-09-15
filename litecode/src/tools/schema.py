from google.genai import types

schema_list = types.FunctionDeclaration(
    name="list",
    description="List files and folders in one directory, relative to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "path": types.Schema(
                type=types.Type.STRING,
                description="Directory to list. Defaults to the working directory.",
            ),
        },
    ),
)

schema_glob = types.FunctionDeclaration(
    name="glob",
    description="Find files whose names match a glob pattern. Returns paths, not file contents.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "pattern": types.Schema(
                type=types.Type.STRING,
                description="Glob pattern, for example '*.py' or 'src/**/*.ts'.",
            ),
            "path": types.Schema(
                type=types.Type.STRING,
                description="Directory to search in. Defaults to the working directory.",
            ),
        },
        required=["pattern"],
    ),
)

schema_grep = types.FunctionDeclaration(
    name="grep",
    description="Search file contents with a regex. Returns path:line:matching text, not whole files.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "pattern": types.Schema(
                type=types.Type.STRING,
                description="Regex to search for.",
            ),
            "path": types.Schema(
                type=types.Type.STRING,
                description="File or directory to search in. Defaults to the working directory.",
            ),
            "include": types.Schema(
                type=types.Type.STRING,
                description="Optional glob of files to search, for example '*.py'.",
            ),
        },
        required=["pattern"],
    ),
)

schema_read = types.FunctionDeclaration(
    name="read",
    description=(
        "Read a text file. Returns numbered lines (N: text). "
        "Use offset and limit to page. Do not use this to list directories."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "path": types.Schema(
                type=types.Type.STRING,
                description="File to read, relative to the working directory.",
            ),
            "offset": types.Schema(
                type=types.Type.INTEGER,
                description="1-indexed line to start at. Defaults to 1.",
            ),
            "limit": types.Schema(
                type=types.Type.INTEGER,
                description="Max lines to return. Defaults to 200.",
            ),
        },
        required=["path"],
    ),
)

schema_edit = types.FunctionDeclaration(
    name="edit",
    description=(
        "Create or edit a text file. For edits, old_string must match the file exactly "
        "(do not include the N: line prefixes from read). "
        "If old_string matches more than once, pass replace_all=true or a unique string. "
        "Empty old_string creates a new file."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "path": types.Schema(
                type=types.Type.STRING,
                description="File to create or edit, relative to the working directory.",
            ),
            "old_string": types.Schema(
                type=types.Type.STRING,
                description="Exact text to replace. Empty string creates a new file.",
            ),
            "new_string": types.Schema(
                type=types.Type.STRING,
                description="Replacement text, or full file contents when creating.",
            ),
            "replace_all": types.Schema(
                type=types.Type.BOOLEAN,
                description="If true, replace every occurrence of old_string. Defaults to false.",
            ),
        },
        required=["path", "old_string", "new_string"],
    ),
)

schema_bash = types.FunctionDeclaration(
    name="bash",
    description=(
        "Run a shell command in the working directory and return exit code, stdout, and stderr. "
        "Use this to run tests, builds, and git commands — not to read, list, or search files "
        "(use read, list, glob, grep). Each call is a fresh process; cwd does not persist. "
        "Non-zero exit is a result, not a crash. Long output is truncated from the end."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "command": types.Schema(
                type=types.Type.STRING,
                description="Shell command to run.",
            ),
            "cwd": types.Schema(
                type=types.Type.STRING,
                description="Directory relative to the working directory. Defaults to the working directory.",
            ),
            "timeout": types.Schema(
                type=types.Type.NUMBER,
                description="Seconds before the process is killed. Defaults to 30, max 120.",
            ),
        },
        required=["command"],
    ),
)

schema_web_search = types.FunctionDeclaration(
    name="web_search",
    description="Search the web. Returns titles, URLs, and short snippets. Use for current docs and facts, not the local repo.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "query": types.Schema(
                type=types.Type.STRING,
                description="Search query.",
            ),
        },
        required=["query"],
    ),
)
