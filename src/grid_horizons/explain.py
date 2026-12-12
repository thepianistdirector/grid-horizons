"""Explain validated AC inputs, verified outcomes and failed checks offline."""
import math

from . import ac, lab

READ_ERRORS = (ValueError, TypeError, KeyError, OSError, IndexError, AttributeError, OverflowError)


def describe(scenario):
    """Return input facts and the root path with greatest series |Z| in pu."""
    s = ac.validate(scenario)
    paths = [([0], 0j)]
    for line in s['branches']:
        buses, z = paths[line['parent']]
        paths.append((buses + [line['child']], z + complex(line['r_pu'], line['x_pu'])))
    buses, z = max(paths, key=lambda item: abs(item[1]))
    return dict(name=s['name'], buses=len(paths), branches=s['branches'],
                longest_path=dict(buses=buses, r_pu=z.real, x_pu=z.imag, magnitude_pu=abs(z)),
                peak_load_kw=max(map(sum, s['load_kw'])), peak_solar_kw=max(map(sum, s['solar_kw'])),
                base_kva=s['base_kva'], base_kv=s['base_kv'], storage=s['storage'],
                voltage_limits_pu=s['voltage_limits_pu'], solver=s['solver'])


def _violation(s, issue):
    reason, value = issue['reason'], issue['value']
    st = s['storage']
    bus = st['node']
    extra = {}
    if reason.startswith('branch '):
        bus = int(reason.split()[1].split('-')[1])
        unit, limit = 'ratio', 1
        extra['current_limit_pu'] = s['branches'][bus - 1]['current_limit_pu']
    elif reason.startswith('bus '):
        bus = int(reason.split()[1])
        low, high = s['voltage_limits_pu'] if reason.endswith(' voltage') else (.8, 1.2)
        unit, limit = 'pu', low if value < low else high
    elif reason == 'storage power':
        unit, limit = 'kW', math.copysign(st['power_kw'], value)
    elif reason == 'storage capacity':
        unit, limit = 'kWh', 0 if value < 0 else st['capacity_kwh']
    elif reason == 'terminal storage neutrality':
        unit, limit = 'kWh', math.copysign(1e-6, value)
    else:
        raise ValueError('unknown constraint in evaluation')
    return dict(**issue, bus=bus, unit=unit, limit=limit, **extra)


def explain(study):
    """Read the same verified policy results used by the offline report."""
    try:
        summary = lab.verify(study)
    except READ_ERRORS as exc:
        raise ValueError(f'cannot explain unverified study: {exc}') from exc
    s = lab.read(study / 'scenario.json')
    policies = []
    for p in summary['policies']:
        issue = _violation(s, p['violations'][0]) if p['violations'] else None
        row = dict(policy=p['policy'], state=p['state'], metrics=p['metrics'],
                   first_violation=issue, invalid=p['invalid'], error=p.get('error'))
        if p['state'] == 'FAILED_SOLVER':
            raw = lab.read(study / (p['policy'] + '.json'))['raw']
            row['failed_interval'] = raw.get('failed_interval')
        policies.append(row)
    return dict(name=s['name'], solver=s['solver'], ranking=summary['ranking'], policies=policies)


def render(report):
    solver = report['solver']
    lines = [report['name'], f"Solver tolerance {solver['tolerance']} pu, "
             f"up to {solver['max_iterations']} iterations per interval."]
    if 'branches' in report:
        path, storage = report['longest_path'], report['storage']
        limits = [b['current_limit_pu'] for b in report['branches']]
        lines.extend([
            f"{report['buses']} buses and {len(limits)} branches on "
            f"{report['base_kva']} kVA and {report['base_kv']} kV bases.",
            f"Highest series impedance path {path['buses']} has magnitude {path['magnitude_pu']} pu.",
            f"Peak load {report['peak_load_kw']} kW. Peak solar {report['peak_solar_kw']} kW.",
            f"Storage at bus {storage['node']} holds up to {storage['capacity_kwh']} kWh "
            f"and allows {storage['power_kw']} kW.",
            f"Voltage bounds {report['voltage_limits_pu']} pu. Current limits in branch order {limits} pu.",
        ])
    else:
        for row in report['policies']:
            state = row['state']
            lines.append(f"\n{row['policy']} — {state}")
            if state == 'FAILED_SOLVER':
                lines.append(f"Unresolved at interval {row['failed_interval']}. {row['error']}.")
            elif state == 'CANCELLED':
                lines.append('Cancelled before evaluation.')
            elif state == 'INVALID_RESULT':
                lines.append(f"Independent checks failed. {row['invalid']}")
            else:
                v = row['first_violation']
                if v:
                    lines.append(f"Infeasible at interval {v['interval']}. Bus {v['bus']}, "
                                 f"{v['reason']} {v['value']} {v['unit']}, limit {v['limit']} {v['unit']}.")
                    if 'current_limit_pu' in v:
                        lines.append(f"Branch current limit {v['current_limit_pu']} pu.")
                else:
                    lines.append('Feasible under the declared limits.')
                m = row['metrics']
                lines.append(f"Total loss {m['total_loss_kwh']} kWh. Voltage range "
                             f"{m['min_voltage_pu']} to {m['max_voltage_pu']} pu.")
        order = ', '.join(report['ranking']) or 'no ranking because the baseline is ineligible'
        lines.append(f'\nOrder by total loss — {order}.')
    return '\n'.join(lines)


