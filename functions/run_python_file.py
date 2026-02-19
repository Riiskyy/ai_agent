import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a Python file in a sepcified directory relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file relative to the working directory"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="A list of arguments to add to the exection of the python file",
            ),
        },
        required=["file_path", "args"],
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_absolute = os.path.abspath(working_directory)
        file_path_absolute = os.path.normpath(os.path.join(working_dir_absolute, file_path))

        if os.path.commonpath([working_dir_absolute, file_path_absolute]) != working_dir_absolute:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(file_path_absolute) or not os.path.isfile(file_path_absolute):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if file_path.split(".")[1] != "py":
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", file_path_absolute]

        if None != args:
            command.extend(args)

        process = subprocess.run(
                command,
                cwd=working_dir_absolute,
                stderr=True,
                stdout=True,
                text=True,
                timeout=30
            )

        output = ""
        if process.returncode != 0:
            output += f"Process exited with code {process.returncode}"
        if process.stderr and process.stdout == None:
            output += "No output produced"
        else:
            output += f"STDOUT: {process.stdout}\n"
            output += f"STDERR: {process.stderr}"

        return output

    except Exception as e:
        return f"Error: executing Python file: {e}"