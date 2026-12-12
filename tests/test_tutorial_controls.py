"""Bound, metric and comparison controls for the lossless tutorial.

Expected numbers are derived here from the scenario inputs with separate
arithmetic; no expected value is read back from the producer or evaluator.
"""

from __future__ import annotations

import copy
import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from grid_horizons.assets import example_scenario
from grid_horizons.contracts import (MAX_INPUT_BYTES, ContractError, decode_json, load_json,
                                     validate_scenario)
from grid_horizons.evaluator import METRIC_UNITS, compare, evaluate
from grid_horizons.kernel import generate


def sized(nodes=3, intervals=4):
    """A zero-load radial chain with the example's quantity declarations."""
    s = example_scenario()
    names = ["grid"] + [f"n{i}" for i in range(1, nodes)]
    branch, profile = s["network"]["branches"][0], s["profiles"][0]

    def at(quantity, location, **changes):
        return dict(copy.deepcopy(quantity), location=location, **changes)

    s["network"]["nodes"] = names
    s["network"]["branches"] = [dict(id=f"b{i}", parent=names[i - 1], child=names[i],
                                     **{k: at(branch[k], f"b{i}") for k in ("resistance", "reactance", "rating")})
                                for i in range(1, nodes)]
    step = 86400 // intervals
    s["intervals"] = [dict(id=f"i{k}", start_s=k * step, end_s=(k + 1) * step) for k in range(intervals)]
    fields = ("load", "reactive_load", "generation_available", "curtailment")
    s["profiles"] = [dict(node_id=name, **{f: at(profile[f], name, values=[0] * intervals) for f in fields})
                     for name in names[1:]]
    s["storage"] = {k: at(v, names[1]) if isinstance(v, dict) else v for k, v in s["storage"].items()}
    s["storage"]["node_id"] = names[1]
    for policy in s["policies"]:
        policy["schedule"] = at(policy["schedule"], names[1], values=[0] * intervals)
    return s


def edit(change, base=example_scenario):
    def build():
        s = base()
        change(s)
        return s
    return build


def quantity(*path, value):
    def change(s):
        target = s
        for step in path:
            target = target[step]
        target["value"] = value
    return edit(change)


def profile(field, value):
    return edit(lambda s: s["profiles"][1][field]["values"].__setitem__(1, value))


def schedule(value):
    return edit(lambda s: s["policies"][1]["schedule"]["values"].__setitem__(1, value))


def interval(**fields):
    return edit(lambda s: s["intervals"][-1].update(fields))


def annotations(value):
    return edit(lambda s: s.update(annotations=value))


