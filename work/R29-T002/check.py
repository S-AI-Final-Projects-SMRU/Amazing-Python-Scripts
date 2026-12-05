"""Run the focused pdf2text tests and propagate their status."""

from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    args = ["-B", "-u", "-m", "unittest", "discover",
            "-s", "Pdf2Video_Converter", "-p", "test_pdf2text.py", "-v"]
    print(
        "Pdf2Video_Converter/script.py (baseline line numbers)\n"
        "Line 15: forwards the input path at 500 DPI and propagates conversion errors.\n"
        "Lines 17–28: number rendered pages from 1.\n"
        "Lines 30–37: an empty result starts as an empty string; concatenate OCR in order.\n"
        "Lines 39–47: remove hyphen-newline pairs and temporary images, then return text.\n"
        f"Command: python3 {' '.join(args)}",
        flush=True,
    )
    sys.exit(subprocess.call([sys.executable, *args], cwd=root))
