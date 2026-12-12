"""Run the message scheduling fixtures and executable example."""

from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    args = ["-B", "-u", "-m", "unittest", "discover", "-s",
            "Amazon-Price-Tracker", "-p", "test_message_sending.py", "-v"]
    print(
        "amazonprice.py baseline lines 19–24: startup uses the entered User-Agent "
        "in the product request.\n"
        "Lines 29–32: the phone and title form a scheduling call using the current "
        "hour and incremented minute. The function returns None.\n"
        "Choose minutes below 59 so the increment stays within the current hour.\n"
        f"Command: {subprocess.list2cmdline(['python3', *args])}",
        flush=True,
    )
    sys.exit(subprocess.call([sys.executable, *args], cwd=root))
