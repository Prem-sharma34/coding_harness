import os
from config import MAX_CHARS

def get_file_content(working_directory, file_path):
     abs_working_dir = os.path.abspath(working_directory)
        abs_directory = os.path.abspath(os.path.join(working_directory,directory))
        
        if not abs_directory.startswith(abs_working_dir):
            return f'Error: "{directory}" is not a working dir'
    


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
