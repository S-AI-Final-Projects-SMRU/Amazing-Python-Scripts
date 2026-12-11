"""Offline contract and executable documentation checks."""

import datetime
import doctest
from pathlib import Path
import importlib.util
import sys
import unittest
from unittest.mock import Mock, patch


def load_tracker():
    source = Path(__file__).with_name("amazonprice.py")
    spec = importlib.util.spec_from_file_location("amazonprice", source)
    tracker = importlib.util.module_from_spec(spec)
    requests = Mock()
    with (
        patch.dict(sys.modules, {"requests": requests, "bs4": Mock(), "pywhatkit": Mock()}),
        patch("builtins.input", side_effect=AssertionError("Unexpected prompt")),
        patch("time.sleep", side_effect=AssertionError("Unexpected sleep")),
    ):
        spec.loader.exec_module(tracker)
    requests.get.assert_not_called()
    return tracker


class MessageSendingTests(unittest.TestCase):
    def check_schedule(self, title, now, expected):
        tracker = load_tracker()
        with patch.object(tracker, "datetime", Mock()) as clock:
            clock.datetime.now.return_value = now
            result = tracker.message_sending("+12025550123", title)
        actual = tracker.pywhatkit.sendwhatmsg.call_args.args
        print(f"time={now:%H:%M} title={title!r} expected={expected!r} actual={actual!r} "
              f"return={result!r}")
        self.assertIsNone(result)
        clock.datetime.now.assert_called_once_with()
        tracker.pywhatkit.sendwhatmsg.assert_called_once_with(*expected)

    def test_one_character_title(self):
        self.check_schedule("X", datetime.datetime(2026, 1, 1, 0, 0), (
            "+12025550123",
            "Price of X is fallen below the threshold amount. Click on the link below "
            "to buy the product!!!\n\n", 0, 1,
        ))

    def test_ordinary_title(self):
        self.check_schedule("USB Cable", datetime.datetime(2026, 1, 1, 9, 30), (
            "+12025550123",
            "Price of USB Cable is fallen below the threshold amount. Click on the link below "
            "to buy the product!!!\n\n", 9, 31,
        ))

    def test_docstring_example(self):
        tracker = load_tracker()
        with patch.dict(sys.modules, {"amazonprice": tracker}):
            failures, examples = doctest.testmod(tracker)
        self.assertEqual(failures, 0)
        self.assertEqual(examples, 2)
        print("Docstring example matched the documented phone, time and alert text.")
