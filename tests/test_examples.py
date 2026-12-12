"""Rebuild the three teaching cases and inspect independent evaluations."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from grid_horizons import ac, lab

ROOT = Path(__file__).resolve().parents[1]
CASES = ('rural-long', 'urban-dense', 'solar-heavy')


class Examples(unittest.TestCase):
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            sentinel = output / 'other.json'
            sentinel.write_text('keep')
            for _ in range(2):
                subprocess.run([sys.executable, ROOT / 'tools/generate_examples.py',
                                '--output', output], check=True)
                for name in CASES:
                    filename = name + '.json'
                    self.assertEqual((output / filename).read_bytes(),
                                     (ROOT / 'scenarios/examples' / filename).read_bytes())
                self.assertEqual(sentinel.read_text(), 'keep')

    def test_voltage_limits(self):
        generators = set()
        for name in CASES:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                scenario = ac.validate(lab.read(ROOT / f'scenarios/examples/{name}.json'))
                generators.add(scenario['provenance']['generator'])
                out = Path(tmp) / 'study'
                lab.run(scenario, out)
                summary = lab.verify(out)
                baseline = summary['policies'][0]
                self.assertEqual(baseline['policy'], 'baseline')
                for policy in summary['policies']:
                    self.assertLessEqual(abs(policy['metrics']['energy_residual_kwh']), 1e-6)
                    self.assertLessEqual(policy['metrics']['max_power_residual_pu'], 1e-7)
                if name == 'urban-dense':
                    self.assertEqual(baseline['state'], 'COMPLETED_VALID')
                    continue
                self.assertEqual(baseline['state'], 'COMPLETED_INFEASIBLE')
                self.assertEqual(summary['ranking'], [])
                low, high = scenario['voltage_limits_pu']
                self.assertTrue(baseline['violations'])
                for issue in baseline['violations']:
                    self.assertRegex(issue['reason'], r'^bus \d+ voltage$')
                    bus = int(issue['reason'].split()[1])
                    row = baseline['intervals'][issue['interval']]
                    self.assertEqual(row['voltage_pu'][bus], issue['value'])
                    if name == 'rural-long':
                        self.assertLess(issue['value'], low)
                    else:
                        self.assertGreater(issue['value'], high)
        self.assertEqual(len(generators), 3)

    def test_change_only_midday_solar(self):
        scenario = lab.read(ROOT / 'scenarios/examples/solar-heavy.json')
        self.assertEqual(scenario['solar_kw'][2][4], 95)
        scenario['solar_kw'][2][4] = 65
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'lower'
            lab.run(scenario, out)
            baseline = lab.verify(out)['policies'][0]
            self.assertEqual(baseline['state'], 'COMPLETED_VALID')
            self.assertLess(baseline['intervals'][2]['voltage_pu'][4], 1.05)
