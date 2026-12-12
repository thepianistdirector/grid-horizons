"""A portable result is useful without disclosing either forecast by default."""
import csv
from pathlib import Path
import tempfile
import unittest

from grid_horizons import forecast, lab, planning_exchange as exchange, planning_review, portfolio


class ExchangeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name) / 'packet'
        pair = forecast.example()
        pair['choices']['data-center'] = 'consumer'
        self.study = portfolio.prepare(pair)

    def test_default_keeps_inputs_local(self):
        exchange.export(self.study, self.directory)
        self.assertEqual({p.name for p in self.directory.iterdir()},
                         {'manifest.json', 'decision.json', 'README.md', 'schedule.csv'})
        text = ''.join(p.read_text() for p in self.directory.iterdir())
        for forbidden in ('data-center', 'hospital', 'branch 0-1', 'annual_increment',
                          'as_of', 'consumer', 'source_sha256', 'load_kw'):
            self.assertNotIn(forbidden, text)
        self.assertIn('2034', text)
        self.assertEqual(exchange.verify(self.directory)['state'], 'CHECKSUMS_MATCH')
        self.assertEqual(lab.read(self.directory / 'decision.json')['decision'], 'ADVANCE')
        with (self.directory / 'schedule.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 61)
        self.assertEqual(rows[0]['state'], 'INFEASIBLE')
        with self.assertRaises(FileExistsError):
            exchange.export(self.study, self.directory)

    def test_full_replay_and_return_proposal(self):
        exchange.export(self.study, self.directory, include_study=True)
        self.assertEqual(exchange.verify(self.directory)['state'], 'REPLAY_MATCH')
        study = lab.read(self.directory / 'study.json')
        self.assertEqual(study, self.study)
        patch = planning_review.suggest(study, 'data-center')
        self.assertEqual(planning_review.preview(self.study, patch)['after']['decision'], 'ABANDON')
        result = self.directory / 'decision.json'
        result.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'decision.json'):
            exchange.verify(self.directory)
        index = self.directory / 'manifest.json'
        manifest = lab.read(index)
        manifest['files']['decision.json'] = lab.sha(result.read_bytes())
        index.write_bytes(lab.data_bytes(manifest))
        with self.assertRaisesRegex(ValueError, 'replay.*decision.json'):
            exchange.verify(self.directory)

    def test_unresolved_and_extra_files(self):
        self.study['assumptions']['max_iterations'] = 1
        exchange.export(self.study, self.directory)
        self.assertIn('INCONCLUSIVE', (self.directory / 'README.md').read_text())
        self.assertIsNone(lab.read(self.directory / 'decision.json')['preferred'])
        (self.directory / 'note.txt').write_text('extra')
        with self.assertRaisesRegex(ValueError, 'unexpected'):
            exchange.verify(self.directory)

    def test_identical_packet_and_invalid_input_no_output(self):
        broken = portfolio.prepare(self.study['forecasts'])
        broken['assumptions']['annual_budget_usd'] = -1
        with self.assertRaises(ValueError):
            exchange.export(broken, self.directory)
        self.assertFalse(self.directory.exists())
        self.assertEqual(exchange.render(self.study), exchange.render(self.study))

    def test_runtime_is_only_in_replay_packet_and_checked_before_solve(self):
        from unittest.mock import patch
        self.assertNotIn(b'"identity"', exchange.render(self.study)['manifest.json'])
        exchange.export(self.study, self.directory, include_study=True)
        index = self.directory / 'manifest.json'
        manifest = lab.read(index)
        self.assertEqual(manifest.get('identity'), lab.identity())
        manifest['identity']['python'] = 'other'
        index.write_bytes(lab.data_bytes(manifest))
        with patch.object(portfolio, 'solve', side_effect=AssertionError('unexpected replay')):
            with self.assertRaisesRegex(ValueError, 'different build'):
                exchange.verify(self.directory)
