"""Run the club scraper reference comparison and propagate failures."""

from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    args = ["-B", "-u", "-m", "unittest", "discover",
            "-s", "Football-Player-Club-Info", "-p", "test_main.py", "-v"]
    print(
        "Football-Player-Club-Info/main.py baseline lines\n"
        "11–18: look up a player page and parse its HTML.\n"
        "20–23: accept section lists and print matching top-level titles.\n"
        "24–32: walk ordered child and grandchild sections.\n"
        "34–35: execute passes the page sections to get_club_details and returns None.\n"
        f"Command: python3 {' '.join(args)}",
        flush=True,
    )
    sys.exit(subprocess.call([sys.executable, *args], cwd=root))
