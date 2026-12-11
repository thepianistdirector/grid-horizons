"""Seeded synthetic perturbations for the existing offline campaign runner.

Example from the checkout with PYTHONPATH=src, using fresh file names:

    from pathlib import Path
    from grid_horizons import ac, lab, uncertainty

    grid = [(1, 1, 0, 0), (.8, 1, 1, 0), (1, 1.2, 0, -2)]
    spec, split = uncertainty.generate(ac.example(), grid, seed=17, holdout=1)
    lab.write(Path('cases.json'), spec)
    lab.write(Path('split.json'), split)

Use python3 grid-horizons.py lab campaign cases.json --output runs for a
fixed comparison. The split is an audit record, not access control. Freeze it
before inspecting outcomes and withhold evaluation cases during tuning.
"""
from __future__ import annotations

import copy
import math

from . import ac, lab


def _profile(rows, factor, offset):
    # Rotate entire rows so all buses (including the zero root) stay aligned.
    return [[value if factor == 1 else float(value * factor)
             for value in rows[(i - offset) % len(rows)]]
            for i in range(len(rows))]


def _perturb(base, point):
    if not isinstance(point, (tuple, list)) or len(point) != 4:
        raise ValueError('expected load scale, solar scale and two interval offsets')
    demand, sun, delay, solar_delay = point
    for factor in (demand, sun):
        if (type(factor) not in (int, float) or factor < 0
                or (type(factor) is float and not math.isfinite(factor))):
            raise ValueError('scales must be finite nonnegative numbers')
    if type(delay) is not int or type(solar_delay) is not int:
        raise ValueError('offsets must be integer interval counts')
    if (delay or solar_delay) and len(set(base['dt_hours'])) != 1:
        raise ValueError('timing shifts require uniform durations to preserve energy')
    case = copy.deepcopy(base)
    try:
        for key in ('load_kw', 'reactive_kvar'):
            case[key] = _profile(base[key], demand, delay)
        case['solar_kw'] = _profile(base['solar_kw'], sun, solar_delay)
    except OverflowError as exc:
        raise ValueError('scaling exceeds the numeric domain') from exc
    return ac.validate(case)


def generate(base: dict, grid: list, *, seed: int, holdout: int) -> tuple[dict, dict]:
    """Return a v1 campaign and a separate scenario SHA-256 to split mapping.

    Supply 1–120 (load multiplier, solar multiplier, demand shift, PV shift)
    points. Shifts count equal-duration intervals, wrap over midnight and are
    positive for later peaks. Demand scales kW and kvar together. Policies,
    feeder and provenance stay fixed. The seed orders hashes for selection
    independently of grid order. Freeze the grid too, since resizing it can
    change membership. Reserve zero or more cases and leave one to explore.

    Raises ValueError on invalid input, duplicate cases or excess payload.
    """
    ac.validate(base)
    if not isinstance(grid, (tuple, list)) or not 1 <= len(grid) <= 120:
        raise ValueError('expected 1..120 perturbations')
    if type(seed) is not int or type(holdout) is not int or not 0 <= holdout < len(grid):
        raise ValueError('integer seed and holdout count below grid size required')
    spec = dict(schema='grid-horizons.campaign/v1', scenarios=[])
    keys = set()
    profiles = set()
    for point in grid:
        case = _perturb(base, point)
        digest = lab.sha(lab.data_bytes(case))
        # Equal physical inputs can have different JSON spellings (1 and 1.0).
        profile = tuple(tuple(map(tuple, case[key])) for key in ('load_kw', 'reactive_kvar', 'solar_kw'))
        if digest in keys or profile in profiles:
            raise ValueError(f'duplicate scenario {digest} cannot enter either split twice')
        profiles.add(profile)
        keys.add(digest)
        spec['scenarios'].append(case)
    if len(lab.data_bytes(spec)) > 64 * 1024 * 1024:
        raise ValueError('campaign exceeds the 64 MiB lab reader limit')
    ordered = sorted(keys, key=lambda key: (lab.sha(f'{seed}:{key}'.encode()), key))
    return spec, {key: 'holdout' if i < holdout else 'explore' for i, key in enumerate(ordered)}