def diagnose(study, failure):
    """Collect independent diagnostics after rejection. Never authorize a study."""
    failures = []

    def add(file, expected, actual, cause):
        failures.append(dict(file=file, expected=expected, actual=actual, likely_cause=cause))

    def load(file):
        try:
            value = lab.read(study / file)
            # The decoder can turn an overflowing exponent into infinity. Keep the
            # diagnostic serializable and attribute the error to its source file.
            lab.canonical_bytes(value)
            return value
        except READ_ERRORS as exc:
            add(file, 'readable JSON', str(exc), 'missing or damaged study file')

    hashes = load('checksums.json')
    if not isinstance(hashes, dict) or not hashes:
        if not failures:
            add('checksums.json', 'nonempty hash table', type(hashes).__name__, 'broken checksum index')
        return failures
    try:
        files = {p.name for p in study.iterdir() if p.is_file()} - {'checksums.json'}
    except OSError as exc:
        add('study', 'readable directory', str(exc), 'inaccessible study')
        return failures
    for name in sorted(files | hashes.keys()):
        if name not in files:
            add(name, hashes[name], 'missing', 'incomplete archive')
        elif name not in hashes:
            add(name, 'absent', 'present', 'extra file')
        else:
            try:
                digest = lab.sha((study / name).read_bytes())
            except OSError as exc:
                add(name, hashes[name], str(exc), 'unreadable file')
                continue
            if digest != hashes[name]:
                add(name, hashes[name], digest, 'edited file or corrupt archive')

    manifest = load('manifest.json')
    scenario = load('scenario.json')
    try:
        ac.validate(scenario)
    except READ_ERRORS as exc:
        add('scenario.json', 'valid v2 input', str(exc), 'invalid scenario')
        scenario = None
    try:
        expected = lab.identity()['build']['implementation_sha256']
        actual = manifest['identity']['build']['implementation_sha256']
        if actual != expected:
            add('manifest.json', expected, actual, 'different build')
        if manifest['schema'] != 'grid-horizons.ac-study/v2':
            add('manifest.json', 'grid-horizons.ac-study/v2', manifest['schema'], 'different schema')
        if scenario:
            expected = lab.sha(lab.data_bytes(scenario))
            if manifest['scenario_sha256'] != expected:
                add('manifest.json', expected, manifest['scenario_sha256'], 'different scenario')
    except READ_ERRORS as exc:
        add('manifest.json', 'complete build identity', str(exc), 'broken manifest')

    if scenario:
        evaluations = []
        outcomes = []
        for policy in scenario['policies']:
            name = policy['id'] + '.json'
            record = load(name)
            try:
                evaluation = lab.verify_policy(scenario, policy, record)
                outcomes.append((record['raw']['state'], len(record['raw']['rows'])))
                evaluations.append(dict(policy=policy['id'], **evaluation))
            except READ_ERRORS as exc:
                add(name, 'matching policy and independent evaluation', str(exc), 'inconsistent record')
        try:
            lab.verify_boundaries(outcomes)
        except ValueError as exc:
            add('study', 'one shared cancellation boundary', str(exc), 'mixed policy records')
        summary = load('summary.json')
        if isinstance(summary, dict):
            try:
                lab.verify_summary_fields(summary)
            except READ_ERRORS as exc:
                add('summary.json', 'valid v2 summary fields', str(exc), 'invalid summary metadata')
            if summary.get('name') != scenario['name']:
                add('summary.json', scenario['name'], summary.get('name'), 'different scenario name')
            if len(evaluations) == len(scenario['policies']):
                if lab.canonical_bytes(evaluations) != lab.canonical_bytes(summary.get('policies')):
                    add('summary.json', 'verified evaluations', 'policy mismatch', 'stale summary')
                ranking = lab.verified_ranking(evaluations)
                if ranking != summary.get('ranking'):
                    add('summary.json', ranking, summary.get('ranking'), 'stale ranking')
        else:
            add('summary.json', 'summary object', type(summary).__name__, 'invalid summary')
    if not failures:
        add('study', 'verified evidence', str(failure), 'inconsistent study')
    return failures
