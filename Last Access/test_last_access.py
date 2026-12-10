"""Check report ordering, file filtering and path-to-timestamp pairing."""

from contextlib import redirect_stdout
from io import StringIO
import ntpath
from pathlib import Path
from random import Random
import runpy
import sys
from types import ModuleType
import unittest
from unittest.mock import Mock, patch

SOURCE = Path(__file__).with_name("Last Access.py")
DIRECTORY = r"C:\Reports"
PROMPT = "ENTER THE PATH TO FOLDER\n"
LABEL = "Last access time(Local time): "


class LastAccessTests(unittest.TestCase):
    def check_report(self, entries, files, expected):
        # Each run receives a fresh listing and controlled filesystem and clock.
        paths = {ntpath.join(DIRECTORY, name): data for name, data in files.items()}
        os = ModuleType("os")
        os.path = ModuleType("os.path")
        os.path.join = ntpath.join
        os.path.isfile = paths.__contains__
        os.path.getatime = Mock(side_effect=lambda path: paths[path][0])
        stamps = {stamp: display for stamp, display in files.values()}
        time = ModuleType("time")
        time.ctime = Mock(side_effect=stamps.__getitem__)
        expected_reads = [(path,) for path in paths]
        expected_stamps = [(stamp,) for stamp, _ in files.values()]
        for _ in range(2):
            listing = list(entries)
            os.listdir = Mock(return_value=listing)
            os.path.getatime.reset_mock()
            time.ctime.reset_mock()
            output = StringIO()
            with (
                patch.dict(sys.modules, {"os": os, "os.path": os.path, "time": time}),
                patch("builtins.input", return_value=DIRECTORY),
                redirect_stdout(output),
            ):
                runpy.run_path(str(SOURCE), run_name="__main__")
            actual = output.getvalue()
            print(f"entries={entries!r} files={files!r} expected={expected!r} actual={actual!r}")
            self.assertEqual(actual, expected)
            self.assertEqual(listing, entries)
            os.listdir.assert_called_once_with(DIRECTORY)
            self.assertEqual([args for args, _ in os.path.getatime.call_args_list], expected_reads)
            self.assertEqual([args for args, _ in time.ctime.call_args_list], expected_stamps)

    def test_empty_directory(self):
        self.check_report([], {}, "ENTER THE PATH TO FOLDER\n")

    def test_single_file(self):
        self.check_report(
            ["photo.jpg"],
            {"photo.jpg": (60, "Thu Jan  1 00:01:00 1970")},
            "ENTER THE PATH TO FOLDER\n"
            "photo.jpg\nLast access time(Local time): Thu Jan  1 00:01:00 1970\n",
        )

    def test_ordinary_mixed_directory(self):
        self.check_report(
            ["z.txt", "folder", "a.txt"],
            {"z.txt": (120, "Thu Jan  1 00:02:00 1970"),
             "a.txt": (60, "Thu Jan  1 00:01:00 1970")},
            "ENTER THE PATH TO FOLDER\n"
            "z.txt\nLast access time(Local time): Thu Jan  1 00:02:00 1970\n"
            "a.txt\nLast access time(Local time): Thu Jan  1 00:01:00 1970\n",
        )

    def test_seeded_reports_preserve_file_order_and_timestamp_pairs(self):
        rng = Random(29004)
        for case in range(100):
            with self.subTest(case=case):
                names = rng.sample(range(32), rng.randrange(9))
                entries = [f"entry_{name:02d}" for name in names]
                files = {}
                lines = [PROMPT]
                for entry in entries:
                    if rng.choice((True, False)):
                        minute = rng.randrange(60)
                        display = f"Thu Jan  1 00:{minute:02d}:00 1970"
                        files[entry] = (60 * minute, display)
                        lines.extend((f"{entry}\n", f"{LABEL}{display}\n"))
                self.check_report(entries, files, "".join(lines))
