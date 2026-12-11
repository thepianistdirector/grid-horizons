"""Build original AGPL-3.0-only teaching inputs. All numbers are assumptions."""
import argparse
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from grid_horizons import ac

# Fixed seed, branch parents, resistance per section in pu, midday PV kW at bus 4.
CASES = {
    'rural-long': (31, [0, 1, 2, 3], .04, 12),
    'urban-dense': (32, [0, 1, 1, 1], .005, 12),
    'solar-heavy': (33, [0, 1, 2, 3], .025, 95),
}


def scenario(name):
    seed, parents, resistance, solar = CASES[name]
    rng = random.Random(seed)
    # Six four-hour means starting at midnight. Only the PV-heavy case
    # reverses enough power to exceed the upper voltage bound.
    load = [[0] + [mean + rng.choice((-1, 0, 1)) for _ in parents]
            for mean in (5, 8, 10, 9, 15, 7)]
    pv = [[0, 0, 0, 0, power] for power in (0, 0, solar, solar // 2, 0, 0)]
    branches = [dict(parent=parent, child=bus, r_pu=resistance,
                     x_pu=.005, current_limit_pu=1)
                for bus, parent in enumerate(parents, 1)]
    return ac.validate(dict(
        schema=ac.SCHEMA, model=ac.MODEL, name=f'Synthetic {name}',
        provenance=dict(kind='ORIGINAL_SYNTHETIC', license='AGPL-3.0-only',
                        generator=f'{name}/v1', seed=seed),
        base_kva=100, base_kv=12.47, dt_hours=[4] * 6, branches=branches,
        load_kw=load, reactive_kvar=[[kw / 4 for kw in row] for row in load],
        solar_kw=pv, voltage_limits_pu=[.95, 1.05],
        solver=dict(tolerance=1e-10, max_iterations=100),
        storage=dict(node=4, capacity_kwh=80, initial_kwh=40, power_kw=20,
                     eta_charge=.95, eta_discharge=.95),
        policies=[dict(id='baseline', dispatch_kw=[0] * 6, tap=[0] * 6)],
    ))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'scenarios/examples')
    directory = parser.parse_args().output
    directory.mkdir(exist_ok=True, parents=True)
    for name in CASES:
        # One field per line keeps the short profiles together for hand editing.
        rows = [f'  "{key}": {json.dumps(value, allow_nan=False)}'
                for key, value in scenario(name).items()]
        (directory / f'{name}.json').write_text('{\n' + ',\n'.join(rows) + '\n}\n', encoding='utf-8')
