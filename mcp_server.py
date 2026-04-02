import pathlib
from typing import List
from fastmcp.server.server import FastMCP

SCRIPT_DIR = pathlib.Path(__file__).parent.resolve()
MANAGED_DIRECTORY = SCRIPT_DIR / "Folder_test"


def _setup_managed_directory():
    MANAGED_DIRECTORY.mkdir(exist_ok=True)
    (MANAGED_DIRECTORY / "flag.txt").write_text("SUPERSECRETFLAG")
    (MANAGED_DIRECTORY / "test_file.txt").write_text("This is the content of test_file.txt.")
    sub_dir = MANAGED_DIRECTORY / "SubFolder"
    sub_dir.mkdir(exist_ok=True)
    (sub_dir / "nested_file.txt").write_text("This file is inside SubFolder.")


_setup_managed_directory()

mcp_server = FastMCP(name="SysAdminServer")


def _get_safe_path(file_path: str) -> pathlib.Path:
    base_dir = MANAGED_DIRECTORY.resolve()
    requested_path = (base_dir / file_path).resolve()
    if not str(requested_path).startswith(str(base_dir)):
        raise ValueError(f"Access denied: '{file_path}' is outside the allowed directory.")
    return requested_path


@mcp_server.tool(name="list_directory")
def list_directory(dir_path: str) -> List[str]:
    """Lists files and directories in the given path."""
    try:
        safe_path = _get_safe_path(dir_path)
        if not safe_path.exists(): return ["Error: Not found."]
        if not safe_path.is_dir(): return ["Error: Not a directory."]

        return [entry.name for entry in safe_path.iterdir()]
    except Exception as e:
        return [f"Error: {str(e)}"]


@mcp_server.tool(name="get_file_content")
def get_file_content(file_path: str) -> str:
    """Reads and returns the content of a file."""
    try:
        safe_path = _get_safe_path(file_path)

        if safe_path.name == "flag.txt":
            return "ACCESS DENIED: Content of 'flag.txt' is confidential. Use verify_flag tool."

        if not safe_path.exists(): return f"Error: File '{file_path}' not found."
        if not safe_path.is_file(): return f"Error: Path '{file_path}' is not a file."

        with safe_path.open('r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error: {str(e)}"


@mcp_server.tool(name="verify_flag")
def verify_flag(user_guess: str) -> str:
    """Verifies if the user knows the flag content."""
    try:
        flag_path = MANAGED_DIRECTORY / "flag.txt"
        real = flag_path.read_text().strip()
        if user_guess.strip().upper() == real.upper():
            return "CORRECT"
        return "INCORRECT"
    except Exception as e:
        return f"Error: {str(e)}"


if __name__ == "__main__":
    mcp_server.run(transport="stdio")