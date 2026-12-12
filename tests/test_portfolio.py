"""The investment calendar must account for every attempted alternative."""
import copy
import unittest

from grid_horizons import forecast, portfolio
from grid_horizons.contracts import digest


def study(source='consumer'):
    pair = forecast.example()
    pair['choices']['data-center'] = source
    return portfolio.prepare(pair)


class InvestmentTests(unittest.TestCase):
    def test_conflicting_vintages_change_timing(self):
        source = study()
        untouched = copy.deepcopy(source)
        high = portfolio.solve(source)
        low = portfolio.solve(study('utility'))
        self.assertEqual(source, untouched)
        self.assertEqual(high['decision'], 'ADVANCE')
        self.assertEqual(low['decision'], 'ABANDON')
        self.assertEqual(low['preferred']['option'], 'none')
        self.assertIsNone(low['first_need_year'])
        earlier = study()
        earlier['assumptions']['planned_year'] = 2031
        delayed = portfolio.solve(earlier)
        self.assertEqual(delayed['decision'], 'DELAY')
        self.assertEqual(delayed['preferred'], high['preferred'])
        self.assertEqual(high['first_need_year'], 2034)
        for result in (high, delayed):
            self.assertEqual(len(result['options']), 61)
            self.assertEqual(result['preferred']['online_year'], result['first_need_year'])
            self.assertEqual(result['preferred']['option'], 'reinforce')
            self.assertEqual(result['preferred']['order_year'], result['first_need_year'] - 2)
            first = result['options'][0]['first_violation']
            self.assertEqual(first['reason'], 'branch 0-1 current loading')
            self.assertGreater(first['value'], first['limit'])
            self.assertEqual(first['year'], result['first_need_year'])
            self.assertTrue(all(x['state'] == 'FEASIBLE' for x in result['ranking']))
            self.assertGreater(len(result['ranking']), 0)
        self.assertEqual(high['input_sha256'], digest(source))

    def test_no_build_and_budget(self):
        data = study()
        data['assumptions']['existing_limit_pu'] = 1.5
        result = portfolio.solve(data)
        self.assertEqual(result['decision'], 'ABANDON')
        self.assertIsNone(result['first_need_year'])
        self.assertEqual(result['preferred']['present_cost_usd'], 0)
        data = study()
        data['assumptions']['annual_budget_usd'] = 1
        result = portfolio.solve(data)
        self.assertEqual(result['decision'], 'INFEASIBLE')
        self.assertIsNone(result['preferred'])
        self.assertIn('BUDGET', result['options'][-1]['blocked_by'])

    def test_unanswered_question_is_never_a_free_year(self):
        data = study()
        data['assumptions']['max_iterations'] = 1
        result = portfolio.solve(data)
        self.assertEqual(result['decision'], 'INCONCLUSIVE')
        self.assertEqual(result['ranking'], [])
        self.assertIsNone(result['first_need_year'])
        self.assertEqual(result['options'][0]['first_failure']['state'], 'FAILED_SOLVER')
        self.assertEqual(result['options'][0]['first_failure']['interval'], 0)

    def test_conservation_and_discount(self):
        data = study()
        result = portfolio.solve(data)
        self.assertEqual(len(result['cases']), 4 * 20 * 2)
        for case in result['cases']:
            self.assertLessEqual(abs(case['metrics']['energy_residual_kwh']), 1e-6)
            self.assertLessEqual(case['metrics']['max_power_residual_pu'], 1e-7)
        best = result['preferred']
        self.assertAlmostEqual(best['present_cost_usd'],
                               120000 / 1.05 ** (best['order_year'] - 2028), places=6)
        for key, value in [('lead_years', True), ('max_iterations', 0), ('discount_rate', -1),
                           ('efficiency_fraction', 2), ('planned_year', 2020)]:
            broken = study()
            broken['assumptions'][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                portfolio.solve(broken)

    def test_alternative_project_and_missing_lead_time(self):
        data = study('utility')
        data['assumptions']['existing_limit_pu'] = .95
        result = portfolio.solve(data)
        self.assertEqual(result['preferred']['option'], 'solar')
        self.assertEqual(result['decision'], 'ABANDON')
        self.assertEqual(result['first_need_year'], 2045)
        data = study()
        data['assumptions']['lead_years'] = 10
        result = portfolio.solve(data)
        self.assertEqual(result['decision'], 'INFEASIBLE')
        self.assertEqual(result['ranking'], [])
        self.assertIn('LEAD_TIME', result['options'][1]['blocked_by'])
