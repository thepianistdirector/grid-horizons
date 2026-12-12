"""Compare verified studies through the same command used in class."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from grid_horizons import ac, lab


class StudyDiff(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.left = self.root / 'before'
        self.right = self.root / 'after'
        self.reference = lab.run(ac.example(), self.left)

    def compare(self, expected=0):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            code = lab.main(['diff', str(self.left), str(self.right)])
        self.assertEqual(code, expected)
        return json.loads(output.getvalue())

    def test_same_experiment_ignores_wall_time(self):
        lab.run(ac.example(), self.right)
        report = self.compare()
        self.assertEqual(report['message'], 'no differences')
        self.assertEqual(report['inputs'], [])
        self.assertEqual(report['policies']['baseline']['delta']['total_loss_kwh'], 0)

    def test_limit_changes_feasibility_without_changing_loss(self):
        other = ac.example()
        other['branches'][0]['current_limit_pu'] = .95
        lab.run(other, self.right)
        report = self.compare()
        self.assertEqual(report['inputs'], [
            dict(path='branches[0].current_limit_pu', before=.9, after=.95)])
        baseline = report['policies']['baseline']
        self.assertEqual(baseline['before']['state'], 'COMPLETED_INFEASIBLE')
        self.assertEqual(baseline['after']['state'], 'COMPLETED_VALID')
        self.assertEqual(baseline['before']['first_violation']['interval'], 73)
        self.assertAlmostEqual(baseline['before']['first_violation']['value'], 1.012215, places=6)
        self.assertIsNone(baseline['after']['first_violation'])
        self.assertEqual(baseline['delta']['total_loss_kwh'], 0)
        self.assertLess(baseline['delta']['max_loading'], 0)
        self.assertEqual(report['before']['ranking'], [])
        self.assertEqual(report['after']['ranking'][0], 'tap')
        self.assertEqual(report['before']['solver']['tolerance'], 1e-10)

    def test_scaled_load_matches_by_policy_id(self):
        other = ac.example(load_scale=.8)
        other['policies'].reverse()
        result = lab.run(other, self.right)
        report = self.compare()
        self.assertIn('load_kw[0][1]', [x['path'] for x in report['inputs']])
        for metric in ('min_voltage_pu', 'max_voltage_pu', 'total_loss_kwh'):
            expected = result['policies'][-1]['metrics'][metric] - self.reference['policies'][0]['metrics'][metric]
            self.assertEqual(report['policies']['baseline']['delta'][metric], expected)

    def test_failed_and_unmatched_policies_are_not_zero(self):
        other = ac.example()
        other['solver']['max_iterations'] = 1
        other['policies'][1]['id'] = 'new'
        lab.run(other, self.right)
        policies = self.compare()['policies']
        self.assertIsNone(policies['storage']['after'])
        self.assertIsNone(policies['new']['before'])
        failed = policies['baseline']['after']
        self.assertEqual(failed['state'], 'FAILED_SOLVER')
        self.assertEqual(failed['failed_interval'], 0)
        self.assertIn('budget', failed['error'])
        for item in policies.values():
            self.assertIsNone(item['delta'])

    def test_cancelled_attempt_does_not_match_a_full_run(self):
        lab.run(ac.example(), self.right, stop_after=5)
        result = self.compare()
        self.assertNotEqual(result['message'], 'no differences')
        self.assertIsNone(result['policies']['baseline']['delta'])

    def test_no_partial_comparison_from_unverified_inputs(self):
        lab.run(ac.example(), self.right)
        for path in (self.left, self.right):
            record = path / 'baseline.json'
            original = record.read_bytes()
            record.write_bytes(original + b' ')
            report = self.compare(2)
            self.assertEqual(report['state'], 'REJECTED')
            self.assertNotIn('policies', report)
            record.write_bytes(original)

    def test_diff_rejects_rehashed_failure_and_boolean_evidence(self):
        scenario = ac.example()
        scenario['solver']['max_iterations'] = 1
        lab.run(scenario, self.right)
        self.assertEqual(self.compare()['policies']['baseline']['after']['failed_interval'], 0)
        for folder, name in [(self.right, 'baseline.json'), (self.left, 'summary.json')]:
            data = lab.read(folder / name)
            if name == 'baseline.json':
                data['raw']['failed_interval'] = 95
            else:
                data['policies'][0]['intervals'][0]['voltage_pu'][0] = True
            before = (folder / name).read_bytes()
            for content in (lab.data_bytes(data), before):
                (folder / name).write_bytes(content)
                index = folder / 'checksums.json'
                checks = lab.read(index)
                checks[name] = lab.sha(content)
                index.write_bytes(lab.data_bytes(checks))
                if content != before:
                    with self.subTest(name=name):
                        self.compare(2)

    def test_signed_zero_is_a_change_to_the_encoded_input(self):
        scenario = ac.example()
        scenario['policies'][0]['dispatch_kw'][0] = -0.0
        lab.run(scenario, self.right)
        self.assertEqual([x['path'] for x in self.compare()['inputs']], ['policies[0].dispatch_kw[0]'])

    def replace_raw(self, policy, raw):
        path = self.right / (policy + '.json')
        path.write_bytes(lab.data_bytes(dict(lab.read(path), raw=raw)))
        index = self.right / 'checksums.json'
        hashes = lab.read(index)
        hashes[path.name] = lab.sha(path.read_bytes())
        index.write_bytes(lab.data_bytes(hashes))

    def test_solved_record_cannot_claim_a_failed_interval(self):
        lab.run(ac.example(), self.right)
        raw = lab.read(self.right / 'baseline.json')['raw']
        for extra in (dict(failed_interval=95), dict(error='iteration budget exhausted')):
            with self.subTest(extra=extra):
                self.replace_raw('baseline', dict(raw, **extra))
                self.compare(2)

    def test_cancellation_is_one_boundary_for_all_policies(self):
        scenario = ac.example()
        lab.run(scenario, self.right, stop_after=5)
        self.compare()
        self.replace_raw('storage', ac.produce(scenario, scenario['policies'][1], 10))
        self.compare(2)

    def test_failure_must_precede_the_shared_stop(self):
        s = ac.example(steps=24)
        for field in ('load_kw', 'reactive_kvar', 'solar_kw'):
            s[field] = [[0.] * 13 for _ in range(24)]
        s['policies'] = s['policies'][:2]
        s['solver']['max_iterations'] = 1
        s['policies'][1]['dispatch_kw'] = [0.] * 5 + [5.] + [0.] * 18
        lab.run(s, self.right, stop_after=6)
        self.assertEqual(self.compare()['policies']['storage']['after']['failed_interval'], 5)
        self.replace_raw('baseline', ac.produce(s, s['policies'][0], 5))
        self.compare(2)

    def test_solved_rows_must_replay_under_the_declared_budget(self):
        scenario = ac.example()
        scenario['branches'][0]['current_limit_pu'] = .95
        self.assertTrue(lab.run(scenario, self.right)['ranking'])
        scenario['solver']['max_iterations'] = 1
        self.assertEqual(ac.produce(scenario, scenario['policies'][0])['state'], 'FAILED_SOLVER')
        index = self.right / 'checksums.json'
        hashes = lab.read(index)
        manifest = lab.read(self.right / 'manifest.json')
        manifest['scenario_sha256'] = lab.sha(lab.data_bytes(scenario))
        for name, data in [('scenario.json', scenario), ('manifest.json', manifest)]:
            payload = lab.data_bytes(data)
            (self.right / name).write_bytes(payload)
            hashes[name] = lab.sha(payload)
        index.write_bytes(lab.data_bytes(hashes))
        for policy in scenario['policies']:
            raw = lab.read(self.right / (policy['id'] + '.json'))['raw']
            for row in raw['rows']:
                row.update(iterations=1, update_pu=0.)
            self.replace_raw(policy['id'], raw)
        self.assertIn('replay', self.compare(2)['error'])
