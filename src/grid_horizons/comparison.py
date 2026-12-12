"""Hold the plant, budget and clock fixed while changing one demand source."""
from copy import deepcopy

from . import forecast, portfolio
from .contracts import digest


def _joint(rows):
    outcomes = {source: {key: row[key] for key in
                         ('state', 'blocked_by', 'first_violation', 'first_failure')}
                for source, row in rows.items()}
    states = {row['state'] for row in rows.values()}
    state = 'INFEASIBLE' if 'INFEASIBLE' in states else (
        'INCONCLUSIVE' if 'INCONCLUSIVE' in states else 'FEASIBLE')
    common = {field: rows['utility'][field] for field in
              ('option', 'order_year', 'online_year', 'present_cost_usd', 'cost_usd')}
    return dict(common, state=state, outcomes=outcomes)


def compare(study, site):
    """Find the lowest discounted capital calendar feasible under both forecasts.

    Change only the selected site. This gives no probability, expected return
    or reliability guarantee. A premium is undefined without both optima.
    """
    demand = portfolio.validate(study)
    if not isinstance(site, str) or site not in demand['differences']:
        raise ValueError('site must be an overlap between utility and consumer')
    results, schedules = {}, {}
    for source in forecast.SOURCES:
        variant = deepcopy(study)
        variant['forecasts']['choices'][site] = source
        result = portfolio.solve(variant)
        results[source] = {key: result[key] for key in
                           ('input_sha256', 'decision', 'first_need_year', 'preferred')}
        results[source]['no_build'] = result['options'][0]
        schedules[source] = {(x['option'], x['online_year']): x for x in result['options']}
    alternatives = {key: _joint({source: rows[key] for source, rows in schedules.items()})
                    for key in schedules['utility']}
    ranking, choice, decision = portfolio.select(alternatives.values(), study['assumptions']['planned_year'])
    wait, premium = None, None
    if choice:
        if all(result['preferred'] for result in results.values()):
            premium = {source: choice['present_cost_usd'] - result['preferred']['present_cost_usd']
                       for source, result in results.items()}
        year = choice['online_year']
        if year is not None and year < demand['years'][-1]:
            wait = alternatives[choice['option'], year + 1].copy()
            wait['feasible_saving_usd'] = (
                choice['present_cost_usd'] - wait['present_cost_usd'] if wait['state'] == 'FEASIBLE' else None)
    return dict(schema='grid-horizons.comparison/v1', input_sha256=digest(study),
                state='FEASIBLE' if choice else decision, site=site, decision=decision,
                selected=study['forecasts']['choices'][site], forecasts=results,
                shared=choice, feasible_count=len(ranking), alternatives=list(alternatives.values()),
                premium_usd=premium, wait_one_year=wait)
