"""Exercise the documented CLI without executing arbitrary shell snippets."""
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
TUTORIAL = ROOT / 'docs/tutorial'
TERMS = ('per unit', 'feeder', 'bus', 'branch', 'slack bus', 'tap', 'voltage limit',
         'loading', 'losses', 'storage efficiency', 'feasibility', 'policy', 'hosting capacity')


class FirstStudy(unittest.TestCase):
    def test_commands_and_evidence(self):
        for page in (ROOT / 'README.md', TUTORIAL / 'first-study.md'):
            with self.subTest(page=page), TemporaryDirectory() as tmp:
                directory = Path(tmp)
                text = page.read_text()
                blocks = re.findall(r'<!-- tested -->\n```sh\n(.*?)\n```', text, re.S)
                self.assertGreater(len(blocks), 0)
                self.assertEqual(len(blocks), text.count('<!-- tested -->'))
                self.assertEqual(len(blocks), text.count('```sh'))
                for block in blocks:
                    for line in block.splitlines():
                        command = shlex.split(line)
                        if command[3:5] in (['run', 'wider.json'], ['run', 'short.json']):
                            copy = json.loads((directory / 'canopy.json').read_text())
                            if command[4] == 'wider.json':
                                copy['branches'][0]['current_limit_pu'] = 0.95
                            else:
                                copy['solver']['max_iterations'] = 1
                            (directory / command[4]).write_text(json.dumps(copy))
                        self.assertEqual(command[:3], ['python3', 'grid-horizons.py', 'lab'])
                        result = subprocess.run([sys.executable, ROOT / command[1], *command[2:]],
                                                cwd=tmp, capture_output=True, text=True)
                        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                        if '--output' in command:
                            self.assertTrue((directory / command[command.index('--output') + 1]).exists())
                self.assertTrue((directory / 'day/report.html').is_file())
                summary = json.loads((directory / 'day/summary.json').read_text())
                self.assertEqual(summary['ranking'], [])
                base = summary['policies'][0]
                self.assertEqual(base['violations'][0]['interval'], 73)
                self.assertEqual(base['violations'][0]['reason'], 'branch 0-1 current loading')
                self.assertAlmostEqual(base['metrics']['max_loading'], 1.045543, places=6)

                if page.name == 'README.md':
                    for label, policy in [('Idle baseline', 'baseline'), ('Storage', 'storage')]:
                        row = next(x for x in summary['policies'] if x['policy'] == policy)
                        m = row['metrics']
                        result = 'Feasible' if row['state'] == 'COMPLETED_VALID' else (
                            f"{len(row['violations'])} overloads")
                        self.assertTrue(all('current loading' in v['reason'] for v in row['violations']))
                        self.assertIn(f"| {label} | {m['peak_import_kw']:.2f} | {m['total_loss_kwh']:.2f} | "
                                      f"{m['max_loading']:.3f} | {result} |", text.splitlines())
                if page.parent == TUTORIAL:
                    wider = json.loads((directory / 'wider/summary.json').read_text())
                    self.assertEqual(wider['ranking'], ['tap', 'baseline', 'combined', 'storage'])
                    self.assertAlmostEqual(wider['policies'][0]['metrics']['max_loading'], .990515, places=6)
                    for old, new in zip(summary['policies'], wider['policies'], strict=True):
                        self.assertEqual(old['metrics']['total_loss_kwh'], new['metrics']['total_loss_kwh'])
                    short = json.loads((directory / 'short/summary.json').read_text())
                    self.assertEqual(short['ranking'], [])
                    self.assertEqual([p['state'] for p in short['policies']], ['FAILED_SOLVER'] * 4)

    def test_reference(self):
        fresh = subprocess.check_output([sys.executable, ROOT / 'tools/expected_results.py', '--stdout'])
        self.assertEqual(fresh, (TUTORIAL / 'expected-results.md').read_bytes())

    def test_glossary(self):
        glossary = (ROOT / 'docs/glossary.md').read_text()
        tutorial = (TUTORIAL / 'first-study.md').read_text()
        for term in TERMS:
            self.assertRegex(glossary, rf'(?im)^## {term}\n\n[A-Za-z]')
            self.assertIn('../glossary.md#' + term.replace(' ', '-') + ')', tutorial)

    def test_long_term_scope_is_labelled(self):
        text = (ROOT / 'README.md').read_text()
        self.assertNotRegex(text, r'/blob/[a-f0-9]{40}/docs/investment\.md')
        for label in ('2036', '20-year', '69/123', 'seasonal', 'research target'):
            self.assertIn(label, text)

    def test_reviewers_must_be_independent_of_the_author(self):
        guide = (ROOT / 'CONTRIBUTING.md').read_text()
        for term in ('outside the author', 'different families', 'current head',
                     'Opus 5.5', 'Gemini 4 Neon', 'green CI', '(.github/review-models.json)'):
            self.assertIn(term, guide)
