"""Does a refit from the last answer do as well as a full search at every step? The run time of a sequence. Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.warm run    <run folder> <first seed> <seeds> <order>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.warm report <run folder> <order> [<first seed> <seeds>]

For each shape the pairs of a fixed order are opened one at a time, from two. Three searches on the same data:

- ``bank``: the 32 starts at every step, circle first (what the rounds do);
- ``warm``: the bank at two pairs; then ONE fit from the last answer with all numbers free;
- ``warm_or_bank``: the warm fit, and the bank as well only when the warm fit does not pass (the 95% line);
- ``warm_or_bank_median``: the same with a tighter line: the bank as well when the warm fit's M lies above the median
  of its chi-square. Added after the first run (files ``warm_kept_00*.json``, three arms, CPU), which showed that a warm
  fit can pass and still sit higher than the bank's best end. Files of that run: ``warm4_<order>_<first>.json``.
- ``bank_first_then_median`` and ``warm_plus4_median``: two safer forms, added after the median trigger lost 0.012 in
  area error on shapes it was not chosen on (200 to 263). The first always runs the bank at the first added pair, when
  the answer is still loose. The second fits the first four bank starts beside the warm fit at every step and runs the
  rest of the bank when the best of those five lies above the median. Files of this run: ``warm6_<order>_<first>.json``.

Each arm follows its own chain of answers. The final state is ``round0.choose`` (data only); no search reads the truth, the
score does. Cost is counted in forward solves (a state at 48 nodes with its Jacobian), which does not depend on the load.
"""
import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

from scipy.stats import chi2

from . import fitter as X
from . import poorer as P
from . import round0 as R
from . import scene as S
from . import table as T

ORDERS = {'kept': P.KEPT, 'close12': P.CLOSE12}
STARTS = 32
ARMS = ('bank', 'warm', 'warm_or_bank', 'warm_or_bank_median', 'bank_first_then_median', 'warm_plus4_median')
PREFIX, FEW = 'warm6', 4
QUANTILE = {'warm_or_bank': 0.95, 'warm_or_bank_median': 0.5}      # the bank is run as well when the warm fit's M lies above this quantile
ALL_FREE = replace(X.DEFAULT, stages=((),))


def run(folder, first, count, name):
    order, seeds = ORDERS[name], R.groups(first, count, count)[0]
    path = folder/f'{PREFIX}_{name}_{first:04d}.json'
    if path.exists():
        return
    cases = [T.make_case(seed) for seed in seeds]
    banks = [S.draw_starts(case.seed, STARTS) for case in cases]
    solves = lambda records: int(sum(r['solves'] for r in records))
    good = lambda record, quantile: record['passes'] and R.level(record) <= chi2.ppf(quantile, record['N'])
    last = {arm: [None]*len(cases) for arm in ARMS}
    spent = {arm: np.zeros(len(cases), int) for arm in ARMS}
    out = []
    for n in range(2, len(order)+1):
        pairs = np.array(order[:n])
        data = [case.measure(pairs) for case in cases]
        full = X.fit_many([(pairs, y, case.eta, bank) for case, y, bank in zip(cases, data, banks)])
        chosen = {'bank': [R.choose(records) for records in full]}
        cost = {'bank': [solves(records) for records in full]}
        triggered = {arm: [False]*len(cases) for arm in ARMS}
        for arm in ARMS[1:]:
            have = [k for k in range(len(cases)) if n > 2 and last[arm][k] is not None]
            fits = X.fit_many([(pairs, data[k], cases[k].eta, np.array(last[arm][k]['q'])[None]) for k in have], ALL_FREE) if have else []
            warm = dict(zip(have, (records[0] for records in fits)))
            chosen[arm], cost[arm] = [], []
            for k in range(len(cases)):
                if k not in warm:                                                  # two pairs, or no answer so far: the bank
                    chosen[arm].append(chosen['bank'][k]), cost[arm].append(cost['bank'][k])
                elif arm == 'warm_plus4_median':                                    # the warm fit and the first few bank starts, every step
                    few = full[k][:FEW]
                    best = R.choose([warm[k]]+few)
                    if best is not None and good(best, 0.5):
                        chosen[arm].append(best), cost[arm].append(warm[k]['solves']+solves(few))
                    else:
                        triggered[arm][k] = True
                        chosen[arm].append(R.choose(full[k]+[warm[k]])), cost[arm].append(warm[k]['solves']+cost['bank'][k])
                elif arm == 'warm' or (good(warm[k], QUANTILE.get(arm, 0.5)) and not (arm == 'bank_first_then_median' and n == 3)):
                    chosen[arm].append(R.choose([warm[k]])), cost[arm].append(warm[k]['solves'])
                else:
                    triggered[arm][k] = True
                    chosen[arm].append(R.choose(full[k]+[warm[k]])), cost[arm].append(warm[k]['solves']+cost['bank'][k])
        for arm in ARMS:
            last[arm] = chosen[arm]
            spent[arm] += np.array(cost[arm])
            for k, case in enumerate(cases):
                final = chosen[arm][k]
                out.append(dict(seed=case.seed, order=name, n=n, arm=arm, errors=R.scored(final, case.truth), passes=bool(final and final['passes']),
                                M=None if final is None else R.level(final), q=None if final is None else final['q'],
                                solves=int(cost[arm][k]), solves_so_far=int(spent[arm][k]), bank_also=bool(triggered[arm][k])))
        print(f'warm seeds {seeds[0]}-{seeds[-1]} {name} n={n}', flush=True)
    path.write_text(json.dumps(out))


