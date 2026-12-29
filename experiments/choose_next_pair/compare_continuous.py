"""Small serial TG-002 comparison of the grid, a rotating 10° pair and two free angles.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.compare_continuous --out <new directory>

See docs/iterations/choose_measurements_actively/06_choose_tx_and_rx_continuously/plan.md.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np
import torch

from bem_inverse.io import curve_from, digest, portable, read, write
from experiments.benchmark import campaign as B

from . import continuous as C
from . import continuous_data as D
from . import fitter as X
from . import scene as S
from . import score as E
from . import table as T

SHAPES = ('circle', 'kite', 'peanut', 'star')
CONTRAST, REPEATS, SECONDS = 4., 2, 1800
COUNTS = (4, 5, 6)


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def fit_row(initial, pairs, data):
    started = perf_counter()
    result = D.fit_measured(initial, pairs, data)
    valid = result['valid'] and result['M'] is not None and np.isfinite(result['M'])
    return dict(fit=result, valid=bool(valid), seconds=perf_counter()-started,
                pairs=pairs.degrees.tolist(), real=data.real, imag=data.imag)


def measure_path(initial, measure, deadline, starting=C.INITIAL):
    """A common fit at n=3, followed by one history per arm. No truth or error measure here."""
    initial_pairs = S.AnglePairs(starting)
    first = fit_row(initial, initial_pairs, measure(initial_pairs))
    yield dict(first, arm='shared', n=3)
    for arm in C.ARMS:
        previous = first
        for n in COUNTS:
            if perf_counter() >= deadline:
                raise TimeoutError('Comparison exceeded the planned wall time.')
            if not previous['valid']:
                yield dict(arm=arm, n=n, valid=False, reason='Earlier fit missing', seconds=0.)
                continue
            fit = previous['fit']
            pick = C.choose(X.model_of(D.FIT), previous['pairs'], fit['q'], fit['M'], T.ETA, arm)
            pairs = S.AnglePairs(previous['pairs']+[pick['pair']])
            data = measure(pairs)
            if not np.array_equal(data[:, :-1], previous['real']+1j*previous['imag']):
                raise RuntimeError('An earlier reading changed.')
            previous = fit_row(initial, pairs, data)
            yield dict(previous, arm=arm, n=n, pick=pick)


def summary(rows):
    """Each shape has the same weight, each draw the same counts, a missing fit costs 2."""
    tasks = [(shape, repeat) for shape in SHAPES for repeat in range(REPEATS)]
    required = {(s, r, a, k) for s, r in tasks for a in C.ARMS for k in COUNTS}
    required.update((s, r, 'shared', 3) for s, r in tasks)
    index = {(row['shape'], row['repeat'], row['arm'], row['n']): row for row in rows}
    if set(index) != required or len(index) != len(rows):
        raise ValueError('Missing or duplicate shape, draw, arm or count.')
    scores, arms = {}, {}
    for arm in C.ARMS:
        block = [index[s, r, arm, n] for s, r in tasks for n in COUNTS]
        raw = [x['errors']['area_error'] for x in block if x['valid']]
        values = np.array([x['capped_area'] for x in block]).reshape(len(SHAPES), REPEATS, len(COUNTS))
        scores[arm] = values
        picks = [x['pick'] for x in block if 'pick' in x]
        gaps = np.array([p['gap_deg'] for p in picks])
        arms[arm] = dict(
            mean=values.mean(), raw_mean_valid=np.mean(raw) if raw else None,
            by_count=dict(zip(COUNTS, values.mean(axis=(0, 1)))),
            by_shape=dict(zip(SHAPES, values.mean(axis=(1, 2)))),
            missing=len(block)-len(raw), capped=sum(value > 2. for value in raw),
            passing=sum(x.get('fit', {}).get('passes', False) for x in block),
            choices=len(picks), same_site=np.sum(gaps == 0.), below_ten=np.sum((gaps > 0.) & (gaps < 10.-1.e-9)),
            ten=np.sum(np.isclose(gaps, 10., rtol=0., atol=1.e-9)), wider=np.sum(gaps > 10.+1.e-9),
            outside_endpoints=sum(any(p['end_problems']) for p in picks),
            refinement_warnings=sum(t['status'] != 0 for p in picks for t in p['refinements']),
            fit_seconds=sum(x['seconds'] for x in block), pick_seconds=sum(p['seconds'] for p in picks))
    differences = {}
    for a, b in (('free', 'grid'), ('free', 'rotate'), ('rotate', 'grid')):
        change = scores[a]-scores[b]
        differences[f'{a}_minus_{b}'] = dict(
            mean=change.mean(), by_count=dict(zip(COUNTS, change.mean(axis=(0, 1)))),
            by_shape=dict(zip(SHAPES, change.mean(axis=(1, 2)))),
            shape_wins=np.sum(change.mean(axis=(1, 2)) < 0), draw_wins=np.sum(change.mean(axis=2) < 0))
    promising = all(d['mean'] < 0 and d['shape_wins'] >= 3
                    for name, d in differences.items() if name.startswith('free_minus_'))
    return dict(arms=arms, differences=differences, promising=promising,
                shared_seconds=sum(x['seconds'] for x in rows if x['arm'] == 'shared'),
                fits=sum('fit' in x for x in rows), choices=sum('pick' in x for x in rows))


def run(out, legacy_start=False):
    starting = C.INITIAL_10 if legacy_start else C.INITIAL
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    started = perf_counter()
    out.mkdir(parents=True, exist_ok=False)
    sources = ('compare_continuous', 'continuous', 'continuous_data', 'fitter', 'model', 'scene', 'rules', 'score', 'table')
    inputs = {s: B.INPUTS/'inputs'/s/'truth.json' for s in SHAPES}
    paths = [Path(__file__).with_name(f'{s}.py') for s in sources]+[B.start_path(), *inputs.values()]
    run_info = dict(started=utc(), status='running', shapes=SHAPES, repeats=REPEATS, contrast=CONTRAST,
                    initial=starting, arms=C.ARMS, frequencies_hz=S.FREQUENCIES_HZ, eta=T.ETA,
                    cpu_threads=1, workers=0, trace_cutoff=D.TRACE, refined=D.REFINED, nodal=D.NODAL,
                    fit_nodes=D.FIT.nodes, warmup_trace=T.TRACE_CUTOFF, initial_contrast=2.,
                    sha256={str(p.relative_to(B.ROOT)): digest(p) for p in paths})
    write(out/'run.json', run_info)
    rows, checks = [], {}
    try:
        initial = curve_from(read(B.start_path()))
        with (out/'steps.jsonl').open('x') as handle:
            for number, shape in enumerate(SHAPES):
                curve = curve_from(read(inputs[shape]))
                ring = D.Ring(curve, CONTRAST)
                truth = S.State(curve.coefficients*S.LENGTH, CONTRAST*S.BACKGROUND_PERMITTIVITY)
                for repeat in range(REPEATS):
                    draw = D.noise(number, repeat)
                    for step in measure_path(initial, lambda pairs: ring.measure(pairs, draw), started+SECONDS, starting):
                        errors = E.errors(S.state(step['fit']['q']), truth) if step['valid'] else None
                        row = dict(step, shape=shape, repeat=repeat, errors=errors,
                                   capped_area=min(errors['area_error'], 2.) if errors else 2.)
                        handle.write(json.dumps(portable(row), allow_nan=False)+'\n')
                        handle.flush()
                        rows.append(row)
                    print(f'{shape} draw {repeat}: {len(rows)} fit records in {perf_counter()-started:.1f} s', flush=True)
                checks[shape] = ring.check()
                write(out/'checks.json', checks)
                if not checks[shape]['passed']:
                    raise ArithmeticError(f'Unqualified scattered predictions for {shape}, see checks.json.')
        report = summary(rows)
        write(out/'summary.json', report)
        run_info.update(status='complete')
        print(json.dumps(portable(report), indent=2))
    except Exception:
        run_info.update(status='failed', failure=traceback.format_exc())
        raise
    finally:
        run_info.update(ended=utc(), seconds=perf_counter()-started)
        write(out/'run.json', run_info)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--legacy-start', action='store_true', help='Use the original 10 degree starting gaps.')
    args = parser.parse_args()
    run(args.out, args.legacy_start)
