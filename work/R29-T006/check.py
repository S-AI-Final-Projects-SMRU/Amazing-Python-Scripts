"""Run the offline EC2 reporting checks and propagate failures."""

from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    args = ["-B", "-u", "-m", "unittest", "discover", "-s",
            "AWS Management Scripts/AWS testing Script", "-p", "test_ec2_report.py", "-v"]
    print(
        "Readme.md lines 1–3 describe the Moto EC2 test and demo AMI.\n"
        "awsTester.py baseline lines 13–19 establish the mocked client, sample AMI, "
        "100 requested instances and first-reservation response shape.\n"
        "Lines 20–25 print instances in order and succeed only at the exact count.\n"
        "awsHandler.py lines 1–2 set both request counts to the same value.\n"
        f"Command: {subprocess.list2cmdline(['python3', *args])}",
        flush=True,
    )
    sys.exit(subprocess.call([sys.executable, *args], cwd=root))
