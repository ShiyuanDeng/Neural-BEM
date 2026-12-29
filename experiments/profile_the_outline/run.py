"""Profile all passing three-pair fits in a single, labelled input set."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
from time import perf_counter, process_time

import numpy as np
import torch

from experiments.choose_next_pair import checked_rule as G, rules as R, table as T
from experiments.finish_the_local_profiles.run import require_cpu
from experiments.profile_area_and_permittivity.worker import atomic_json
from .profile import Contact, Readings, side
from .score import score


def checked(readings, q):
    """Replay only the neighbour construction from checked_rule.choose."""
    def check(candidate):
        return G._check(candidate, readings.pairs, readings.data, T.ETA, readings.line)

    problem, first, A = check(q)
    if problem:
        raise ValueError(problem)
    reach = np.sqrt(readings.line-max(first['M'], first['M_fine']))
    delta = reach*R.valley_direction(q, A)
    states, retained = [dict(first, side=0)], [q]
    for sign in (-1, 1):
        _, candidate, _ = G._side(q, sign*delta, retained, check)
        if candidate is not None:
            states.append(dict(candidate, side=sign))
            retained.append(np.asarray(candidate['q']))
    return states


def inputs(source):
    def read(path):
        raw = path.read_bytes()
        hashes[str(path)] = sha256(raw).hexdigest()
        return raw

    hashes, rows = {}, {}
    if (source/'fits').exists():
        label, gap = 'zero-gap starts', 0
        meta = json.loads(read(source/'state.json'))
        if meta['status'] != 'complete' or meta['noise'] != T.ETA:
            raise ValueError('incomplete or incompatible source')
        for path in sorted((source/'fits').glob('*_3_A.json')):
            shape, repeat, _, _ = path.stem.rsplit('_', 3)
            rows[f'{shape}-{repeat}'] = json.loads(read(path)), None
    else:
        label, gap = '10 degree starts', 10
        data = [json.loads(line) for line in read(source/'steps.jsonl').splitlines()]
        for row in data:
            if row['policy'] != 'shared' or row['n'] != 3:
                continue
            key = f"{row['shape']}-{row['repeat']}"
            choices = [r for r in data if f"{r['shape']}-{r['repeat']}" == key and r['n'] == 4
                       and r['policy'] in ('checked_grid', 'checked_free')]
            if len(choices) != 2 or any(r['previous_id'] != row['fit_id'] for r in choices):
                raise ValueError('wrong saved prefix')
            states = choices[0]['pick']['states']
            if states != choices[1]['pick']['states']:
                raise ValueError('inconsistent neighbours')
            rows[key] = row, states

    cases = {}
    for key, (row, saved) in rows.items():
        fit = row['fit']
        if not fit['passes']:
            continue
        if (not fit['stationary'] or fit['N'] != 30
                or row['pairs'] != [[i, i+gap] for i in (0, 120, 240)]):
            raise ValueError(key)
        # Only the measured prefix and fitted state go to the worker.
        cases[key] = (dict(pairs=row['pairs'], real=row['real'], imag=row['imag']),
                      {k: fit[k] for k in ('q', 'M', 'M_fine')}, saved)
    if len(rows) != 12 or len(cases) != 4:
        raise ValueError('unexpected roster')
    return cases, dict(label=label, source=str(source), hashes=hashes,
                       excluded=sorted(set(rows)-set(cases)), selected=sorted(cases))


def profiles(out, key, case):
    row, fit, saved = case
    readings = Readings(row)
    readings.check_saved([fit])
    centre = np.asarray(fit['q'])
    if saved is None:
        saved = checked(readings, centre)
    if saved[0]['q'] != fit['q']:
        raise ValueError('inconsistent centre')
    readings.check_saved(saved)
    folder = out/key
    folder.mkdir()
    atomic_json(folder/'baseline.json', saved)
    for i in range(8):
        atomic_json(folder/'state.json', dict(position=i, status='running', pid=os.getpid()))
        start, cpu = perf_counter(), process_time()
        calls = readings.calls.copy()
        Contact(centre, i, .5, i*np.pi/4).check(centre)
        sides = [side(readings, saved[0], i, sign) for sign in (-1, 1)]
        atomic_json(folder/f'{i}.json', dict(position=i, sides=sides, limit=readings.line,
                    calls=dict(readings.calls-calls), cpu_s=process_time()-cpu, wall_s=perf_counter()-start))
        print(key, i, [s['outcome'] for s in sides], flush=True)
    atomic_json(folder/'state.json', dict(positions=8, status='complete'))


def read_case(folder):
    saved = json.loads((folder/'baseline.json').read_text())
    positions = [json.loads((folder/f'{i}.json').read_text()) for i in range(8)]
    sides = [s for p in positions for s in p['sides']]
    added = [r for s in sides for part in (s, s['rise']) for r in part['targets'] if r['passes']]
    return saved, saved+added, sides, positions


def classify(folder):
    _, _, sides, positions = read_case(folder)
    counts = Counter(s['outcome'] for s in sides)
    rise = Counter(s['rise']['outcome'] for s in sides)
    if counts['solver stop']:
        extent = 'unresolved'
    elif counts['bracket'] == 16:
        extent = 'data limited'
    else:
        extent = 'lower bound'
    return dict(extent=extent, counts=dict(counts), rise=dict(rise),
                sides=[[s['outcome'], s['rise']['outcome']] for s in sides],
                targets=sum(len(s['targets'])+len(s['rise']['targets']) for s in sides),
                cpu_s=sum(p['cpu_s'] for p in positions), wall_s=sum(p['wall_s'] for p in positions))


def verdict(result, counts):
    brackets = counts.get('bracket', 0)
    if result['hit']:
        if result['mean_width_mm'] > 4:
            return 'too few readings for 2 mm'
        return 'hit' if brackets >= 12 else 'no verdict'
    return 'miss' if brackets+counts.get('geometry edge while passing', 0) == 16 else 'no verdict'


def evaluate(out, key, row, counts):
    saved, combined, _, _ = read_case(out/key)
    readings = Readings(row)
    shape = key.rsplit('-', 1)[0]
    result = score(shape, combined, readings)
    return dict(saved=score(shape, saved, readings), combined=result, verdict=verdict(result, counts))


def main(source, out, continue_set=False):
    require_cpu()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    out.mkdir(parents=True, exist_ok=continue_set)
    reuse = set()
    cases, meta = inputs(source)
    if continue_set:
        if (json.loads((out/'state.json').read_text())['status'] != 'failed'
                or json.loads((out/'inputs.json').read_text()) != meta):
            raise ValueError('expected a failed run on identical inputs')
        for k in cases:
            if (out/k).exists():
                if json.loads((out/k/'state.json').read_text())['status'] != 'complete':
                    raise ValueError('partial case')
                read_case(out/k)
                reuse.add(k)
        if set(cases)-reuse != {'circle-3'}:
            raise ValueError('only the missing circle case can be continued')
        (out/'state.json').rename(out/'first-state.json')
    start = perf_counter()

    def state(status, **extra):
        atomic_json(out/'state.json', dict(status=status, pid=os.getpid(), wall_s=perf_counter()-start,
                    utc=datetime.now(timezone.utc).isoformat(), **extra))

    try:
        state('loading')
        if not continue_set:
            atomic_json(out/'inputs.json', meta)
        state('running')
        with ProcessPoolExecutor(max_workers=4) as pool:
            jobs = [pool.submit(profiles, out, k, v) for k, v in cases.items() if k not in reuse]
            for job in jobs:
                job.result()
            frozen = {k: classify(out/k) for k in cases}
            atomic_json(out/'classification.json', frozen)
            state('scoring')
            jobs = {k: pool.submit(evaluate, out, k, v[0], frozen[k]['counts']) for k, v in cases.items()}
            atomic_json(out/'scores.json', {k: job.result() for k, job in jobs.items()})
        state('complete')
    except BaseException as error:
        state('failed', error=repr(error))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--continue-set', action='store_true')
    main(**vars(parser.parse_args()))