ADMITTED = {
    "title of one character": edit(lambda s: s.update(title="x")),
    "title of 120 characters": edit(lambda s: s.update(title="x" * 120)),
    "title with non-ASCII text": edit(lambda s: s.update(title="Tarde num alimentador fictício")),
    "16 annotations": annotations({f"k{i}": "" for i in range(16)}),
    "annotation key of 64 and text of 500 characters": annotations({"k" * 64: "v" * 500}),
    "annotation key of one character": annotations({"k": "v"}),
    "identifier of 48 characters": edit(lambda s: s.update(scenario_id="a" + "9" * 47)),
    "identifier of one character": edit(lambda s: s.update(scenario_id="a")),
    "one interval": lambda: sized(intervals=1),
    "96 intervals": lambda: sized(intervals=96),
    "last interval ends at 86400 s": interval(end_s=86400),
    "two nodes": lambda: sized(nodes=2),
    "16 nodes": lambda: sized(nodes=16),
    "smallest base power": quantity("base", "apparent_power", value=1000),
    "largest base power": quantity("base", "apparent_power", value=1e9),
    "smallest base voltage": quantity("base", "voltage_line_to_line", value=100),
    "largest base voltage": quantity("base", "voltage_line_to_line", value=1e5),
    "lowest root voltage": quantity("network", "root_voltage", value=.9),
    "highest root voltage": quantity("network", "root_voltage", value=1.1),
    "zero impedance": edit(lambda s: [s["network"]["branches"][0][k].update(value=0) for k in ("resistance", "reactance")]),
    "largest impedance": edit(lambda s: [s["network"]["branches"][0][k].update(value=.2) for k in ("resistance", "reactance")]),
    "smallest rating": quantity("network", "branches", 0, "rating", value=1),
    "largest rating": quantity("network", "branches", 0, "rating", value=1e9),
    "largest load": profile("load", 1e6),
    "largest reactive load": profile("reactive_load", 1e6),
    "largest generation fully curtailed": edit(lambda s: [s["profiles"][1][k]["values"].__setitem__(1, 1e6)
                                                          for k in ("generation_available", "curtailment")]),
    "smallest capacity": edit(lambda s: [s["storage"][k].update(value=1) for k in ("capacity", "initial_energy")]),
    "largest capacity initially full": edit(lambda s: [s["storage"][k].update(value=1e12) for k in ("capacity", "initial_energy")]),
    "initially empty": quantity("storage", "initial_energy", value=0),
    "no storage power": edit(lambda s: [s["storage"][k].update(value=0) for k in ("charge_limit", "discharge_limit")]),
    "largest storage power": edit(lambda s: [s["storage"][k].update(value=1e6) for k in ("charge_limit", "discharge_limit")]),
    "lowest efficiencies": edit(lambda s: [s["storage"][k].update(value=.01) for k in ("charge_efficiency", "discharge_efficiency")]),
    "lossless storage": edit(lambda s: [s["storage"][k].update(value=1) for k in ("charge_efficiency", "discharge_efficiency")]),
    "largest charge schedule": schedule(1e6),
    "largest discharge schedule": schedule(-1e6),
    "widest voltage limits": edit(lambda s: (s["limits"]["voltage_min"].update(value=.9), s["limits"]["voltage_max"].update(value=1.1))),
    "equal voltage limits": edit(lambda s: (s["limits"]["voltage_min"].update(value=1.), s["limits"]["voltage_max"].update(value=1.))),
}

