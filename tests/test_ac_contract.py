"""Boundary checks for the AC scenario contract and its producer.

Each admitted value sits on a documented bound and each rejection names the rule
that must refuse it, so a relaxed or misplaced limit cannot pass unnoticed.
"""

from __future__ import annotations

import copy
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from grid_horizons import ac
from grid_horizons.ac_check import evaluate


def resized(intervals):
    """The example reduced to explicit interval durations."""
    s = ac.example(steps=24)
    count = len(intervals)
    s["dt_hours"] = list(intervals)
    for key in ("load_kw", "reactive_kvar", "solar_kw"):
        s[key] = [s[key][index % 24] for index in range(count)]
    for policy in s["policies"]:
        policy["dispatch_kw"] = [0.] * count
        policy["tap"] = policy["tap"][:1] * count
    return s


def chain(buses):
    """A radial chain with the example's profiles repeated across buses."""
    s = ac.example(steps=24)
    s["branches"] = [dict(parent=i, child=i + 1, r_pu=.004, x_pu=.003, current_limit_pu=5.)
                     for i in range(buses - 1)]
    for key in ("load_kw", "reactive_kvar", "solar_kw"):
        s[key] = [[0.] + [row[1 + i % 12] for i in range(buses - 1)] for row in s[key]]
    s["storage"]["node"] = 1
    return s


def policies(count):
    s = ac.example(steps=24)
    s["policies"] = [s["policies"][0]] + [dict(id=f"p{i}", dispatch_kw=[0.] * 24, tap=[0] * 24)
                                          for i in range(count - 1)]
    return s


def edit(change, base=None):
    def build():
        s = ac.example(steps=24) if base is None else base()
        change(s)
        return s
    return build


def branch(**fields):
    return edit(lambda s: s["branches"][3].update(fields))


def storage(**fields):
    return edit(lambda s: s["storage"].update(fields))


def solver(**fields):
    return edit(lambda s: s["solver"].update(fields))


def policy(**fields):
    return edit(lambda s: s["policies"][1].update(fields))


def profile_value(key, value):
    return edit(lambda s: s[key][5].__setitem__(4, value))


def values(first, rest=0., count=24):
    return [first] + [rest] * (count - 1)


ADMITTED = {
    "name of one character": edit(lambda s: s.update(name="x")),
    "name of 160 characters": edit(lambda s: s.update(name="x" * 160)),
    "empty generator": edit(lambda s: s["provenance"].update(generator="")),
    "generator of 100 characters": edit(lambda s: s["provenance"].update(generator="g" * 100)),
    "negative seed": edit(lambda s: s["provenance"].update(seed=-3)),
    "smallest base": edit(lambda s: s.update(base_kva=1, base_kv=.1)),
    "largest base": edit(lambda s: s.update(base_kva=100000, base_kv=100)),
    "one 24 hour interval": lambda: resized([24.]),
    "shortest interval": lambda: resized([1 / 3600, 24 - 1 / 3600]),
    "480 intervals": lambda: ac.example(steps=480),
    "day within 1e-8 hours": edit(lambda s: s["dt_hours"].__setitem__(0, 1 + 5e-9)),
    "two buses": lambda: chain(2),
    "33 buses": lambda: chain(33),
    "branch from the root": branch(parent=0),
    "branch from its predecessor": branch(parent=3),
    "smallest resistance": branch(r_pu=1e-6),
    "largest impedance": branch(r_pu=.2, x_pu=.2),
    "zero reactance": branch(x_pu=0),
    "smallest current limit": branch(current_limit_pu=.001),
    "largest current limit": branch(current_limit_pu=100),
    "largest load": profile_value("load_kw", 10000),
    "largest reactive load": profile_value("reactive_kvar", 10000),
    "largest solar": profile_value("solar_kw", 10000),
    "widest voltage limits": edit(lambda s: s.update(voltage_limits_pu=[.8, 1.2])),
    "tightest solver tolerance": solver(tolerance=1e-13),
    "loosest solver tolerance": solver(tolerance=1e-3),
    "one iteration": solver(max_iterations=1),
    "100 iterations": solver(max_iterations=100),
    "storage at first bus": storage(node=1),
    "storage at last bus": storage(node=12),
    "smallest capacity": storage(capacity_kwh=.001, initial_kwh=0),
    "largest capacity": storage(capacity_kwh=10000),
    "initially full": storage(initial_kwh=80.),
    "initially empty": storage(initial_kwh=0),
    "no storage power": storage(power_kw=0),
    "largest storage power": storage(power_kw=10000),
    "lowest efficiencies": storage(eta_charge=.5, eta_discharge=.5),
    "lossless storage": storage(eta_charge=1, eta_discharge=1),
    "baseline alone": lambda: policies(1),
    "16 policies": lambda: policies(16),
    "policy id of one character": policy(id="x"),
    "policy id of 40 characters": policy(id="a" * 40),
    "policy id with hyphen and underscore": policy(id="Peak-shave_2"),
    "largest dispatch": policy(dispatch_kw=values(10000., -10000.)),
    "extreme taps": policy(tap=values(4, -4)),
}

