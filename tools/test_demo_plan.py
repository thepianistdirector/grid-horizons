"""Check the public reading order against the dated quest snapshot."""
import json
import re
import unittest
from graphlib import TopologicalSorter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DemoPlanTests(unittest.TestCase):
    def test_dependencies_and_coverage(self):
        plan = json.loads((ROOT / 'tanduna/quarter-plan.json').read_text())
        sequence = [q for wave in plan['waves'] for q in wave['quests']]
        expected = {f'GH-Q{i:02}' for i in [*range(4, 11), 14, 20, *range(63, 104)]}
        self.assertCountEqual(sequence, expected)
        graph = plan['prerequisites']
        self.assertEqual(set(graph), expected)
        self.assertEqual(set(TopologicalSorter(graph).static_order()), expected)
        for task, requirements in graph.items():
            for parent in requirements:
                self.assertLess(sequence.index(parent), sequence.index(task))
        for child, parent in [(98, 8), (99, 9), (101, 10), (102, 10)]:
            self.assertIn(f'GH-Q{parent:02}', graph[f'GH-Q{child}'])
        cards = (ROOT / 'docs/quests.md').read_text()
        self.assertEqual(re.findall(r'^## (GH-Q\d+)$', cards, re.M), sequence)
        for card in cards.split('\n## GH-Q')[1:]:
            for part in ('Start', 'Exclude', 'Check', 'Paths', 'python3', 'quests/tsk_'):
                self.assertIn(part, card)
        roadmap = (ROOT / 'ROADMAP.md').read_text()
        for wave in plan['waves']:
            self.assertIn(wave['outcome'], roadmap)
        for quarter in json.loads((ROOT / 'tanduna/roadmap.json').read_text())['quarters']:
            self.assertIn(quarter['summary'], roadmap)

    def test_planning_ambition_and_quest_boundaries(self):
        roadmap = (ROOT / 'ROADMAP.md').read_text()
        for phrase in ('2036', '10,000', '69/123', 'seasonal', '20%', 'infeasible run'):
            self.assertIn(phrase, roadmap)
        brief = (ROOT / 'docs/investment-roadmap.md').read_text()
        self.assertEqual(len(re.findall(r'^## Wave [1-6] ', brief, re.M)), 6)
        for wave in brief.split('\n## Wave ')[1:]:
            for term in ('First test', 'Proof', 'Exclude', 'GH-Q', 'python3'):
                self.assertIn(term, wave)

    def test_board_observation(self):
        snapshot = json.loads((ROOT / 'tanduna/board-observation.json').read_text())
        publication = json.loads((ROOT / 'plan/publication.json').read_text())
        self.assertEqual(publication['publication']['verifiedPublicProjectId'], snapshot['projectId'])
        groups = snapshot['publishedWaves']
        self.assertEqual(len(groups), 13)
        tasks = [key for tasks in groups.values() for key in tasks]
        self.assertEqual(len(tasks), 50)
        cards = (ROOT / 'docs/quests.md').read_text()
        self.assertCountEqual(tasks, re.findall(r'^## (GH-Q\d+)$', cards, re.M))

    def test_source_bundle_includes_demo_inputs(self):
        from tempfile import TemporaryDirectory
        import shutil
        import subprocess
        import sys
        from zipfile import ZipFile
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ('src', 'tools', 'plan', 'tanduna', 'docs/models', 'scenarios'):
                shutil.copytree(ROOT / name, root / name)
            for name in ('LICENSE', 'grid-horizons.py', '.gitignore'):
                shutil.copyfile(ROOT / name, root / name)
            subprocess.run([sys.executable, root / 'tools/build_release.py'], check=True, capture_output=True)
            with ZipFile(next(root.glob('releases/*/*-source.zip'))) as archive:
                for name in ('quarter-plan', 'roadmap', 'board-observation'):
                    path = f'tanduna/{name}.json'
                    self.assertIn(path, archive.namelist())
                    self.assertEqual(archive.read(path), (ROOT / path).read_bytes())