REJECTED = {
    "must contain 1–120 printable characters": {
        "empty title": edit(lambda s: s.update(title="")),
        "title of 121 characters": edit(lambda s: s.update(title="x" * 121)),
        "title with a control character": edit(lambda s: s.update(title="fictional\x1ffeeder")),
        "title with a line break": edit(lambda s: s.update(title="fictional\nfeeder")),
        "title with DEL": edit(lambda s: s.update(title="fictional\x7ffeeder")),
        "title is not text": edit(lambda s: s.update(title=["feeder"])),
    },
    "must be at most 16 short text pairs": {
        "17 annotations": annotations({f"k{i}": "" for i in range(17)}),
        "empty annotation key": annotations({"": "x"}),
        "annotation key of 65 characters": annotations({"k" * 65: "x"}),
        "annotation text of 501 characters": annotations({"k": "v" * 501}),
        "annotation value is not text": annotations({"k": 1}),
        "one invalid annotation among valid ones": annotations({"k": "v", "note": "x" * 501}),
        "annotations are not an object": annotations([["k", "v"]]),
    },
    "use 1–48 lowercase letters, digits or hyphens": {
        "identifier of 49 characters": edit(lambda s: s.update(scenario_id="a" + "9" * 48)),
        "empty identifier": edit(lambda s: s.update(scenario_id="")),
        "identifier beginning with a digit": edit(lambda s: s.update(scenario_id="9a")),
        "identifier with upper case": edit(lambda s: s.update(scenario_id="Orchard")),
        "identifier with a trailing line break": edit(lambda s: s.update(scenario_id="orchard\n")),
        "identifier is not text": edit(lambda s: s.update(scenario_id=7)),
        "interval identifier with a space": interval(id="i 3"),
    },
    "must be an array with 1–96 entries": {
        "no interval": edit(lambda s: s.update(intervals=[])),
        "97 intervals": edit(lambda s: s.update(intervals=[dict(id=f"i{k}", start_s=k, end_s=k + 1) for k in range(97)])),
    },
    "intervals must be positive, contiguous, start at 0 and end by 86400 s": {
        "interval ends after one day": interval(end_s=86401),
        "empty interval": interval(end_s=10800),
        "reversed interval": interval(end_s=10799),
        "gap before an interval": interval(start_s=10801),
        "overlap with the previous interval": interval(start_s=10799),
        "first interval starts late": edit(lambda s: s["intervals"][0].update(start_s=1)),
    },
    "interval endpoints must be integer seconds": {
        "fractional endpoint": interval(end_s=14400.),
        "Boolean endpoint": edit(lambda s: s["intervals"][0].update(start_s=False)),
    },
    "duplicate interval ID": {"repeated interval identifier": interval(id="i0")},
    "must be an array with 2–16 entries": {
        "one node": edit(lambda s: s["network"].update(nodes=["grid"])),
        "17 nodes": lambda: sized(nodes=17),
    },
    "node IDs must be unique and include the root": {
        "repeated node": edit(lambda s: s["network"].update(nodes=["grid", "orchard", "orchard"])),
        "root is not a node": edit(lambda s: s["network"].update(root="substation")),
    },
    "must be an array with 2–2 entries": {
        "missing branch": edit(lambda s: s["network"]["branches"].pop()),
        "extra branch": edit(lambda s: s["network"]["branches"].append(copy.deepcopy(s["network"]["branches"][0]))),
        "one policy": edit(lambda s: s["policies"].pop()),
        "three policies": edit(lambda s: s["policies"].append(copy.deepcopy(s["policies"][1]))),
        "missing profile": edit(lambda s: s["profiles"].pop()),
    },
    "must be finite and in": {
        "base power below 1 kVA": quantity("base", "apparent_power", value=999.9),
        "base power above 1 GVA": quantity("base", "apparent_power", value=1.0000001e9),
        "base voltage below 100 V": quantity("base", "voltage_line_to_line", value=99.9),
        "base voltage above 100 kV": quantity("base", "voltage_line_to_line", value=100000.1),
        "root voltage below 0.9 pu": quantity("network", "root_voltage", value=.8999),
        "root voltage above 1.1 pu": quantity("network", "root_voltage", value=1.1001),
        "negative resistance": quantity("network", "branches", 0, "resistance", value=-1e-9),
        "resistance above 0.2 pu": quantity("network", "branches", 0, "resistance", value=.2001),
        "negative reactance": quantity("network", "branches", 0, "reactance", value=-1e-9),
        "reactance above 0.2 pu": quantity("network", "branches", 0, "reactance", value=.2001),
        "rating below 1 VA": quantity("network", "branches", 0, "rating", value=.999),
        "rating above 1 GVA": quantity("network", "branches", 0, "rating", value=1.0000001e9),
        "negative load": profile("load", -1e-9),
        "load above 1 MW": profile("load", 1000000.1),
        "negative reactive load": profile("reactive_load", -1e-9),
        "reactive load above 1 Mvar": profile("reactive_load", 1000000.1),
        "generation above 1 MW": profile("generation_available", 1000000.1),
        "negative curtailment": profile("curtailment", -1e-9),
        "capacity below 1 J": edit(lambda s: (s["storage"]["capacity"].update(value=.999), s["storage"]["initial_energy"].update(value=0))),
        "capacity above 1e12 J": quantity("storage", "capacity", value=1.0000001e12),
        "negative initial energy": quantity("storage", "initial_energy", value=-1e-9),
        "negative charge limit": quantity("storage", "charge_limit", value=-1e-9),
        "charge limit above 1 MW": quantity("storage", "charge_limit", value=1000000.1),
        "negative discharge limit": quantity("storage", "discharge_limit", value=-1e-9),
        "discharge limit above 1 MW": quantity("storage", "discharge_limit", value=1000000.1),
        "charge efficiency below 0.01": quantity("storage", "charge_efficiency", value=.0099),
        "charge efficiency above 1": quantity("storage", "charge_efficiency", value=1.0001),
        "discharge efficiency below 0.01": quantity("storage", "discharge_efficiency", value=.0099),
        "discharge efficiency above 1": quantity("storage", "discharge_efficiency", value=1.0001),
        "schedule above 1 MW": schedule(1000000.1),
        "schedule below -1 MW": schedule(-1000000.1),
        "voltage minimum below 0.9 pu": quantity("limits", "voltage_min", value=.8999),
        "voltage minimum above 1.1 pu": edit(lambda s: [s["limits"][k].update(value=1.1001) for k in ("voltage_min", "voltage_max")]),
        "voltage maximum above 1.1 pu": quantity("limits", "voltage_max", value=1.1001),
        "voltage maximum below 0.9 pu": edit(lambda s: [s["limits"][k].update(value=.8999) for k in ("voltage_min", "voltage_max")]),
    },
    "curtailment cannot exceed available generation": {
        "curtailment above generation": profile("curtailment", 50000.1),
    },
    "initial energy exceeds capacity": {
        "initial energy above capacity": quantity("storage", "initial_energy", value=72000000.1),
    },
    "voltage minimum exceeds maximum": {
        "reversed voltage limits": edit(lambda s: (s["limits"]["voltage_min"].update(value=1.01), s["limits"]["voltage_max"].update(value=1.))),
    },
    "must name a non-root node": {
        "storage at the root": edit(lambda s: s["storage"].update(node_id="grid")),
        "storage at an unknown node": edit(lambda s: s["storage"].update(node_id="barn")),
        "storage node is not text": edit(lambda s: s["storage"].update(node_id=["workshop"])),
    },
    "one profile is required for each non-root node": {
        "profile for the root": edit(lambda s: s["profiles"][0].update(node_id="grid")),
        "two profiles for one node": edit(lambda s: s["profiles"].__setitem__(1, copy.deepcopy(s["profiles"][0]))),
        "profile node is not text": edit(lambda s: s["profiles"][0].update(node_id=1)),
    },
    "idle baseline must have exactly zero storage dispatch": {
        "baseline dispatches once": edit(lambda s: s["policies"][0]["schedule"]["values"].__setitem__(3, 1e-9)),
    },
}


