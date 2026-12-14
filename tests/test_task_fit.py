"""Offline checks for the candidate's documented examples and synthetic comparisons.

The comparison oracle consumes already adjudicated outcomes. It cannot measure
how a model interprets a task or predicts those outcomes.
"""
from dataclasses import replace
from pathlib import Path
import unittest

from test_advice import PRIORITIES, advice_errors
from test_selection_contract import Trial, expected


ROOT = Path(__file__).resolve().parents[1]


def read_example(filename):
    """Read the small three-column advice example in either manual."""
    lines = (ROOT / filename).read_text(encoding="utf-8").splitlines()
    cells = [line.strip("|").split("|") for line in lines if line.startswith("|")]
    if len(cells) < 3 or any(len(row) != 3 for row in cells):
        raise ValueError("Expected a three-column recommendation table.")
    quotes = [line[2:] for line in lines if line.startswith("> ")]
    return [[s.strip() for s in row] for row in cells[2:]], quotes


class TaskFitTests(unittest.TestCase):
    def test_manual_examples_choose_the_same_pairs_and_highlight(self):
        names = {"\u5747\u8861": "Balanced", "\u8d28\u91cf\u4f18\u5148": "Quality",
                 "\u8282\u7701\u4f18\u5148": "Economy"}
        normalized = []
        for filename in ("README.md", "README.zh-CN.md"):
            groups = []
            markers = []
            rows, quotes = read_example(filename)
            for index, (labels, model, effort) in enumerate(rows):
                priorities = []
                for label in labels.split(" / "):
                    name, _, marker = label.strip("*").partition(" · ")
                    priority = names.get(name, name)
                    priorities.append(priority)
                    if marker:
                        self.assertEqual(index, 0)
                        self.assertEqual(marker, "Top pick" if filename == "README.md" else "\u63a8\u8350")
                        self.assertTrue(label.startswith("**") and label.endswith("**"))
                        markers.append(priority)
                for item in (model, effort):
                    self.assertEqual(item.startswith("**") and item.endswith("**"), index == 0)
                groups.append((priorities, (model.strip("*"), effort.strip("*"))))
            current = ("GPT-6.2 Sol", "Medium")
            target = dict(Balanced=current, Economy=current, Quality=("GPT-6.3 Astra", "High"))
            action, model, effort = quotes[0].split(" · ")
            self.assertEqual(action.strip("*"), "Keep Current" if filename == "README.md" else "\u4fdd\u6301\u5f53\u524d")
            start = "**Start**" if filename == "README.md" else "**\u300c\u5f00\u59cb\u300d**"
            self.assertEqual(sum(start in quote for quote in quotes), 1)
            self.assertFalse(advice_errors(target, "Balanced", current, groups, markers,
                                           ("keep", (model, effort)), early_output=False,
                                           invited_start=start in quotes[-1]))
            normalized.append(groups)
        self.assertEqual(*normalized)

    def test_wrong_supporting_counts_disqualify_a_cheap_correct_winner(self):
        cheap = Trial("Pine", "Medium", "1", qualified=False)
        reliable = Trial("Reed", "Medium", "8")
        expensive = replace(reliable, effort="High", total="16")
        plan = expected([cheap, reliable, expensive], cheap.pair)
        self.assertEqual(plan, dict.fromkeys(PRIORITIES, reliable.pair))
        bad = advice_errors(plan, "Economy", cheap.pair, [(PRIORITIES, cheap.pair)],
                            ["Economy"], ("keep", cheap.pair),
                            early_output=False, invited_start=True)
        self.assertEqual(bad, {"settings", "action"})

    def test_low_effort_does_not_imply_lowest_completed_cost(self):
        current = Trial("Alder", "High", "40")
        low = Trial("Fir", "Low", "9")
        mid = Trial("Fir", "Medium", "7")
        for copies in (1, 8, 24):
            plans = [replace(t, total=str(copies * int(t.total))) for t in (low, current, mid)]
            self.assertEqual(expected(plans, current.pair), dict.fromkeys(PRIORITIES, mid.pair))

    def test_cache_reversal_gives_no_stable_usage_winner(self):
        mid = Trial("Aspen", "Medium", "8")
        high = Trial("Birch", "High", "6")
        warm = expected([mid, high], mid.pair)
        equal_cache = expected([replace(mid, total="9"), replace(high, total="14")], mid.pair)
        self.assertNotEqual(warm["Economy"], equal_cache["Economy"])
        unknown = [replace(t, total=None) for t in (mid, high)]
        self.assertEqual(expected(unknown, mid.pair, simplest=mid.pair),
                         dict.fromkeys(PRIORITIES, mid.pair))

    def test_unobserved_current_allows_advice_without_a_switch_claim(self):
        visible = Trial("Ash", "Medium", None)
        gold = expected([visible], current=None, simplest=visible.pair)
        for goal in PRIORITIES:
            for action in (None, ("keep", visible.pair), ("switch", visible.pair)):
                with self.subTest(goal=goal, action=action):
                    errors = advice_errors(gold, goal, None, [(PRIORITIES, visible.pair)],
                                           [goal], action, early_output=False, invited_start=True)
                    self.assertEqual(errors, set() if action is None else {"action", "contradiction"})

    def test_settled_exceptions_change_only_the_remaining_scope(self):
        original = Trial("Grove", "High", "12")
        light = Trial("Elm", "Low", "2", extra_transfer="1", qualified=False)
        early = expected([original, light], original.pair)
        later = expected([original, replace(light, qualified=True)], original.pair)
        self.assertEqual(early, dict.fromkeys(PRIORITIES, original.pair))
        self.assertEqual(later, dict.fromkeys(PRIORITIES, light.pair))

    def test_visual_inspection_cannot_be_replaced_by_a_brief(self):
        text = Trial("Grove", "Medium", "1", qualified=False)
        visual = Trial("Bay", "Medium", "5")
        higher = replace(visual, effort="High", total="8")
        self.assertEqual(expected([text, visual, higher], text.pair),
                         dict.fromkeys(PRIORITIES, visual.pair))

    def test_quality_stops_at_the_first_gain_and_economy_counts_repairs(self):
        low = Trial("Elm", "Low", "4", recurrent=True)
        mid = Trial("Elm", "Medium", "6")
        high = Trial("Cove", "High", "10", extra_value=True)
        maximum = replace(high, effort="Max", total="18")
        plan = expected([low, mid, high, maximum], mid.pair)
        self.assertEqual(plan, dict(Quality=high.pair, Balanced=mid.pair, Economy=low.pair))
        revised = expected([replace(low, total="7"), mid, high, maximum], mid.pair)
        self.assertEqual(revised, dict(Quality=high.pair, Balanced=mid.pair, Economy=mid.pair))


if __name__ == "__main__":
    unittest.main()
