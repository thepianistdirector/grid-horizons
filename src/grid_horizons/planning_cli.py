"""Offline synthetic planning commands. Each output is a new file."""
import argparse
import json
from pathlib import Path

from . import forecast, portfolio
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
    for name in ('example', 'reconcile', 'prepare', 'solve'):
        command = commands.add_parser(name)
        if name != 'example':
            command.add_argument('input', type=Path)
        command.add_argument('--output', type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == 'example':
            result = forecast.example()
        else:
            action = dict(reconcile=forecast.reconcile, prepare=portfolio.prepare, solve=portfolio.solve)
            result = action[args.action](load_json(args.input))
        emit(result, args.output)
        return 0
    except (ValueError, OSError) as exc:
        emit(dict(state='REJECTED', error=str(exc)))
        return 2
