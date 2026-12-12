"""A human or local agent can propose one bounded edit. No I/O or model calls."""
from copy import deepcopy

from . import forecast, portfolio
from .contracts import digest, exact, object_fields

SCHEMA = 'grid-horizons.proposal/v1'
EDITABLE = ('planned_year', 'lead_years', 'annual_budget_usd', 'reinforce_usd',
            'efficiency_usd', 'solar_usd', 'discount_rate')


def suggest(study, site):
    """Propose a sensitivity test using the other source, without endorsing it."""
    demand = portfolio.validate(study)
    if not isinstance(site, str) or site not in demand['differences']:
        raise ValueError('choose a contested site')
    current = study['forecasts']['choices'][site]
    alternative = next(name for name in forecast.SOURCES if name != current)
    return dict(schema=SCHEMA, base_sha256=digest(study), field='choices.' + site, value=alternative)


def _change(study, proposal):
    portfolio.validate(study)
    object_fields(proposal, {'schema', 'base_sha256', 'field', 'value'}, 'proposal')
    exact(proposal['schema'], SCHEMA, 'proposal.schema')
    if proposal['base_sha256'] != digest(study):
        raise ValueError('stale proposal. Keep manual changes and request a fresh comparison.')
    changed = deepcopy(study)
    field = proposal['field']
    if field in EDITABLE:
        target, key = changed['assumptions'], field
    elif isinstance(field, str) and field.startswith('choices.'):
        target, key = changed['forecasts']['choices'], field.removeprefix('choices.')
        if key not in target:
            raise ValueError('unknown forecast choice')
    else:
        raise ValueError('field outside proposal scope')
    previous = target[key]
    target[key] = proposal['value']
    portfolio.validate(changed)
    if previous == target[key]:
        raise ValueError('proposal makes no change')
    return changed, {'field': field, 'from': previous, 'to': target[key]}


def summary(result):
    """Project only the decision, capital preference and no-build diagnostics."""
    return dict(decision=result['decision'], first_need_year=result['first_need_year'],
                preferred=result['preferred'], first_violation=result['options'][0]['first_violation'],
                first_failure=result['options'][0]['first_failure'])


def preview(study, proposal):
    """Recompute both calendars and bind the exact visible diff to its input."""
    changed, change = _change(study, proposal)
    report = dict(base_sha256=digest(study), output_sha256=digest(changed), change=change,
                  before=summary(portfolio.solve(study)), after=summary(portfolio.solve(changed)))
    return dict(report, review_sha256=digest(report))


def accept(study, proposal, review_sha256):
    """Return a fresh copy only for the exact preview. The digest is not authentication."""
    if preview(study, proposal)['review_sha256'] != review_sha256:
        raise ValueError('review digest mismatch. Preview the current proposal first.')
    changed, _ = _change(study, proposal)
    return changed