class ScenarioBounds(unittest.TestCase):
    def test_values_on_each_bound_are_admitted_unchanged(self):
        for label, build in ADMITTED.items():
            with self.subTest(case=label):
                s = build()
                before = copy.deepcopy(s)
                self.assertIs(validate_scenario(s), s)
                self.assertEqual(s, before)

    def test_values_beyond_each_bound_are_rejected_by_their_rule(self):
        for message, cases in REJECTED.items():
            for label, build in cases.items():
                with self.subTest(case=label):
                    with self.assertRaises(ContractError) as caught:
                        validate_scenario(build())
                    self.assertIn(message, caught.exception.message)

    def test_json_size_and_depth_limits_are_exact(self):
        def nested(wrap):
            value = 0
            for _ in range(32):
                value = wrap(value)
            return value
        self.assertEqual(decode_json(b"[" * 32 + b"0" + b"]" * 32), nested(lambda value: [value]))
        self.assertEqual(decode_json(b'{"a":' * 32 + b"0" + b"}" * 32), nested(lambda value: {"a": value}))
        for document in (b"[" * 33 + b"0" + b"]" * 33, b'{"a":' * 33 + b"0" + b"}" * 33):
            with self.assertRaisesRegex(ContractError, "nesting exceeds 32 levels"):
                decode_json(document)
        exact = b"[" + b" " * (MAX_INPUT_BYTES - 2) + b"]"
        self.assertEqual((len(exact), decode_json(exact)), (1024 * 1024, []))
        self.assertEqual(decode_json(b"[]  ", 4), [])
        with self.assertRaisesRegex(ContractError, "exceeds the 3-byte limit"):
            decode_json(b"[]  ", 3)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "document.json"
            path.write_bytes(exact)
            self.assertEqual(load_json(path), [])
            path.write_bytes(exact + b" ")
            with self.assertRaisesRegex(ContractError, "exceeds the 1048576-byte limit"):
                load_json(path)
            self.assertEqual(load_json(path, MAX_INPUT_BYTES + 1), [])
            with self.assertRaisesRegex(ContractError, "cannot read JSON"):
                load_json(Path(directory) / "missing.json")


# The bundled feeder: grid -> orchard -> workshop, 100 kVA base, four one-hour intervals.
LOAD = {"orchard": [18000, 22000, 32000, 24000], "workshop": [14000, 16000, 30000, 18000]}
REACTIVE = {"orchard": [3600, 4400, 6400, 4800], "workshop": [2800, 3200, 6000, 3600]}
GENERATION, CURTAILMENT = [0, 50000, 8000, 0], [0, 2000, 0, 0]
DISPATCH = {"baseline": [0, 0, 0, 0], "candidate": [0, 10000, -8100, 0]}


