"""Serial comparison of checked and original ring selectors with matched TG-002 readings."""
import argparse
from collections import Counter
import json
from pathlib import Path
from time import perf_counter
import traceback

import numpy as np
import torch

from bem_inverse.io import curve_from, digest, portable, read, write
from experiments.benchmark import campaign as B

from . import checked_fit as K
from . import checked_rule as G
from . import compare_continuous as original
from . import continuous as C
from . import continuous_data as D
from . import scene as S
from . import score as E
from . import table as T

SHAPES = original.SHAPES+('asymmetric', 'c_shape')
REPEATS = (2, 3)
POLICIES = ('fixed', 'old_grid', 'old_free', 'checked_grid', 'checked_free')
COUNTS = (4, 5, 6)
MARGIN = .0025


def select(policy, previous):
    fit, pairs = previous['fit'], previous['pairs']
    data = previous['real']+1j*previous['imag']
    if policy in ('checked_grid', 'checked_free'):
        return G.choose(fit, pairs, data, T.ETA, policy.split('_')[1])
    if policy == 'fixed' or not previous['valid']:
        started = perf_counter()
        pick = G.fixed_pick(pairs, 'fixed' if policy == 'fixed' else 'invalid fit')
        return dict(pick, seconds=perf_counter()-started)
    if policy not in ('old_grid', 'old_free'):
        raise ValueError('Unknown policy.')
    return dict(C.choose(K.model(S.NUMBERS), pairs, fit['q'], fit['M'], T.ETA, policy.split('_')[1]),
                reason='original')


def histories(initial, measure, deadline, starting=C.INITIAL):
    """Do not pass labels, truth or pending readings to the selector or fit. Reuse full prefixes."""
    cache = {}

    def prefix(angles):
        pairs = S.AnglePairs(angles)
        key = tuple(map(tuple, pairs.degrees))
        if key in cache:
            return dict(cache[key], reused=True)
        if perf_counter() >= deadline:
            raise TimeoutError('Comparison time limit.')
        data = measure(pairs)
        row = original.fit_row(initial, pairs, data)
        base = row['fit']
        if row['valid'] and not base['stationary']:
            row['before_continuation'] = base
            row['fit'] = K.continue_fit(base, pairs, data, T.ETA)
            row['seconds'] += row['fit']['seconds']
        if not row['valid']:
            row['fit'] = dict(base, valid=False, passes=False, stationary=False)
        cache[key] = dict(row, fit_id=len(cache), reused=False)
        return cache[key]

    first = prefix(starting)
    yield dict(first, policy='shared', n=3)
    for policy in POLICIES:
        previous = first
        for n in COUNTS:
            pick = select(policy, previous)
            answer = prefix(previous['pairs']+[pick['pair']])
            if any(not np.array_equal(answer[k][:, :-1], previous[k]) for k in ('real', 'imag')):
                raise ValueError('An earlier measurement changed.')
            if policy.startswith('checked'):
                states = pick['states']
                if states:
                    for state in states:
                        if K.problem(state['q']) or not max(state['M'], state['M_fine']) <= pick['line']:
                            raise ValueError('Inadmissible state in a checked choice.')
                elif pick['pair'] != G.fixed_pair(previous['pairs']):
                    raise ValueError('Incorrect fallback.')
            yield dict(answer, policy=policy, n=n, pick=pick, previous_id=previous['fit_id'])
            previous = answer


