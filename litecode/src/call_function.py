from google.genai import types
from tools.bash import run_bash
from tools.edit import edit_file
from tools.navigation import glob_search, grep_search, list_dir
from tools.read import read_file
from tools.web_search import web_search

working_directory = "."

_TOOLS = {
    "list": list_dir,
    "glob": glob_search,
    "grep": grep_search,
    "read": read_file,
    "edit": edit_file,
    "bash": run_bash,
    "web_search": web_search,
}

_NEEDS_WORKDIR = {"list", "glob", "grep", "read", "edit", "bash"}


def call_function(function_call_part, verbose=False):
    name = function_call_part.name
    args = dict(function_call_part.args or {})

    if verbose:
        print(f"Calling function: {name}({args})")
    else:
        print(f"- Calling function: {name}")

    fn = _TOOLS.get(name)
    if fn is None:
        return types.Content(
            role="user",
            parts=[
                types.Part.from_function_response(
                    name=name,
                    response={"error": f"Unknown function: {name}"},
                )
            ],
        )

    result = fn(working_directory, **args) if name in _NEEDS_WORKDIR else fn(**args)
    return types.Content(
        role="user",
        parts=[
            types.Part.from_function_response(
                name=name,
                response={"result": result},
            )
        ],
    )
