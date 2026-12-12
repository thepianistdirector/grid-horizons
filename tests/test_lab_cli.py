"""Command, persistence and reopening checks for the AC laboratory.

The laboratory admits one runtime. These checks present that runtime to the
command entry point so the same assertions run on a development machine.
"""

from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import sys
import tempfile
import types
import unittest
import warnings
import zipfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from grid_horizons import ac, lab

SUPPORTED = dict(platform="linux", implementation="cpython", version_info=(3, 12, 0, "final", 0))


def runtime(**changes):
    values = dict(SUPPORTED, **changes)
    return types.SimpleNamespace(platform=values["platform"], version_info=values["version_info"],
                                 implementation=types.SimpleNamespace(name=values["implementation"]))


def file_hashes(directory):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(directory.iterdir()) if p.is_file()}


class LaboratoryCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="lab-")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        patcher = patch.object(lab, "sys", runtime())
        patcher.start()
        self.addCleanup(patcher.stop)

    def cli(self, *arguments):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = lab.main([str(argument) for argument in arguments])
        self.text = output.getvalue()
        return code, json.loads(self.text)

    def rejected(self, *arguments):
        code, result = self.cli(*arguments)
        self.assertEqual((code, result["state"]), (2, "REJECTED"), result)
        self.assertIn("recovery", result)
        return result["error"]

    def scenario(self, name="scenario.json", **example):
        path = self.base / name
        path.write_bytes(lab.data_bytes(ac.example(steps=24, **example)))
        return path

    def study(self, name="study", **example):
        path = self.base / name
        lab.run(ac.example(steps=24, **example), path)
        return path

    def rewrite(self, study, name, change):
        """Edit one retained JSON document and make the checksum index agree with it."""
        document = json.loads((study / name).read_text(encoding="utf-8"))
        change(document)
        (study / name).write_bytes(lab.data_bytes(document))
        (study / "checksums.json").write_bytes(lab.data_bytes(
            {p.name: lab.sha(p.read_bytes()) for p in sorted(study.iterdir()) if p.is_file() and p.name != "checksums.json"}))