def report(folder, name, first=None, count=None):
    """All shapes on disk, or the ``count`` seeds from ``first`` only (their report gets the first seed in its name)."""
    rows = [row for path in sorted(folder.glob(f'{PREFIX}_{name}_[0-9]*.json')) for row in json.loads(path.read_text())]
    if first is not None:
        rows = [row for row in rows if first <= row['seed'] < first+count]
    seeds, counts, out = sorted({row['seed'] for row in rows}), sorted({row['n'] for row in rows}), dict(order=name, pairs=ORDERS[name], steps={})
    at = {(row['seed'], row['n'], row['arm']): row for row in rows}
    out['shapes'] = len(seeds)
    for n in counts:
        entry = {}
        for arm in ARMS:
            own = [at[seed, n, arm] for seed in seeds]
            for key in ('area_error', 'image_error'):
                values = np.array([np.nan if row['errors'] is None else row['errors'][key] for row in own])
                entry[f'{arm}_{key}'] = dict(mean=float(np.nanmean(values)), median=float(np.nanmedian(values)), no_answer=int(np.isnan(values).sum()))
                if arm != 'bank':
                    base = np.array([np.nan if at[seed, n, 'bank']['errors'] is None else at[seed, n, 'bank']['errors'][key] for seed in seeds])
                    gap = values-base
                    gap = gap[~np.isnan(gap)]
                    draws = np.random.default_rng(20261226).choice(gap, (4000, len(gap))).mean(1)
                    entry[f'{arm}_minus_bank_{key}'] = dict(mean=float(gap.mean()), low=float(np.percentile(draws, 2.5)), high=float(np.percentile(draws, 97.5)),
                                                           worse_by_0p05=int((gap > 0.05).sum()), better_by_0p05=int((gap < -0.05).sum()))
            entry[f'{arm}_passes'] = int(sum(row['passes'] for row in own))
            entry[f'{arm}_solves_a_step'] = float(np.mean([row['solves'] for row in own]))
            entry[f'{arm}_solves_so_far'] = float(np.mean([row['solves_so_far'] for row in own]))
        for arm in ARMS[2:]:
            entry[f'{arm}_bank_also'] = int(sum(at[seed, n, arm]['bank_also'] for seed in seeds))
        out['steps'][n] = entry
    (folder/(f'{PREFIX}_{name}_report.json' if first is None else f'{PREFIX}_{name}_report_{first:04d}.json')).write_text(json.dumps(out, indent=1))
    return out


if __name__ == '__main__':
    part, folder = sys.argv[1], Path(sys.argv[2])
    if part == 'report':
        print(json.dumps(report(folder, sys.argv[3], *map(int, sys.argv[4:6])), indent=1))
    else:
        run(folder, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
