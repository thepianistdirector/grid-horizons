"""Screen single-project calendars on two fictional representative days per year."""
from __future__ import annotations

from . import ac, ac_check, forecast, lab
from .contracts import digest, exact, finite, object_fields

SCHEMA = 'grid-horizons.investment/v1'
PROJECTS = ('reinforce', 'efficiency', 'solar')


def prepare(pair):
    """Bind both demand vintages to editable fictional capital assumptions."""
    demand = forecast.reconcile(pair)
    study = dict(schema=SCHEMA, forecasts=pair, assumptions=dict(
        planned_year=demand['years'][9], lead_years=2, annual_budget_usd=180000,
        reinforce_usd=120000, efficiency_usd=155000, solar_usd=85000, discount_rate=.05,
        existing_limit_pu=1., expanded_limit_pu=1.65, efficiency_fraction=.30,
        winter_factor=1.10, summer_factor=1., solar_kw=20., max_iterations=100))
    validate(study)
    return study


def validate(study):
    """Return normalized demand after validating all calendar and solver inputs."""
    object_fields(study, {'schema', 'forecasts', 'assumptions'}, 'study')
    exact(study['schema'], SCHEMA, 'schema')
    demand = forecast.reconcile(study['forecasts'])
    a = study['assumptions']
    rules = dict(annual_budget_usd=(0, 1e12), discount_rate=(0, 1),
                 existing_limit_pu=(.001, 100), expanded_limit_pu=(.001, 100),
                 efficiency_fraction=(0, 1), solar_kw=(0, 10000),
                 winter_factor=(.1, 3), summer_factor=(.1, 3))
    for option in PROJECTS:
        rules[option + '_usd'] = (1, 1e12)
    calendars = dict(planned_year=demand['years'], lead_years=range(20), max_iterations=range(1, 101))
    object_fields(a, rules.keys() | calendars.keys(), 'assumptions')
    for key, bounds in rules.items():
        finite(a[key], key, *bounds)
    for key, allowed in calendars.items():
        if type(a[key]) is not int or a[key] not in allowed:
            raise ValueError(f'{key} must be an integer in {allowed[0]}..{allowed[-1]}')
    if a['expanded_limit_pu'] <= a['existing_limit_pu']:
        raise ValueError('expanded_limit_pu must exceed existing_limit_pu')
    for site, series in demand['sites'].items():
        for year, day in zip(demand['years'], series):
            for season in ('winter', 'summer'):
                peak = max(day) * a[season + '_factor']
                finite(peak, f'{site} {year} {season} scaled demand in kW', 0, 10000)
    return demand


def _scenario(demand, a, index, season, option):
    """Build one standard AC v2 case. The source and four sites form a radial tree."""
    limit = a['expanded_limit_pu'] if option == 'reinforce' else a['existing_limit_pu']
    loads, solar = [], []
    for interval, sun in enumerate((0, .6, 1, 0)):
        load = [0.] + [demand['sites'][site][index][interval] * a[season + '_factor']
                       for site in forecast.SITES]
        if option == 'efficiency':
            load[4] *= 1 - a['efficiency_fraction']
        loads.append(load)
        pv = a['solar_kw'] * sun * (.5 if season == 'winter' else 1) if option == 'solar' else 0.
        solar.append([0., 0., 0., 0., pv])
    branches = [dict(parent=parent, child=i, r_pu=.006, x_pu=.004,
                     current_limit_pu=limit if i == 1 else 1.5)
                for i, parent in enumerate([0, 1, 1, 1], 1)]
    return ac.validate(dict(
        schema=ac.SCHEMA, model=ac.MODEL, name=f"Fictional {demand['years'][index]} {season} {option}",
        provenance=dict(kind='ORIGINAL_SYNTHETIC', license='AGPL-3.0-only',
                        generator='investment/v1', seed=0),
        base_kva=100, base_kv=12.47, dt_hours=[6.] * 4, branches=branches,
        load_kw=loads, reactive_kvar=[[.25 * kw for kw in row] for row in loads], solar_kw=solar,
        voltage_limits_pu=[.95, 1.05], solver=dict(tolerance=1e-10, max_iterations=a['max_iterations']),
        storage=dict(node=4, capacity_kwh=1., initial_kwh=0., power_kw=0.,
                     eta_charge=1., eta_discharge=1.),
        policies=[dict(id='baseline', dispatch_kw=[0.] * 4, tap=[0] * 4)]))