class Commands(LaboratoryCase):
    def test_only_the_supported_runtime_is_admitted(self):
        target = self.base / "example.json"
        for change in (dict(platform="darwin"), dict(platform="win32"), dict(implementation="pypy"),
                       dict(version_info=(3, 11, 9, "final", 0)), dict(version_info=(3, 13, 0, "final", 0)),
                       dict(version_info=(2, 12, 0, "final", 0))):
            with self.subTest(runtime=change), patch.object(lab, "sys", runtime(**change)):
                self.assertIn("Linux CPython 3.12", self.rejected("example", "--output", target))
                self.assertFalse(target.exists())
        self.assertEqual(self.cli("example", "--output", target)[0], 0)

    def test_example_is_valid_editable_and_never_overwritten(self):
        target = self.base / "example.json"
        self.assertEqual(self.cli("example", "--output", target), (0, dict(state="EXAMPLE_WRITTEN", path=str(target))))
        written = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(written, ac.example())
        self.assertEqual((len(written["dt_hours"]), written["provenance"]["seed"]), (96, 17))
        self.assertEqual(self.cli("validate", target), (0, dict(state="VALIDATED_INPUT")))
        before = target.read_bytes()
        self.assertIn("File exists", self.rejected("example", "--output", target))
        self.assertEqual(target.read_bytes(), before)
        for steps in (24, 48, 96, 288, 480):
            other = self.base / f"example-{steps}.json"
            self.assertEqual(self.cli("example", "--output", other, "--steps", steps, "--seed", 5)[0], 0)
            written = json.loads(other.read_text(encoding="utf-8"))
            self.assertEqual((len(written["dt_hours"]), written["provenance"]["seed"]), (steps, 5))

    def test_identity_names_build_runtime_and_model(self):
        code, identity = self.cli("identity")
        self.assertEqual((code, identity), (0, lab.identity()))
        self.assertEqual(identity["model"], ac.MODEL)
        self.assertEqual(len(identity["build"]["implementation_sha256"]), 64)

    def test_run_reports_states_and_verify_repeats_them(self):
        scenario, study = self.scenario(), self.base / "study"
        code, result = self.cli("run", scenario, "--output", study)
        self.assertEqual(code, 0)
        self.assertEqual(set(result), {"states", "ranking", "seconds"})
        self.assertEqual(result["states"], dict(baseline="COMPLETED_INFEASIBLE", storage="COMPLETED_VALID",
                                                tap="COMPLETED_INFEASIBLE", combined="COMPLETED_VALID"))
        self.assertEqual(result["ranking"], [])
        self.assertTrue(0 <= result["seconds"] < 60, result["seconds"])
        self.assertTrue(self.text.startswith('{\n  "states": {\n    "baseline": "COMPLETED_INFEASIBLE",'), self.text)
        self.assertEqual({p.name for p in study.iterdir()},
                         {"scenario.json", "manifest.json", "summary.json", "checksums.json", "report.html",
                          "feasibility.csv", "baseline.json", "storage.json", "tap.json", "combined.json"})
        self.assertEqual(self.cli("verify", study), (0, result))
        before = file_hashes(study)
        self.assertIn("File exists", self.rejected("run", scenario, "--output", study))
        self.assertEqual(file_hashes(study), before)

    def test_invalid_input_is_rejected_without_an_output_directory(self):
        scenario = json.loads(self.scenario().read_text(encoding="utf-8"))
        scenario["outage"] = True
        invalid = self.base / "invalid.json"
        invalid.write_text(json.dumps(scenario), encoding="utf-8")
        self.assertIn("unsupported or missing fields", self.rejected("validate", invalid))
        self.assertIn("unsupported or missing fields", self.rejected("run", invalid, "--output", self.base / "out"))
        self.assertIn("stop-after must be nonnegative", self.rejected("run", self.scenario(), "--output", self.base / "out", "--stop-after", "-1"))
        self.assertIn("No such file", self.rejected("run", self.base / "missing.json", "--output", self.base / "out"))
        self.assertFalse((self.base / "out").exists())

    def test_cancelled_study_is_retained_and_resumed_into_a_new_directory(self):
        scenario, cancelled, resumed = self.scenario(load_scale=.8), self.base / "cancelled", self.base / "resumed"
        code, result = self.cli("run", scenario, "--output", cancelled, "--stop-after", 5)
        self.assertEqual((code, set(result["states"].values()), result["ranking"]), (0, {"CANCELLED"}, []))
        record = json.loads((cancelled / "storage.json").read_text(encoding="utf-8"))
        self.assertEqual([row["interval"] for row in record["raw"]["rows"]], [0, 1, 2, 3, 4])
        self.assertEqual(record["evaluation"], dict(state="CANCELLED", error="requested interval-boundary cancellation",
                                                    metrics={}, violations=[], invalid=[], intervals=[]))
        self.assertEqual(self.cli("verify", cancelled)[0], 0)
        before = file_hashes(cancelled)
        code, result = self.cli("resume", cancelled, "--output", resumed)
        self.assertEqual((code, set(result["states"].values())), (0, {"COMPLETED_VALID"}))
        self.assertEqual(file_hashes(cancelled), before)
        self.assertEqual(self.cli("run", scenario, "--output", self.base / "complete", "--stop-after", 24)[1]["states"], result["states"])
        code, result = self.cli("run", scenario, "--output", self.base / "unstarted", "--stop-after", 0)
        self.assertEqual((code, set(result["states"].values())), (0, {"CANCELLED"}))
        self.assertEqual(json.loads((self.base / "unstarted" / "tap.json").read_text(encoding="utf-8"))["raw"]["rows"], [])

    def test_interrupted_directory_is_recovered_only_by_resume_with_a_matching_manifest(self):
        study, interrupted = self.study(load_scale=.8), self.base / "interrupted"
        interrupted.mkdir()
        for name in ("scenario.json", "manifest.json"):
            (interrupted / name).write_bytes((study / name).read_bytes())
        self.assertIn("No such file", self.rejected("rerun", interrupted, "--output", self.base / "rerun"))
        self.assertIn("No such file", self.rejected("verify", interrupted))
        code, result = self.cli("resume", interrupted, "--output", self.base / "recovered")
        self.assertEqual((code, set(result["states"].values())), (0, {"COMPLETED_VALID"}))
        self.assertEqual({p.name for p in interrupted.iterdir()}, {"scenario.json", "manifest.json"})
        for label, name, change in (("scenario", "scenario.json", lambda d: d.update(name="edited")),
                                    ("build", "manifest.json", lambda d: d["identity"]["build"].update(version="0")),
                                    ("runtime", "manifest.json", lambda d: d["identity"].update(python="3.12.0+other")),
                                    ("scenario digest", "manifest.json", lambda d: d.update(scenario_sha256="0" * 64))):
            with self.subTest(changed=label):
                other = self.base / f"interrupted-{label.replace(' ', '-')}"
                other.mkdir()
                for copied in ("scenario.json", "manifest.json"):
                    (other / copied).write_bytes((study / copied).read_bytes())
                document = json.loads((other / name).read_text(encoding="utf-8"))
                change(document)
                (other / name).write_bytes(lab.data_bytes(document))
                self.assertIn("interrupted manifest mismatch", self.rejected("resume", other, "--output", self.base / f"out-{label}"))
                self.assertFalse((self.base / f"out-{label}").exists())
        # A missing member of an otherwise sealed study is damage, not an interruption.
        (study / "tap.json").unlink()
        self.assertIn("missing or unexpected study files", self.rejected("resume", study, "--output", self.base / "damaged"))

    def test_export_import_and_rerun_reproduce_every_policy_record(self):
        study, archive = self.study(load_scale=.8), self.base / "study.zip"
        self.assertEqual(self.cli("export", study, "--output", archive), (0, dict(state="EXPORTED", path=str(archive))))
        with zipfile.ZipFile(archive) as z:
            self.assertEqual(sorted(z.namelist()), sorted(p.name for p in study.iterdir()))
        self.assertIn("File exists", self.rejected("export", study, "--output", archive))
        code, imported = self.cli("import", archive, "--output", self.base / "reopened")
        self.assertEqual((code, imported), self.cli("verify", study))
        self.assertEqual(file_hashes(self.base / "reopened"), file_hashes(study))
        code, rerun = self.cli("rerun", self.base / "reopened", "--output", self.base / "rerun")
        self.assertEqual((code, rerun["states"], rerun["ranking"]), (0, imported["states"], imported["ranking"]))
        for name in ("scenario.json", "baseline.json", "storage.json", "tap.json", "combined.json", "feasibility.csv"):
            self.assertEqual((self.base / "rerun" / name).read_bytes(), (study / name).read_bytes(), name)

    def test_campaign_inventory_retains_every_case(self):
        valid = ac.example(steps=24, load_scale=.8)
        failing = copy.deepcopy(valid)
        failing["solver"]["max_iterations"] = 1
        spec, output = self.base / "campaign.json", self.base / "campaign"
        spec.write_text(json.dumps(dict(schema="grid-horizons.campaign/v1", scenarios=[valid, dict(outage=True), failing])), encoding="utf-8")
        code, result = self.cli("campaign", spec, "--output", output)
        self.assertEqual((code, result), (0, dict(state="CAMPAIGN_RECORDED", attempts=3, inventory=str(output / "inventory.json"))))
        inventory = json.loads((output / "inventory.json").read_text(encoding="utf-8"))
        self.assertEqual([(entry["case"], entry["state"]) for entry in inventory],
                         [(0, "RECORDED"), (1, "REJECTED_INPUT"), (2, "RECORDED")])
        self.assertIn("unsupported or missing fields", inventory[1]["error"])
        self.assertEqual({p["policy"]: p["state"] for p in inventory[0]["policies"]},
                         dict.fromkeys(("baseline", "storage", "tap", "combined"), "COMPLETED_VALID"))
        self.assertEqual({p["state"] for p in inventory[2]["policies"]}, {"FAILED_SOLVER"})
        self.assertEqual({key for p in inventory[2]["policies"] for key in p["metrics"]}, set())
        summary = json.loads((output / "case-000" / "summary.json").read_text(encoding="utf-8"))
        self.assertEqual([p["metrics"] for p in inventory[0]["policies"]], [p["metrics"] for p in summary["policies"]])
        self.assertEqual(sorted(p.name for p in output.iterdir()), ["case-000", "case-002", "inventory.json", "spec.json"])
        self.assertEqual(json.loads((output / "spec.json").read_text(encoding="utf-8")), json.loads(spec.read_text(encoding="utf-8")))
        for case in ("case-000", "case-002"):
            self.assertEqual(self.cli("verify", output / case)[0], 0)
        self.assertIn("File exists", self.rejected("campaign", spec, "--output", output))

    def test_campaign_specification_is_closed_and_bounded(self):
        valid = ac.example(steps=24)
        probes = dict(
            schema=dict(schema="grid-horizons.campaign/v2", scenarios=[valid]),
            extra=dict(schema="grid-horizons.campaign/v1", scenarios=[valid], note="x"),
            missing=dict(schema="grid-horizons.campaign/v1"),
            empty=dict(schema="grid-horizons.campaign/v1", scenarios=[]),
            object=dict(schema="grid-horizons.campaign/v1", scenarios={"0": valid}),
            many=dict(schema="grid-horizons.campaign/v1", scenarios=[{}] * 121),
        )
        for label, document in probes.items():
            with self.subTest(spec=label):
                spec = self.base / f"{label}.json"
                spec.write_text(json.dumps(document), encoding="utf-8")
                self.assertIn("1..120 inline scenarios required", self.rejected("campaign", spec, "--output", self.base / label))
                self.assertFalse((self.base / label).exists())
        spec = self.base / "bound.json"
        spec.write_text(json.dumps(dict(schema="grid-horizons.campaign/v1", scenarios=[{}] * 120)), encoding="utf-8")
        code, result = self.cli("campaign", spec, "--output", self.base / "bound")
        self.assertEqual((code, result["attempts"]), (0, 120))
        spec.write_text(json.dumps(dict(schema="grid-horizons.campaign/v1", scenarios=[{}])), encoding="utf-8")
        code, result = self.cli("campaign", spec, "--output", self.base / "single")
        self.assertEqual((code, result["attempts"]), (0, 1))


