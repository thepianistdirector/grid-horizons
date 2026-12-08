"""Regression tests for the plain-language roadmap section of ROADMAP.md."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import render_plan  # noqa: E402

SAMPLE = dict(summary=["What it changes."], months=["Month 1.", "Month 2.", "Month 3."], questsNote="Note.",
              waves=[dict(name="Wave one", outcome="True once done.", quests=["GH-Q11 · First quest (size S)"])],
              quarters=["Q1.", "Q2.", "Q3.", "Q4."], year3="Three years.", year5="Five years.")


class RenderHorizonsTests(unittest.TestCase):
    def test_sections_render_in_reading_order(self):
        text = "\n".join(render_plan.render_horizons(SAMPLE))
        headings = ["## In plain words", "## Next 3 months", "#### Wave one", "## Next 12 months", "## In 3 years", "## In 5 years"]
        positions = [text.index(h) for h in headings]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("- GH-Q11 · First quest (size S)", text)

    def test_missing_horizons_render_nothing(self):
        self.assertEqual(render_plan.render_horizons(None), [])

    def test_canonical_plan_has_every_horizon(self):
        h = json.loads((ROOT / "plan" / "tasks.json").read_text())["scope"]["horizons"]
        self.assertEqual(len(h["months"]), 3)
        self.assertEqual(len(h["quarters"]), 4)
        self.assertTrue(h["year3"].strip() and h["year5"].strip())
        self.assertTrue(all(w["quests"] and w["outcome"] for w in h["waves"]))


if __name__ == "__main__":
    unittest.main()
