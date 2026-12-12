import copy
import unittest

from grid_horizons import forecast, portfolio, comparison


def study():
    pair = forecast.example()
    pair['choices']['data-center'] = 'utility'
    return portfolio.prepare(pair)


class CompareTests(unittest.TestCase):
    def test_shared_calendar_and_waiting_cost(self):
        data = study()
        before = copy.deepcopy(data)
        result = comparison.compare(data, 'data-center')
        self.assertEqual(data, before)
        self.assertEqual(result['selected'], 'utility')
        self.assertEqual(result['forecasts']['consumer']['decision'], 'ADVANCE')
        self.assertEqual(result['forecasts']['utility']['decision'], 'ABANDON')
        self.assertEqual(result['shared']['online_year'], 2034)
        self.assertEqual(result['shared']['option'], 'reinforce')
        self.assertEqual(result['shared']['state'], 'FEASIBLE')
        self.assertEqual(result['premium_usd']['consumer'], 0)
        self.assertEqual(result['premium_usd']['utility'], result['shared']['present_cost_usd'])
        self.assertEqual(result['wait_one_year']['online_year'], 2035)
        waiting = result['wait_one_year']['outcomes']
        self.assertEqual(waiting['consumer']['state'], 'INFEASIBLE')
        self.assertEqual(waiting['consumer']['first_violation']['year'], 2034)
        self.assertEqual(waiting['utility']['state'], 'FEASIBLE')
        self.assertEqual(result['wait_one_year']['state'], 'INFEASIBLE')
        self.assertNotIn('feasible_saving_usd', result['wait_one_year'])

    def test_unresolved_or_unaffordable_means_no_shared_choice(self):
        for key, state in [('annual_budget_usd', 'INFEASIBLE'), ('max_iterations', 'INCONCLUSIVE')]:
            data = study()
            data['assumptions'][key] = 1
            result = comparison.compare(data, 'data-center')
            self.assertIsNone(result['shared'])
            self.assertEqual(result['state'], state)
            self.assertIsNone(result['wait_one_year'])
            self.assertIsNone(result['premium_usd'])

    def test_shared_no_build_and_wrong_site(self):
        data = study()
        data['assumptions']['existing_limit_pu'] = 1.5
        result = comparison.compare(data, 'data-center')
        self.assertEqual(result['shared']['option'], 'none')
        self.assertIsNone(result['wait_one_year'])
        with self.assertRaisesRegex(ValueError, 'overlap'):
            comparison.compare(data, 'hospital')

    def test_one_shot_iterable_keeps_unresolved_contenders(self):
        options = [dict(option='reinforce', online_year=2034, state=state, present_cost_usd=cost)
                   for state, cost in [('FEASIBLE', 100), ('INCONCLUSIVE', 50)]]
        _, choice, decision = portfolio.select(iter(options), 2037)
        self.assertIsNone(choice)
        self.assertEqual(decision, 'INCONCLUSIVE')
