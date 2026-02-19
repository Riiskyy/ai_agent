import os

from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a specified file path relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file relative to the working directory"
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to be written to the file"
            ),
        },
        required=["file_path", "content"],
    ),
)

def write_file(working_directory, file_path, content):
    try:
        working_dir_absolute = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_absolute, file_path))

        if os.path.commonpath([working_dir_absolute, target_file]) != working_dir_absolute:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(target_file):
            return f'Error: cannot write to "{file_path}" as it is a directory'

        os.makedirs(os.path.commonpath([working_dir_absolute, target_file]), exist_ok=True)

        with open(target_file, mode="w") as file:
            file.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f'Error: failed to write file: {e}'