def hand_reference(policy):
    """Lossless radial flows and squared-voltage drops written out for the three-node chain."""
    squared, loading, imports = [1.] * 4, [], []
    for t in range(4):
        workshop_p = LOAD["workshop"][t] - (GENERATION[t] - CURTAILMENT[t]) + DISPATCH[policy][t]
        workshop_q = REACTIVE["workshop"][t]
        feeder_p, feeder_q = workshop_p + LOAD["orchard"][t], workshop_q + REACTIVE["orchard"][t]
        orchard = 1 - 2 * (.015 * feeder_p + .01 * feeder_q) / 100000
        squared += [orchard, orchard - 2 * (.02 * workshop_p + .01 * workshop_q) / 100000]
        loading += [math.hypot(feeder_p, feeder_q) / 60000, math.hypot(workshop_p, workshop_q) / 40000]
        imports.append(feeder_p)
    charge = sum(max(x, 0) for x in DISPATCH[policy]) * 3600
    discharge = sum(max(-x, 0) for x in DISPATCH[policy]) * 3600
    return dict(
        import_energy=sum(max(x, 0) for x in imports) * 3600, export_energy=sum(max(-x, 0) for x in imports) * 3600,
        net_import_energy=sum(imports) * 3600, served_load_energy=sum(map(sum, LOAD.values())) * 3600,
        unserved_load_energy=0, available_generation_energy=sum(GENERATION) * 3600,
        injected_generation_energy=(sum(GENERATION) - sum(CURTAILMENT)) * 3600, curtailed_potential_energy=sum(CURTAILMENT) * 3600,
        storage_charge_energy=charge, storage_discharge_energy=discharge,
        storage_conversion_loss=.1 * charge + (1 / .9 - 1) * discharge,
        initial_storage_energy=36000000, final_storage_energy=36000000 + .9 * charge - discharge / .9,
        peak_import_power=max(imports), min_voltage=math.sqrt(min(squared)), max_voltage=math.sqrt(max(squared)),
        max_loading=max(loading))


def declared(unit, basis, sign, location, aggregation):
    return dict(unit=unit, basis=basis, sign=sign, location=location, support=dict(start_s=0, end_s=14400, aggregation=aggregation))


def energy(location, sign="nonnegative", basis="real_energy", aggregation="integral"):
    return declared("J", basis, sign, location, aggregation)


METRIC_DECLARATIONS = dict(
    import_energy=energy("grid"), export_energy=energy("grid"), net_import_energy=energy("grid", "import_positive"),
    served_load_energy=energy("network"), unserved_load_energy=energy("network"),
    available_generation_energy=energy("network"), injected_generation_energy=energy("network"),
    curtailed_potential_energy=energy("network"), storage_charge_energy=energy("workshop"),
    storage_discharge_energy=energy("workshop"), storage_conversion_loss=energy("workshop"),
    initial_storage_energy=energy("workshop", "stored_energy_positive", "stored_energy", "state_start"),
    final_storage_energy=energy("workshop", "stored_energy_positive", "stored_energy", "state_end"),
    peak_import_power=declared("W", "three_phase_total", "nonnegative", "grid", "maximum"),
    min_voltage=declared("pu", "voltage_base", "nonnegative", "all_nodes", "minimum"),
    max_voltage=declared("pu", "voltage_base", "nonnegative", "all_nodes", "maximum"),
    max_loading=declared("1", "apparent_power_over_rating", "nonnegative", "all_branches", "maximum"))
LEDGER_DECLARATIONS = dict(
    real_energy_residual=declared("J", "real_energy_balance", "signed_residual", "network", "integral"),
    max_interval_real_energy_residual=declared("J", "real_energy_balance", "nonnegative", "network", "maximum"),
    max_real_node_residual=declared("W", "three_phase_total", "nonnegative", "all_nodes", "maximum"),
    max_reactive_node_residual=declared("var", "three_phase_total", "nonnegative", "all_nodes", "maximum"))


