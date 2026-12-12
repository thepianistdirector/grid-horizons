"""Check explanations against source records and independent verification."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

from grid_horizons import ac, lab


class ExplainTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.study = Path(tmp.name) / 'study'
        self.scenario = ac.example()

    def cli(self, *args, expected=0):
        with redirect_stdout(StringIO()) as output:
            code = lab.main(list(map(str, args)))
        self.assertEqual(code, expected, output.getvalue())
        return output.getvalue()

    def rewrite(self, name, record):
        path = self.study / name
        path.write_bytes(lab.data_bytes(record))
        index = self.study / 'checksums.json'
        hashes = lab.read(index)
        hashes[name] = lab.sha(path.read_bytes())
        index.write_bytes(lab.data_bytes(hashes))

    def test_describe(self):
        lab.run(self.scenario, self.study)
        path = self.study / 'scenario.json'
        self.assertIn('13 buses', self.cli('describe', path))
        info = json.loads(self.cli('describe', path, '--json'))
        self.assertEqual(info['branches'], self.scenario['branches'])
        self.assertEqual(info['storage'], self.scenario['storage'])
        self.assertEqual(info['solver'], self.scenario['solver'])
        for key in ('load_kw', 'solar_kw'):
            self.assertEqual(info['peak_' + key], max(map(sum, self.scenario[key])))
        self.assertEqual(info['longest_path']['buses'], [0, 1, 2, 5, 6, 7])
        self.assertAlmostEqual(info['longest_path']['x_pu'], .02)

    def test_first_overload(self):
        summary = lab.run(self.scenario, self.study)
        info = json.loads(self.cli('explain', self.study, '--json'))
        self.assertEqual(info['ranking'], summary['ranking'])
        for actual, expected in zip(info['policies'], summary['policies'], strict=True):
            self.assertEqual(actual['metrics'], expected['metrics'])
        first = info['policies'][0]['first_violation']
        self.assertEqual(first['value'], summary['policies'][0]['violations'][0]['value'])
        self.assertEqual((first['bus'], first['limit'], first['interval']), (1, 1, 73))
        self.assertEqual(first['current_limit_pu'], .9)
        text = self.cli('explain', self.study)
        for label in ('branch 0-1', 'interval 73', 'kWh', '1e-10', 'no ranking'):
            self.assertIn(label, text)
        self.assertEqual(self.cli('verify', self.study), self.cli('verify', self.study, '--explain'))

    def test_voltage(self):
        self.scenario['voltage_limits_pu'] = [.999, 1.01]
        lab.run(self.scenario, self.study)
        baseline = json.loads(self.cli('explain', self.study, '--json'))['policies'][0]
        self.assertEqual(baseline['first_violation']['limit'], .999)
        self.assertEqual(baseline['first_violation']['unit'], 'pu')

    def test_unresolved_is_not_infeasible(self):
        self.scenario['solver']['max_iterations'] = 1
        lab.run(self.scenario, self.study)
        text = self.cli('explain', self.study)
        self.assertIn('FAILED_SOLVER', text)
        self.assertIn('interval 0', text)
        self.assertNotIn('loss 0', text)

    def test_multiple_failures_and_regular_verify(self):
        lab.run(self.scenario, self.study)
        for name in ('report.html', 'feasibility.csv'):
            (self.study / name).write_text('changed')
        errors = json.loads(self.cli('verify', '--explain', self.study, expected=2))['failures']
        self.assertEqual({e['file'] for e in errors}, {'report.html', 'feasibility.csv'})
        for error in errors:
            self.assertEqual(error['actual'], lab.sha(b'changed'))
            self.assertNotEqual(error['expected'], error['actual'])
            self.assertTrue(error['likely_cause'])
        self.assertNotIn('failures', json.loads(self.cli('verify', self.study, expected=2)))
        self.assertEqual(json.loads(self.cli('explain', self.study, expected=2))['state'], 'REJECTED')

    def test_rehashed_build_and_policy_mismatches(self):
        lab.run(self.scenario, self.study)
        manifest = lab.read(self.study / 'manifest.json')
        manifest['identity']['build']['implementation_sha256'] = 'other'
        self.rewrite('manifest.json', manifest)
        for name in ('baseline.json', 'storage.json'):
            record = lab.read(self.study / name)
            record['evaluation']['metrics']['total_loss_kwh'] += 1
            self.rewrite(name, record)
        errors = json.loads(self.cli('verify', self.study, '--explain', expected=2))['failures']
        self.assertEqual({e['file'] for e in errors}, {'manifest.json', 'baseline.json', 'storage.json'})

    def test_terminal_energy(self):
        self.scenario['policies'][1]['dispatch_kw'][0] = 1
        lab.run(self.scenario, self.study)
        issue = json.loads(self.cli('explain', self.study, '--json'))['policies'][1]['first_violation']
        self.assertEqual((issue['interval'], issue['unit'], issue['limit']), ('terminal', 'kWh', 1e-6))

    def test_malformed_index_is_a_failed_check(self):
        lab.run(self.scenario, self.study)
        (self.study / 'checksums.json').write_text('[]')
        errors = json.loads(self.cli('verify', self.study, '--explain', expected=2))['failures']
        self.assertEqual(errors[0]['file'], 'checksums.json')

    def test_failed_interval_and_retained_rows_must_replay(self):
        self.scenario['solver']['max_iterations'] = 1
        for field in ('load_kw', 'reactive_kvar'):
            self.scenario[field][0] = [0.] * 13
        lab.run(self.scenario, self.study)
        name = 'baseline.json'
        record = lab.read(self.study / name)
        self.assertEqual(record['raw']['failed_interval'], 1)
        lab.verify(self.study)
        raw = record['raw']
        for change in (dict(failed_interval=95), dict(failed_interval=True),
                       dict(failed_interval=0, rows=[]), dict(rows=[]), dict(error='other')):
            with self.subTest(change=change):
                self.rewrite(name, dict(record, raw=dict(raw, **change)))
                self.cli('explain', self.study, '--json', expected=2)
                result = json.loads(self.cli('verify', self.study, '--explain', expected=2))
                self.assertIn(name, [item['file'] for item in result['failures']])

    def test_rehashed_boolean_substitution_is_reported(self):
        lab.run(self.scenario, self.study)
        summary = lab.read(self.study / 'summary.json')
        summary['policies'][0]['intervals'][0]['voltage_pu'][0] = True
        self.rewrite('summary.json', summary)
        result = json.loads(self.cli('verify', self.study, '--explain', expected=2))
        self.assertEqual(result['failures'][0]['file'], 'summary.json')

    def test_rehashed_summary_names_invalid_field(self):
        summary = lab.run(self.scenario, self.study)
        for key, value in [('seconds', None), ('seconds', True), ('seconds', -1),
                           ('schema', 'other'), ('ranking_objective', 'other')]:
            with self.subTest(key=key, value=value):
                edited = dict(summary)
                if value is None:
                    del edited[key]
                else:
                    edited[key] = value
                self.rewrite('summary.json', edited)
                result = json.loads(self.cli('verify', self.study, '--explain', expected=2))
                issue = result['failures'][0]
                self.assertEqual(issue['file'], 'summary.json')
                self.assertIn(key, issue['actual'])

    def test_report_cross_policy_cancellation_mismatch(self):
        lab.run(self.scenario, self.study, stop_after=5)
        record = lab.read(self.study / 'baseline.json')
        record['raw']['rows'].pop()
        self.rewrite('baseline.json', record)
        result = json.loads(self.cli('verify', self.study, '--explain', expected=2))
        self.assertIn('cancellation', result['failures'][0]['actual'])

    def test_reject_false_convergence_even_with_matching_metrics(self):
        lab.run(self.scenario, self.study)
        record = lab.read(self.study / 'baseline.json')
        record['raw']['rows'][0]['iterations'] = 1
        self.rewrite('baseline.json', record)
        self.cli('explain', self.study, '--json', expected=2)
        result = json.loads(self.cli('verify', self.study, '--explain', expected=2))
        self.assertEqual(result['failures'][0]['file'], 'baseline.json')
        self.assertIn('replay', result['failures'][0]['actual'])

    def test_overflowing_summary_metric_is_a_named_diagnostic(self):
        summary = lab.run(self.scenario, self.study)
        summary['policies'][0]['metrics']['max_loading'] = 'overflow'
        payload = lab.data_bytes(summary).replace(b'"overflow"', b'1e999')
        (self.study / 'summary.json').write_bytes(payload)
        index = self.study / 'checksums.json'
        hashes = lab.read(index)
        hashes['summary.json'] = lab.sha(payload)
        index.write_bytes(lab.data_bytes(hashes))
        result = json.loads(self.cli('verify', self.study, '--explain', expected=2))
        self.assertIn('summary.json', [entry['file'] for entry in result['failures']])
