import os
import subprocess


schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Runs a Python file with optional arguments in a specified directory relative to the working directory, and captures the result of running the file",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to file to execute",
                },
                "args": {
                    "type": "array", 
                    "items": {"type": "string"},
                    "description": "Optional list of arguments to pass to the Python script",
                },
            },
            "required": ["file_path"],
        },
    },
}

def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_file_path = (
            os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs
        )

        if not valid_target_file_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file_path]
        if args:
            command.extend(args)
            
        completed_process = subprocess.run(command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30, check=True)
        return_strings = []
        
        if completed_process.returncode != 0:
            return_strings.append(f"Process exited with code {completed_process.returncode}")
        if not completed_process.stdout and not completed_process.stderr:
            return_strings.append("No output produced")
        if completed_process.stdout:
            return_strings.append(f"STDOUT: {completed_process.stdout}")
        if completed_process.stderr:
            return_strings.append(f"STDERR: {completed_process.stderr}")
        
        return "\n".join(return_strings)
    
    # except subprocess.CalledProcessError as e:
    #     return f"Process exited with code {e.returncode}"

    except Exception as e:
        return f"Error: executing Python file {e}"
