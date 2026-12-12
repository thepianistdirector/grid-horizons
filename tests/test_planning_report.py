"""Visual comparisons keep the calculator's distinctions and need no service."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from grid_horizons import forecast, lab, planning_report, portfolio
from grid_horizons.contracts import digest


class ReportTests(unittest.TestCase):
    def setUp(self):
        pair = forecast.example()
        pair['choices']['data-center'] = 'consumer'
        self.study = portfolio.prepare(pair)

    def render(self):
        return planning_report.render(self.study, 'data-center')

    def test_shared_and_separate_explanations(self):
        html = self.render()
        for phrase in ('ADVANCE', 'ABANDON', '2032', '2034', '98,724.30', '1.017392',
                       'branch 0-1', 'No eligible saving', '2035', 'winter', 'interval 1',
                       '5 of 61', '1e-10', '1e-7', '1e-6', digest(self.study)):
            self.assertIn(phrase, html)
        self.assertEqual(html.count('type="radio"'), 3)
        self.assertEqual(html.count('class="cell '), 180)
        for forbidden in ('<script', '<iframe', 'http:', 'https:', 'annual_increment', 'load_kw'):
            self.assertNotIn(forbidden, html)
        self.assertEqual(html, self.render())
        with self.assertRaises(ValueError):
            planning_report.render(self.study, '<img src=x>')

    def test_unresolved_and_blocked_have_no_preference(self):
        self.study['assumptions']['max_iterations'] = 1
        text = self.render()
        self.assertIn('INCONCLUSIVE', text)
        self.assertIn('FAILED_SOLVER', text)
        self.assertNotIn('<strong>USD', text)
        self.assertIn('No comparable pair of preferences.', text)
        self.assertIn('<td>USD 98,724.30</td>', text)
        self.assertIn('No preferred calendar', text)
        self.study['assumptions'].update(max_iterations=100, annual_budget_usd=1)
        text = self.render()
        self.assertIn('INFEASIBLE', text)
        self.assertIn('BUDGET', text)
        self.assertIn('No preferred calendar', text)

    def test_no_build_and_changed_year(self):
        self.study['assumptions']['planned_year'] = 2031
        self.assertIn('DELAY', self.render())
        self.study['assumptions'].update(existing_limit_pu=1.6, expanded_limit_pu=2.)
        text = self.render()
        self.assertIn('No build through 2047', text)
        self.assertNotIn('No preferred calendar', text)

    def test_report_command_never_replaces_a_file(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / 'study.json'
            output = Path(folder) / 'brief.html'
            source.write_bytes(lab.data_bytes(self.study))
            cmd = [sys.executable, 'grid-horizons.py', 'plan', 'report', str(source),
                   '--site', 'data-center', '--output', str(output)]
            root = Path(__file__).resolve().parents[1]
            subprocess.run(cmd, cwd=root, capture_output=True, check=True)
            self.assertEqual(output.read_text(encoding='utf-8'), self.render())
            output.write_text('kept')
            self.assertEqual(subprocess.run(cmd, cwd=root, capture_output=True).returncode, 2)
            self.assertEqual(output.read_text(), 'kept')

    def test_small_breach_remains_distinct_and_hash_scope_is_explicit(self):
        violation = portfolio.solve(self.study)['options'][0]['first_violation']
        self.study['assumptions']['existing_limit_pu'] = violation['value'] / 1.0000002
        html = self.render()
        self.assertIn('1.0000002', html.split('class="note"')[1].split('</p>')[0])
        self.assertIn('whole study variant', html)
        self.assertNotIn('Eligible discounted saving', html)

    def test_only_unresolved_deferral_is_labelled_unresolved(self):
        wait = dict(option='reinforce', online_year=2035, outcomes={})
        for state in ('FEASIBLE', 'INFEASIBLE', 'INCONCLUSIVE'):
            with self.subTest(state=state):
                note = planning_report._deferral(dict(wait_one_year=dict(wait, state=state)))
                self.assertEqual('Savings unresolved' in note, state == 'INCONCLUSIVE')
                self.assertEqual('No eligible saving' in note, state == 'INFEASIBLE')
