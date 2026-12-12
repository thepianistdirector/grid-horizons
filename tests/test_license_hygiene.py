"""Regression checks for repository license hygiene and CI governance files."""

from __future__ import annotations

import json
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


class LicenseAndGovernanceTests(unittest.TestCase):
    def test_license_has_no_leading_whitespace_and_preserves_agpl3_text(self) -> None:
        license_bytes = (REPO_ROOT / "LICENSE").read_bytes()
        lineage_bytes = (
            REPO_ROOT / "docs" / "lineage" / "foundation-2026-09-07" / "LICENSE"
        ).read_bytes()

        self.assertTrue(
            license_bytes.startswith(b"GNU AFFERO GENERAL PUBLIC LICENSE\n"),
            "LICENSE must start at byte 0 with the AGPL-3.0 header without leading whitespace",
        )
        self.assertEqual(
            license_bytes,
            lineage_bytes.lstrip(),
            "LICENSE text must match the original AGPL-3.0-only text except leading whitespace",
        )

    def test_review_models_allowlist_and_ci_workflow_exist(self) -> None:
        allowlist_path = REPO_ROOT / ".github" / "review-models.json"
        self.assertTrue(allowlist_path.is_file(), ".github/review-models.json is missing")
        allowlist = json.loads(allowlist_path.read_text(encoding="utf-8"))
        models = allowlist.get("models", allowlist)
        self.assertEqual(models.get("claude-opus-5-5"), "anthropic")
        self.assertEqual(models.get("gpt-6.3-astra"), "openai")
        self.assertEqual({k for k, family in models.items() if family == "openai"}, {"gpt-6.3-astra"})
        for alias in ("gpt-6.2-astra", "gpt-6-astra", "GPT", "gpt-6.3", "gpt-6.3-astra-high"):
            self.assertNotIn(alias, models)
        self.assertEqual(models.get("gemini-4-neon-high"), "google")
        self.assertEqual(models.get("gemini-4-neon-medium"), "google")
        self.assertEqual(models.get("gemini-4-neon"), "google")

        ci_path = REPO_ROOT / ".github" / "workflows" / "ci.yml"
        self.assertTrue(ci_path.is_file(), ".github/workflows/ci.yml is missing")
        ci_text = ci_path.read_text(encoding="utf-8")
        self.assertIn("tools/validate_plan.py", ci_text)
        self.assertIn("tools/render_plan.py --check", ci_text)
        self.assertIn("unittest discover -s tests", ci_text)


if __name__ == "__main__":
    unittest.main()
