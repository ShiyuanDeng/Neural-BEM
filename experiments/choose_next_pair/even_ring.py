"""One scene without noise: six evenly spaced pairs that stay put, against the pick rule. Every fit starts from circles.

Owner: investigator-pairs. Plan: docs/iterations/choose_measurements_actively/04_compare_the_rule_with_an_even_fixed_ring/plan.md.

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.even_ring fixed
    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.even_ring rule

At every count from 1 to 6 all pairs measured so far are fitted together, from the same circles: the 32 of the shape's
start bank and the 276 of the grid. Nothing starts from the answer of the step before, from the truth or from another
fit. The data are the clean table at the pairs (``Case.clean``): no noise is added. ``ETA`` stays as the weight of the
misfit and of the rule's information gain, the same in both arms.

The answer of a count is the valid end of lowest misfit (``rules.judge``). An end is an exact answer when it is valid
and its misfit is at most ``ZERO``; all ends are kept, so that what the pairs leave open can be drawn.

``fixed`` follows ``SEQUENCES['close']``. ``rule`` takes its first three pairs and then the picks of
``information@valley``, each made by the frozen code (``Round.score``, ``next_pair``) from this run's own fit.
"""
import argparse
import json
import subprocess
from dataclasses import replace
from time import perf_counter

import numpy as np

from . import fitter as X
from . import rules as R
from . import scene as S
from . import score as E
from . import table as T
from .run_round import OUT, SEQUENCES, Round, key, next_pair

SEED, RULE, COUNTS = 1282, 'information@valley', 6
EVEN = SEQUENCES['close']                                 # one pair every 60 degrees, each 10 degrees wide
BANK, GRID = 32, 0.015                                    # circles of the shape's bank; metres between the grid's centres
ZERO = 0.01                                               # 'essentially zero': M at most this, the coordinator's line, fixed before seed 1282 was fitted
SAVED = ((30, 32), (38, 40), (18, 20))                    # the rule's picks in the confirmation run, with noise


def circles(seed):
    """The starts of every fit: circles only. They read the seed and nothing else."""
    return np.vstack((S.draw_starts(seed, BANK), S.grid_starts(GRID)))


def exact(record):
    return bool(record['valid'] and record['M'] is not None and np.isfinite(record['M']) and record['M'] <= ZERO)


def run(arm, seed):
    started = perf_counter()
    case = T.make_case(seed)
    clean = replace(case, noisy=case.clean)                                      # ``measure`` now reads the clean table
    bank = circles(seed)
    if np.abs(bank[:, 3:-1]).max() > 0:
        raise ValueError('A start is not a circle.')
    round_ = Round([seed], len(bank), X.Settings(gpu_gb=4.), truth_start=False, cases={seed: clean})
    round_.bank[seed] = bank
    candidates, pairs, rows = S.all_pairs(2), EVEN[:1], []
    for n in range(1, COUNTS+1):
        one = (seed, key(pairs), None)                                           # None: no answer is carried over
        round_.fit([one])
        pool = round_.pools[one]['pool']
        if len(pool) != len(bank):
            raise ValueError('The pool has other ends than those of the circles.')
        first = R.judge(pool)['first']
        zero = [k for k, r in enumerate(pool) if exact(r)]
        row = dict(n=n, pairs=[list(p) for p in pairs], N=int(case.count(pairs)), starts=len(pool),
                   valid=sum(bool(r['valid'] and r['M'] is not None) for r in pool), exact=len(zero),
                   solves=int(sum(r['solves'] for r in pool)), seconds=float(sum(r['seconds'] for r in pool)),
                   ends=[dict(start=r['start'], q=r['q'], M=r['M'], M_fine=r.get('M_fine'), valid=bool(r['valid']), stop=r['stop'], exact=exact(r)) for r in pool])
        if first is not None:
            answer = pool[first]
            state = S.state(answer['q'])
            row['answer'] = dict(q=answer['q'], M=answer['M'], M_fine=answer['M_fine'], start=answer['start'], exact=exact(answer), stop=answer['stop'],
                                 **E.errors(state, case.truth))
            others = [S.state(pool[k]['q']) for k in zero if k != first]
            if others:                                                           # how far the other exact answers lie from the answer
                row['widest_image_distance'] = float(max(E.image_distance(state, other) for other in others))
                row['exact_area_errors'] = sorted(E.errors(other, case.truth)['area_error'] for other in others+[state])
        if n < COUNTS:
            if arm == 'fixed' or n < 3:
                pair, by = EVEN[n], 'the fixed order'
            else:
                round_.score([one], candidates)
                pair, by, _ = next_pair(RULE, one, n-3, round_, candidates, None)
                row.update(valley=round_.scores[one].get('valley'), saved_pick=list(SAVED[n-3]), same_as_saved=tuple(pair) == SAVED[n-3])
                round_.scores.clear()
            row.update(next=list(pair), picked_by=by)
            pairs = pairs+(tuple(pair),)
        rows.append(row)
        a = row.get('answer', {})
        print(f"{arm} seed {seed} n={n} pairs {row['pairs']}: exact ends {row['exact']} of {row['valid']} valid, answer M {a.get('M', float('nan')):.2e} "
              f"(fine {a.get('M_fine', float('nan')):.2e}) area error {a.get('area_error', float('nan')):.4f} image error {a.get('image_error', float('nan')):.4f}"
              f" widest {row.get('widest_image_distance', 0):.3f}; next {row.get('next')} by {row.get('picked_by')}", flush=True)
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(['git', 'status', '--porcelain', '--', 'experiments/choose_next_pair'], capture_output=True, text=True).stdout.split('\n')[:-1]
    out = OUT/'even_ring'
    out.mkdir(exist_ok=True)
    note = dict(seed=seed, arm=arm, noise='none: the clean table at the pairs', eta=case.eta, zero=ZERO, starts=dict(bank=BANK, grid_spacing=GRID, all=len(bank)),
                truth=S.numbers(case.truth).tolist(), commit=commit, uncommitted=dirty, seconds=perf_counter()-started, rows=rows)
    (out/f'{arm}_{seed:04d}.json').write_text(json.dumps(note))
    return note


def decades(note):
    """How the misfits of the valid ends spread, a count: for choosing ``ZERO`` on development shapes."""
    for row in note['rows']:
        worst = np.array([max(e['M'], e['M_fine']) for e in row['ends'] if e['valid'] and e['M'] is not None and e['M_fine'] is not None])
        edges = [0, 1e-8, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1, 10, 100, np.inf]
        print(f"  n={row['n']}: " + ' '.join(f"<{high:g}:{int(((worst >= low) & (worst < high)).sum())}" for low, high in zip(edges, edges[1:])), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('arm', choices=('fixed', 'rule'))
    parser.add_argument('--seed', type=int, default=SEED)
    args = parser.parse_args()
    if args.seed >= S.CONFIRMATION_1[0] and args.seed != SEED:
        raise SystemExit('Of the seeds from 1000 on only 1282 is asked for.')
    decades(run(args.arm, args.seed))


if __name__ == '__main__':
    main()