class MetricControls(unittest.TestCase):
    def setUp(self):
        self.scenario = example_scenario()

    def result(self, policy, change=None, scenario=None):
        scenario = self.scenario if scenario is None else scenario
        raw = generate(scenario, policy)
        if change:
            change(raw["intervals"])
        return evaluate(scenario, raw, policy)

    def test_every_metric_matches_the_hand_reference_and_its_declaration(self):
        self.assertEqual(set(METRIC_DECLARATIONS), set(METRIC_UNITS))
        for policy in ("baseline", "candidate"):
            with self.subTest(policy=policy):
                r = self.result(policy)
                self.assertEqual((r["state"], r["findings"], r["comparison_eligible"]), ("COMPLETED_VALID", [], True))
                expected = hand_reference(policy)
                self.assertEqual(set(r["metrics"]), set(expected))
                for key, value in expected.items():
                    self.assertAlmostEqual(r["metrics"][key]["value"], value, delta=1e-6 if METRIC_UNITS[key] in "JW" else 1e-12, msg=key)
                    self.assertEqual({k: v for k, v in r["metrics"][key].items() if k != "value"}, METRIC_DECLARATIONS[key], key)
                self.assertEqual(set(r["ledger"]), set(LEDGER_DECLARATIONS))
                for key, declaration in LEDGER_DECLARATIONS.items():
                    self.assertEqual({k: v for k, v in r["ledger"][key].items() if k != "value"}, declaration, key)
                    self.assertAlmostEqual(r["ledger"][key]["value"], 0, delta=1e-6, msg=key)
                    if key != "real_energy_residual":
                        self.assertGreaterEqual(r["ledger"][key]["value"], 0, key)

    def test_ledger_reports_the_largest_absolute_residual_inside_the_allowance(self):
        def lower(section, field, amount, index=2):
            def change(intervals):
                intervals[index][section][field]["value"] -= amount
            return change
        # Each perturbation is far inside its identity allowance, so the result stays valid.
        for key, change, expected in (("max_real_node_residual", lower("grid", "import_power", 5e-7), 5e-7),
                                      ("max_reactive_node_residual", lower("grid", "reactive_power", 5e-7), 5e-7),
                                      ("max_interval_real_energy_residual", lower("grid", "import_power", 5e-7), 5e-7 * 3600)):
            with self.subTest(ledger=key):
                r = self.result("candidate", change)
                self.assertEqual(r["state"], "COMPLETED_VALID", r["findings"])
                self.assertAlmostEqual(r["ledger"][key]["value"], expected, delta=expected * 1e-3)
        r = self.result("candidate", lower("grid", "import_power", 5e-7))
        self.assertAlmostEqual(r["ledger"]["real_energy_residual"]["value"], -5e-7 * 3600, delta=1e-6)

    def test_identity_allowance_has_an_absolute_and_a_relative_part(self):
        def shift(section, field, amount):
            def change(intervals):
                intervals[2][section][field]["value"] += amount
            return change
        # Grid exchange near 45.9 kW: allowance 1e-6 + 1e-11 * 91800 W, about 1.9e-6 W.
        # Storage continuity near 68.4 MJ: allowance 1e-6 + 1e-11 * 136.8e6 J, about 1.37e-3 J.
        for section, field, inside, outside, code in (("grid", "import_power", 1.4e-6, 2.6e-6, "GRID_EXCHANGE"),
                                                      ("grid", "import_power", -1.4e-6, -2.6e-6, "GRID_EXCHANGE"),
                                                      ("storage", "energy_start", 9e-4, 2.1e-3, "STORAGE_CONTINUITY"),
                                                      ("storage", "energy_start", -9e-4, -2.1e-3, "STORAGE_CONTINUITY")):
            with self.subTest(field=field, inside=inside):
                self.assertEqual(self.result("candidate", shift(section, field, inside))["state"], "COMPLETED_VALID")
                r = self.result("candidate", shift(section, field, outside))
                self.assertEqual((r["state"], r["metrics"]), ("INVALID_RESULT", {}))
                self.assertIn(code, {f["code"] for f in r["findings"]})

    def test_small_identities_use_the_absolute_allowance(self):
        def at(section, field, value, index=1):
            def change(intervals):
                record = intervals[2][section]
                (record[index] if isinstance(record, list) else record)[field]["value"] += value
            return change
        # Unserved load is zero, so only the absolute 1e-6 W part applies; loading uses a fixed 1e-10.
        for change_inside, change_outside, code in ((at("nodes", "unserved_load", 7e-7), at("nodes", "unserved_load", 1.5e-6), "NO_SHEDDING"),
                                                    (at("branches", "loading", 7e-11), at("branches", "loading", 1.5e-10), "LOADING_IDENTITY"),
                                                    (at("branches", "loading", -7e-11), at("branches", "loading", -1.5e-10), "LOADING_IDENTITY")):
            with self.subTest(code=code):
                self.assertEqual(self.result("candidate", change_inside)["state"], "COMPLETED_VALID")
                r = self.result("candidate", change_outside)
                self.assertEqual(r["state"], "INVALID_RESULT")
                self.assertIn(code, {f["code"] for f in r["findings"]})

    def test_storage_may_reach_exactly_empty(self):
        s = example_scenario()
        s["storage"]["initial_energy"]["value"] = 32400000
        s["policies"][1]["schedule"]["values"] = [-8100, 10000, 0, 0]
        r = self.result("candidate", scenario=s)
        self.assertEqual((r["state"], r["findings"]), ("COMPLETED_VALID", []))
        self.assertEqual(generate(s, "candidate")["intervals"][0]["storage"]["energy_end"]["value"], 0)
        s["storage"]["initial_energy"]["value"] = 32399999
        r = self.result("candidate", scenario=s)
        self.assertEqual((r["state"], {f["code"] for f in r["findings"]}), ("COMPLETED_INFEASIBLE", {"STORAGE_ENERGY"}))

    def test_final_storage_finding_names_the_last_interval_and_storage_node(self):
        s = example_scenario()
        s["policies"][1]["schedule"]["values"][0] = 1000
        r = self.result("candidate", scenario=s)
        self.assertEqual(r["state"], "COMPLETED_INFEASIBLE")
        self.assertEqual([(f["code"], f["location"], f["interval"]) for f in r["findings"]],
                         [("FINAL_STORAGE_EQUALITY", "workshop", "i3")])

    def test_voltage_above_the_model_domain_is_its_own_finding(self):
        # 1.1 pu at the root and 50 kW exported through 0.2 + 0.2 pu raises the far node above 1.1 pu.
        s = example_scenario()
        s["network"]["root_voltage"]["value"] = 1.1
        s["limits"]["voltage_max"]["value"] = 1.1
        for branch in s["network"]["branches"]:
            branch["resistance"]["value"], branch["reactance"]["value"] = .2, 0
            branch["rating"]["value"] = 1e9
        for p in s["profiles"]:
            for field in ("load", "reactive_load", "curtailment"):
                p[field]["values"] = [0] * 4
        s["profiles"][1]["generation_available"]["values"] = [0, 50000, 0, 0]
        s["policies"][1]["schedule"]["values"] = [0] * 4
        r = self.result("baseline", scenario=s)
        self.assertEqual(r["state"], "COMPLETED_INFEASIBLE")
        self.assertEqual({(f["code"], f["location"], f["interval"]) for f in r["findings"]},
                         {(code, node, "i1") for code in ("MODEL_DOMAIN_VOLTAGE", "VOLTAGE_LIMIT") for node in ("orchard", "workshop")})
        self.assertAlmostEqual(r["metrics"]["max_voltage"]["value"], math.sqrt(1.21 + 2 * .4 * .5), delta=1e-12)
        self.assertTrue(all("maximum" in f["message"] for f in r["findings"]))

    def test_raw_quantities_are_bounded(self):
        def set_load(value):
            def change(intervals):
                intervals[0]["nodes"][1]["load"]["value"] = value
            return change
        for value in (2e15, -2e15, 10 ** 400):
            r = self.result("baseline", set_load(value))
            self.assertEqual((r["state"], [f["code"] for f in r["findings"]]), ("INVALID_RESULT", ["RAW_CONTRACT"]))
        r = self.result("baseline", set_load(1e15))
        self.assertEqual(r["state"], "INVALID_RESULT")
        self.assertNotIn("RAW_CONTRACT", {f["code"] for f in r["findings"]})


