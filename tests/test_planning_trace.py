"""The reported binding day must replay through the ordinary AC study path."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from grid_horizons import forecast, lab, planning_trace, portfolio
from grid_horizons.contracts import digest


def sample():
    data = forecast.example()
    data['choices']['data-center'] = 'consumer'
    return portfolio.prepare(data)


class TraceTests(unittest.TestCase):
    def test_explain_and_replay_with_lab(self):
        study = sample()
        report = planning_trace.explain(study, 2034, 'winter', 'none')
        case = planning_trace.case(study, 2034, 'winter', 'none')
        self.assertEqual(case['solver'], report['solver'])
        self.assertEqual(report['input_sha256'], digest(study))
        self.assertEqual(report['first_violation']['interval'], 1)
        self.assertEqual(report['first_violation']['unit'], 'ratio')
        self.assertEqual(report['first_violation']['current_limit_pu'], 1)
        self.assertEqual(report['power_tolerance_pu'], 1e-7)
        self.assertEqual(report['energy_tolerance_kwh'], 1e-6)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'day'
            lab.run(case, path)
            manifest = lab.read(path / 'manifest.json')
            self.assertEqual(manifest['scenario_sha256'], report['scenario_sha256'])
            self.assertEqual(manifest['identity'], portfolio.solve(study)['identity'])
            policy = lab.verify(path)['policies'][0]
            self.assertEqual(policy['state'], report['state'])
            self.assertEqual(policy['metrics'], report['metrics'])
            interval = report['intervals'][1]
            self.assertEqual(interval['branch_loading'][0], report['first_violation']['value'])
            self.assertEqual(interval['load_kw'], case['load_kw'][1])
            self.assertAlmostEqual(interval['load_kw'][4], 40 * .85 * 1.10)

    def test_failed_attempt_never_returns_a_completed_trace(self):
        study = sample()
        study['assumptions']['max_iterations'] = 1
        report = planning_trace.explain(study, 2034, 'winter', 'none')
        self.assertEqual(report['state'], 'FAILED_SOLVER')
        self.assertEqual(report['interval'], 0)
        self.assertEqual(report['intervals'], [])
        self.assertIsNone(report['first_violation'])
        for args in [(2048, 'winter', 'none'), (2034, 'spring', 'none'), (2034, 'summer', 'gas')]:
            with self.assertRaises(ValueError):
                planning_trace.explain(study, *args)

    def test_tampered_calendar_and_changed_input(self):
        study = sample()
        result = portfolio.solve(study)
        self.assertEqual(planning_trace.verify(study, result)['calendar_sha256'], digest(result))
        result['cases'][0]['metrics']['load_kwh'] = 0
        with self.assertRaisesRegex(ValueError, r'cases\[0\].metrics.load_kwh'):
            planning_trace.verify(study, result)
        study['assumptions']['discount_rate'] = .02
        with self.assertRaisesRegex(ValueError, 'input_sha256'):
            planning_trace.verify(study, result)

    def test_cli_rejects_forged_decision(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            lab.write(path / 'input.json', sample())
            calendar = portfolio.solve(sample())
            calendar['decision'] = 'ABANDON'
            lab.write(path / 'result.json', calendar)
            process = subprocess.run([sys.executable, Path(__file__).resolve().parents[1] / 'grid-horizons.py',
                                      'plan', 'verify', 'input.json', 'result.json'],
                                     cwd=tmp, capture_output=True, text=True)
            self.assertEqual(process.returncode, 2)
            self.assertIn('decision', json.loads(process.stdout)['error'])

    def test_build_mismatch_is_distinct_from_altered_results(self):
        from unittest.mock import patch
        study = sample()
        result = portfolio.solve(study)
        result['identity'] = dict(lab.identity(), python='different')
        with patch.object(portfolio, 'solve', side_effect=AssertionError('replayed on wrong runtime')):
            with self.assertRaisesRegex(ValueError, 'different build'):
                planning_trace.verify(study, result)
