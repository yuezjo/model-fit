"""Test-only decision oracle for structured, matched outcomes and transcript checks.

Each scenario states the required quality, available pairs and comparable usage.
These tests do not inspect a user's account, switch a setting, or call a model.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import permutations, product
import unittest

from test_advice import PRIORITIES, advice_errors


@dataclass(frozen=True)
class Trial:
    model: str
    effort: str
    total: str | None
    extra_transfer: str | None = None
    recurrent: bool = False
    extra_value: bool = False
    qualified: bool = True

    @property
    def pair(self):
        return self.model, self.effort

    def complete_use(self, current):
        if self.total is None:
            return None
        value = Decimal(self.total)
        if self.extra_transfer is not None:
            fee = Decimal(self.extra_transfer)
            if current is None or not fee.is_finite() or fee < 0:
                raise ValueError("Check transfer evidence.")
            if self.pair != current:
                value += fee
        if not value.is_finite() or value < 0:
            raise ValueError("Check comparable totals.")
        return value


def expected(trials, current=None, simplest=None):
    """Return one verifiable pair per objective or reject an underspecified test."""
    eligible = [t for t in trials if t.qualified]
    if not eligible:
        return {}
    if len({t.pair for t in eligible}) != len(eligible):
        raise ValueError("Ambiguous evidence.")
    costs = {t.pair: t.complete_use(current) for t in eligible}
    if None in costs.values():
        if (simplest not in costs or set(costs.values()) != {None}
                or len({(t.recurrent, t.extra_value) for t in eligible}) != 1):
            raise ValueError("Missing or incomparable evidence.")
        return dict.fromkeys(PRIORITIES, simplest)

    def first(group):
        lowest = min(costs[t.pair] for t in group)
        ties = [t.pair for t in group if costs[t.pair] == lowest]
        if current in ties:
            return current
        if len(ties) != 1:
            raise ValueError("No unique expected choice.")
        return ties[0]

    stable = [t for t in eligible if not t.recurrent] or eligible
    detailed = [t for t in stable if t.extra_value] or stable
    return dict(Economy=first(eligible), Balanced=first(stable), Quality=first(detailed))


class MatchedTrialTests(unittest.TestCase):
    def test_transfer_threshold_and_inclusive_quotes(self):
        for stay, base, fee in product(range(1, 13), range(1, 13), range(13)):
            here = Trial("First", "High", str(stay))
            other = Trial("Second", "Low", str(base), str(fee))
            included = replace(other, total=str(base + fee), extra_transfer=None)
            want = other.pair if stay - base > fee else here.pair
            for plan in ([here, other], [included, here]):
                self.assertEqual(expected(plan, here.pair), dict.fromkeys(PRIORITIES, want))

    def test_small_decimal_and_free_transfer(self):
        here = Trial("Bay", "High", "0.30")
        other = Trial("Bay", "Low", "0.20")
        for charge, winner in [("0", other), ("0.09", other), ("0.10", here), ("0.11", here)]:
            plan = [here, replace(other, extra_transfer=charge)]
            self.assertEqual(expected(plan, here.pair), dict.fromkeys(PRIORITIES, winner.pair))

    def test_each_priority_is_independent_of_current_and_input_order(self):
        low = Trial("Bay", "Low", "5", recurrent=True)
        mid = Trial("Bay", "Medium", "8")
        high = Trial("Grove", "High", "17", extra_value=True)
        plateau = replace(high, effort="Max", total="30")
        blocked = Trial("Hidden", "Low", "1", qualified=False, extra_value=True)
        outcomes = [low, mid, high, plateau, blocked]
        for order in permutations(outcomes):
            for current in [t.pair for t in outcomes] + [None]:
                self.assertEqual(expected(order, current),
                                 dict(Quality=high.pair, Balanced=mid.pair, Economy=low.pair))

    def test_included_cost_of_fixes_does_not_remove_a_reliable_option(self):
        low = Trial("Bay", "Low", "3", recurrent=True)
        mid = Trial("Bay", "Medium", "4")
        result = expected([low, mid])
        self.assertEqual(result["Economy"], low.pair)
        self.assertEqual(result["Balanced"], mid.pair)
        self.assertEqual(result["Quality"], mid.pair)
        self.assertEqual(expected([replace(low, total="5"), mid]), dict.fromkeys(PRIORITIES, mid.pair))

    def test_unknown_usage_is_not_a_measured_tie(self):
        low = Trial("Bay", "Low", None)
        high = Trial("Bay", "High", None)
        self.assertEqual(expected([high, low], high.pair, low.pair),
                         dict.fromkeys(PRIORITIES, low.pair))
        measured = [replace(t, total="4") for t in [high, low]]
        self.assertEqual(expected(measured, high.pair), dict.fromkeys(PRIORITIES, high.pair))
        with self.assertRaises(ValueError):
            expected([low, replace(high, total="7")], high.pair, low.pair)

    def test_ambiguous_or_impossible_evidence_is_not_an_answer_key(self):
        low = Trial("Bay", "Low", "3")
        self.assertEqual(expected([replace(low, qualified=False)]), {})
        for bad in ([low, low], [replace(low, total="-1")], [replace(low, total="NaN")],
                    [replace(low, extra_transfer="1")], [low, replace(low, model="Other")]):
            with self.assertRaises(ValueError):
                expected(bad)

    def test_presentation_can_be_wrong_while_all_three_choices_are_correct(self):
        low = Trial("Bay", "Low", "2")
        mid = Trial("Bay", "Medium", "5", extra_value=True)
        gold = expected([mid, low], mid.pair)
        rows = [(["Quality"], mid.pair), (["Balanced", "Economy"], low.pair)]
        for goal in PRIORITIES:
            pick = gold[goal]
            action = ("keep" if pick == mid.pair else "switch", pick)
            self.assertFalse(advice_errors(gold, goal, mid.pair, rows, [goal], action,
                                           early_output=False, invited_start=True))
            opposite = ("switch" if action[0] == "keep" else "keep", pick)
            self.assertEqual(advice_errors(gold, goal, mid.pair, rows, [goal], opposite,
                                          early_output=False, invited_start=True),
                             {"action", "contradiction"})


if __name__ == "__main__":
    unittest.main()