class ComparisonControls(unittest.TestCase):
    def setUp(self):
        s = example_scenario()
        self.results = [evaluate(s, generate(s, p), p) for p in ("baseline", "candidate")]

    def compared(self, change, both=True):
        results = copy.deepcopy(self.results)
        for result in results if both else results[1:]:
            change(result)
        return compare(results)

    def test_every_difference_is_candidate_minus_baseline_with_retained_declaration(self):
        c = compare(self.results)
        self.assertEqual((c["state"], set(c["differences"])), ("INDETERMINATE", set(METRIC_UNITS)))
        baseline, candidate = hand_reference("baseline"), hand_reference("candidate")
        for key, difference in c["differences"].items():
            self.assertAlmostEqual(difference["value"], candidate[key] - baseline[key], delta=1e-6 if METRIC_UNITS[key] in "JW" else 1e-12, msg=key)
            self.assertEqual({k: v for k, v in difference.items() if k != "value"},
                             dict(METRIC_DECLARATIONS[key], sign="candidate_minus_baseline"), key)
        self.assertEqual(compare(self.results[::-1]), c)

    def test_identity_gates_apply_even_when_both_results_agree(self):
        for field, value in (("model_id", "another-model/v1"), ("schema_version", "grid-horizons.result/v0"),
                             ("evaluator_version", "independent-incidence/v0"), ("scenario_sha256", ""),
                             ("scenario_sha256", "0" * 63), ("scenario_sha256", "G" * 64), ("scenario_sha256", "0" * 63 + "g"),
                             ("raw_sha256", None), ("raw_sha256", "0" * 65), ("comparison_eligible", 1)):
            with self.subTest(field=field, value=value):
                self.assertEqual(self.compared(lambda r: r.__setitem__(field, value))["state"], "INELIGIBLE")
        self.assertEqual(self.compared(lambda r: r.__setitem__("raw_sha256", "0" * 64))["state"], "INDETERMINATE")
        self.assertEqual(self.compared(lambda r: r.__setitem__("raw_sha256", "0" * 65), both=False)["state"], "INELIGIBLE")
        self.assertEqual(compare([self.results[0], "candidate"])["state"], "INELIGIBLE")

    def test_metric_evidence_must_be_complete_declared_and_bounded(self):
        def metric(key, **fields):
            return lambda r: r["metrics"][key].update(fields)
        ineligible = (
            lambda r: r["metrics"].pop("max_loading"),
            lambda r: r["metrics"].__setitem__("score", copy.deepcopy(r["metrics"]["max_loading"])),
            lambda r: r.__setitem__("metrics", None),
            lambda r: r["metrics"].__setitem__("max_loading", 1.),
            lambda r: r["metrics"]["max_loading"].pop("basis"),
            lambda r: r["metrics"]["max_loading"].__setitem__("note", "x"),
            metric("max_loading", value=1.0000001e15), metric("max_loading", value=-1.0000001e15),
            metric("max_loading", location=""), metric("max_loading", basis="voltage_base"),
            metric("net_import_energy", sign="nonnegative"), metric("min_voltage", unit="1"),
            metric("max_loading", support=dict(start_s=0, end_s=0, aggregation="maximum")),
            metric("max_loading", support=dict(start_s=0, end_s=86401, aggregation="maximum")),
            metric("max_loading", support=dict(start_s=1, end_s=14400, aggregation="maximum")),
            metric("max_loading", support=dict(start_s=0, end_s=14400, aggregation="minimum")),
            metric("max_loading", support=dict(start_s=0, end_s=7200, aggregation="maximum")),
            metric("max_loading", support=dict(start_s=0, end_s=14400, aggregation="maximum", note="x")),
            metric("initial_storage_energy", support=dict(start_s=0, end_s=14400, aggregation="state_end")),
        )
        for index, change in enumerate(ineligible):
            with self.subTest(both=index):
                self.assertEqual(self.compared(change)["state"], "INELIGIBLE")
            with self.subTest(candidate_only=index):
                self.assertEqual(self.compared(change, both=False)["state"], "INELIGIBLE")
        eligible = (metric("max_loading", value=1e15), metric("max_loading", value=-1e15), metric("max_loading", value=0),
                    metric("max_loading", location="another-declared-location"))
        for index, change in enumerate(eligible):
            with self.subTest(eligible=index):
                self.assertEqual(self.compared(change)["state"], "INDETERMINATE")
        def ending(end_s):
            return lambda r: [q["support"].update(end_s=end_s) for q in r["metrics"].values()]
        self.assertEqual(self.compared(ending(86400))["state"], "INDETERMINATE")
        self.assertEqual(self.compared(ending(86400), both=False)["state"], "INELIGIBLE")
        for end_s in (0, 86401):
            self.assertEqual(self.compared(ending(end_s))["state"], "INELIGIBLE", end_s)


if __name__ == "__main__":
    unittest.main()
