"""Does the room for a per-shape pick add up over a sequence? A greedy pick that knows the truth. Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.greedy run    <run folder> <first seed> <seeds> <draws> <steps>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.greedy report <run folder>

One step of ``expected`` showed about a fifth of room at the third pair and at the fifth. This asks what a whole
sequence can win. From the main start, for each shape and each step:

- ``oracle``: every candidate pair is tried as in ``expected`` (the opened pairs keep their measured data, the
  candidate's noise is drawn ``draws`` times, refit from the truth's cut and from the last answer, scored with the truth);
  the candidate with the lowest mean area error is opened. So it reads the truth: no rule may do this.
- ``fixed``: the next pair of layout-helper's kept order, the same for every shape.

After a pair is opened it is measured ONCE with the case's own noise, which the oracle's draws never used, and the shape
is refitted with the same search in both arms: the truth's cut, the last answer and the 32 bank starts, the final state
chosen from the data alone. So the two arms differ in the pairs only, and the search is not what limits either.
"""
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np

from . import fitter as X
from . import poorer as P
from . import round0 as R
from . import scene as S
from . import table as T

START = R.LAYOUTS['main']
FIXED = P.KEPT[len(START):]                        # (48,50), (16,18), (30,32), (8,10)
ARMS = ('oracle', 'fixed')
GROUP = 8
STARTS = 32


def run(folder, first, count, draws, steps):
    for seeds in R.groups(first, count, GROUP):
        path = folder/f'greedy_{seeds[0]:04d}.json'
        if path.exists():
            continue
        cases, started = [T.make_case(seed) for seed in seeds], perf_counter()
        truths = [S.numbers(case.truth) for case in cases]
        banks = [S.draw_starts(case.seed, STARTS) for case in cases]
        opened = {arm: [list(START) for _ in cases] for arm in ARMS}
        fits = X.fit_many([(np.array(START), case.measure(np.array(START)), case.eta, np.concatenate((truth[None], bank)))
                           for case, truth, bank in zip(cases, truths, banks)])
        last = {arm: [R.choose(records) for records in fits] for arm in ARMS}
        out = [dict(seed=case.seed, n=len(START), arm=arm, pair=None, errors=R.scored(last[arm][k], case.truth), passes=bool(last[arm][k] and last[arm][k]['passes']))
               for arm in ARMS for k, case in enumerate(cases)]
        for step in range(steps):
            jobs, keys = [], []
            for k, case in enumerate(cases):                                        # the oracle's look at every candidate
                have, now = opened['oracle'][k], last['oracle'][k]
                starts = np.array([truths[k]]+([] if now is None else [now['q']]))
                noise = [T.unit_noise(case.seed+10000*(100*(step+1)+draw)) for draw in range(draws)]
                for extra in R.candidates(tuple(have)):
                    pairs = np.array(have+[extra])
                    measured = case.measure(pairs)
                    for draw in noise:
                        y = measured.copy()
                        y[:, -1] = case.clean[:, extra[0], extra[1]]+case.eta*draw[:, extra[0], extra[1]]
                        jobs.append((pairs, y, case.eta, starts))
                        keys.append((k, extra))
            looks = {}
            for (k, extra), records in zip(keys, X.fit_many(jobs)):
                errors = R.scored(R.choose(records), cases[k].truth)
                looks.setdefault((k, extra), []).append(np.nan if errors is None else errors['area_error'])
            picks = {'oracle': [], 'fixed': [FIXED[step]]*len(cases)}
            for k in range(len(cases)):
                mine = {extra: float(np.nanmean(values)) for (j, extra), values in looks.items() if j == k}
                picks['oracle'].append(min(mine, key=mine.get))
            jobs = []
            for arm in ARMS:                                                        # open the pair, measure it once, refit
                for k, case in enumerate(cases):
                    opened[arm][k].append(tuple(picks[arm][k]))
                    pairs, now = np.array(opened[arm][k]), last[arm][k]
                    starts = np.concatenate((truths[k][None], banks[k]) if now is None else (truths[k][None], np.array(now['q'])[None], banks[k]))
                    jobs.append((pairs, case.measure(pairs), case.eta, starts))
            fits = X.fit_many(jobs)
            for number, arm in enumerate(ARMS):
                for k, case in enumerate(cases):
                    final = R.choose(fits[number*len(cases)+k])
                    last[arm][k] = final
                    out.append(dict(seed=case.seed, n=len(opened[arm][k]), arm=arm, pair=list(picks[arm][k]), errors=R.scored(final, case.truth),
                                    passes=bool(final and final['passes']), looked=float(np.nanmean(looks[k, tuple(picks[arm][k])])) if arm == 'oracle' else None))
            print(f'greedy seeds {seeds[0]}-{seeds[-1]} step {step+1}: {perf_counter()-started:.0f} s so far', flush=True)
        path.write_text(json.dumps(out))


def report(folder):
    rows = [row for path in sorted(folder.glob('greedy_[0-9]*.json')) for row in json.loads(path.read_text())]
    seeds, counts = sorted({row['seed'] for row in rows}), sorted({row['n'] for row in rows})
    at = {(row['seed'], row['n'], row['arm']): row for row in rows}
    out = dict(shapes=len(seeds), start=START, fixed=FIXED, steps={})
    for n in counts:
        entry = {}
        for key in ('area_error', 'image_error'):
            values = {arm: np.array([np.nan if at[seed, n, arm]['errors'] is None else at[seed, n, arm]['errors'][key] for seed in seeds]) for arm in ARMS}
            for arm in ARMS:
                entry[f'{arm}_{key}'] = dict(mean=float(np.nanmean(values[arm])), median=float(np.nanmedian(values[arm])))
            gap = values['oracle']-values['fixed']
            gap = gap[~np.isnan(gap)]
            draws = np.random.default_rng(20261226).choice(gap, (4000, len(gap))).mean(1)
            entry[f'oracle_minus_fixed_{key}'] = dict(mean=float(gap.mean()), low=float(np.percentile(draws, 2.5)), high=float(np.percentile(draws, 97.5)),
                                                      oracle_lower_in=int((gap < 0).sum()), shapes=len(gap))
        if n > len(START):
            picks = [tuple(at[seed, n, 'oracle']['pair']) for seed in seeds]
            entry['oracle_pairs_close'] = int(sum(S.separation(pair)[0] <= 4 for pair in picks))
            entry['oracle_looked'] = float(np.mean([at[seed, n, 'oracle']['looked'] for seed in seeds]))
        out['steps'][n] = entry
    (folder/'greedy_report.json').write_text(json.dumps(out, indent=1))
    return out


if __name__ == '__main__':
    part, folder = sys.argv[1], Path(sys.argv[2])
    if part == 'report':
        print(json.dumps(report(folder), indent=1))
    else:
        run(folder, *map(int, sys.argv[3:7]))