REJECTED = {
    "unsupported or missing fields": {
        "extra scenario field": edit(lambda s: s.update(outage=True)),
        "missing scenario field": edit(lambda s: s.pop("solver")),
        "extra provenance field": edit(lambda s: s["provenance"].update(note="x")),
        "extra branch field": branch(length_km=1),
        "missing branch field": edit(lambda s: s["branches"][3].pop("x_pu")),
        "extra solver field": solver(method="newton"),
        "extra storage field": storage(degradation=0),
        "extra policy field": policy(kind="fixed"),
        "scenario is not an object": lambda: [ac.example(steps=24)],
    },
    "unsupported schema/model": {
        "other schema": edit(lambda s: s.update(schema="grid-horizons.ac-scenario/v1")),
        "other model": edit(lambda s: s.update(model="balanced-radial-pq/v1")),
    },
    "name: 1..160 characters": {
        "empty name": edit(lambda s: s.update(name="")),
        "name of 161 characters": edit(lambda s: s.update(name="x" * 161)),
        "name is not text": edit(lambda s: s.update(name=["x"])),
    },
    "only original synthetic AGPL data admitted": {
        "other provenance kind": edit(lambda s: s["provenance"].update(kind="OBSERVED")),
        "other license": edit(lambda s: s["provenance"].update(license="MIT")),
    },
    "generator string": {
        "generator of 101 characters": edit(lambda s: s["provenance"].update(generator="g" * 101)),
        "generator is not text": edit(lambda s: s["provenance"].update(generator=["canopy13/v1"])),
    },
    "seed must be integer": {
        "Boolean seed": edit(lambda s: s["provenance"].update(seed=True)),
        "fractional seed": edit(lambda s: s["provenance"].update(seed=17.)),
    },
    "base out of domain": {
        "base power below 1 kVA": edit(lambda s: s.update(base_kva=.999)),
        "base power above 100 MVA": edit(lambda s: s.update(base_kva=100000.5)),
        "base voltage below 0.1 kV": edit(lambda s: s.update(base_kv=.099)),
        "base voltage above 100 kV": edit(lambda s: s.update(base_kv=100.5)),
        "Boolean base": edit(lambda s: s.update(base_kva=True)),
    },
    "1..480 intervals": {
        "no interval": edit(lambda s: s.update(dt_hours=[])),
        "481 intervals": edit(lambda s: s.update(dt_hours=[24 / 481] * 481)),
        "durations are not an array": edit(lambda s: s.update(dt_hours=tuple(s["dt_hours"]))),
    },
    "positive intervals must sum to 24 hours": {
        "day too long": edit(lambda s: s["dt_hours"].__setitem__(0, 1 + 1.5e-8)),
        "day too short": edit(lambda s: s["dt_hours"].__setitem__(0, 1 - 1.5e-8)),
        "interval under one second": lambda: resized([1 / 3601, 24 - 1 / 3601]),
        "zero interval": lambda: resized([0., 24.]),
        "textual duration": edit(lambda s: s["dt_hours"].__setitem__(0, "1")),
    },
    "2..33 buses": {
        "no branch": edit(lambda s: s.update(branches=[])),
        "34 buses": lambda: chain(34),
        "branches are not an array": edit(lambda s: s.update(branches=tuple(s["branches"]))),
    },
    "ordered connected radial topology required": {
        "branch from itself": branch(parent=4),
        "branch from a later bus": branch(parent=5),
        "negative parent": branch(parent=-1),
        "Boolean parent": branch(parent=True),
        "child out of order": branch(child=5),
        "fractional child": branch(child=4.),
    },
    "branch outside domain": {
        "resistance below 1e-6": branch(r_pu=9e-7),
        "resistance above 0.2": branch(r_pu=.21),
        "negative reactance": branch(x_pu=-1e-9),
        "reactance above 0.2": branch(x_pu=.21),
        "current limit below 0.001": branch(current_limit_pu=.0009),
        "current limit above 100": branch(current_limit_pu=100.5),
        "Boolean resistance": branch(r_pu=True),
    },
    "profile length mismatch": {
        "load misses an interval": edit(lambda s: s["load_kw"].pop()),
        "reactive load misses an interval": edit(lambda s: s["reactive_kvar"].pop()),
        "solar misses an interval": edit(lambda s: s["solar_kw"].pop()),
        "profile is not an array": edit(lambda s: s.update(solar_kw=tuple(s["solar_kw"]))),
    },
    "profile dimensions, signs or units invalid; root must be zero": {
        "row misses a bus": edit(lambda s: s["load_kw"][5].pop()),
        "row has an extra bus": edit(lambda s: s["solar_kw"][5].append(0.)),
        "root load": edit(lambda s: s["load_kw"][5].__setitem__(0, 1.)),
        "root solar": edit(lambda s: s["solar_kw"][5].__setitem__(0, 1.)),
        "negative load": profile_value("load_kw", -1e-9),
        "negative reactive load": profile_value("reactive_kvar", -1e-9),
        "negative solar": profile_value("solar_kw", -1e-9),
        "load above 10 MW": profile_value("load_kw", 10000.5),
        "Boolean load": profile_value("load_kw", True),
        "row is not an array": edit(lambda s: s["load_kw"].__setitem__(5, tuple(s["load_kw"][5]))),
    },
    "voltage limits invalid": {
        "lower limit below the model domain": edit(lambda s: s.update(voltage_limits_pu=[.79, 1.05])),
        "upper limit above the model domain": edit(lambda s: s.update(voltage_limits_pu=[.95, 1.21])),
        "equal limits": edit(lambda s: s.update(voltage_limits_pu=[1., 1.])),
        "reversed limits": edit(lambda s: s.update(voltage_limits_pu=[1.05, .95])),
        "single limit": edit(lambda s: s.update(voltage_limits_pu=[.95])),
        "three limits": edit(lambda s: s.update(voltage_limits_pu=[.95, 1., 1.05])),
        "limits are not an array": edit(lambda s: s.update(voltage_limits_pu=(.95, 1.05))),
    },
    "solver budget invalid": {
        "tolerance below 1e-13": solver(tolerance=9e-14),
        "tolerance above 1e-3": solver(tolerance=2e-3),
        "no iteration": solver(max_iterations=0),
        "101 iterations": solver(max_iterations=101),
        "Boolean iterations": solver(max_iterations=True),
        "fractional iterations": solver(max_iterations=10.),
    },
    "storage node invalid": {
        "storage at the root": storage(node=0),
        "storage beyond the last bus": storage(node=13),
        "fractional storage node": storage(node=7.),
        "Boolean storage node": storage(node=True),
    },
    "storage bounds invalid": {
        "capacity below 0.001 kWh": storage(capacity_kwh=.0009, initial_kwh=0),
        "capacity above 10 MWh": storage(capacity_kwh=10000.5),
        "initial energy above capacity": storage(initial_kwh=80.000001),
        "negative initial energy": storage(initial_kwh=-1e-9),
        "negative storage power": storage(power_kw=-1e-9),
        "storage power above 10 MW": storage(power_kw=10000.5),
    },
    "efficiency out of domain": {
        "charge efficiency below 0.5": storage(eta_charge=.49),
        "charge efficiency above 1": storage(eta_charge=1.01),
        "discharge efficiency below 0.5": storage(eta_discharge=.49),
        "discharge efficiency above 1": storage(eta_discharge=1.01),
    },
    "1..16 policies": {
        "no policy": edit(lambda s: s.update(policies=[])),
        "17 policies": lambda: policies(17),
        "policies are not an array": edit(lambda s: s.update(policies=tuple(s["policies"]))),
    },
    "policy id invalid": {
        "empty policy id": policy(id=""),
        "policy id of 41 characters": policy(id="a" * 41),
        "policy id with a space": policy(id="peak shave"),
        "policy id with a path separator": policy(id="a/b"),
        "policy id is not text": policy(id=7),
    },
    "dispatch invalid": {
        "dispatch above 10 MW": policy(dispatch_kw=values(10000.5)),
        "dispatch below -10 MW": policy(dispatch_kw=values(-10000.5)),
        "dispatch misses an interval": policy(dispatch_kw=[0.] * 23),
        "Boolean dispatch": policy(dispatch_kw=values(True)),
        "dispatch is not an array": policy(dispatch_kw=tuple([0.] * 24)),
    },
    "tap must be discrete -4..4": {
        "tap above 4": policy(tap=values(5, 0)),
        "tap below -4": policy(tap=values(-5, 0)),
        "fractional tap": policy(tap=values(1., 0)),
        "Boolean tap": policy(tap=values(True, 0)),
        "tap misses an interval": policy(tap=[0] * 23),
        "tap is not an array": policy(tap=tuple([0] * 24)),
    },
    "unique policies including baseline required": {
        "repeated policy id": edit(lambda s: s["policies"][2].update(id="storage")),
        "no baseline": edit(lambda s: s["policies"][0].update(id="reference")),
    },
    "baseline is fixed idle, zero tap": {
        "baseline dispatches once": edit(lambda s: s["policies"][0].update(dispatch_kw=values(1.))),
        "baseline taps once": edit(lambda s: s["policies"][0].update(tap=values(1, 0))),
    },
}