def summary(rows):
    keys = [(s, i) for s in SHAPES for i in REPEATS]
    expected = {(s, i, p, n) for s, i in keys for p in POLICIES for n in COUNTS}
    expected.update((s, i, 'shared', 3) for s, i in keys)
    index = {(x['shape'], x['repeat'], x['policy'], x['n']): x for x in rows}
    if len(index) != len(rows) or set(index) != expected:
        raise ValueError('Missing or duplicate step.')
    fresh = [x for x in rows if not x['reused']]
    values, policies = {}, {}
    for policy in POLICIES:
        block = [index[s, i, policy, n] for s, i in keys for n in COUNTS]
        area = np.array([x['capped_area'] for x in block]).reshape(len(SHAPES), len(REPEATS), len(COUNTS))
        values[policy] = area
        picks = [x['pick'] for x in block]
        policies[policy] = dict(
            mean=area.mean(), by_shape=dict(zip(SHAPES, area.mean((1, 2)))),
            by_count=dict(zip(COUNTS, area.mean((0, 1)))),
            valid=sum(x['valid'] for x in block), passes=sum(x['fit']['passes'] for x in block),
            stationary=sum(x['fit']['stationary'] for x in block),
            capped=sum(x['valid'] and x['errors']['area_error'] > 2 for x in block),
            choices=len(picks), pick_ms=1000*np.mean([p['seconds'] for p in picks]),
            reasons=Counter(p['reason'] for p in picks),
            retained_states=Counter(len(p['states']) for p in picks if p['reason']=='checked'),
            outside_endpoints=sum(any(p.get('end_problems', [])) for p in picks),
            same_site=sum(p['gap_deg'] == 0 for p in picks),
            near=sum(0 < p['gap_deg'] < 1.e-5 for p in picks), wide=sum(p['gap_deg'] > 90 for p in picks),
            refinement_warnings=sum(t['status'] != 0 for p in picks for t in p['refinements']))

    diffs = {}
    for a, b in [('checked_grid', 'old_grid'), ('checked_free', 'old_free'),
                 ('checked_grid', 'fixed'), ('checked_free', 'fixed'), ('checked_free', 'checked_grid')]:
        change = values[a]-values[b]
        wins = int(np.sum(change.mean((1, 2)) < 0))
        diffs[a+'_minus_'+b] = dict(mean=change.mean(), by_shape=dict(zip(SHAPES, change.mean((1, 2)))),
                                    shape_wins=wins, by_count=dict(zip(COUNTS, change.mean((0, 1)))),
                                    promising_against_original=bool(change.mean() < 0 and wins >= 4)
                                    if b.startswith('old_') else None)

    fourth = {}
    for s, i in keys:
        grid, free = [index[s, i, p, 4] for p in ('checked_grid', 'checked_free')]
        if grid['pick']['reason'] != free['pick']['reason'] or grid['previous_id'] != free['previous_id']:
            raise ValueError('Unmatched starts.')
    usable = np.array([index[s, i, 'checked_grid', 4]['pick']['reason']=='checked' for s, i in keys])
    for name, mask in (('usable', usable), ('fallback', ~usable)):
        group = {s for (s, i), kept in zip(keys, mask) if kept}
        fourth[name] = dict(count=int(mask.sum()), shapes=sorted(group), area={
            p: v[:, :, 0].ravel()[mask].mean() if mask.any() else None for p, v in values.items()})
    subset = fourth['usable']
    promote = bool(len(subset['shapes']) >= 3 and
                   subset['area']['checked_grid']-subset['area']['checked_free'] >= MARGIN and
                   policies['checked_free']['mean'] < policies['checked_grid']['mean'])
    return dict(policies=policies, differences=diffs, fourth=fourth, promote_free=promote, fits=len(fresh),
                continued=sum('before_continuation' in x for x in fresh), fit_seconds=sum(x['seconds'] for x in fresh),
                choices=sum('pick' in x for x in rows))


def run(out, legacy_start=False):
    starting = C.INITIAL_10 if legacy_start else C.INITIAL
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    started = perf_counter()
    sources = ('compare_checked', 'checked_rule', 'checked_fit', 'compare_continuous', 'continuous',
               'continuous_data', 'fitter', 'model', 'scene', 'rules', 'score', 'table')
    inputs = {s: B.INPUTS/'inputs'/s/'truth.json' for s in SHAPES}
    files = [Path(__file__).with_name(s+'.py') for s in sources]+[G.LAYOUT, B.start_path(), *inputs.values()]
    out.mkdir(parents=True, exist_ok=False)
    info = dict(started=original.utc(), status='running', shapes=SHAPES, repeats=REPEATS, contrast=original.CONTRAST,
                policies=POLICIES, noise=T.ETA, frequencies_hz=S.FREQUENCIES_HZ, initial=starting, fixed=G.FIXED_10 if legacy_start else G.FIXED,
                halvings=G.HALVINGS, duplicate_tolerance=G.DUPLICATE, margin=MARGIN, cpu_threads=1, workers=0,
                trace=D.TRACE, refined=D.REFINED, nodal=D.NODAL, warmup_trace=T.TRACE_CUTOFF, fit_nodes=D.FIT.nodes,
                sha256={str(p.relative_to(B.ROOT)): digest(p) for p in files})
    write(out/'run.json', info)
    rows, checks = [], {}
    try:
        initial = curve_from(read(B.start_path()))
        with (out/'steps.jsonl').open('x') as handle:
            for number, shape in enumerate(SHAPES):
                curve = curve_from(read(inputs[shape]))
                ring = D.Ring(curve, original.CONTRAST)
                truth = S.State(curve.coefficients*S.LENGTH, original.CONTRAST*S.BACKGROUND_PERMITTIVITY)
                for repeat in REPEATS:
                    draw = D.noise(number, repeat)
                    for step in histories(initial, lambda pairs: ring.measure(pairs, draw), started+original.SECONDS, starting):
                        errors = E.errors(S.state(step['fit']['q']), truth) if step['valid'] else None
                        row = dict(step, shape=shape, repeat=repeat, errors=errors,
                                   capped_area=min(errors['area_error'], 2.) if errors else 2.)
                        handle.write(json.dumps(portable(row), allow_nan=False)+'\n')
                        handle.flush()
                        rows.append(row)
                    print(f'{shape} draw {repeat} finished in {perf_counter()-started:.1f}s', flush=True)
                checks[shape] = ring.check()
                write(out/'checks.json', checks)
                if not checks[shape]['passed']:
                    raise ArithmeticError(f'Unqualified scattered predictions for {shape}.')
        report = summary(rows)
        write(out/'summary.json', report)
        print(json.dumps(portable(report['fourth'])), 'promote free', report['promote_free'])
        info['status'] = 'complete'
    except Exception:
        info.update(status='failed', failure=traceback.format_exc())
        raise
    finally:
        write(out/'run.json', dict(info, ended=original.utc(), seconds=perf_counter()-started))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--legacy-start', action='store_true', help='Use the original 10 degree starting gaps.')
    args = parser.parse_args()
    run(args.out, args.legacy_start)
