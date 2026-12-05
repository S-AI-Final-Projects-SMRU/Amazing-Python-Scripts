"""Regression tests for the Snake-Water-Game result contract."""

import importlib.util
from pathlib import Path
import sys
from types import ModuleType
import unittest
from unittest.mock import patch


class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = Path(__file__).with_name("Snake-Water Game.py")
        spec = importlib.util.spec_from_file_location("snake_water_game", source)
        cls.module = importlib.util.module_from_spec(spec)
        # The script imports Tree but never uses it. Stub it on headless systems.
        tix = ModuleType("tkinter.tix")
        tix.Tree = object
        with (
            patch.dict(sys.modules, {"tkinter.tix": tix}),
            patch("random.randint", return_value=0),
            patch("builtins.input", return_value="snake"),
            patch("builtins.print"),
        ):
            spec.loader.exec_module(cls.module)

    def check_round(self, comp, mine, expected):
        # Each fixture supplies fresh pairs of immutable strings in role order.
        inputs = [(comp, mine), (comp, mine)]
        with patch("builtins.print") as write:
            actual = [self.module.game(*pair) for pair in inputs]
        print(f"inputs={inputs!r} expected={[expected, expected]!r} actual={actual!r}")
        for result in actual:
            self.assertIs(result, expected)
        self.assertEqual(inputs, [(comp, mine), (comp, mine)])
        self.assertEqual(self.module.choice, ("snake", "water", "gun"))
        self.assertEqual(write.call_args_list, [])

    def test_first_choice_tie_returns_none(self):
        self.check_round("snake", "snake", None)

    def test_water_beats_gun_in_player_position(self):
        self.check_round("gun", "water", True)

    def test_reversing_players_changes_win_to_loss(self):
        self.check_round("water", "gun", False)
