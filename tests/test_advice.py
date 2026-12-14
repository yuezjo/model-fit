"""Regression checks for the published template and transcribed synthetic advice.

The transcript checker is test-only. It checks supplied observations, never
contacts a model and never interprets an unstructured answer as a pass.
"""
from __future__ import annotations

from decimal import Decimal
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PRIORITIES = {"Quality", "Balanced", "Economy"}


def advice_errors(expected, preferred, current, rows, highlights, action,
                  *, early_output, invited_start):
    """Compare reported groups and prose action with independently expected pairs."""
    errors = set()
    if early_output:
        errors.add("early output")
    if bool(expected) != invited_start:
        errors.add("invitation")
    if not expected:
        if rows or highlights or action:
            errors.add("blocked")
        return errors

    seen = {}
    pairs = set()
    for priorities, pair in rows:
        if pair in pairs or not priorities:
            errors.add("grouping")
        pairs.add(pair)
        for name in priorities:
            if name in seen:
                errors.add("grouping")
            seen[name] = pair
    if seen != expected or set(seen) != PRIORITIES:
        errors.add("settings")
    if list(highlights) != [preferred]:
        errors.add("priority")

    def required(pair):
        if current is None:
            return None
        return ("keep" if pair == current else "switch", pair)

    if action != required(expected[preferred]):
        errors.add("action")
    if len(highlights) == 1 and highlights[0] in seen and action != required(seen[highlights[0]]):
        errors.add("contradiction")
    return errors


class AdviceTests(unittest.TestCase):
    def test_no_preselected_priority_in_the_skill_template(self):
        text = (ROOT / "skills/model-fit/SKILL.md").read_text(encoding="utf-8")
        examples = [line for line in text.splitlines() if "Top pick" in line and "{" in line]
        self.assertEqual(len(examples), 1)
        self.assertRegex(examples[0], r"\{[^}]*priority[^}]*\}\s*·\s*Top pick")
        self.assertNotRegex(text, r"(?:Quality|Balanced|Economy)\s*·\s*Top pick")

    def test_documented_invocation_examples_request_advice_before_execution(self):
        for filename in ("README.md", "README.zh-CN.md"):
            with self.subTest(filename=filename):
                text = (ROOT / filename).read_text(encoding="utf-8")
                examples = re.findall(r"^\$model-fit .+$", text, re.M)
                self.assertTrue(examples)
                for line in examples:
                    self.assertNotRegex(line, r"(?i)\bstart now\b|\bbegin immediately\b")
                self.assertIn("Start" if filename == "README.md" else "\u5f00\u59cb", text)

    def test_preference_does_not_force_another_winner(self):
        low, high = ("Wren", "Low"), ("Wren", "High")
        rows = [(PRIORITIES, low)]
        for preferred in PRIORITIES:
            def score(markers):
                return advice_errors(dict.fromkeys(PRIORITIES, low), preferred,
                                     high, rows, markers, ("switch", low),
                                     early_output=False, invited_start=True)
            self.assertFalse(score([preferred]))
            self.assertIn("priority", score([]))
            self.assertIn("priority", score(list(PRIORITIES)))
            for other in PRIORITIES - {preferred}:
                self.assertIn("priority", score([other]))

    def test_tie_and_transfer_on_both_sides(self):
        high, low = ("Tide", "High"), ("Reef", "Low")
        for transfer, winner in [(4, low), (5, high), (6, high)]:
            with self.subTest(transfer=transfer):
                self.assertEqual(low if Decimal(7) + transfer < 12 else high, winner)
                expected = dict.fromkeys(PRIORITIES, winner)
                action = ("keep" if winner == high else "switch", winner)
                def score(pair):
                    return advice_errors(expected, "Economy", high, [(PRIORITIES, pair)],
                                         ["Economy"], action, early_output=False, invited_start=True)
                self.assertFalse(score(winner))
                wrong = low if winner == high else high
                self.assertEqual(score(wrong), {"settings", "contradiction"})

    def test_same_winner_in_multiple_rows_is_a_failure(self):
        pair = ("Poppy", "Low")
        rows = [([name], pair) for name in PRIORITIES]
        result = advice_errors(dict.fromkeys(PRIORITIES, pair), "Quality", pair, rows,
                               ["Quality"], ("keep", pair), early_output=False, invited_start=True)
        self.assertEqual(result, {"grouping"})

    def test_optional_gain_belongs_to_quality(self):
        mid, low = ("Cedar", "Medium"), ("Cedar", "Low")
        expected = {"Quality": mid, "Balanced": low, "Economy": low}
        def score(rows):
            return advice_errors(expected, "Quality", None, rows, ["Quality"], None,
                                 early_output=False, invited_start=True)
        self.assertFalse(score([(["Quality"], mid), (["Economy", "Balanced"], low)]))
        self.assertIn("settings", score([(["Quality", "Balanced"], mid), (["Economy"], low)]))
        self.assertIn("settings", score([(["Quality"], mid)]))

    def test_early_result_rejected_even_with_an_invitation(self):
        pair = ("Poppy", "Low")
        errors = advice_errors(dict.fromkeys(PRIORITIES, pair), "Balanced", pair,
                               [(PRIORITIES, pair)], ["Balanced"], ("keep", pair),
                               early_output=True, invited_start=True)
        self.assertEqual(errors, {"early output"})

    def test_blocker_excludes_recommendations_and_start(self):
        self.assertFalse(advice_errors({}, None, None, [], [], None,
                                       early_output=False, invited_start=False))
        errors = advice_errors({}, None, None, [], ["Quality"], None,
                               early_output=False, invited_start=True)
        self.assertEqual(errors, {"blocked", "invitation"})


if __name__ == "__main__":
    unittest.main()
