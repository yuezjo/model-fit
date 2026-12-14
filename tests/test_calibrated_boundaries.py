"""Offline guidance checks. They do not run a model or estimate savings."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills/model-fit"
POLICY = (ROOT / "SKILL.md").read_text(encoding="utf-8")
GUIDE = (ROOT / "references/model-selection.md").read_text(encoding="utf-8")


class CalibratedBoundaries(unittest.TestCase):
    def test_independent_copy_is_distinct_from_field_extraction(self):
        self.assertIn("Independent captions with flexible wording and layout | Lightweight Medium", POLICY)
        self.assertIn("Independent fields with reliable verification | Lightweight Low", POLICY)
        self.assertIn("Do not substitute Lightweight Low", GUIDE)
        self.assertIn("GPT-6 Luna · Medium", GUIDE)

    def test_literal_prose_does_not_inherit_flexible_caption_choice(self):
        self.assertIn("Exclude it from exact batch copy for all priorities", GUIDE)
        self.assertIn("Verify every title and every literal phrase", GUIDE)
        self.assertIn("no fixed titles and no verbatim phrases", GUIDE)
        self.assertIn("Copy with required titles or verbatim phrases, guides from complete notes | Generalist Low", POLICY)

    def test_shared_facts_need_a_generalist(self):
        self.assertIn("Copy with required titles or verbatim phrases, guides from complete notes | Generalist Low", POLICY)
        self.assertIn("shared details", GUIDE)
        self.assertIn("Verified totals, prescribed metrics, short appendix | Generalist Low", POLICY)
        self.assertIn("authoritative aggregates, formulas and the decision rule", GUIDE)

    def test_raw_inputs_and_regressions_remain_protected(self):
        self.assertIn("Reconciliation, completeness audits, regression fixes, other strict handoffs | Generalist Medium", POLICY)
        self.assertIn("Reconstructing totals from raw exports", GUIDE)
        self.assertIn("Manual comparison never qualifies", POLICY)
        self.assertIn("A failed transfer", GUIDE)
        self.assertIn("individual allowance savings remain unverified", GUIDE)
