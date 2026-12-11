"""Regenerate the displayed reference from a freshly verified synthetic day."""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from grid_horizons import ac, lab


def render():
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / 'day'
        lab.run(ac.example(), path)
        summary = lab.verify(path)
    lines = ['# Canopy 13 at seed 17', '',
             'The [first study](first-study.md) uses 96 intervals. Values below are rounded for display only.',
             '', '| Policy | State | Total loss (kWh) | Minimum (pu) | Maximum (pu) |',
             '| --- | --- | ---: | ---: | ---: |']
    for entry in summary['policies']:
        m = entry['metrics']
        lines.append(f"| {entry['policy']} | {entry['state']} | {m['total_loss_kwh']:.6f} | "
                     f"{m['min_voltage_pu']:.6f} | {m['max_voltage_pu']:.6f} |")
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stdout', action='store_true')
    if parser.parse_args().stdout:
        print(render(), end='')
    else:
        (ROOT / 'docs/tutorial/expected-results.md').write_text(render(), encoding='utf-8')
