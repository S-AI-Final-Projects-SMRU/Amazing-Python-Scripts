"""Check the clock wrapper without opening Tk or touching the database."""

from datetime import datetime
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


class GetDateTests(unittest.TestCase):
    def setUp(self):
        source = Path(__file__).with_name("main.py")
        spec = importlib.util.spec_from_file_location("health_log", source)
        self.log = importlib.util.module_from_spec(spec)
        self.gui = Mock()
        self.database = Mock()
        with patch.dict(sys.modules, {"tkinter": self.gui, "database": self.database}):
            spec.loader.exec_module(self.log)
        self.gui.reset_mock()
        self.database.reset_mock()
        self.now = Mock()
        clock = patch.object(
            self.log, "datetime", SimpleNamespace(datetime=SimpleNamespace(now=self.now))
        )
        clock.start()
        self.addCleanup(clock.stop)

    def assert_log_state(self, connection, entries):
        self.assertIs(self.log.connection, connection)
        self.assertEqual((self.log.exercise_entry, self.log.food_entry), entries)
        self.assertEqual(self.gui.mock_calls, [])
        self.assertEqual(self.database.mock_calls, [])

    def test_no_argument_call_returns_midnight(self):
        expected = datetime(2026, 12, 12, 0, 0)
        self.now.return_value = expected
        actual = self.log.getdate()
        print(f"getdate() at midnight: expected={expected!r}; actual={actual!r}")
        self.assertIs(actual, expected)
        self.now.assert_called_once_with()

    def test_clock_failure_propagates_and_next_call_succeeds(self):
        connection = self.log.connection
        entries = (self.log.exercise_entry, self.log.food_entry)
        failure = OSError("fixture clock unavailable")
        expected = datetime(2026, 12, 12, 14, 35, 26)
        self.now.side_effect = [failure, expected]

        with self.assertRaises(OSError) as raised:
            self.log.getdate()
        print(f"getdate() with failing clock: expected={failure!r}; actual={raised.exception!r}")
        self.assertIs(raised.exception, failure)
        self.assert_log_state(connection, entries)

        actual = self.log.getdate()
        print(f"getdate() after failure: expected={expected!r}; actual={actual!r}")
        self.assertIs(actual, expected)
        self.assertEqual(self.now.call_count, 2)
        self.assert_log_state(connection, entries)
