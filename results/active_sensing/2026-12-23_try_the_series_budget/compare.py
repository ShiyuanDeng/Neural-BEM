"""Compare fits made with the series budget with the earlier record of the same seed, layout and start, bit for bit.

    PYTHONPATH=solvers:. python results/active_sensing/2026-12-23_try_the_series_budget/compare.py <run folder> [<run folder> ...]

The earlier records are those listed in the replay's fits.json (made without a cap or budget). Writes compare.json in each run folder.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KEYS = ('state', 'misfit', 'misfit_fine', 'outcome', 'valid', 'problem')
listed = json.loads((ROOT/'results/active_sensing/2026-12-23_add_up_the_series_terms/fits.json').read_text())['fits']
earlier = {(seed, layout, index): first for seed, layout, index, first in listed}

for run in map(Path, sys.argv[1:]):
    count = dict(fits=0, met_budget=[], no_earlier_record=[], same=0, different=[])
    for path in sorted((run/'cases').glob('seed*/start_*.json')):
        seed, layout = path.parent.name[4:].split('_')
        now = json.loads(path.read_text())
        key = int(seed), layout, now['index']
        first, name = earlier.get(key), f'seed {key[0]} {layout} start {key[2]}'
        count['fits'] += 1
        if now.get('met_budget'):
            count['met_budget'].append(name)
        elif first is None:
            count['no_earlier_record'].append(name)
        else:
            changed = [k for k in KEYS if json.dumps(now.get(k)) != json.dumps(first.get(k))]          # as text, so nan equals nan
            if changed:
                count['different'].append([name, changed])
            else:
                count['same'] += 1
    (run/'compare.json').write_text(json.dumps(count, indent=1))
    print(run.name, {k: v if isinstance(v, int) else (len(v), v[:8]) for k, v in count.items()})
