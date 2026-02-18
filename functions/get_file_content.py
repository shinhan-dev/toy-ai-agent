import os
from config import MAX_CHARS

def get_file_content(working_directory, file_path):
    working_dir_abs = os.path.abspath(working_directory)
    target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
    valid_file_path = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs

    try:
        if not valid_file_path:
            raise RuntimeError(f'Error: Cannot read "{file_path}" as it is outside the permitted working directory')
        if not os.path.isfile(target_file_path):
            raise RuntimeError(f'Error: File not found or is not a regular file: "{file_path}"')
        
        # Read only up to 10000 characters from the file, in case it's very large.
        with open(target_file_path, 'r') as f:
            file_content_string = f.read(MAX_CHARS)
            if not file_content_string:
                raise ValueError("Error: File is empty.")
            # Check if the file was larger than the limit.
            # if more character: After reading the first MAX_CHARS...
            if f.read(1):
                file_content_string += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return file_content_string

    except RuntimeError as e:
        return e
    except ValueError as e:
        return e