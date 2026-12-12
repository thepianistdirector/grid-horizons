"""Two vintages, one meter per site and one shared clock."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from grid_horizons import forecast
from grid_horizons.contracts import digest


class ForecastTests(unittest.TestCase):
    def test_conflict_requires_explicit_correction(self):
        data = forecast.example()
        before = copy.deepcopy(data)
        with self.assertRaisesRegex(ValueError, 'data-center'):
            forecast.reconcile(data)
        self.assertEqual(data, before)
        data['choices']['data-center'] = 'consumer'
        result = forecast.reconcile(data)
        self.assertEqual(result['source_sha256'], digest(data))
        self.assertEqual(result['years'], list(range(2028, 2048)))
        self.assertEqual(result['sites']['data-center'][0], [0] * 4)
        self.assertEqual(result['sites']['data-center'][2][2], 32)
        self.assertEqual(result['sites']['data-center'][3][2], 34)
        self.assertEqual(result['differences']['data-center']['first_year'], 2030)
        self.assertEqual(result['differences']['data-center']['selected'], 'consumer')
        self.assertEqual(result['sites']['hospital'][0][2], 10)
        self.assertEqual(len(result['sites']), 4)
        expected = [sum(rows[2][i] for rows in result['sites'].values()) for i in range(4)]
        self.assertEqual(result['coincident_kw'][2], expected)
        self.assertLess(max(expected), sum(max(rows[2]) for rows in result['sites'].values()))
        self.assertEqual(result['day_kwh'][2], sum(expected) * 6)

    def test_unknown_units_and_lookahead_rejected(self):
        for key, bad in [('unit', 'kWh'), ('as_of', '2032-01-01'), ('as_of', '2027-02-29'),
                         ('interval_hours', 12), ('origin', 'external')]:
            data = forecast.example()
            data['consumer'][key] = bad
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                forecast.reconcile(data)

    def test_duplicate_site_and_bad_resolution(self):
        data = forecast.example()
        data['choices'] = {'data-center': 'sum'}
        with self.assertRaisesRegex(ValueError, 'choices'):
            forecast.reconcile(data)
        data['consumer']['sites'] *= 2
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            forecast.reconcile(data)

    def test_cli_saves_only_resolved_forecasts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            def cli(*args):
                return subprocess.run([sys.executable, Path(__file__).resolve().parents[1] / 'grid-horizons.py',
                                       'plan', *args], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(cli('example', '--output', 'in.json').returncode, 0)
            command = ('reconcile', 'in.json', '--output', 'out.json')
            failure = cli(*command)
            self.assertEqual(failure.returncode, 2)
            self.assertIn('data-center', failure.stdout)
            self.assertFalse((path / 'out.json').exists())
            data = json.loads((path / 'in.json').read_text())
            data['choices']['data-center'] = 'utility'
            (path / 'in.json').write_text(json.dumps(data))
            self.assertEqual(cli(*command).returncode, 0)
            self.assertEqual(json.loads((path / 'out.json').read_text()), forecast.reconcile(data))
            self.assertEqual(cli(*command).returncode, 2)