class ScenarioContract(unittest.TestCase):
    def test_values_on_each_bound_are_admitted(self):
        for label, build in ADMITTED.items():
            with self.subTest(case=label):
                s = build()
                self.assertIs(ac.validate(s), s)

    def test_values_beyond_each_bound_are_rejected_by_their_rule(self):
        for message, cases in REJECTED.items():
            for label, build in cases.items():
                with self.subTest(case=label):
                    with self.assertRaises(ValueError) as caught:
                        ac.validate(build())
                    self.assertIn(message, str(caught.exception))


class ProducerControls(unittest.TestCase):
    def two_bus(self):
        s = chain(2)
        s["branches"][0].update(r_pu=.1, x_pu=0.)
        return s

    def test_no_load_converges_in_the_first_counted_iteration(self):
        s = ac.example(steps=24)
        result = ac.solve(s, [0] * 13, [0] * 13, 1)
        self.assertEqual((result["iterations"], result["update_pu"]), (1, 0))

    def test_iteration_budget_is_exact(self):
        s = self.two_bus()
        reference = ac.solve(s, [0, 10], [0, 0], 1)
        needed = reference["iterations"]
        self.assertGreater(needed, 2)
        s["solver"]["max_iterations"] = needed
        self.assertEqual(ac.solve(s, [0, 10], [0, 0], 1), reference)
        s["solver"]["max_iterations"] = needed - 1
        with self.assertRaisesRegex(ArithmeticError, "iteration budget exhausted"):
            ac.solve(s, [0, 10], [0, 0], 1)

    def test_collapse_at_one_bus_leaves_the_numerical_domain(self):
        s = self.two_bus()
        with self.assertRaisesRegex(ArithmeticError, "left numerical domain"):
            ac.solve(s, [0, 300], [0, 0], 1)
        raw = ac.produce(dict(s, load_kw=[[0, 300.]] * 24, solar_kw=[[0, 0.]] * 24,
                              reactive_kvar=[[0, 0.]] * 24), s["policies"][0])
        self.assertEqual((raw["state"], raw["failed_interval"], raw["rows"]), ("FAILED_SOLVER", 0, []))

    def test_source_power_is_taken_at_the_root_of_every_feeder(self):
        # Two independent resistive branches leave the root: p = 0.1 and 0.2 pu, r = 0.1 pu.
        s = chain(3)
        s["branches"] = [dict(parent=0, child=1, r_pu=.1, x_pu=0., current_limit_pu=5.),
                         dict(parent=0, child=2, r_pu=.1, x_pu=0., current_limit_pu=5.)]
        result = ac.solve(s, [0, 10, 20], [0, 0, 0], 1)
        expected = 0
        for bus, p in ((1, .1), (2, .2)):
            voltage = (1 + math.sqrt(1 - .4 * p)) / 2
            self.assertAlmostEqual(result["voltage"][bus][0], voltage, delta=1e-9)
            expected += 100 * (p + .1 * (p / voltage) ** 2)
        self.assertAlmostEqual(result["source_kva"][0], expected, delta=1e-7)
        self.assertAlmostEqual(result["source_kva"][1], 0, delta=1e-9)
        # A resistive branch consumes no reactive power, so the source supplies exactly both reactive loads.
        result = ac.solve(s, [0, 10, 20], [0, 3, 4], 1)
        losses = sum(.1 * abs(complex(p, q) / 100 / complex(*result["voltage"][bus])) ** 2 * 100
                     for bus, p, q in ((1, 10, 3), (2, 20, 4)))
        self.assertAlmostEqual(result["source_kva"][0], 30 + losses, delta=1e-7)
        self.assertAlmostEqual(result["source_kva"][1], 7, delta=1e-7)

    def test_tap_sets_the_slack_voltage_in_its_direction(self):
        s = ac.example(steps=24, load_scale=.8)
        for tap, slack in ((4, 1.025), (2, 1.0125), (0, 1.), (-4, .975)):
            with self.subTest(tap=tap):
                p = dict(id="probe", dispatch_kw=[0.] * 24, tap=[tap] * 24)
                raw = ac.produce(s, p)
                self.assertEqual(raw["state"], "SOLVED")
                for row in raw["rows"]:
                    self.assertAlmostEqual(row["voltage"][0][0], slack, delta=1e-12)
                    self.assertEqual(row["voltage"][0][1], 0)
                self.assertEqual({row["tap"] for row in raw["rows"]}, {tap})
                self.assertEqual(evaluate(s, p, raw)["invalid"], [])

    def test_storage_energy_follows_each_efficiency_direction_and_duration(self):
        s = resized([.5] * 24 + [1.] * 12)
        s["storage"].update(eta_charge=.9, eta_discharge=.8)
        p = dict(id="probe", dispatch_kw=[0.] * 36, tap=[0] * 36)
        p["dispatch_kw"][2], p["dispatch_kw"][3], p["dispatch_kw"][30] = 10., -4., 10.
        rows = ac.produce(s, p)["rows"]
        for index, start, end in ((1, 40, 40), (2, 40, 44.5), (3, 44.5, 42), (4, 42, 42), (30, 42, 51), (31, 51, 51)):
            self.assertAlmostEqual(rows[index]["energy_start_kwh"], start, delta=1e-9)
            self.assertAlmostEqual(rows[index]["energy_end_kwh"], end, delta=1e-9)
        self.assertEqual([rows[i]["dispatch_kw"] for i in (2, 3, 30)], [10., -4., 10.])

    def test_cancellation_stops_before_the_requested_interval(self):
        s = ac.example(steps=24, load_scale=.8)
        p = s["policies"][0]
        for stop in (0, 1, 7, 23):
            with self.subTest(stop_after=stop):
                raw = ac.produce(s, p, stop)
                self.assertEqual((raw["state"], [row["interval"] for row in raw["rows"]]),
                                 ("CANCELLED", list(range(stop))))
        self.assertEqual(ac.produce(s, p, 24)["state"], "SOLVED")


