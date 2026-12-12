"""Trace a calendar through its original AC model and reject changed evidence."""
from . import forecast, lab, portfolio
from .contracts import canonical_bytes, digest


def case(study, year, season, option):
    """Return the standalone AC v2 input for one modeled condition."""
    demand = portfolio.validate(study)
    if type(year) is not int or year not in demand['years']:
        raise ValueError('year outside the investment horizon')
    if season not in ('winter', 'summer') or option not in ('none', *portfolio.PROJECTS):
        raise ValueError('unknown season or project')
    return portfolio._scenario(demand, study['assumptions'], demand['years'].index(year), season, option)


def explain(study, year, season, option):
    """Recalculate input, solver and evaluator quantities for a single day."""
    scenario = case(study, year, season, option)
    report = portfolio._check(scenario, year, season, option, detailed=True)
    report.update(input_sha256=digest(study), first_violation=next(iter(report['violations']), None),
                  buses=['source', *forecast.SITES])
    return report


def _match(expected, actual, path):
    if type(actual) is not type(expected):
        raise ValueError(f'{path} type differs from replay')
    if isinstance(expected, dict):
        if expected.keys() != actual.keys():
            raise ValueError(f'{path} fields differ from replay')
        for key in expected:
            _match(expected[key], actual[key], f'{path}.{key}')
    elif isinstance(expected, list):
        if len(expected) != len(actual):
            raise ValueError(f'{path} length differs from replay')
        for i, pair in enumerate(zip(expected, actual)):
            _match(*pair, f'{path}[{i}]')
    elif canonical_bytes(expected) != canonical_bytes(actual):
        raise ValueError(f'{path} differs from replay')


def verify(study, calendar):
    """Require exact replay of every case, exclusion, rank and investment date."""
    if not isinstance(calendar, dict) or calendar.get('input_sha256') != digest(study):
        raise ValueError('calendar.input_sha256 does not match the supplied study')
    if canonical_bytes(calendar.get('identity')) != canonical_bytes(lab.identity()):
        raise ValueError('different build or runtime, or missing identity. Replay with the original build.')
    expected = portfolio.solve(study)
    _match(expected, calendar, 'calendar')
    return dict(state='REPLAY_MATCH', calendar_sha256=digest(calendar),
                decision=expected['decision'], input_sha256=expected['input_sha256'])
