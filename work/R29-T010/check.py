"""Run only the Snake-Water-Game regression tests."""

from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    arguments = [
        "-B", "-u", "-m", "unittest", "discover",
        "-s", "Snake-Water-Game", "-p", "test_game.py", "-v",
    ]
    print(
        "Snake-Water Game.py source preconditions:\n"
        "Line 8: computer choice comes first, then player choice.\n"
        "Lines 9–10: equal choices return None.\n"
        "Lines 11–18: player wins return True, all remaining pairs return False.\n"
        "Line 23: snake is the first valid choice, followed by water and gun.\n"
        "Lines 25–37: startup needs controlled randomness, input, and output.\n"
        f"Command: python {' '.join(arguments)}",
        flush=True,
    )
    sys.exit(subprocess.call([sys.executable, *arguments], cwd=root))
