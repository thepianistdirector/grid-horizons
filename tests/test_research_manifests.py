"""Smoke tests for verifying frozen research artifacts without rewriting them."""

import json
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "verify_research_manifests.py"
MANIFESTS = {
    "benchmark": "evidence-sha256.json",
    "policies": "artifact-manifest.json",
    "robustness": "study-checksums.json",
}
METADATA = {
    "benchmark": ("preregistration.json", "preregistration.md", "preregistration.sha256"),
    "policies": ("final-package-integrity.json", "identity.json", "preregistration.json"),
    "robustness": ("runtime-identity.json", "preregistration.md"),
}


def snapshot(root):
    return {p.relative_to(root): sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file()}


class TestResearchManifests(unittest.TestCase):
    def run_tool(self, root):
        return subprocess.run([sys.executable, str(TOOL), "--root", str(root)],
                              capture_output=True, text=True, check=False)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name, manifest in MANIFESTS.items():
            original = ROOT / "research" / name
            study = self.root / "research" / name
            study.mkdir(parents=True)
            for file in (*METADATA[name], "findings.json", "report.md"):
                shutil.copyfile(original / file, study / file)
            files = {k.as_posix(): v for k, v in snapshot(study).items()}
            if name == "policies":
                data = {"files": files, "file_count": len(files),
                        "file_bytes_excluding_this_manifest": sum(
                            p.stat().st_size for p in study.iterdir())}
            else:
                data = files
            (study / manifest).write_text(json.dumps(data), encoding="utf-8")

    def assert_rejected_unchanged(self, name, filename):
        before = snapshot(self.root)
        result = self.run_tool(self.root)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(name, result.stderr)
        self.assertIn(filename, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(snapshot(self.root), before)

    def test_valid_packages_are_not_modified(self):
        before = snapshot(self.root)
        result = self.run_tool(self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in MANIFESTS:
            self.assertIn(f"{name}: OK", result.stdout)
        self.assertEqual(snapshot(self.root), before)

    def test_missing_required_report(self):
        (self.root / "research/policies/report.md").unlink()
        self.assert_rejected_unchanged("policies", "report.md")

    def test_malformed_manifest(self):
        (self.root / "research/robustness/study-checksums.json").write_text("{", encoding="utf-8")
        self.assert_rejected_unchanged("robustness", "study-checksums.json")

    def test_changed_report(self):
        with (self.root / "research/benchmark/report.md").open("a", encoding="utf-8") as report:
            report.write("\nChanged.\n")
        self.assert_rejected_unchanged("benchmark", "report.md")

    def test_metadata_cannot_be_omitted_from_manifest(self):
        manifest = self.root / "research/robustness/study-checksums.json"
        files = json.loads(manifest.read_text(encoding="utf-8"))
        del files["runtime-identity.json"]
        manifest.write_text(json.dumps(files), encoding="utf-8")
        self.assert_rejected_unchanged("robustness", "runtime-identity.json")

    def test_malformed_metadata_even_when_hash_matches(self):
        study = self.root / "research/robustness"
        filename = "runtime-identity.json"
        manifest = study / "study-checksums.json"
        (study / filename).write_text("[]", encoding="utf-8")
        files = json.loads(manifest.read_text(encoding="utf-8"))
        files[filename] = sha256((study / filename).read_bytes()).hexdigest()
        manifest.write_text(json.dumps(files), encoding="utf-8")
        self.assert_rejected_unchanged("robustness", filename)
