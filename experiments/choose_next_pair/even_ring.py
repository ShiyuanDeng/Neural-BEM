"""One scene: six evenly spaced pairs that stay put, against the pick rule. Every fit starts from circles.

Owner: investigator-pairs. Plan: docs/iterations/choose_measurements_actively/04_compare_the_rule_with_an_even_fixed_ring/plan.md.

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.even_ring fixed            the fits, with the saved noise
    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.even_ring fixed --refits   then the 200 refits a count
    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.even_ring rule [--refits]
    ... fixed --no-noise        the finished check without noise (the clean table at the pairs)

At every count from 1 to 6 all pairs measured so far are fitted together, from the same circles: the 32 of the shape's
start bank and the 276 of the grid. Nothing starts from the answer of the step before, from the truth or from another
fit. The data are the saved noisy ones of the confirmation run (``Case.measure``). The answer of a count is the valid
end of lowest misfit (``rules.judge``); the misfit is given with its 95% line and with the misfit of the truth on the
same pairs (the noise's own; nothing is fitted from the truth).

``--refits``: what the data leave open, as ``video_sample``: ``DRAWS`` refits a count, each on the measured data plus one
more draw of the known noise, from its own ``REFIT_STARTS`` circles and nothing else. Of a refit's valid ends one is
kept, at random with the weight exp(-(M - least M)/2); with one pair every end under the 95% line counts the same. The
draw of a pair and the circles of a refit are the same in both arms and at every count.

``--no-noise`` (a finished check): the clean table at the pairs. An end is then an exact answer when it is valid and
its misfit is at most ``ZERO``.

``fixed`` follows ``SEQUENCES['close']``. ``rule`` takes its first three pairs and then the picks of
``information@valley``, each made by the frozen code (``Round.score``, ``next_pair``) from this run's own fit.
"""
import argparse
import json
import subprocess
from dataclasses import replace
from time import perf_counter

import numpy as np
from scipy.stats import chi2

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
SAVED = ((30, 32), (38, 40), (18, 20))                    # the rule's picks in the confirmation run
DRAWS, REFIT_STARTS, FITS = 200, 32, 3200                 # refits a count, circles of each, fits in one call of the fitter
REFIT_SETTINGS = replace(X.DEFAULT, fine=False, gpu_gb=8.)  # as video_sample: the refits skip the check at twice the nodes


def circles(seed):
    """The starts of every fit: circles only. They read the seed and nothing else."""
    return np.vstack((S.draw_starts(seed, BANK), S.grid_starts(GRID)))


def exact(record):
    return bool(record['valid'] and record['M'] is not None and np.isfinite(record['M']) and record['M'] <= ZERO)


def name(arm, seed, noise):
    return f"{arm}_{seed:04d}" + ('_with_noise' if noise else '')


def run(arm, seed, noise):
    started = perf_counter()
    true_case = T.make_case(seed)
    case = true_case if noise else replace(true_case, noisy=true_case.clean)     # without noise ``measure`` reads the clean table
    bank = circles(seed)
    if np.abs(bank[:, 3:-1]).max() > 0:
        raise ValueError('A start is not a circle.')
    round_ = Round([seed], len(bank), X.Settings(gpu_gb=4.), truth_start=False, cases={seed: case})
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
        i, j = np.array(pairs).T
        row = dict(n=n, pairs=[list(p) for p in pairs], N=int(case.count(pairs)), starts=len(pool),
                   valid=sum(bool(r['valid'] and r['M'] is not None) for r in pool), exact=len(zero),
                   line95=float(chi2.ppf(.95, case.count(pairs))), passing=sum(bool(r['passes']) for r in pool),
                   M_truth=float(np.sum(np.abs(case.measure(pairs)-case.clean[:, i, j])**2)/case.eta**2),   # the noise's own misfit: for the table only
                   solves=int(sum(r['solves'] for r in pool)), seconds=float(sum(r['seconds'] for r in pool)),
                   ends=[dict(start=r['start'], q=r['q'], M=r['M'], M_fine=r.get('M_fine'), valid=bool(r['valid']), stop=r['stop'], exact=exact(r), passes=bool(r['passes'])) for r in pool])
        if first is not None:
            answer = pool[first]
            state = S.state(answer['q'])
            row['answer'] = dict(q=answer['q'], M=answer['M'], M_fine=answer['M_fine'], start=answer['start'], exact=exact(answer), stop=answer['stop'], passes=bool(answer['passes']),
                                 **E.errors(state, case.truth))
            others = [S.state(pool[k]['q']) for k in ([k for k, r in enumerate(pool) if r['passes']] if noise else zero) if k != first]
            if others:                                                           # how far the other ends that fit lie from the answer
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
        print(f"{arm} seed {seed} n={n} pairs {row['pairs']}: exact ends {row['exact']}, passing {row['passing']} of {row['valid']} valid, answer M {a.get('M', float('nan')):.3g} "
              f"(fine {a.get('M_fine', float('nan')):.3g}; 95% line {row['line95']:.1f}; truth {row['M_truth']:.1f}) area error {a.get('area_error', float('nan')):.4f} image error {a.get('image_error', float('nan')):.4f}"
              f" widest {row.get('widest_image_distance', 0):.3f}; next {row.get('next')} by {row.get('picked_by')}", flush=True)
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(['git', 'status', '--porcelain', '--', 'experiments/choose_next_pair'], capture_output=True, text=True).stdout.split('\n')[:-1]
    out = OUT/'even_ring'
    out.mkdir(exist_ok=True)
    note = dict(seed=seed, arm=arm, noise='the saved noise of the confirmation run' if noise else 'none: the clean table at the pairs', eta=case.eta, zero=ZERO, starts=dict(bank=BANK, grid_spacing=GRID, all=len(bank)),
                truth=S.numbers(case.truth).tolist(), commit=commit, uncommitted=dirty, seconds=perf_counter()-started, rows=rows)
    (out/f'{name(arm, seed, noise)}.json').write_text(json.dumps(note))
    return note


