"""Planning API v1 for in-process clients. Only data crosses the tool boundary."""
from copy import deepcopy

from . import comparison, forecast, planning_review, planning_trace, portfolio
from .contracts import object_fields

PAIR = dict(type='object', description='A fictional grid-horizons.forecasts/v1 pair with explicit choices.')
STUDY = dict(type='object', description='The full investment/v1 object returned by prepare.')
SITE = dict(type='string', enum=list(forecast.SITES), description='One site present in both forecasts.')
PROPOSAL = dict(type='object', description='One proposal/v1 object from suggest or a human edit.')

# Share validation, calculations and result shapes with the CLI and Python functions.
_OPERATIONS = {
    'example': ('Get the fictional pair. Resolve choices with the user before preparing a study.',
                forecast.example, {}),
    'reconcile': ('Align the two forecasts and expose site differences and coincident kW.',
                  forecast.reconcile, dict(pair=PAIR)),
    'prepare': ('Create an editable study from a resolved pair.', portfolio.prepare, dict(pair=PAIR)),
    'solve': ('Return all calendars and AC case evidence. Large result.',
              portfolio.solve, dict(study=STUDY)),
    'compare': ('Change one forecast source and compare capital, timing and one year of delay.',
                comparison.compare, dict(study=STUDY, site=SITE)),
    'explain': ('Replay one representative day with units, limits and failure evidence.',
                planning_trace.explain, dict(study=STUDY, year=dict(type='integer'),
                                             season=dict(type='string', enum=['winter', 'summer']),
                                             option=dict(type='string', enum=['none', *portfolio.PROJECTS]))),
    'suggest': ('Propose testing the other forecast source without changing the study.',
                planning_review.suggest, dict(study=STUDY, site=SITE)),
    'preview': ('Check a proposed change and show before and after. Never applies it.',
                planning_review.preview, dict(study=STUDY, proposal=PROPOSAL)),
}


def tools():
    """Return a fresh MCP tools/list inventory. Domain functions validate nested schemas."""
    return [dict(name=name, description=description,
                 inputSchema=dict(type='object', properties=deepcopy(fields),
                                  required=list(fields), additionalProperties=False),
                 annotations=dict(readOnlyHint=True, destructiveHint=False,
                                  openWorldHint=False, idempotentHint=True))
            for name, (description, _, fields) in _OPERATIONS.items()]


def invoke(name, arguments):
    """Invoke a read-only operation with JSON values and return an independent result."""
    if not isinstance(name, str) or name not in _OPERATIONS:
        raise ValueError('unknown planning operation')
    _, function, fields = _OPERATIONS[name]
    object_fields(arguments, set(fields), 'arguments')
    values = []
    for key, spec in fields.items():
        value = arguments[key]
        expected = {'object': dict, 'integer': int, 'string': str}[spec['type']]
        if type(value) is not expected or ('enum' in spec and value not in spec['enum']):
            raise ValueError(f'invalid {key}, expected {spec}')
        values.append(value)
    return deepcopy(function(*values))
