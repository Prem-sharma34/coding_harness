import os
from config import MAX_CHARS
from google.genai import types

def get_file_content(working_directory, file_path):
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory,file_path))
        
    if not abs_file_path.startswith(abs_working_dir):
        return f'Error: "{file_path}" is not a working dir'


    if not os.path.isfile(abs_file_path):
        return f'Errorl: "{file_path}" is not a file'

    try:

        with open(abs_file_path, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            if len(file_content_string) >= MAX_CHARS:
                file_content_string  += (
                    f'[...File "{file_path}" truncated at 10000 characters]')
        return file_content_string
                
    except Exception as e:
        return f"Exception reading files: {e}"



schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the full text contents of a single file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory (e.g. 'tests.py' or 'pkg/calculator.py').",
            ),
        },
        required=["file_path"],
    ),
)