def _check(s, year, season, option, *, detailed=False):
    policy = s['policies'][0]
    raw = ac.produce(s, policy)
    case = dict(year=year, season=season, option=option, scenario_sha256=lab.sha(lab.data_bytes(s)),
                state=raw['state'], metrics={}, violations=[], invalid=[])
    if detailed:
        case.update(intervals=[], solver=s['solver'], power_tolerance_pu=1e-7,
                    energy_tolerance_kwh=1e-6, base_kva=s['base_kva'], base_kv=s['base_kv'],
                    branches=s['branches'], voltage_limits_pu=s['voltage_limits_pu'])
    if raw['state'] != 'SOLVED':
        return dict(case, error=raw['error'], interval=raw['failed_interval'])
    checked = ac_check.evaluate(s, policy, raw)
    case.update({key: checked[key] for key in ('state', 'metrics', 'violations', 'invalid')})
    if detailed:
        for i, row in enumerate(checked['intervals']):
            case['intervals'].append(dict(row, load_kw=s['load_kw'][i], solar_kw=s['solar_kw'][i],
                                          reactive_kvar=s['reactive_kvar'][i],
                                          iterations=raw['rows'][i]['iterations'],
                                          update_pu=raw['rows'][i]['update_pu']))
    for issue in case['violations']:
        reason = issue['reason']
        if reason.startswith('branch '):
            child = int(reason.split()[1].split('-')[1])
            issue.update(unit='ratio', limit=1, current_limit_pu=s['branches'][child - 1]['current_limit_pu'])
        else:
            low, high = (.8, 1.2) if reason.endswith('domain') else s['voltage_limits_pu']
            issue.update(unit='pu', limit=low if issue['value'] < low else high)
    return case


def _calendar(a, years, cases, option, online):
    order = online - a['lead_years'] if online is not None else None
    cost = a[option + '_usd'] if order is not None else 0
    blocked, violation, failure = [], None, None
    if order is not None and order < years[0]:
        blocked.append('LEAD_TIME')
    if cost > a['annual_budget_usd']:
        blocked.append('BUDGET')
    for year in years:
        active = option if online is not None and year >= online else 'none'
        for season in ('winter', 'summer'):
            case = cases[year, season, active]
            if case['state'] == 'COMPLETED_INFEASIBLE' and violation is None:
                violation = dict(year=year, season=season, **case['violations'][0])
            if case['state'] in ('INVALID_RESULT', 'FAILED_SOLVER') and failure is None:
                failure = dict(year=year, season=season, state=case['state'], interval=case.get('interval'),
                               reason=case.get('error') or case['invalid'])
    if violation:
        blocked.append('NETWORK')
    state = 'INFEASIBLE' if blocked else 'INCONCLUSIVE' if failure else 'FEASIBLE'
    present = cost / (1 + a['discount_rate']) ** (order - years[0]) if order is not None else 0.
    return dict(option=option, order_year=order, online_year=online, cost_usd=cost,
                present_cost_usd=present, state=state, blocked_by=blocked,
                first_violation=violation, first_failure=failure)


def select(options, planned_year):
    """Rank eligible calendars and withhold a decision if a contender is unresolved."""
    options = tuple(options)
    ranking = sorted((x for x in options if x['state'] == 'FEASIBLE'),
                     key=lambda x: (x['present_cost_usd'], -(x['online_year'] or 0), x['option']))
    # No preference if an unresolved, possibly feasible calendar could beat it.
    preferred = ranking[0] if ranking else None
    unresolved = [x for x in options if x['state'] == 'INCONCLUSIVE']
    if any(not preferred or x['present_cost_usd'] <= preferred['present_cost_usd'] for x in unresolved):
        preferred = None
    if preferred is None:
        decision = 'INCONCLUSIVE' if unresolved else 'INFEASIBLE'
    elif preferred['option'] != 'reinforce':
        decision = 'ABANDON'
    else:
        delta = preferred['online_year'] - planned_year
        decision = 'ADVANCE' if delta < 0 else 'DELAY' if delta > 0 else 'KEEP'
    return ranking, preferred, decision


def solve(study):
    """Compare all single builds and no build under a discounted capital objective."""
    demand = validate(study)
    years, a = demand['years'], study['assumptions']
    cases = {}
    for i, year in enumerate(years):
        for season in ('winter', 'summer'):
            for option in ('none', *PROJECTS):
                s = _scenario(demand, a, i, season, option)
                cases[year, season, option] = _check(s, year, season, option)
    baseline = _calendar(a, years, cases, 'none', None)
    options = [baseline] + [_calendar(a, years, cases, option, year)
                            for option in PROJECTS for year in years]
    ranking, preferred, decision = select(options, a['planned_year'])
    violation, failure = baseline['first_violation'], baseline['first_failure']
    first = violation['year'] if violation and (not failure or failure['year'] >= violation['year']) else None
    return dict(schema='grid-horizons.calendar/v1', input_sha256=digest(study), identity=lab.identity(),
                scope='Fictional peak-day capital screen only', decision=decision,
                planned_year=a['planned_year'], first_need_year=first, preferred=preferred,
                ranking=ranking, options=options, cases=list(cases.values()))
