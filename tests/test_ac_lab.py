import copy
import json
import math
import tempfile
import unittest
from pathlib import Path
from grid_horizons import ac, lab
from grid_horizons.ac_check import evaluate
from grid_horizons.lab import run, verify, export, import_study

class ACLabTests(unittest.TestCase):
 def test_analytic_resistive(self):
  s=ac.example(steps=24);s['branches']=[dict(parent=0,child=1,r_pu=.1,x_pu=0,current_limit_pu=1)]
  v=(1+math.sqrt(.96))/2
  r=ac.solve(s,[0,10],[0,0],1)
  self.assertAlmostEqual(r['voltage'][1][0],v,places=10)
  self.assertAlmostEqual(r['source_kva'][0]-10,.1*(.1/v)**2*100,places=8)
 def test_zero(self):
  s=ac.example(steps=24);r=ac.solve(s,[0]*13,[0]*13,1.0125)
  self.assertEqual(r['voltage'],[[1.0125,0]]*13)
 def test_mutations(self):
  s=ac.example(steps=24,load_scale=.8);p=s['policies'][0];raw=ac.produce(s,p)
  self.assertEqual(evaluate(s,p,raw)['state'],'COMPLETED_VALID')
  for field,value in [('source_kva',[900,0]),('energy_end_kwh',41),('dispatch_kw',1),('voltage',[[1,0]]*13)]:
   r=copy.deepcopy(raw);r['rows'][0][field]=value
   self.assertEqual(evaluate(s,p,r)['state'],'INVALID_RESULT',field)
  r=copy.deepcopy(raw);r['rows'].pop();self.assertEqual(evaluate(s,p,r)['state'],'INVALID_RESULT')
 def test_infeasible_no_clipping(self):
  s=ac.example(steps=24);s['storage']['capacity_kwh']=41
  r=ac.produce(s,s['policies'][1]);ev=evaluate(s,s['policies'][1],r)
  self.assertEqual(ev['state'],'COMPLETED_INFEASIBLE')
  self.assertGreater(max(x['energy_end_kwh'] for x in r['rows']),41)
 def test_nonconvergence_and_cancel(self):
  s=ac.example(steps=24);s['solver']['max_iterations']=1
  self.assertEqual(ac.produce(s,s['policies'][0])['state'],'FAILED_SOLVER')
  self.assertEqual(ac.produce(ac.example(steps=24),s['policies'][0],0)['state'],'CANCELLED')
 def test_input_rejections(self):
  for mutate in [lambda s:s.update(outage=True),lambda s:s['branches'][0].update(parent=2),lambda s:s['storage'].update(eta_charge=True),lambda s:s['dt_hours'].pop(),lambda s:s['load_kw'][0].__setitem__(1,float('nan')),lambda s:s.update(base_kva=10**400)]:
   s=ac.example(steps=24);mutate(s)
   with self.assertRaises(ValueError):ac.validate(s)
 def test_reserved_policy_names_rejected_before_writing(self):
  for name in ('scenario','manifest','summary','checksums'):
   s=ac.example(steps=24);s['policies'][1]['id']=name
   with tempfile.TemporaryDirectory() as d:
    out=Path(d)/'study'
    with self.assertRaisesRegex(ValueError,'reserved'):run(s,out)
    self.assertFalse(out.exists())
  s=ac.example(steps=24);s['policies'][1]['id']='custom_schedule'
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'study';run(s,out);verify(out)
 def test_round_trip_and_integrity(self):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);s=ac.example(steps=24);run(s,d/'a');verify(d/'a');export(d/'a',d/'a.zip');import_study(d/'a.zip',d/'b')
   self.assertEqual((d/'a'/'baseline.json').read_bytes(),(d/'b'/'baseline.json').read_bytes())
   (d/'b'/'baseline.json').write_text('{}')
   with self.assertRaises(ValueError):verify(d/'b')


