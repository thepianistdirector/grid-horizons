"""Offline synthetic planning commands. Each output is a new file."""
import argparse
import json
from pathlib import Path

from . import comparison, forecast, planning_trace, portfolio
from .contracts import load_json


def emit(value, output=None):
    text = json.dumps(value, indent=2, allow_nan=False, sort_keys=True)
    if output is None:
        print(text)
    else:
        with output.open('x', encoding='utf-8') as stream:
            stream.write(text + '\n')


def main(argv):
    parser = argparse.ArgumentParser(prog='grid-horizons plan', description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    for name in ('example', 'reconcile', 'prepare', 'solve', 'compare', 'explain', 'case', 'verify'):
        command = commands.add_parser(name)
        if name != 'example':
            command.add_argument('input', type=Path)
        if name in ('case', 'explain'):
            command.add_argument('--year', required=True, type=int)
            command.add_argument('--season', required=True, choices=['winter', 'summer'])
            command.add_argument('--option', required=True, choices=['none', *portfolio.PROJECTS])
        if name == 'verify':
            command.add_argument('calendar', type=Path)
        if name == 'compare':
            command.add_argument('--site', required=True)
        command.add_argument('--output', type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == 'example':
            result = forecast.example()
        elif args.action == 'verify':
            result = planning_trace.verify(load_json(args.input), load_json(args.calendar, 16 * 1024 * 1024))
        elif args.action in ('case', 'explain'):
            trace = planning_trace.case if args.action == 'case' else planning_trace.explain
            result = trace(load_json(args.input), args.year, args.season, args.option)
        elif args.action == 'compare':
            result = comparison.compare(load_json(args.input), args.site)
        else:
            action = dict(reconcile=forecast.reconcile, prepare=portfolio.prepare, solve=portfolio.solve)
            result = action[args.action](load_json(args.input))
        emit(result, args.output)
        return 0
    except (ValueError, OSError) as exc:
        emit(dict(state='REJECTED', error=str(exc)))
        return 2