class Persistence(LaboratoryCase):
    def test_evidence_bytes_are_sorted_indented_ascii_json(self):
        self.assertEqual(lab.data_bytes({"b": 1, "a": ["é", 1.5, None, True]}),
                         b'{\n  "a": [\n    "\\u00e9",\n    1.5,\n    null,\n    true\n  ],\n  "b": 1\n}\n')
        with self.assertRaises(ValueError):
            lab.data_bytes({"a": float("nan")})
        self.assertEqual(lab.sha(b"grid"), hashlib.sha256(b"grid").hexdigest())

    def test_ranking_orders_feasible_policies_by_loss_only_with_a_feasible_baseline(self):
        s = ac.example(steps=24, load_scale=.8)
        over_power = dict(id="over-power", dispatch_kw=[0.] * 24, tap=[0] * 24)
        over_power["dispatch_kw"][2], over_power["dispatch_kw"][3] = 21., -21 * .95 * .95
        s["policies"].append(over_power)
        summary = lab.run(s, self.base / "ranked")
        by_policy = {p["policy"]: p for p in summary["policies"]}
        self.assertEqual(by_policy["over-power"]["state"], "COMPLETED_INFEASIBLE")
        losses = [by_policy[name]["metrics"]["total_loss_kwh"] for name in summary["ranking"]]
        self.assertEqual(sorted(summary["ranking"]), ["baseline", "combined", "storage", "tap"])
        self.assertEqual(losses, sorted(losses))
        self.assertLess(losses[0], losses[-1])
        self.assertEqual(lab.verify(self.base / "ranked")["ranking"], summary["ranking"])
        self.assertIn("only feasible candidates and feasible baseline", summary["ranking_objective"])
        # The bundled case overloads its idle baseline, so nothing is ranked.
        overloaded = lab.run(ac.example(steps=24), self.base / "overloaded")
        self.assertEqual({p["policy"] for p in overloaded["policies"] if p["state"] == "COMPLETED_VALID"}, {"storage", "combined"})
        self.assertEqual(overloaded["ranking"], [])

    def test_feasibility_table_lists_every_policy_with_its_evaluation(self):
        study = self.study()
        rows = (study / "feasibility.csv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(rows[0], "policy,state,violations,invalid,total_loss_kwh,peak_import_kw,min_voltage_pu,max_loading")
        summary = json.loads((study / "summary.json").read_text(encoding="utf-8"))
        for row, policy in zip(rows[1:], summary["policies"], strict=True):
            m = policy["metrics"]
            self.assertEqual(row, ",".join(map(str, [policy["policy"], policy["state"], len(policy["violations"]), len(policy["invalid"]),
                                                    m["total_loss_kwh"], m["peak_import_kw"], m["min_voltage_pu"], m["max_loading"]])))
        failed = self.base / "failed"
        s = ac.example(steps=24)
        s["solver"]["max_iterations"] = 1
        lab.run(s, failed)
        self.assertEqual((failed / "feasibility.csv").read_text(encoding="utf-8").splitlines()[1], "baseline,FAILED_SOLVER,0,0,,,,")

    def test_verify_names_each_inconsistent_retained_document(self):
        probes = (
            ("invalid checksums", "checksums.json", lambda d: d.clear()),
            ("manifest mismatch", "manifest.json", lambda d: d.update(schema="grid-horizons.ac-study/v1")),
            ("manifest mismatch", "manifest.json", lambda d: d.update(scenario_sha256="0" * 64)),
            ("different implementation", "manifest.json", lambda d: d["identity"]["build"].update(implementation_sha256="0" * 64)),
            ("policy binding mismatch", "tap.json", lambda d: d.update(policy="storage")),
            ("independent evaluation mismatch", "tap.json", lambda d: d["evaluation"]["metrics"].update(total_loss_kwh=0.)),
            ("independent evaluation mismatch", "tap.json", lambda d: d["raw"]["rows"][0]["voltage"][3].__setitem__(0, 1.)),
            ("summary mismatch", "summary.json", lambda d: d.update(name="another study")),
            ("summary mismatch", "summary.json", lambda d: d["policies"][1]["metrics"].update(total_loss_kwh=0.)),
            ("summary mismatch", "summary.json", lambda d: d["policies"].pop()),
            ("ranking mismatch", "summary.json", lambda d: d["ranking"].reverse()),
            ("ranking mismatch", "summary.json", lambda d: d["ranking"].pop()),
        )
        source = self.study("source", load_scale=.8)
        for index, (message, name, change) in enumerate(probes):
            with self.subTest(message=message, document=name, probe=index):
                study = self.base / f"probe-{index}"
                study.mkdir()
                for path in source.iterdir():
                    (study / path.name).write_bytes(path.read_bytes())
                self.assertEqual(lab.verify(study)["name"], "Synthetic Canopy 13 / seed 17")
                if name == "checksums.json":
                    (study / name).write_bytes(lab.data_bytes({}))
                else:
                    self.rewrite(study, name, change)
                with self.assertRaisesRegex(ValueError, message):
                    lab.verify(study)
        for message, change in (("study integrity mismatch: tap.json", lambda study: (study / "tap.json").write_bytes(b"{}\n")),
                                ("missing or unexpected study files", lambda study: (study / "notes.txt").write_text("x")),
                                ("missing or unexpected study files", lambda study: (study / "tap.json").unlink()),
                                ("invalid checksums", lambda study: (study / "checksums.json").write_bytes(b"[]\n"))):
            with self.subTest(message=message):
                study = self.base / f"damaged-{len(list(self.base.iterdir()))}"
                study.mkdir()
                for path in source.iterdir():
                    (study / path.name).write_bytes(path.read_bytes())
                change(study)
                with self.assertRaisesRegex(ValueError, message):
                    lab.verify(study)

    def test_verify_checks_retained_failures_too(self):
        s = ac.example(steps=24)
        s["solver"]["max_iterations"] = 1
        for label, stop in (("failed", None), ("cancelled", 3)):
            source = self.base / label
            lab.run(s if stop is None else ac.example(steps=24), source, stop)
            self.assertEqual(lab.verify(source)["ranking"], [])
            for message, change in (("failure evaluation mismatch", lambda d: d["evaluation"].update(error="edited")),
                                    ("failure evaluation mismatch", lambda d: d["evaluation"].update(state="COMPLETED_VALID")),
                                    ("failure evaluation mismatch", lambda d: d["evaluation"]["metrics"].update(total_loss_kwh=0.)),
                                    ("unknown failure state", lambda d: d["raw"].update(state="ABANDONED"))):
                with self.subTest(study=label, message=message):
                    study = self.base / f"{label}-{len(list(self.base.iterdir()))}"
                    study.mkdir()
                    for path in source.iterdir():
                        (study / path.name).write_bytes(path.read_bytes())
                    self.rewrite(study, "tap.json", change)
                    with self.assertRaisesRegex(ValueError, message):
                        lab.verify(study)

    def test_import_admits_only_flat_bounded_archives(self):
        def archive(name, members):
            path = self.base / name
            with zipfile.ZipFile(path, "x") as z, warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)  # zipfile reports the deliberate duplicate
                for member in members:
                    z.writestr(zipfile.ZipInfo(member), b"{}")
            return path
        for label, members in (("nested", ["study/scenario.json"]), ("parent", ["../scenario.json"]), ("absolute", ["/scenario.json"]),
                               ("backslash", ["study\\scenario.json"]), ("dot", ["."]), ("dots", [".."]), ("directory", ["study/"]),
                               ("repeated", ["scenario.json", "scenario.json"]),
                               ("one nested member", ["scenario.json", "study/tap.json"]),
                               ("one backslash member", ["scenario.json", "a\\b"]), ("one parent member", ["scenario.json", ".."])):
            with self.subTest(archive=label):
                with self.assertRaisesRegex(ValueError, "unsafe archive paths"):
                    lab.import_study(archive(label + ".zip", members), self.base / label)
                self.assertFalse((self.base / label).exists())
        with self.assertRaisesRegex(ValueError, "archive resource bound exceeded"):
            lab.import_study(archive("many.zip", [f"{index}.json" for index in range(41)]), self.base / "many")
        self.assertFalse((self.base / "many").exists())
        with self.assertRaises(FileNotFoundError):
            lab.import_study(archive("forty.zip", [f"{index}.json" for index in range(40)]), self.base / "forty")
        self.assertEqual(len(list((self.base / "forty").iterdir())), 40)


if __name__ == "__main__":
    unittest.main()
