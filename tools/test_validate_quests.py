"""Regression tests for the Tanduna contributor quests schema validator."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = REPO_ROOT / "tools" / "validate_quests.py"
QUESTS_PATH = REPO_ROOT / "tanduna" / "quests.json"


class QuestValidatorTests(unittest.TestCase):
    def run_validator(self, path: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(VALIDATOR), str(path)],
            cwd=REPO_ROOT,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_repo_quests_file_passes(self) -> None:
        self.assertTrue(VALIDATOR.is_file(), "tools/validate_quests.py is missing")
        self.assertTrue(QUESTS_PATH.is_file(), "tanduna/quests.json is missing")
        result = self.run_validator(QUESTS_PATH)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS:", result.stdout)

    def test_rejects_duplicate_ids_and_escaping_scope_paths(self) -> None:
        data = json.loads(QUESTS_PATH.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            bad_dup = Path(tmp) / "dup.json"
            dup_data = json.loads(json.dumps(data))
            dup_data["quests"][1]["id"] = dup_data["quests"][0]["id"]
            bad_dup.write_text(json.dumps(dup_data), encoding="utf-8")
            res = self.run_validator(bad_dup)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("duplicate quest id", res.stdout + res.stderr)

            bad_path = Path(tmp) / "escape.json"
            esc_data = json.loads(json.dumps(data))
            esc_data["quests"][0]["scope_paths"] = ["../outside.py"]
            bad_path.write_text(json.dumps(esc_data), encoding="utf-8")
            res = self.run_validator(bad_path)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("escapes repository", res.stdout + res.stderr)

    def test_rejects_invalid_difficulty_and_missing_required_field(self) -> None:
        data = json.loads(QUESTS_PATH.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            bad_diff = Path(tmp) / "diff.json"
            d1 = json.loads(json.dumps(data))
            d1["quests"][0]["difficulty"] = "impossible"
            bad_diff.write_text(json.dumps(d1), encoding="utf-8")
            res = self.run_validator(bad_diff)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("invalid difficulty", res.stdout + res.stderr)

            bad_missing = Path(tmp) / "missing.json"
            d2 = json.loads(json.dumps(data))
            del d2["quests"][0]["acceptance_criteria"]
            bad_missing.write_text(json.dumps(d2), encoding="utf-8")
            res = self.run_validator(bad_missing)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("missing required fields", res.stdout + res.stderr)

            bad_unhashable = Path(tmp) / "unhashable.json"
            d3 = json.loads(json.dumps(data))
            d3["quests"][0]["difficulty"] = ["starter"]
            d3["quests"][0]["milestone"] = {"id": "M2"}
            bad_unhashable.write_text(json.dumps(d3), encoding="utf-8")
            res = self.run_validator(bad_unhashable)
            self.assertNotEqual(res.returncode, 0)
            out = res.stdout + res.stderr
            self.assertIn("invalid difficulty", out)
            self.assertIn("invalid milestone", out)
            self.assertNotIn("Traceback", out)


if __name__ == "__main__":
    unittest.main()
