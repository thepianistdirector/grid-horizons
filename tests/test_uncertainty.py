"""Offline split and energy checks for the campaign generator."""
import contextlib
import copy
import io
import math
from pathlib import Path
import tempfile
import unittest

from grid_horizons import ac, lab, uncertainty

GRID = [(1, 1, 0, 0), (1, 1, 2, -1), (.8, 1.2, -1, 0), (1.25, 0, 0, 0)]


class Uncertainty(unittest.TestCase):
    def setUp(self):
        self.base = ac.example(steps=24)

    def test_reproducible_and_separate(self):
        original = copy.deepcopy(self.base)
        campaign, splits = uncertainty.generate(self.base, GRID, seed=9, holdout=2)
        again = uncertainty.generate(self.base, GRID, seed=9, holdout=2)
        self.assertEqual(lab.data_bytes([campaign, splits]), lab.data_bytes(again))
        self.assertEqual(self.base, original)
        self.assertEqual(lab.data_bytes(campaign['scenarios'][0]), lab.data_bytes(original))
        self.assertEqual(set(campaign), {'schema', 'scenarios'})
        self.assertEqual(list(splits.values()).count('holdout'), 2)
        self.assertEqual(list(splits.values()).count('explore'), 2)
        self.assertEqual(splits, uncertainty.generate(self.base, GRID[::-1], seed=9, holdout=2)[1])
        for case in campaign['scenarios']:
            ac.validate(case)
            self.assertEqual(case['provenance'], original['provenance'])
            self.assertIn(lab.sha(lab.data_bytes(case)), splits)
        self.assertNotEqual(splits, uncertainty.generate(self.base, GRID, seed=31, holdout=2)[1])

    def test_no_leakage_or_duplicate_weight(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            uncertainty.generate(self.base, [(1, 1, 0, 0), (1, 1, 24, 0)], seed=9, holdout=1)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            uncertainty.generate(self.base, [(1, 1, 0, 0), (1., 1., 0, 0)], seed=9, holdout=1)
        zero = ac.example(steps=24, solar_scale=0)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            uncertainty.generate(zero, [(1, 1, 0, 0), (1, 2, 0, 0)], seed=9, holdout=1)

    def test_energy_and_time_direction(self):
        def energy(case, field):
            return math.fsum(sum(row) * dt for row, dt in zip(case[field], case['dt_hours']))
        cases = uncertainty.generate(self.base, GRID, seed=1, holdout=1)[0]['scenarios']
        for case, (load, solar, hour, sun) in zip(cases, GRID, strict=True):
            for field in ('load_kw', 'reactive_kvar', 'solar_kw'):
                scale, shift = (solar, sun) if field == 'solar_kw' else (load, hour)
                self.assertAlmostEqual(energy(case, field), scale * energy(self.base, field), delta=1e-9)
                self.assertEqual(case[field][0], [x * scale for x in self.base[field][-shift]])
            self.assertEqual(case['policies'], self.base['policies'])

    def test_invalid_grid(self):
        for grid in ([], GRID * 31, [(True, 1, 0, 0)], [(1, -1, 0, 0)],
                     [(1, math.nan, 0, 0)], [(1, 1, .5, 0)], [(1, 1e8, 0, 0)]):
            with self.subTest(grid=grid[:1]), self.assertRaises(ValueError):
                uncertainty.generate(self.base, grid, seed=1, holdout=0)
        self.base['dt_hours'][:2] = [.5, 1.5]
        with self.assertRaisesRegex(ValueError, 'uniform'):
            uncertainty.generate(self.base, GRID, seed=1, holdout=1)

    def test_real_campaign_keeps_failed_solves(self):
        self.base['solver']['max_iterations'] = 1
        spec, splits = uncertainty.generate(self.base, GRID[:2], seed=4, holdout=1)
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            path = Path(tmp)
            lab.write(path / 'cases.json', spec)
            out = path / 'runs'
            self.assertEqual(lab.main(['campaign', str(path / 'cases.json'), '--output', str(out)]), 0)
            for i in range(2):
                case = out / f'case-{i:03d}'
                self.assertIn(lab.sha((case / 'scenario.json').read_bytes()), splits)
                result = lab.verify(case)
                self.assertEqual(result['ranking'], [])
                self.assertEqual(result['policies'][0]['state'], 'FAILED_SOLVER')
