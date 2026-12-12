"""Agent tools carry data, have no write operations and share the CLI engine."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from grid_horizons import forecast, planning_api, planning_trace, portfolio

ROOT = Path(__file__).resolve().parents[1]


def rpc(i, method, **params):
    return dict(jsonrpc='2.0', id=i, method=method, params=params)


def run(*requests):
    lines = [item if isinstance(item, str) else json.dumps(item) for item in requests]
    process = subprocess.run([sys.executable, 'grid-horizons.py', 'plan', 'mcp'], cwd=ROOT,
                             input='\n'.join(lines) + '\n', capture_output=True, text=True, check=True)
    return [json.loads(line) for line in process.stdout.splitlines()]


INIT = rpc(1, 'initialize', protocolVersion='2025-06-18', capabilities={},
           clientInfo={'name': 'offline-test', 'version': '1'})
READY = dict(jsonrpc='2.0', method='notifications/initialized')


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.pair = forecast.example()
        self.pair['choices']['data-center'] = 'consumer'
        self.study = portfolio.prepare(self.pair)

    def test_same_physics_and_hash(self):
        invoke = planning_api.invoke
        self.assertEqual(invoke('reconcile', dict(pair=self.pair)), forecast.reconcile(self.pair))
        self.assertEqual(invoke('prepare', dict(pair=self.pair)), self.study)
        self.assertEqual(invoke('solve', dict(study=self.study)), portfolio.solve(self.study))
        args = dict(study=self.study, year=2034, season='winter', option='none')
        self.assertEqual(invoke('explain', args), planning_trace.explain(**args))
        with self.assertRaises(ValueError):
            invoke('explain', dict(args, year=True))
        with self.assertRaises(ValueError):
            invoke('accept', {})

    def test_real_stdio_review_and_recovery(self):
        args = dict(study=self.study, site='data-center')
        init, listing, compare, suggest = run(
            INIT, READY, rpc(2, 'tools/list'), rpc(3, 'tools/call', name='compare', arguments=args),
            rpc(4, 'tools/call', name='suggest', arguments=args))
        self.assertEqual(init['result']['protocolVersion'], '2025-06-18')
        tools = listing['result']['tools']
        self.assertEqual({tool['name'] for tool in tools},
                         {'example', 'reconcile', 'prepare', 'solve', 'compare', 'explain', 'suggest', 'preview'})
        self.assertTrue(all(tool['annotations']['readOnlyHint'] for tool in tools))
        self.assertEqual(compare['result']['structuredContent']['shared']['online_year'], 2034)
        proposal = json.loads(suggest['result']['content'][0]['text'])
        args = dict(study=self.study, proposal=proposal)
        call = rpc(5, 'tools/call', name='preview', arguments=args)
        _, review = run(INIT, READY, call)
        self.assertEqual(review['result']['structuredContent']['after']['decision'], 'ABANDON')
        self.study['assumptions']['lead_years'] = 3
        _, stale, forbidden, corrected = run(
            INIT, READY, call, rpc(6, 'tools/call', name='solve', arguments={'path': 'study.json'}),
            rpc(7, 'tools/call', name='suggest', arguments=dict(study=self.study, site='data-center')))
        self.assertIn('stale proposal', stale['result']['content'][0]['text'])
        self.assertTrue(forbidden['result']['isError'])
        self.assertNotEqual(corrected['result']['structuredContent']['base_sha256'], proposal['base_sha256'])

    def test_protocol_errors_do_not_poison_next_request(self):
        responses = run(rpc(0, 'tools/list'), INIT, READY, '{', 'x' * 1100000,
                        rpc(2, 'tools/call', name='accept'), rpc(3, 'other'), rpc(4, 'ping'))
        self.assertEqual([responses[i]['error']['code'] for i in [0, 2, 3, 4, 5]],
                         [-32600, -32700, -32700, -32602, -32601])
        self.assertEqual(responses[-1]['result'], {})

    def test_unexpected_tool_failure_keeps_session_alive_without_details(self):
        from unittest.mock import patch
        from grid_horizons.planning_mcp import Session
        session = Session()
        session.handle(INIT)
        session.handle(READY)
        with patch.object(planning_api, 'invoke', side_effect=RuntimeError('private detail')):
            error = session.handle(rpc(3, 'tools/call', name='example'))
        self.assertEqual(error['error']['code'], -32603)
        self.assertNotIn('private detail', json.dumps(error))
        self.assertEqual(session.handle(rpc(4, 'ping'))['result'], {})

    def test_whole_valued_continuous_numbers_survive_stdio(self):
        client = json.loads(json.dumps(self.study), parse_float=lambda x: int(x[:-2]) if x.endswith('.0') else float(x))
        _, suggested = run(INIT, READY, rpc(2, 'tools/call', name='suggest',
                                            arguments=dict(study=client, site='data-center')))
        proposal = suggested['result']['structuredContent']
        review = planning_api.invoke('preview', dict(study=self.study, proposal=proposal))
        self.assertEqual(review['after']['decision'], 'ABANDON')
