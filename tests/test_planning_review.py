"""A suggestion may be wrong or stale. A reader must see what will change."""
from copy import deepcopy
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from grid_horizons import forecast, lab, planning_review as review, portfolio
from grid_horizons.contracts import digest


def example():
    data = forecast.example()
    data['choices']['data-center'] = 'consumer'
    return portfolio.prepare(data)


class ReviewTests(unittest.TestCase):
    def test_counterfactual_and_recovery(self):
        original = example()
        original['assumptions']['solar_usd'] = 85321
        snapshot = deepcopy(original)
        proposal = review.suggest(original, 'data-center')
        diff = review.preview(original, proposal)
        self.assertEqual(diff['before']['decision'], 'ADVANCE')
        self.assertEqual(diff['after']['decision'], 'ABANDON')
        self.assertEqual(diff['change']['from'], 'consumer')
        self.assertEqual(diff['change']['to'], 'utility')
        changed = review.accept(original, proposal, diff['review_sha256'])
        self.assertEqual(changed['assumptions']['solar_usd'], 85321)
        self.assertEqual(review.review_digest(changed), diff['output_sha256'])
        self.assertEqual(original, snapshot)
        with self.assertRaisesRegex(ValueError, 'stale'):
            review.preview(changed, proposal)

    def test_agent_cannot_change_units_or_authorize_itself(self):
        source = example()
        patch = review.suggest(source, 'data-center')
        for edit in (dict(field='consumer.unit', value='kWh'), dict(value='sum'),
                     dict(approve=True), dict(field='annual_budget_usd', value=False),
                     dict(field='max_iterations', value=1), dict(field='__class__')):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                review.preview(source, dict(patch, **edit))
        code = review.preview(source, patch)['review_sha256']
        new = dict(patch, field='annual_budget_usd', value=1)
        self.assertEqual(review.preview(source, new)['after']['decision'], 'INFEASIBLE')
        with self.assertRaisesRegex(ValueError, 'review'):
            review.accept(source, new, code)
        source['assumptions']['annual_budget_usd'] += 1
        with self.assertRaisesRegex(ValueError, 'stale'):
            review.accept(source, patch, code)

    def test_cli_keeps_earlier_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lab.write(root / 'study.json', example())
            def run(*args):
                return subprocess.run([sys.executable, Path(__file__).resolve().parents[1] / 'grid-horizons.py',
                                       'plan', *args], cwd=root, text=True, capture_output=True)
            source = (root / 'study.json').read_bytes()
            self.assertEqual(run('suggest', 'study.json', '--site', 'data-center',
                                 '--output', 'patch.json').returncode, 0)
            before = (root / 'patch.json').read_bytes()
            request = ('study.json', 'patch.json')
            code = json.loads(run('preview', *request).stdout)['review_sha256']
            self.assertEqual(run('accept', *request, '--review', 'wrong',
                                 '--output', 'bad.json').returncode, 2)
            self.assertFalse((root / 'bad.json').exists())
            self.assertEqual(run('accept', *request, '--review', code, '--output', 'new.json').returncode, 0)
            self.assertEqual(run('accept', *request, '--review', code, '--output', 'study.json').returncode, 2)
            self.assertEqual((root / 'study.json').read_bytes(), source)
            self.assertEqual((root / 'patch.json').read_bytes(), before)
            self.assertEqual(lab.read(root / 'new.json')['forecasts']['choices']['data-center'], 'utility')

    def test_json_client_normalizes_continuous_numbers_only(self):
        original = example()
        client = json.loads(json.dumps(original), parse_float=lambda x: int(x[:-2]) if x.endswith('.0') else float(x))
        self.assertNotEqual(digest(original), digest(client))
        proposal = review.suggest(client, 'data-center')
        self.assertEqual(proposal['base_sha256'], digest(client))
        manual = review.preview(original, proposal)
        remote = review.preview(client, proposal)
        self.assertEqual(manual['review_sha256'], remote['review_sha256'])
        self.assertEqual(review.accept(original, proposal, remote['review_sha256'])['forecasts']['choices'],
                         {'data-center': 'utility'})
        for key, bad in [('lead_years', 2.0), ('lead_years', True), ('summer_factor', True)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                data = deepcopy(client)
                data['assumptions'][key] = bad
                review.preview(data, proposal)