DURATIONS = [.5] * 24 + [1.] * 12  # deliberately not one hour each


def two_bus(load_kw=10., solar_kw=0.):
    """One resistive branch, r = 0.1 pu on 100 kVA: V = (1 + sqrt(1 - 4 r p)) / 2."""
    s = resized(DURATIONS)
    count = len(DURATIONS)
    s["branches"] = [dict(parent=0, child=1, r_pu=.1, x_pu=0., current_limit_pu=1.)]
    s["load_kw"], s["solar_kw"], s["reactive_kvar"] = [[0., load_kw]] * count, [[0., solar_kw]] * count, [[0., 0.]] * count
    s["storage"]["node"] = 1
    s["voltage_limits_pu"] = [.9, 1.1]
    s["policies"] = [dict(id="baseline", dispatch_kw=[0.] * count, tap=[0] * count),
                     dict(id="probe", dispatch_kw=[0.] * count, tap=[0] * count)]
    return ac.validate(s)


def reasons(findings):
    return {item["reason"] for item in findings}


class EvaluatorControls(unittest.TestCase):
    def evaluated(self, s, policy_index=0):
        p = s["policies"][policy_index]
        raw = ac.produce(s, p)
        self.assertEqual(raw["state"], "SOLVED")
        return raw, evaluate(s, p, raw)

    def dispatched(self, dispatch, **storage_fields):
        s = two_bus()
        s["storage"].update(storage_fields)
        s["policies"][1]["dispatch_kw"] = dispatch + [0.] * (len(DURATIONS) - len(dispatch))
        return self.evaluated(s, 1)[1]

    def test_two_bus_metrics_match_the_closed_form(self):
        voltage = (1 + math.sqrt(.96)) / 2
        current = .1 / voltage
        loss_kw = .1 * current ** 2 * 100
        _, ev = self.evaluated(two_bus())
        self.assertEqual((ev["state"], ev["violations"], ev["invalid"]), ("COMPLETED_VALID", [], []))
        expected = dict(import_kwh=24 * (10 + loss_kw), export_kwh=0, load_kwh=240, solar_kwh=0,
                        network_loss_kwh=24 * loss_kw, storage_loss_kwh=0, storage_delta_kwh=0,
                        total_loss_kwh=24 * loss_kw, peak_import_kw=10 + loss_kw, min_voltage_pu=voltage,
                        max_voltage_pu=1, max_loading=current, energy_residual_kwh=0, max_power_residual_pu=0)
        self.assertEqual(set(ev["metrics"]), set(expected))
        for key, value in expected.items():
            self.assertAlmostEqual(ev["metrics"][key], value, delta=1e-9, msg=key)
        self.assertEqual([detail["dt_hours"] for detail in ev["intervals"]], DURATIONS)
        for index, detail in enumerate(ev["intervals"]):
            self.assertEqual((detail["interval"], detail["energy_kwh"]), (index, 40))
            for key, value in (("source_kw", 10 + loss_kw), ("network_loss_kw", loss_kw), ("max_loading", current),
                               ("min_voltage_pu", voltage), ("max_voltage_pu", 1)):
                self.assertAlmostEqual(detail[key], value, delta=1e-9, msg=key)
            self.assertAlmostEqual(detail["voltage_pu"][1], voltage, delta=1e-9)
            self.assertEqual((detail["voltage_pu"][0], len(detail["voltage_pu"]), len(detail["branch_loading"])), (1, 2, 1))

    def test_reverse_flow_is_export_not_negative_import(self):
        voltage = (1 + math.sqrt(1.08)) / 2
        loss_kw = .1 * (.2 / voltage) ** 2 * 100
        _, ev = self.evaluated(two_bus(load_kw=10., solar_kw=30.))
        self.assertEqual(ev["state"], "COMPLETED_VALID")
        for key, value in (("export_kwh", 24 * (20 - loss_kw)), ("import_kwh", 0), ("peak_import_kw", 0),
                           ("solar_kwh", 720), ("load_kwh", 240), ("max_voltage_pu", voltage), ("min_voltage_pu", 1)):
            self.assertAlmostEqual(ev["metrics"][key], value, delta=1e-9, msg=key)

    def test_example_ledger_closes_and_extrema_span_branches_and_intervals(self):
        s = ac.example(steps=48, load_scale=.8)
        _, ev = self.evaluated(s, 1)
        m, details = ev["metrics"], ev["intervals"]
        self.assertEqual(ev["state"], "COMPLETED_VALID")
        self.assertAlmostEqual(m["storage_loss_kwh"], 8 * 4 * .05 + 7.22 * 4 * (1 / .95 - 1), delta=1e-9)
        self.assertAlmostEqual(m["load_kwh"], sum(map(sum, s["load_kw"])) / 2, delta=1e-9)
        self.assertAlmostEqual(m["solar_kwh"], sum(map(sum, s["solar_kw"])) / 2, delta=1e-9)
        self.assertAlmostEqual(m["total_loss_kwh"], m["network_loss_kwh"] + m["storage_loss_kwh"], delta=1e-12)
        self.assertAlmostEqual(m["network_loss_kwh"], sum(d["network_loss_kw"] for d in details) / 2, delta=1e-9)
        self.assertAlmostEqual(m["import_kwh"] - m["export_kwh"], sum(d["source_kw"] for d in details) / 2, delta=1e-9)
        self.assertGreater(m["export_kwh"], 0)
        self.assertGreater(m["import_kwh"], 0)
        ledger = (m["import_kwh"] - m["export_kwh"] + m["solar_kwh"] - m["load_kwh"]
                  - m["network_loss_kwh"] - m["storage_loss_kwh"] - m["storage_delta_kwh"])
        self.assertAlmostEqual(ledger, 0, delta=1e-9)
        self.assertAlmostEqual(m["energy_residual_kwh"], ledger, delta=1e-12)
        self.assertAlmostEqual(m["storage_delta_kwh"], 0, delta=1e-9)
        for detail in details:
            self.assertEqual(detail["max_loading"], max(detail["branch_loading"]))
            self.assertGreater(detail["max_loading"], min(detail["branch_loading"]))
            self.assertEqual((detail["min_voltage_pu"], detail["max_voltage_pu"]), (min(detail["voltage_pu"]), max(detail["voltage_pu"])))
        for key, extreme, field in (("max_loading", max, "max_loading"), ("min_voltage_pu", min, "min_voltage_pu"),
                                    ("max_voltage_pu", max, "max_voltage_pu"), ("peak_import_kw", max, "source_kw"),
                                    ("max_power_residual_pu", max, "residual_pu")):
            observed = [d[field] for d in details]
            self.assertEqual(m[key], extreme(observed), key)
            self.assertNotEqual(max(observed), min(observed), key)

    def test_limits_use_the_documented_numerical_allowance(self):
        _, reference = self.evaluated(two_bus())
        current, voltage = reference["metrics"]["max_loading"], reference["metrics"]["min_voltage_pu"]
        probes = (
            ("branch 0-1 current loading", lambda s, excess: s["branches"][0].update(current_limit_pu=current / (1 + excess)), 1),
            ("bus 1 voltage", lambda s, excess: s.update(voltage_limits_pu=[voltage + excess, 1.1]), voltage),
            ("bus 0 voltage", lambda s, excess: s.update(voltage_limits_pu=[.9, 1 - excess]), 1),
        )
        for reason, change, value in probes:
            with self.subTest(limit=reason):
                inside, outside = two_bus(), two_bus()
                change(inside, 7e-10)
                change(outside, 1.5e-9)
                self.assertEqual(self.evaluated(inside)[1]["state"], "COMPLETED_VALID")
                ev = self.evaluated(outside)[1]
                self.assertEqual(ev["state"], "COMPLETED_INFEASIBLE")
                self.assertEqual(reasons(ev["violations"]), {reason})
                self.assertEqual([v["interval"] for v in ev["violations"]], list(range(len(DURATIONS))))
                for violation in ev["violations"]:
                    self.assertIs(type(violation["value"]), float)
                    self.assertAlmostEqual(violation["value"], value, delta=1e-8)

    def test_model_voltage_domain_is_a_separate_violation(self):
        # p = 1.275 pu gives V = 0.85; p = 1.875 pu gives V = 0.75, below the 0.8 pu admission bound.
        for load_kw, voltage, expected in ((127.5, .85, {"bus 1 voltage"}),
                                           (187.5, .75, {"bus 1 voltage", "bus 1 model domain"})):
            with self.subTest(voltage=voltage):
                s = two_bus(load_kw)
                s["branches"][0]["current_limit_pu"] = 100.
                _, ev = self.evaluated(s)
                self.assertAlmostEqual(ev["metrics"]["min_voltage_pu"], voltage, delta=1e-8)
                self.assertEqual((ev["state"], reasons(ev["violations"])), ("COMPLETED_INFEASIBLE", expected))
                for violation in ev["violations"]:
                    self.assertIs(type(violation["value"]), float)
                    self.assertAlmostEqual(violation["value"], voltage, delta=1e-8)
        # Four taps up and 2.3 pu of export: V = (1.025 + sqrt(1.025^2 + 0.92)) / 2, above the 1.2 pu bound.
        s = two_bus(load_kw=0., solar_kw=230.)
        s["branches"][0]["current_limit_pu"] = 100.
        s["voltage_limits_pu"] = [.8, 1.2]
        s["policies"][0]["id"], s["policies"][1]["id"] = "probe", "baseline"
        s["policies"][0]["tap"] = [4] * len(DURATIONS)
        ev = self.evaluated(s)[1]
        self.assertAlmostEqual(ev["metrics"]["max_voltage_pu"], (1.025 + math.sqrt(1.025 ** 2 + .92)) / 2, delta=1e-8)
        self.assertEqual((ev["state"], reasons(ev["violations"])), ("COMPLETED_INFEASIBLE", {"bus 1 voltage", "bus 1 model domain"}))

    def test_model_domain_bounds_carry_the_same_allowance(self):
        def lower(voltage):  # load that puts the far bus at this voltage below a 1.0 pu source
            s = two_bus(load_kw=100 * (1 - (2 * voltage - 1) ** 2) / .4)
            return s

        def upper(voltage):  # export that puts the far bus at this voltage above a 1.025 pu source
            s = two_bus(load_kw=0., solar_kw=100 * ((2 * voltage - 1.025) ** 2 - 1.025 ** 2) / .4)
            s["policies"][0]["id"], s["policies"][1]["id"] = "probe", "baseline"
            s["policies"][0]["tap"] = [4] * len(DURATIONS)
            return s
        for build, bound, direction in ((lower, .8, -1), (upper, 1.2, 1)):
            for excess, flagged in ((7e-10, False), (1.5e-9, True)):
                with self.subTest(bound=bound, excess=excess):
                    s = build(bound + direction * excess)
                    s["branches"][0]["current_limit_pu"] = 100.
                    s["solver"]["tolerance"] = 1e-13
                    s["voltage_limits_pu"] = [.8, 1.2]
                    ev = self.evaluated(s)[1]
                    extreme = ev["metrics"]["min_voltage_pu" if direction < 0 else "max_voltage_pu"]
                    self.assertAlmostEqual(extreme, bound + direction * excess, delta=1e-11)
                    self.assertEqual(ev["invalid"], [])
                    self.assertEqual(reasons(ev["violations"]), {"bus 1 voltage", "bus 1 model domain"} if flagged else set())

    def test_storage_limits_are_reported_without_clipping(self):
        neutral = [4., -4 * .95 * .95]
        self.assertEqual(self.dispatched(neutral, power_kw=4.)["state"], "COMPLETED_VALID")
        self.assertEqual(self.dispatched([4 + 7e-10, -(4 + 7e-10) * .95 * .95], power_kw=4.)["state"], "COMPLETED_VALID")
        for dispatch, interval in (([4 + 1.5e-9, -(4 + 1.5e-9) * .95 * .95], 0), ([0., 4 + 1.5e-9], 1), ([-(4 + 1.5e-9)], 0)):
            ev = self.dispatched(dispatch, power_kw=4.)
            self.assertEqual(ev["state"], "COMPLETED_INFEASIBLE")
            self.assertIn(dict(interval=interval, reason="storage power", value=dispatch[interval]), ev["violations"])
            self.assertNotIn("storage capacity", reasons(ev["violations"]))
        # Charging 4 kW for half an hour at 0.95 stores 1.9 kWh.
        self.assertEqual(self.dispatched(neutral, capacity_kwh=41.9 - 7e-7)["state"], "COMPLETED_VALID")
        ev = self.dispatched(neutral, capacity_kwh=41.9 - 1.5e-6)
        self.assertEqual((ev["state"], [(v["interval"], v["reason"]) for v in ev["violations"]]),
                         ("COMPLETED_INFEASIBLE", [(0, "storage capacity")]))
        self.assertAlmostEqual(ev["violations"][0]["value"], 41.9, delta=1e-9)
        emptying = [-3.8, 4 / .95]
        self.assertEqual(self.dispatched(emptying, initial_kwh=2 - 7e-7)["state"], "COMPLETED_VALID")
        ev = self.dispatched(emptying, initial_kwh=2 - 1.5e-6)
        self.assertEqual([(v["interval"], v["reason"]) for v in ev["violations"]], [(0, "storage capacity")])
        self.assertAlmostEqual(ev["violations"][0]["value"], -1.5e-6, delta=1e-9)

    def test_terminal_storage_energy_must_return_in_either_direction(self):
        for dispatch, delta, loss in (([4.], 1.9, .1), ([-3.8], -2., .1)):
            with self.subTest(dispatch=dispatch):
                ev = self.dispatched(dispatch)
                self.assertEqual(ev["state"], "COMPLETED_INFEASIBLE")
                self.assertEqual([(v["interval"], v["reason"]) for v in ev["violations"]], [("terminal", "terminal storage neutrality")])
                self.assertAlmostEqual(ev["violations"][0]["value"], delta, delta=1e-9)
                self.assertAlmostEqual(ev["metrics"]["storage_delta_kwh"], delta, delta=1e-9)
                self.assertAlmostEqual(ev["metrics"]["storage_loss_kwh"], loss, delta=1e-9)
                self.assertAlmostEqual(ev["metrics"]["energy_residual_kwh"], 0, delta=1e-9)
        for excess, state in ((7e-7, "COMPLETED_VALID"), (1.5e-6, "COMPLETED_INFEASIBLE"), (-7e-7, "COMPLETED_VALID"), (-1.5e-6, "COMPLETED_INFEASIBLE")):
            self.assertEqual(self.dispatched([4., -4 * .95 * .95 + 2 * .95 * excess])["state"], state, excess)

    def test_each_inconsistency_in_raw_evidence_is_named(self):
        s = two_bus()
        p = s["policies"][0]
        raw, reference = self.evaluated(s)
        row = raw["rows"][3]
        source, far = row["source_kva"], row["voltage"][1]
        probes = (
            ("declared policy/interval mismatch", dict(interval=4)),
            ("declared policy/interval mismatch", dict(tap=1)),
            ("declared policy/interval mismatch", dict(dispatch_kw=1e-9)),
            ("iteration count", dict(iterations=0)),
            ("iteration count", dict(iterations=101)),
            ("iteration count", dict(iterations=True)),
            ("iteration count", dict(iterations=6.)),
            ("reported convergence tolerance", dict(update_pu=1.1e-10)),
            ("reported convergence tolerance", dict(update_pu=-1e-300)),
            ("slack voltage", dict(voltage=[[1 + 1.5e-10, 0.], far])),
            ("slack voltage", dict(voltage=[[1 - 1.5e-10, 0.], far])),
            ("slack voltage", dict(voltage=[[1., 1.5e-10], far])),
            ("complex nodal power residual exceeds 1e-7 pu", dict(voltage=[row["voltage"][0], [far[0] + 3e-8, 0.]])),
            ("complex nodal power residual exceeds 1e-7 pu", dict(voltage=[row["voltage"][0], [far[0] - 3e-8, 0.]])),
            ("complex nodal power residual exceeds 1e-7 pu", dict(source_kva=[source[0] + 3e-5, source[1]])),
            ("complex nodal power residual exceeds 1e-7 pu", dict(source_kva=[source[0], 1.5e-5])),
            ("complex nodal power residual exceeds 1e-7 pu", dict(source_kva=[source[0], -1.5e-5])),
            ("storage transition/continuity", dict(energy_start_kwh=40 + 1.5e-6)),
            ("storage transition/continuity", dict(energy_start_kwh=40 - 1.5e-6)),
            ("storage transition/continuity", dict(energy_end_kwh=40 + 1.5e-6)),
            ("storage transition/continuity", dict(energy_end_kwh=40 - 1.5e-6)),
        )
        for reason, fields in probes:
            with self.subTest(reason=reason, fields=fields):
                tampered = copy.deepcopy(raw)
                tampered["rows"][3].update(fields)
                ev = evaluate(s, p, tampered)
                self.assertEqual(ev["state"], "INVALID_RESULT")
                self.assertIn(dict(interval=3, reason=reason), ev["invalid"])
        within = (dict(update_pu=1e-10), dict(update_pu=0), dict(iterations=1), dict(iterations=100),
                  dict(voltage=[[1 + 7e-11, 0.], far]), dict(voltage=[[1., -7e-11], far]),
                  dict(voltage=[row["voltage"][0], [far[0] + 3e-9, 0.]]),
                  dict(source_kva=[source[0] + 1.4e-6, source[1]]), dict(source_kva=[source[0] - 1.4e-6, source[1]]),
                  dict(source_kva=[source[0], 7e-6]), dict(source_kva=[source[0], -7e-6]),
                  dict(energy_start_kwh=40 - 7e-7), dict(energy_start_kwh=40 + 7e-7),
                  dict(energy_end_kwh=40 + 7e-7), dict(energy_end_kwh=40 - 7e-7))
        for fields in within:
            with self.subTest(within=fields):
                tampered = copy.deepcopy(raw)
                tampered["rows"][3].update(fields)
                self.assertEqual(evaluate(s, p, tampered)["state"], "COMPLETED_VALID")
        self.assertEqual(evaluate(s, p, raw), reference)
        # 3e-6 kW for half an hour is inside the 1e-7 pu power allowance but 1.5e-6 kWh outside the ledger.
        for error in (3e-6, -3e-6):
            tampered = copy.deepcopy(raw)
            tampered["rows"][3]["source_kva"][0] += error
            ev = evaluate(s, p, tampered)
            self.assertEqual((ev["state"], ev["invalid"]),
                             ("INVALID_RESULT", [dict(interval="total", reason="full energy balance exceeds 1e-6 kWh")]))
            self.assertAlmostEqual(ev["metrics"]["energy_residual_kwh"], error / 2, delta=1e-9)

    def test_structurally_malformed_raw_evidence_is_invalid_not_an_error(self):
        s = two_bus()
        p = s["policies"][0]
        raw, _ = self.evaluated(s)
        probes = (
            ("raw fields mismatch", lambda r: r["rows"][3].update(note="x")),
            ("raw fields mismatch", lambda r: r["rows"][3].pop("tap")),
            ("voltage/source dimensions", lambda r: r["rows"][3]["voltage"].append([1., 0.])),
            ("voltage/source dimensions", lambda r: r["rows"][3]["voltage"][1].append(0.)),
            ("voltage/source dimensions", lambda r: r["rows"][3]["source_kva"].append(0.)),
            ("nonfinite or nonnumeric raw value", lambda r: r["rows"][3]["voltage"][1].__setitem__(0, float("inf"))),
            ("nonfinite or nonnumeric raw value", lambda r: r["rows"][3]["source_kva"].__setitem__(1, "0")),
            ("nonfinite or nonnumeric raw value", lambda r: r["rows"][3].update(energy_end_kwh=True)),
            ("nonfinite or nonnumeric raw value", lambda r: r["rows"][3].update(update_pu=float("nan"))),
            ("incomplete solved trajectory", lambda r: r.update(state="CANCELLED")),
            ("incomplete solved trajectory", lambda r: r["rows"].append(copy.deepcopy(r["rows"][-1]))),
        )
        for reason, change in probes:
            with self.subTest(reason=reason):
                tampered = copy.deepcopy(raw)
                change(tampered)
                ev = evaluate(s, p, tampered)
                self.assertEqual(ev["state"], "INVALID_RESULT")
                self.assertIn(dict(interval="structure", reason=reason), ev["invalid"])


if __name__ == "__main__":
    unittest.main()
