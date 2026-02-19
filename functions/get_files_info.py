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
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)"
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    working_dir_absolute = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_absolute, directory))

    if os.path.commonpath([working_dir_absolute, target_dir]) != working_dir_absolute:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(target_dir):
        return f'Error: {directory} is not a directory'

    try:
        contents = os.listdir(target_dir)
    except:
        return f"Error: unable to get contents of {directory}"

    paths = []
    for item in contents:
        item_path = os.path.join(target_dir, item)
        try:
            size = os.path.getsize(item_path)
        except:
            return f"Error: unable to get size of {item}"
        is_dir = os.path.isdir(item_path)
        paths.append(f"- {item}: file_size={size} bytes, is_dir={is_dir}")

    return "\n".join(paths)