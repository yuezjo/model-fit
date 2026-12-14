"""Offline checks of the shipped instructions. Live replies are scored separately."""
import json
from pathlib import Path
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "model-fit"


class PrecisionAndHandoff(unittest.TestCase):
    def test_explicit_invocation_and_later_start(self):
        text = (SKILL / "agents/openai.yaml").read_text(encoding="utf-8")
        prompt = json.loads(next(s.split(": ", 1)[1] for s in text.splitlines()
                                 if s.strip().startswith("default_prompt:")))
        self.assertTrue(prompt.startswith("$model-fit "))
        self.assertIn("later send Start", prompt)
        self.assertIn("allow_implicit_invocation: false", text)

    def test_timing_and_cancel(self):
        policy = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        first, later = policy.split("## After advice")
        self.assertIn("Give advice only", first)
        self.assertIn("even after a model change", later)
        self.assertIn("without reconfirming", later)
        self.assertIn("No pending task means no execution", later)
        self.assertIn("A later start requires a new task", later)
        self.assertIn("need separate permission", later)

    def test_fragile_transformations_and_coverage(self):
        policy = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        guide = (SKILL / "references/model-selection.md").read_text(encoding="utf-8")
        self.assertIn("Independent fields with reliable verification | Lightweight Low", policy)
        self.assertIn("deterministic check covers every transformed value and its position", policy)
        self.assertIn("comparable whole-task results", policy)
        self.assertIn("each input occurrence appears once", policy)
        self.assertIn("regrouping across lists | GPT-6.2 Sol · Medium", guide)
        self.assertIn("including duplicates", guide)
