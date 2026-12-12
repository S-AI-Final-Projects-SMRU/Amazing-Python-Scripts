"""Deterministic checks of the Yoda-speak output contract."""

from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

import Speak_Like_yoda as yoda


class SpeakLikeYodaTests(unittest.TestCase):
    def check_sentence(self, sentence, expected):
        output = StringIO()
        with redirect_stdout(output), patch.object(
            yoda.random, "shuffle", side_effect=list.reverse
        ) as shuffle:
            result = yoda.speak_like_yoda(sentence)
        actual = output.getvalue()
        print(f"input={sentence!r} expected={expected!r} actual={actual!r} return={result!r}")
        self.assertEqual(actual, expected)
        self.assertIsNone(result)
        self.assertEqual(shuffle.call_count, 1)

    def test_empty_string(self):
        self.check_sentence("", "\nYour Yodenglish sentence: \n\n")

    def test_case_punctuation_apostrophe_and_word_order(self):
        self.check_sentence(
            "Hello, I'm HERE!", "\nYour Yodenglish sentence: \nHere i'm hello\n"
        )
