"""Run the focused contract suite and return its exit status."""

from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    command = [
        sys.executable, "-B", "-m", "unittest", "discover",
        "-s", "Stone-Paper-Scissors-Game", "-p", "test_get_user_input.py", "-v",
    ]
    print(f"Source: Stone-Paper-Scissors-Game/Rock-Paper-Scissors Game.py\n"
          f"Baseline lines 7–10: parse an integer and accept only 1, 2, or 3.\n"
          f"Baseline lines 11–14: report range and parsing failures separately.\n"
          f"Baseline line 49: defines the stone, paper, scissors labels.\n"
          f"Baseline lines 50–56: zero turns and N end startup without gameplay.\n"
          f"Command: {' '.join(command)}", flush=True)
    sys.exit(subprocess.call(command, cwd=root))