def decades(note):
    """How the misfits of the valid ends spread, a count: for choosing ``ZERO`` on development shapes."""
    for row in note['rows']:
        worst = np.array([max(e['M'], e['M_fine']) for e in row['ends'] if e['valid'] and e['M'] is not None and e['M_fine'] is not None])
        edges = [0, 1e-8, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1, 10, 100, np.inf]
        print(f"  n={row['n']}: " + ' '.join(f"<{high:g}:{int(((worst >= low) & (worst < high)).sum())}" for low, high in zip(edges, edges[1:])), flush=True)


def draw(seed, k, pair):
    """Refit k's extra noise of one pair, a unit complex number a frequency: the same in both arms and at every count."""
    parts = np.random.default_rng([20261226, 11, seed, k, *pair]).standard_normal((len(S.FREQUENCIES_HZ), 2))
    return parts[:, 0]+1j*parts[:, 1]


def refit_pairs(seed, case, pairs, bank):
    """``DRAWS`` refits of one pair list: (the kept ends (DRAWS, 10), their misfits, a record). ``bank``: (DRAWS, starts, 10) circles."""
    pairs, n, begun = [tuple(p) for p in pairs], len(pairs), perf_counter()
    y, line = case.measure(pairs), float(chi2.ppf(.95, case.count(pairs)))
    noise = case.eta*np.array([np.column_stack([draw(seed, k, pair) for pair in pairs]) for k in range(DRAWS)])
    jobs = [(np.array(pairs), y+noise[k], case.eta, bank[k], None) for k in range(DRAWS)]
    pools, each = [], FITS//REFIT_STARTS
    for at in range(0, DRAWS, each):
        pools += X.fit_many(jobs[at:at+each], REFIT_SETTINGS)
    kept, least, valid = [], [], []
    for k, pool in enumerate(pools):
        ends = [r for r in pool if r['valid'] and r['M'] is not None and np.isfinite(r['M'])]
        M = np.array([r['M'] for r in ends])
        weight = np.exp(-(M-M.min())/2)
        if n == 1:                                                               # as many unknowns as numbers: every end that fits counts the same
            weight = (M <= max(M.min(), line)).astype(float)
        chosen = ends[np.random.default_rng([20261226, 12, seed, n, k]).choice(len(ends), p=weight/weight.sum())]
        kept.append(chosen['q']), least.append(float(chosen['M'])), valid.append(len(ends))
    record = dict(n=n, median_misfit=float(np.median(least)), N=int(case.count(pairs)), least_valid_ends=int(min(valid)),
                  solves=int(sum(r['solves'] for pool in pools for r in pool)), seconds=perf_counter()-begun)
    return np.array(kept), np.array(least), record


def refit_bank(seed):
    """The circles of each refit: the same in every arm and at every count."""
    return S.draw_starts(seed+10**6, DRAWS*REFIT_STARTS).reshape(DRAWS, REFIT_STARTS, S.NUMBERS)


def refits(arm, seed):
    """``DRAWS`` refits of every count of the arm's saved fits, from circles only. With noise only."""
    started, out = perf_counter(), OUT/'even_ring'
    note, case = json.loads((out/f'{name(arm, seed, True)}.json').read_text()), T.make_case(seed)
    bank = refit_bank(seed)
    other = out/f"{name('fixed', seed, True)}_refits.npz"                        # the same pairs, draws and circles: taken over
    other = np.load(other) if arm != 'fixed' and other.exists() else None
    q, misfit, records = [], [], []
    for row in note['rows']:
        pairs, n = [tuple(p) for p in row['pairs']], row['n']
        if other is not None and pairs == [tuple(p) for p in SEQUENCES['close'][:n]]:
            q.append(other['q'][n-1]), misfit.append(other['M'][n-1])
            records.append(dict(n=n, taken_over='the fixed arm has the same pairs, draws and circles', median_misfit=float(np.median(misfit[-1]))))
            continue
        kept, least, record = refit_pairs(seed, case, pairs, bank)
        q.append(kept), misfit.append(least)
        records.append(record)
        print(arm, seed, records[-1], flush=True)
    np.savez_compressed(out/f'{name(arm, seed, True)}_refits.npz', q=np.array(q), M=np.array(misfit), truth=S.numbers(case.truth))
    (out/f'{name(arm, seed, True)}_refits.json').write_text(json.dumps(dict(seed=seed, arm=arm, draws=DRAWS, starts=REFIT_STARTS, refits=records, seconds=perf_counter()-started), indent=1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('arm', choices=('fixed', 'rule'))
    parser.add_argument('--seed', type=int, default=SEED)
    parser.add_argument('--no-noise', action='store_true', help='the clean table at the pairs: a finished check')
    parser.add_argument('--refits', action='store_true', help='the refits with fresh noise of the saved fits')
    args = parser.parse_args()
    if args.seed >= S.CONFIRMATION_1[0] and args.seed != SEED:
        raise SystemExit('Of the seeds from 1000 on only 1282 is asked for.')
    if args.refits:
        return refits(args.arm, args.seed)
    note = run(args.arm, args.seed, not args.no_noise)
    if args.no_noise:
        decades(note)


if __name__ == '__main__':
    main()
