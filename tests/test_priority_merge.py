"""Offline checks of the runtime rules and supplied advice. No model requests."""
from itertools import product
from pathlib import Path
import unittest

from test_advice import advice_errors
from test_selection_contract import Trial, expected


class PriorityMerge(unittest.TestCase):
    def test_filter_once_then_group(self):
        text = (Path(__file__).resolve().parents[1] / "skills/model-fit/SKILL.md").read_text(encoding="utf-8")
        self.assertLess(text.index("one eligible set"), text.index("Assign once"))
        self.assertLess(text.index("Freeze the highlighted pair"), text.index("Group by model AND effort"))
        for phrase in ("Keep Current", "Unknown Current", "Switch to {model}", "Each priority once"):
            self.assertIn(phrase, text)

    def test_required_quality_applies_to_every_priority(self):
        good = Trial("Alder", "Medium", "4")
        bad = Trial("Ash", "Low", "1", qualified=False)
        for active in (good.pair, bad.pair, None):
            self.assertEqual(set(expected([bad, good], active).values()), {good.pair})

    def test_correction_and_optional_gain(self):
        cheap = Trial("Birch", "Low", "1", recurrent=True)
        solid = Trial("Birch", "Medium", "3")
        best = Trial("Fir", "High", "6", extra_value=True)
        for active in (cheap.pair, solid.pair, best.pair, None):
            self.assertEqual(expected([best, cheap, solid], active),
                             dict(Economy=cheap.pair, Balanced=solid.pair, Quality=best.pair))

    def test_all_groupings_and_actions(self):
        labels = ("Balanced", "Economy", "Quality")
        settings = (("Birch", "Low"), ("Birch", "Medium"), ("Fir", "Medium"))
        for combination in product(settings, repeat=3):
            choices = dict(zip(labels, combination))
            for focus, active in product(labels, (*settings, None)):
                winner = choices[focus]
                grouped = {}
                for key in (focus, *(label for label in labels if label != focus)):
                    grouped.setdefault(choices[key], []).append(key)
                rows = [(names, pair) for pair, names in grouped.items()]
                self.assertEqual(len(rows), len(set(combination)))
                self.assertEqual(rows[0][1], winner)
                action = None if active is None else ("keep" if winner == active else "switch", winner)
                issues = advice_errors(choices, focus, active, rows, [focus], action,
                                       early_output=False, invited_start=True)
                self.assertFalse(issues)
