"""Offline synthetic planning commands. Each output is a new file."""
import argparse
import json
from pathlib import Path

from . import comparison, forecast, planning_exchange, planning_review, planning_trace, portfolio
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
    for name in ('example', 'reconcile', 'prepare', 'solve', 'compare', 'explain', 'case', 'verify',
                 'suggest', 'preview', 'accept'):
        command = commands.add_parser(name)
        if name != 'example':
            command.add_argument('input', type=Path)
        if name in ('case', 'explain'):
            command.add_argument('--year', required=True, type=int)
            command.add_argument('--season', required=True, choices=['winter', 'summer'])
            command.add_argument('--option', required=True, choices=['none', *portfolio.PROJECTS])
        if name == 'verify':
            command.add_argument('calendar', type=Path)
        if name in ('preview', 'accept'):
            command.add_argument('proposal', type=Path)
        if name == 'accept':
            command.add_argument('--review', required=True, help='Exact review_sha256 from preview')
        if name in ('compare', 'suggest'):
            command.add_argument('--site', required=True)
        command.add_argument('--output', type=Path, required=name == 'accept')
    commands.add_parser('mcp', help='Serve read-only planning tools on standard input and output')
    report = commands.add_parser('report', help='Write an offline two-forecast investment brief')
    report.add_argument('input', type=Path)
    report.add_argument('--site', required=True)
    report.add_argument('--output', type=Path, required=True)
    export = commands.add_parser('export', help='Save portable results in a new directory')
    export.add_argument('input', type=Path)
    export.add_argument('--include-study', action='store_true', help='Also disclose both full fictional forecasts')
    export.add_argument('--output', type=Path, required=True)
    check = commands.add_parser('check-export', help='Check saved results and replay included inputs')
    check.add_argument('directory', type=Path)
    args = parser.parse_args(argv)
    if args.action == 'mcp':
        from .planning_mcp import serve
        return serve()
    try:
        if args.action == 'report':
            from .planning_report import render
            html = render(load_json(args.input), args.site)
            with args.output.open('x', encoding='utf-8') as stream:
                stream.write(html)
            emit(dict(state='EXPORTED', format='HTML'))
            return 0
        if args.action == 'export':
            emit(planning_exchange.export(load_json(args.input), args.output, include_study=args.include_study))
            return 0
        if args.action == 'check-export':
            emit(planning_exchange.verify(args.directory))
            return 0
        if args.action == 'example':
            result = forecast.example()
        elif args.action == 'suggest':
            result = planning_review.suggest(load_json(args.input), args.site)
        elif args.action in ('preview', 'accept'):
            study, proposal = load_json(args.input), load_json(args.proposal)
            if args.action == 'preview':
                result = planning_review.preview(study, proposal)
            else:
                result = planning_review.accept(study, proposal, args.review)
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
