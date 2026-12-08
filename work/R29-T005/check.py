"""Run only the offline animation tests, returning unittest's exit status."""

from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    args = ["-B", "-u", "-m", "unittest", "discover",
            "-s", "AI Chat Bot", "-p", "test_animate.py", "-v"]
    print(
        "AI Chat Bot/main.py baseline lines\n"
        "18–21: no arguments; done=True stops before any frame.\n"
        "19–24: cycle four frames in order; write, flush, then sleep 0.1 seconds.\n"
        "26–28: clear and flush terminal output on stopping; no return value.\n"
        "8–15 and 31–34: headers, payload and network belong to ask(), outside animate().\n"
        "48–55: the main thread controls the stop flag.\n"
        f"Command: {subprocess.list2cmdline(['python3', *args])}",
        flush=True,
    )
    sys.exit(subprocess.call([sys.executable, *args], cwd=root))
