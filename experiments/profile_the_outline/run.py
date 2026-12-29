"""Time one position now. The separate full command requires review first."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
from time import perf_counter, process_time

import numpy as np
import torch

from experiments.finish_the_local_profiles.run import require_cpu
from experiments.profile_area_and_permittivity.worker import atomic_json
from .profile import Contact, Readings, side
from .score import score

SOURCE = Path('results/active_sensing/2026-12-29_ring_pairs_no_material_limit/steps.jsonl')
SOURCE_HASH = '5737f078c4d11bed266953727f3621693671c622eccc8a584dc8189ced01ced1'
ROOT = Path('results/shape_uncertainty/2026-12-29_profile_the_outline')
CASES = list(product(('circle', 'kite'), (2, 3)))
TIMED = (*CASES[0], 0)


def fingerprint():
    # Include the ring and reduced solver modules that define this timing.
    sources = [Path(__file__), Path(__file__).with_name('profile.py')]
    for folder in ('choose_next_pair', 'profile_area_and_permittivity', 'quantify_shape_uncertainty'):
        sources.extend(sorted((Path('experiments')/folder).glob('*.py')))
    return sha256(b''.join(p.read_bytes() for p in sources)).hexdigest()


def load(name, repeat):
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_HASH:
        raise ValueError('ring source changed')
    rows = [json.loads(line) for line in raw.splitlines()]
    case = {(r['policy'], r['n']): r for r in rows if (r['shape'], r['repeat']) == (name, repeat)}
    row = case['shared', 3]
    readings = Readings(row)
    choice = case['checked_grid', 4]
    states = choice['pick']['states']
    if (not row['fit']['passes'] or not row['fit']['stationary'] or row['fit']['N'] != 30
            or choice['previous_id'] != row['fit_id'] or states[0]['q'] != row['fit']['q']
            or states != case['checked_free', 4]['pick']['states']
            or readings.line != choice['pick']['line']):
        raise ValueError('wrong three-pair prefix')
    return readings, states


def position(key, code):
    start, cpu = perf_counter(), process_time()
    name, repeat, index = key
    readings, states = load(name, repeat)
    readings.check_saved(states)
    centre = np.array(states[0]['q'])
    Contact(centre, index, .5, index*np.pi/4).check(centre)
    sides = [side(readings, centre, index, sign) for sign in (-1, 1)]
    return dict(key=key, code=code, input=SOURCE_HASH, limit=readings.line,
                sides=sides, calls=dict(readings.calls), cpu_s=process_time()-cpu,
                wall_s=perf_counter()-start)


def summarize(receipts):
    summary = {}
    for name, repeat in CASES:
        readings, saved = load(name, repeat)
        sides = [s for i in range(8) for s in receipts[name, repeat, i]['sides']]
        added = [r for s in sides for r in s['targets'] if r['passes']]
        summary[f'{name}-{repeat}'] = dict(
            saved=score(name, saved, readings), combined=score(name, saved+added, readings),
            outcomes=dict(Counter(s['outcome'] for s in sides)),
            wall_s=sum(receipts[name, repeat, i]['wall_s'] for i in range(8)))
    return summary


def main(mode):
    if mode == 'full':
        require_cpu()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    code = fingerprint()
    keys = [TIMED] if mode == 'time' else [(n, r, i) for n, r in CASES for i in range(8)]
    ROOT.mkdir(parents=True, exist_ok=True)
    paths = {k: ROOT/('%s-%d-%d.json' % k) for k in keys}
    if any(p.exists() != (mode == 'full' and k == TIMED) for k, p in paths.items()):
        raise FileExistsError('expected only the timed receipt for full, none for time')
    receipts = {}

    def state(status, current=None, error=None):
        atomic_json(ROOT/'state.json', dict(status=status, mode=mode, current=current, error=error,
                    pid=os.getpid(), utc=datetime.now(timezone.utc).isoformat(), completed=len(receipts)))

    try:
        for key, path in paths.items():
            state('running', key)
            if mode == 'full' and key == TIMED:
                receipt = json.loads(path.read_text())
                if (tuple(receipt['key']) != key or receipt['code'] != code
                        or receipt['input'] != SOURCE_HASH):
                    raise ValueError('timing receipt mismatch')
            else:
                receipt = position(key, code)
                atomic_json(path, receipt)
            receipts[key] = receipt
            print(key, receipt['wall_s'], receipt['cpu_s'], receipt['calls'], flush=True)
        if mode == 'full':
            state('scoring')
            atomic_json(ROOT/'scores.json', summarize(receipts))
        state('complete')
    except BaseException as error:
        state('failed', key, repr(error))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('time', 'full'))
    main(parser.parse_args().mode)
