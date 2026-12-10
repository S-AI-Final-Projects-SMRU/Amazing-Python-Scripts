"""Run the Last Access property checks and propagate failures."""

from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    args = ["-B", "-u", "-m", "unittest", "discover",
            "-s", "Last Access", "-p", "test_last_access.py", "-v"]
    print(
        "Last Access.py baseline lines\n"
        "5–6: read a directory path and print a prompt.\n"
        "7–9: filter regular files and print names in listing order.\n"
        "10: Windows path separator; query each listed file's access time.\n"
        "11–12: format through ctime and print the result after the name.\n"
        f"Command: {subprocess.list2cmdline(['python3', *args])}",
        flush=True,
    )
    sys.exit(subprocess.call([sys.executable, *args], cwd=root))
