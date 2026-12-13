"""Run the offline getdate tests and propagate unittest's exit status."""

from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    args = ["-B", "-u", "-m", "unittest", "discover", "-s",
            "Health_Log_Book", "-p", "test_getdate.py", "-v"]
    print(
        "Health_Log_Book/main.py baseline lines\n"
        "10–11: getdate takes no arguments and directly returns datetime.datetime.now(). "
        "A clock exception exits at the same call because the wrapper has no fallback.\n"
        "15–17 and 137–180: database and Tk startup are mocked.\n"
        "65 and 107: Treeview columns belong to display functions outside the clock wrapper.\n"
        f"Command: {' '.join(['python3', *args])}",
        flush=True,
    )
    sys.exit(subprocess.call([sys.executable, *args], cwd=root))
