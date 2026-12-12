"""Portable planning evidence. Default to aggregate result fields only."""
import csv
import io

from . import lab, portfolio
from .contracts import exact, load_json, object_fields

SCHEMA = 'grid-horizons.planning-exchange/v1'
RESULTS = {'README.md', 'decision.json', 'schedule.csv'}
COLUMNS = ('option', 'state', 'order_year', 'online_year', 'cost_usd', 'present_cost_usd')


def _project(row):
    return {key: row[key] for key in COLUMNS}


def render(study, *, include_study=False):
    """Return an in-memory packet. Only an explicit true includes both raw vintages."""
    if type(include_study) is not bool:
        raise ValueError('include_study must be a boolean')
    result = portfolio.solve(study)
    best = result['preferred']
    decision = dict(schema='grid-horizons.decision/v1', scope=result['scope'],
                    decision=result['decision'], planned_year=result['planned_year'],
                    first_need_year=result['first_need_year'], preferred=_project(best) if best else None)
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=COLUMNS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(_project(item) for item in result['options'])
    text = ['# Fictional investment comparison', '', f"**{result['decision']}** for the proposed "
            f"{result['planned_year']} reinforcement.", '']
    if best:
        text.append('No build within this horizon.' if best['option'] == 'none' else
                    f"Order {best['option']} in {best['order_year']} for {best['online_year']}. "
                    f"Present capital cost is USD {best['present_cost_usd']:,.2f}.")
    else:
        text.append('No preferred calendar. Inspect the state of each alternative.')
    text.extend(['', 'The objective is discounted capital spending. Two representative days per year '
                 'cannot establish national adequacy. INCONCLUSIVE means unresolved evidence. '
                 'Only FEASIBLE rows can rank. Empty dates represent no build.', '',
                 'Use decision.json for the result and schedule.csv for the comparison. '
                 'Keep a clean copy before editing. Local checksums detect changes against the supplied '
                 'manifest and cannot establish origin.'])
    files = {'schedule.csv': stream.getvalue().encode(), 'decision.json': lab.data_bytes(decision)}
    if include_study:
        files['study.json'] = lab.data_bytes(study)
        text.extend(['', 'This packet includes all fictional inputs. From a matching checkout use '
                     '`python3 grid-horizons.py plan solve study.json` with the path to the extracted input. '
                     'Return a separate proposal file for human review.'])
    else:
        text.extend(['', 'Results only. No independent replay is possible from this packet alone.'])
    files['README.md'] = ('\n'.join(text) + '\n').encode()
    manifest = dict(schema=SCHEMA, includes_study=include_study,
                    files={name: lab.sha(data) for name, data in files.items()})
    if include_study:
        manifest['identity'] = result['identity']
    files['manifest.json'] = lab.data_bytes(manifest)
    return files


def export(study, directory, *, include_study=False):
    files = render(study, include_study=include_study)
    directory.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        with (directory / name).open('xb') as output:
            output.write(data)
    return dict(state='EXPORTED', files=sorted(files), includes_study=include_study)


def verify(directory):
    """Check the fixed inventory. Rebuild every output when inputs are present."""
    index = directory / 'manifest.json'
    if index.is_symlink() or not index.is_file():
        raise ValueError('missing regular manifest.json')
    manifest = load_json(index)
    object_fields(manifest, {'schema', 'includes_study', 'files'}, 'manifest', optional={'identity'})
    exact(manifest['schema'], SCHEMA, 'schema')
    full = manifest['includes_study']
    if type(full) is not bool:
        raise ValueError('invalid includes_study')
    if full and manifest.get('identity') != lab.identity():
        raise ValueError('different build or runtime, or missing identity. Use the original build.')
    if not full and 'identity' in manifest:
        raise ValueError('unexpected build identity in aggregate packet')
    names = RESULTS | ({'study.json'} if full else set())
    object_fields(manifest['files'], names, 'manifest.files')
    actual = {p.name for p in directory.iterdir()}
    if actual != names | {'manifest.json'}:
        raise ValueError('missing or unexpected packet files')
    for name in sorted(names):
        file = directory / name
        if file.is_symlink() or not file.is_file() or file.stat().st_size > 2**20:
            raise ValueError(f'{name} must be a regular file within 1 MiB')
        if lab.sha(file.read_bytes()) != manifest['files'][name]:
            raise ValueError(f'checksum mismatch for {name}')
    if full:
        expected = render(load_json(directory / 'study.json'), include_study=True)
        for name, data in expected.items():
            if name != 'manifest.json' and data != (directory / name).read_bytes():
                raise ValueError(f'replay mismatch for {name}')
    return dict(state='REPLAY_MATCH' if full else 'CHECKSUMS_MATCH', includes_study=full)
