"""Reconcile synthetic site forecasts on a common 20-year calendar."""
from datetime import date
from decimal import Decimal, localcontext

from .contracts import digest, exact, finite, object_fields, sequence

SITES = ('factory', 'school', 'hospital', 'data-center')
SOURCES = ('utility', 'consumer')


def example():
    """Return an unresolved fictional utility and consumer forecast pair."""
    def site(name, start, peak, increment, shape):
        return dict(site=name, start=start, peak=peak, annual_increment=increment, shape=shape)

    def source(as_of, unit, sites):
        return dict(as_of=as_of, origin='FICTIONAL', unit=unit, interval_hours=6, sites=sites)

    return dict(schema='grid-horizons.forecasts/v1', decision_date='2027-12-31', choices={},
                utility=source('2027-06-30', 'kW', [
                    site('factory', 2028, 31, .5, [.5, 1, .85, .6]),
                    site('school', 2028, 12, 0, [.1, 1, .8, .1]),
                    site('hospital', 2028, 10, 0, [.75, .9, 1, .95]),
                    site('data-center', 2030, 12, 1, [.8, .85, 1, .9])]),
                consumer=source('2027-11-01', 'MW', [
                    site('data-center', 2030, .032, .002, [.8, .85, 1, .9])]))


def _date(value, field):
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() == value:
            return parsed
    except (TypeError, ValueError):
        pass
    raise ValueError(f'{field} must be a calendar date YYYY-MM-DD')


def _series(source, name, decision, years):
    object_fields(source, {'as_of', 'origin', 'unit', 'interval_hours', 'sites'}, name)
    if _date(source['as_of'], name + '.as_of') > decision:
        raise ValueError(f'{name}.as_of postdates the decision')
    exact(source['origin'], 'FICTIONAL', name + '.origin')
    exact(source['interval_hours'], 6, name + '.interval_hours')
    if source['unit'] not in ('kW', 'MW'):
        raise ValueError(f'{name}.unit must be kW or MW of mean power, not energy')
    factor = 1000 if source['unit'] == 'MW' else 1
    values = {}
    for i, item in enumerate(sequence(source['sites'], name + '.sites', 1, len(SITES))):
        path = f'{name}.sites[{i}]'
        object_fields(item, {'site', 'start', 'peak', 'annual_increment', 'shape'}, path)
        site = item['site']
        if site not in SITES or site in values:
            raise ValueError(f'{path}.site unknown or duplicate')
        start = item['start']
        if type(start) is not int or start not in years:
            raise ValueError(f'{path}.start must be a year in the study')
        peak = Decimal(str(finite(item['peak'], path + '.peak', 0, 10000 / factor)))
        step = Decimal(str(finite(item['annual_increment'], path + '.annual_increment', -10000, 10000)))
        shape = [finite(x, path + '.shape', 0, 1)
                 for x in sequence(item['shape'], path + '.shape', 4, 4)]
        if max(shape) != 1:
            raise ValueError(f'{path}.shape must include the peak factor 1')
        rows = []
        for year in years:
            # Progress in the declared decimal unit before converting to binary kW.
            with localcontext() as ctx:
                ctx.prec = 34
                demand = 0. if year < start else float((peak + (year - start) * step) * factor)
            finite(demand, f'{path} peak kW in {year}', 0, 10000)
            rows.append([demand * fraction for fraction in shape])
        values[site] = rows
    return values


def reconcile(data):
    """Return coincident six-hour mean kW by site. Reject unresolved overlaps."""
    object_fields(data, {'schema', 'decision_date', 'choices', *SOURCES}, 'forecasts')
    exact(data['schema'], 'grid-horizons.forecasts/v1', 'schema')
    decision = _date(data['decision_date'], 'decision_date')
    if decision.year > 9979:
        raise ValueError('decision_date must allow twenty future years')
    years = list(range(decision.year + 1, decision.year + 21))
    sources = {name: _series(data[name], name, decision, years) for name in SOURCES}
    utility, consumer = sources.values()
    if set(utility) | set(consumer) != set(SITES):
        raise ValueError('supply all four fictional sites')
    choices = data['choices']
    overlap = set(utility) & set(consumer)
    if not isinstance(choices, dict) or set(choices) != overlap or any(
            value not in SOURCES for value in choices.values()):
        raise ValueError(f'choices must select utility or consumer for each overlap {sorted(overlap)}')
    sites, differences = {}, {}
    for site in SITES:
        if site in overlap:
            old, new = utility[site], consumer[site]
            first = next((year for year, a, b in zip(years, old, new) if a != b), None)
            differences[site] = dict(first_year=first, selected=choices[site],
                                     utility_kw=old, consumer_kw=new)
            sites[site] = sources[choices[site]][site]
        else:
            sites[site] = (utility if site in utility else consumer)[site]
    totals = [[sum(sites[site][y][h] for site in SITES) for h in range(4)] for y in range(20)]
    return dict(schema='grid-horizons.reconciled/v1', source_sha256=digest(data),
                decision_date=data['decision_date'], years=years, interval_hours=6,
                vintages={k: data[k]['as_of'] for k in SOURCES}, differences=differences,
                sites=sites, coincident_kw=totals, day_kwh=[sum(row) * 6 for row in totals])
