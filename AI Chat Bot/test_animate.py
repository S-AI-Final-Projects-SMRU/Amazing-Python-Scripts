"""Offline checks for the chat bot's terminal spinner."""

import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, call, patch

STOPPED = [call.write("\r"), call.flush()]
FIVE_FRAMES = [
    call.write("\r|"), call.flush(),
    call.write("\r/"), call.flush(),
    call.write("\r-"), call.flush(),
    call.write("\r\\"), call.flush(),
    call.write("\r|"), call.flush(),
    call.write("\r"), call.flush(),
]


class AnimateTests(unittest.TestCase):
    def load_bot(self):
        spec = importlib.util.spec_from_file_location(
            "chat_bot", Path(__file__).with_name("main.py")
        )
        bot = importlib.util.module_from_spec(spec)
        requests = Mock()
        with patch.dict(sys.modules, {"requests": requests, "pyfiglet": Mock()}):
            spec.loader.exec_module(bot)
        return bot, requests

    def check_run(self, bot, frames, expected, *, injected=False):
        output = Mock()
        bot.done = frames == 0
        sleeps = []

        def advance(seconds):
            sleeps.append(seconds)
            if len(sleeps) == frames:
                bot.done = True
            elif len(sleeps) > frames:
                self.fail("Animation slept after its stop signal")

        default_sleep = Mock(side_effect=AssertionError("Injected clock was bypassed"))
        with (
            patch.object(bot, "sys", SimpleNamespace(stdout=output)),
            patch.object(bot, "time", SimpleNamespace(
                sleep=default_sleep if injected else advance
            )),
        ):
            result = bot.animate(sleep=advance) if injected else bot.animate()
        print(f"frames={frames} injected={injected} expected={expected!r} "
              f"actual={output.mock_calls!r} sleep_calls={sleeps!r} result={result!r}")
        self.assertEqual(output.mock_calls, expected)
        self.assertEqual(sleeps, [0.1] * frames)
        self.assertIsNone(result)
        if injected:
            default_sleep.assert_not_called()

    def test_already_stopped_only_clears_terminal(self):
        bot, requests = self.load_bot()
        self.check_run(bot, 0, STOPPED)
        requests.post.assert_not_called()

    def test_ordinary_run_repeats_in_fresh_state_and_after_stopped_run(self):
        for _ in range(2):
            bot, requests = self.load_bot()
            self.check_run(bot, 5, FIVE_FRAMES)
            requests.post.assert_not_called()
        self.check_run(bot, 0, STOPPED)
        self.check_run(bot, 5, FIVE_FRAMES)
        requests.post.assert_not_called()

    def test_injected_delay_preserves_output_and_stop_behavior(self):
        bot, requests = self.load_bot()
        self.check_run(bot, 5, FIVE_FRAMES, injected=True)
        requests.post.assert_not_called()
