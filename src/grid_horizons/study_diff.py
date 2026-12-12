"""Descriptive changes between two verified AC studies. No cross-case ranking."""
from itertools import zip_longest

from . import lab

METRICS = ('total_loss_kwh', 'network_loss_kwh', 'storage_loss_kwh',
           'min_voltage_pu', 'max_voltage_pu', 'peak_import_kw', 'max_loading',
           'energy_residual_kwh', 'max_power_residual_pu')


def changes(before, after, path=''):
    """Use scenario field names and zero-based indices. v2 has no null fields."""
    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(before.keys() | after.keys()):
            yield from changes(before.get(key), after.get(key), f'{path}.{key}' if path else key)
    elif isinstance(before, list) and isinstance(after, list):
        for i, (a, b) in enumerate(zip_longest(before, after)):
            yield from changes(a, b, f'{path}[{i}]')
    elif lab.data_bytes(before) != lab.data_bytes(after):
        yield dict(path=path, before=before, after=after)


def describe(study, scenario, summary):
    details = {}
    for entry in summary['policies']:
        name = entry['policy']
        raw = lab.read(study / (name + '.json'))['raw']
        solved = entry['state'] in ('COMPLETED_VALID', 'COMPLETED_INFEASIBLE')
        details[name] = dict(
            state=entry['state'], failed_interval=raw['failed_interval'] if entry['state'] == 'FAILED_SOLVER' else None,
            error=entry.get('error'), invalid=entry['invalid'],
            recorded_intervals=len(raw['rows']),
            first_violation=next(iter(entry['violations']), None),
            violation_count=len(entry['violations']),
            metrics={key: entry['metrics'][key] for key in METRICS} if solved else None,
        )
    context = dict(scenario_sha256=lab.sha(lab.data_bytes(scenario)), solver=scenario['solver'],
                   ranking=summary['ranking'], voltage_limits_pu=scenario['voltage_limits_pu'])
    return context, details


def compare(left, right):
    """Verify both directories before emitting any output. Ignore run time."""
    a, b = lab.verify(left), lab.verify(right)
    first, second = (lab.read(path / 'scenario.json') for path in (left, right))
    inputs = list(changes(first, second))
    before, old = describe(left, first, a)
    after, new = describe(right, second, b)
    policies = {}
    for name in sorted(old.keys() | new.keys()):
        x, y = old.get(name), new.get(name)
        delta = None
        if x and y and x['metrics'] and y['metrics']:
            delta = {key: y['metrics'][key] - x['metrics'][key] for key in METRICS}
        policies[name] = dict(before=x, after=y, delta=delta)
    same = not inputs and before == after and old == new and a['policies'] == b['policies']
    return dict(message='no differences' if same else 'differences found',
                scope='Scenario inputs and policy evaluations. Deltas are after minus before. '
                      'Loading is current divided by limit. Null means unavailable.',
                before=before, after=after, inputs=inputs, policies=policies)
