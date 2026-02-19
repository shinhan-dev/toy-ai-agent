import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):

    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
    valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
    
    try:
        #Check if target directory is in the working directory
        if valid_target_dir is False:
            raise RuntimeError(f'Error: Cannot list "{directory}" as it is outside the permitted working directory')
            return
            #Check if target direcotry exist, if not throw an error.
        if not os.path.isdir(target_dir):
            raise RuntimeError(f"Error: {directory} does not exist")
            return
        
        list_of_targret_dir = os.listdir(target_dir)

        return_value = []

        for item in list_of_targret_dir:
            item_path = os.path.normpath(os.path.join(target_dir, item))
            size = os.path.getsize(item_path) if os.path.isfile(item_path) else get_folder_size(item_path)
            return_value.append(f'- {item}: file_size={size} bytes, is_dir={os.path.isdir(item_path)}')
        return '\n'.join(return_value)

    except RuntimeError as e:
        return e
    
def get_folder_size(folder_path):
    total_size = 0
    # Walk through all directories and files in the specified path
    for dirpath, dirnames, filenames in os.walk(folder_path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            # Add file size to total, handling potential errors (e.g., inaccessible files)
            try:
                total_size += os.path.getsize(fp)
            except OSError:
                print(f"Error accessing file: {fp}")
                continue
    return total_size