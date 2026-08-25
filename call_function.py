from functions.get_files_info import get_files_info 
from functions.get_file_content import get_file_content
from functions.run_python_file import  run_python_file
from functions.write_file import write_file
from functions.web_search import web_search
from google.genai import types

working_directory = ""

def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f"- Calling function: {function_call_part.name}")

    result = None
    if function_call_part.name == "get_files_info":
        result = get_files_info(working_directory, **function_call_part.args)
    elif function_call_part.name == "get_file_content":
        result = get_file_content(working_directory, **function_call_part.args)
    elif function_call_part.name == "run_python_file":
        result = run_python_file(working_directory, **function_call_part.args)
    elif function_call_part.name == "write_file":
        result = write_file(working_directory, **function_call_part.args)
    elif function_call_part.name == "web_search":
        result = web_search(**function_call_part.args)

    if result is None:
        print(f"Unknown function: {function_call_part.name}")
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"}
                )
            ]
        )


    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call_part.name,
                response={"result": result}
            )
        ]
    )
