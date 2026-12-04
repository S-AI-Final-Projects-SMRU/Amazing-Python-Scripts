"""Contract tests for the game's terminal input function."""

import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch


class GetUserInputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = Path(__file__).with_name("Rock-Paper-Scissors Game.py")
        spec = importlib.util.spec_from_file_location("rock_paper_scissors", source)
        cls.game = importlib.util.module_from_spec(spec)
        # Finish the module's startup with zero turns, then decline a replay.
        with patch("builtins.input", side_effect=["0", "N"]), patch("builtins.print"):
            spec.loader.exec_module(cls.game)

    def check_choice(self, responses, expected, expected_messages):
        with patch("builtins.input", side_effect=responses) as read:
            with patch("builtins.print") as write:
                actual = self.game.get_user_input()
        messages = [args[0] for args, _ in write.call_args_list]
        print(
            f"inputs={responses!r} expected={expected!r} actual={actual!r}; "
            f"expected messages={expected_messages!r} actual messages={messages!r}"
        )
        self.assertIs(type(actual), int)
        self.assertEqual(actual, expected)
        self.assertEqual(read.call_count, len(responses))
        self.assertEqual(messages, expected_messages)

    def test_smallest_supported_choice(self):
        self.check_choice(["1"], 1, [])

    def test_ordinary_choice(self):
        self.check_choice(["2"], 2, [])

    def test_upper_boundary_after_repeated_rejected_input(self):
        message = "Invalid input. Please enter a number between 1 and 3."
        self.check_choice(["4", "4", "3"], 3, [message, message])

    def test_non_integer_is_retried(self):
        message = "Invalid input. Please enter a valid integer."
        self.check_choice(["stone", "1"], 1, [message])

    def test_choice_labels_are_not_mutated(self):
        expected = ["stone", "paper", "scissors"]
        self.assertEqual(self.game.a, expected)
        with patch("builtins.input", return_value="2"), patch("builtins.print"):
            self.game.get_user_input()
        print(f"input='2' expected labels={expected!r} actual labels={self.game.a!r}")
        self.assertEqual(self.game.a, expected)