class TrajectoryExport(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.study = Path(temporary.name) / 'study'
        self.destination = Path(temporary.name) / 'csv'
        self.scenario = ac.example(steps=24)

    def invoke(self, expected=0):
        from contextlib import redirect_stdout
        from io import StringIO
        with redirect_stdout(StringIO()) as output:
            result = lab.main(['export-csv', str(self.study), '--output', str(self.destination)])
        self.assertEqual(result, expected)
        return json.loads(output.getvalue())

    def rows(self, filename):
        import csv
        with (self.destination / filename).open(newline='') as stream:
            return list(csv.reader(stream))

    def test_export_verified_values_and_preserve_input(self):
        run(self.scenario, self.study)
        original = {p.name: p.read_bytes() for p in self.study.iterdir() if p.is_file()}
        summary = json.loads(original['summary.json'])
        self.destination = self.study / 'scratch' / '..' / '..' / 'csv'
        response = self.invoke()
        self.destination = self.study.parent / 'csv'
        self.assertEqual(Path(response['path']), self.destination.resolve())
        self.assertEqual(response['scenario_sha256'], json.loads(original['manifest.json'])['scenario_sha256'])
        self.assertEqual(original, {p.name: p.read_bytes() for p in self.study.iterdir() if p.is_file()})
        self.assertEqual(set(self.study.rglob('*')), {self.study / name for name in original})
        self.assertEqual(len(list(self.destination.iterdir())), 8)
        for policy in summary['policies']:
            name = policy['policy']
            self.assertEqual(response['states'][name], policy['state'])
            voltage = self.rows(name + '-voltage.csv')
            loading = self.rows(name + '-loading.csv')
            self.assertEqual(voltage[0], ['interval', 'dt_hours', 'state', 'bus', 'voltage_pu'])
            self.assertEqual(loading[0], ['interval', 'dt_hours', 'state', 'parent', 'child', 'loading_ratio'])
            self.assertEqual(len(voltage), 1 + 24 * 13)
            self.assertEqual(len(loading), 1 + 24 * 12)
            for t, row in enumerate(policy['intervals']):
                prefix = [str(t), str(row['dt_hours']), policy['state']]
                for bus, value in enumerate(row['voltage_pu']):
                    self.assertEqual(voltage[1 + t * 13 + bus], prefix + [str(bus), str(value)])
                for i, value in enumerate(row['branch_loading']):
                    edge = self.scenario['branches'][i]
                    self.assertEqual(loading[1 + t * 12 + i],
                                     prefix + [str(edge['parent']), str(edge['child']), str(value)])

    def test_reject_missing_corrupt_nested_and_existing(self):
        self.invoke(2)
        self.assertFalse(self.destination.exists())
        run(self.scenario, self.study)
        outside = self.destination
        self.destination = self.study / 'subdir' / 'csv'
        self.invoke(2)
        self.assertFalse((self.study / 'subdir').exists())
        self.destination = outside
        self.destination.mkdir()
        self.invoke(2)
        self.assertEqual(list(outside.iterdir()), [])
        self.destination = outside / 'new'
        (self.study / 'baseline.json').write_text('{}')
        self.invoke(2)
        self.assertFalse(self.destination.exists())

    def test_failed_solve_has_no_exported_samples(self):
        self.scenario['solver']['max_iterations'] = 1
        run(self.scenario, self.study)
        self.assertEqual(self.invoke()['states']['baseline'], 'FAILED_SOLVER')
        self.assertEqual(len(self.rows('baseline-voltage.csv')), 1)
        self.assertEqual(len(self.rows('baseline-loading.csv')), 1)

    def rewrite(self, name, payload):
        (self.study / name).write_bytes(payload)
        index = self.study / 'checksums.json'
        hashes = lab.read(index)
        hashes[name] = lab.sha(payload)
        index.write_bytes(lab.data_bytes(hashes))

    def test_boolean_evidence_never_reaches_csv(self):
        run(self.scenario, self.study)
        for name in ('summary.json', 'baseline.json'):
            with self.subTest(name=name):
                original = (self.study / name).read_bytes()
                data = json.loads(original)
                row = data['policies'][0] if name == 'summary.json' else data['evaluation']
                row['intervals'][0]['voltage_pu'][0] = True
                self.rewrite(name, lab.data_bytes(data))
                self.invoke(2)
                self.assertFalse(self.destination.exists())
                self.rewrite(name, original)

    def test_case_collisions_refused_before_any_csv(self):
        self.scenario['policies'][1]['id'] = 'BASELINE'
        (self.study.parent / 'probe').touch()
        if (self.study.parent / 'PROBE').exists():
            self.skipTest('the source study itself cannot be created on this filesystem')
        run(self.scenario, self.study)
        self.invoke(2)
        self.assertFalse(self.destination.exists())

    def test_mixed_invalid_policy_exports_only_verified_trajectories(self):
        s = self.scenario
        for field in ('load_kw', 'reactive_kvar', 'solar_kw'):
            s[field] = [[0.] * 13 for _ in range(24)]
        s['policies'] = s['policies'][:2]
        s['policies'][1]['dispatch_kw'] = [5.] + [0.] * 23
        s['solver']['tolerance'] = .001
        summary = run(s, self.study)
        self.assertIn('residual', summary['policies'][1]['invalid'][0]['reason'])
        self.assertEqual(self.invoke()['states'], dict(baseline='COMPLETED_VALID', storage='INVALID_RESULT'))
        for table, count in [('voltage', 13), ('loading', 12)]:
            self.assertEqual(len(self.rows(f'baseline-{table}.csv')), 1 + 24 * count)
            self.assertEqual(len(self.rows(f'storage-{table}.csv')), 1)

    def test_reject_rehashed_conflicting_prefix_before_export(self):
        self.reject_edited_record(5, lambda rows: rows.pop())

    def test_reject_impossible_convergence_before_export(self):
        self.reject_edited_record(None, lambda rows: rows[0].update(update_pu=0.))

    def reject_edited_record(self, stop, edit):
        run(self.scenario, self.study, stop_after=stop)
        record = lab.read(self.study / 'baseline.json')
        edit(record['raw']['rows'])
        self.rewrite('baseline.json', lab.data_bytes(record))
        self.invoke(2)
        self.assertFalse(self.destination.exists())
