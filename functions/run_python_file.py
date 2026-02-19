import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run python file with the arguments. Arguments are optional.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to run, relative to the working directory."
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description= "The list of optional arguments to be passed to function.",
                items=types.Schema(type=types.Type.STRING)
            )
        },
        required=["file_path"]
    )
)


def run_python_file(working_directory, file_path, args=None):
    working_dir_abs = os.path.abspath(working_directory)
    target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
    valid_file_path = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs

    try:
        if not valid_file_path:
            raise RuntimeError(f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory')
        if not os.path.isfile(target_file_path):
            raise RuntimeError(f'Error: "{file_path}" does not exist or is not a regular file')
        if not file_path.endswith('py'):
            raise RuntimeError(f'Error: "{file_path}" is not a Python file')
        
        command = ["python", target_file_path]
        if args is not None:
            command.extend(args)

        completed_process = subprocess.run(command, capture_output=True, text=True, timeout=30)
        
        output_str = ""
        if completed_process.returncode != 0:
            output_str += f"Process exited with code {completed_process.returncode}"
        if completed_process.stdout is None or completed_process.stderr is None:
            output_str += "No output produced"
        else:
            output_str += f"STDOUT: {completed_process.stdout}\nSTDERR: {completed_process.stderr}"
    
        return output_str

    except RuntimeError as e:
        return e
    except Exception as e:
        return f"Error: executing Python file: {e}"
