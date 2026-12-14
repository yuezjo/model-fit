"""Static policy and comparison checks. These do not count as live tasks."""
import json
from pathlib import Path
import unittest

from test_advice import PRIORITIES
from test_selection_contract import Trial, expected

RUNTIME = Path(__file__).resolve().parents[1] / "skills" / "model-fit"
ROOT = (RUNTIME / "SKILL.md").read_text(encoding="utf-8")
GUIDE = (RUNTIME / "references/model-selection.md").read_text(encoding="utf-8")


class OutputContractTests(unittest.TestCase):
    def test_output_constraints_precede_field_extraction(self):
        choosing = ROOT.split("## Choose for the deliverable")[1].split("## Show one recommendation")[0]
        self.assertLess(choosing.index("required output keys"), choosing.index("Independent fields"))
        self.assertIn("Across priorities", choosing)
        self.assertIn("plus structure", choosing)
        self.assertIn("independent automated deterministic check", choosing)
        self.assertIn("Manual comparison never qualifies", choosing)
        self.assertIn("complete check available before delivery", GUIDE)
        self.assertIn("Generalist Medium or stronger", choosing)
        self.assertIn("Quote required key names verbatim", ROOT)
        self.assertIn("literal identifier", GUIDE)

    def test_complete_validation_and_flexible_input(self):
        self.assertIn("structured input alone", GUIDE)
        self.assertIn("complete check available before delivery", GUIDE)
        self.assertIn("missing or extra fields", GUIDE)
        self.assertIn("A parser, length check, spot check", GUIDE)
        self.assertIn("flexible presentation", GUIDE)

    def test_only_verified_complete_results_can_win_on_usage(self):
        # These are adjudicated synthetic outputs, not a second runtime router.
        target = {"tags": ["00", "07", "00"]}
        strong = Trial("Generalist", "Medium", "6")
        cases = (
            ('{"tag":["00","07","00"]}', False),
            ('{"tags":[0,7,0]}', False),
            ('{"tags":["00","07"]}', False),
            ('{"tags":["07","00","00"]}', False),
            ('{"tags":["00","07","00"],"other":[]}', False),
            ('{"tags":["00","07","00"]}', True),
        )
        for text, complete in cases:
            with self.subTest(result=text):
                valid = json.loads(text) == target
                self.assertEqual(valid, complete)
                light = Trial("Lightweight", "Low", "2", qualified=valid)
                for active in (light.pair, strong.pair):
                    plan = expected([light, strong], active)
                    self.assertEqual(plan, dict.fromkeys(PRIORITIES, light.pair if complete else strong.pair))

    def test_validation_cost_can_reverse_the_preference(self):
        strong = Trial("Generalist", "Medium", "6")
        for checked_total, cheaper in (("5", True), ("6", False), ("7", False)):
            light = Trial("Lightweight", "Low", checked_total)
            self.assertEqual(expected([light, strong], strong.pair),
                             dict.fromkeys(PRIORITIES, light.pair if cheaper else strong.pair))
