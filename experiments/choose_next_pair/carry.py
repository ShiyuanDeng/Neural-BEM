"""Does a smaller bank with the carried answer do what 32 starts do at every step? Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.carry run    <run folder> <first seed> <seeds> <order>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.carry report <run folder> <order> [<first seed> <seeds>]
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.carry timing <run folder> <first seed> <seeds> <order>

Asked for the confirmation's freeze (26 December 2026, 06:10 UTC): ``starts.py`` read from saved pools that 16 starts
give the answer of 32 at two and three pairs, without a carried answer and on the shapes the bank was first tried on.
This is the direct check over a sequence, on other shapes. Pairs are opened in a fixed order from ``FIRST`` pairs on.
At each step every arm chooses, by the usual data-only rule, among the ends of the first k bank starts and, if it
carries, one fit from its own last answer with all numbers free. An arm is (k at the first fit, k later, carry).
The 32 bank fits of a step are run once and shared, so the arms differ in nothing else. Cost is counted in solves.
Output: ``carry_<order>_<first>.json`` a group, ``carry_<order>_report[_<first>].json``. Scores read the truth.
"""
import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

from . import expected as C
from . import fitter as X
from . import round0 as R
from . import scene as S
from . import score as E
from . import table as T
from . import warm as W

FIRST = 3
ARMS = {                                          # starts at the first fit, starts at each later fit, carry the last answer
    'bank32': (32, 32, False),
    'bank32_carry': (32, 32, True),
    'first32_then16_carry': (32, 16, True),
    'bank16_carry': (16, 16, True),
    'first32_then8_carry': (32, 8, True),
    'bank8_carry': (8, 8, True),
    'first32_then4_carry': (32, 4, True),
    'first32_then_carry_only': (32, 0, True),
}
SAME = 0.05                                       # image distance under which two answers count as the same
WORST = 3.0                                       # error written for a shape without a valid end
ALL_FREE = replace(X.DEFAULT, stages=((),))


def run(folder, first, count, name):
    order, seeds = W.ORDERS[name], R.groups(first, count, count)[0]
    path = folder/f'carry_{name}_{first:04d}.json'
    if path.exists():
        return
    cases = [T.make_case(seed) for seed in seeds]
    banks = [S.draw_starts(case.seed, 32) for case in cases]
    solves = lambda records: int(sum(r['solves'] for r in records))
    last = {arm: [None]*len(cases) for arm in ARMS}
    spent = {arm: np.zeros(len(cases), int) for arm in ARMS}
    out = []
    for n in range(FIRST, len(order)+1):
        pairs = np.array(order[:n])
        data = [case.measure(pairs) for case in cases]
        full = X.fit_many([(pairs, y, case.eta, bank) for case, y, bank in zip(cases, data, banks)])
        keys = [(arm, k) for arm, (_, _, carries) in ARMS.items() if carries for k in range(len(cases)) if last[arm][k] is not None]
        fits = X.fit_many([(pairs, data[k], cases[k].eta, np.array(last[arm][k]['q'])[None]) for arm, k in keys], ALL_FREE) if keys else []
        warm = {key: records[0] for key, records in zip(keys, fits)}
        for arm, (at_first, later, _) in ARMS.items():
            for k, case in enumerate(cases):
                pool = full[k][:at_first if n == FIRST else later]+([warm[arm, k]] if (arm, k) in warm else [])
                final = R.choose(pool)
                last[arm][k] = final
                spent[arm][k] += solves(pool)
                out.append(dict(seed=case.seed, order=name, n=n, arm=arm, errors=R.scored(final, case.truth), passes=bool(final and final['passes']),
                                M=None if final is None else R.level(final), q=None if final is None else final['q'],
                                from_the_carried_answer=bool(final is not None and (arm, k) in warm and final is warm[arm, k]),
                                solves=solves(pool), solves_so_far=int(spent[arm][k])))
        print(f'carry seeds {seeds[0]}-{seeds[-1]} {name} n={n}', flush=True)
    path.write_text(json.dumps(out))


def report(folder, name, first=None, count=None):
    rows = [row for path in sorted(folder.glob(f'carry_{name}_[0-9]*.json')) for row in json.loads(path.read_text())]
    if first is not None:
        rows = [row for row in rows if first <= row['seed'] < first+count]
    seeds = sorted({row['seed'] for row in rows})
    find = {(row['seed'], row['n'], row['arm']): row for row in rows}
    error = lambda row, key: WORST if row['errors'] is None else row['errors'][key]
    out = dict(order=name, shapes=len(seeds), first_seed=seeds[0], last_seed=seeds[-1], steps={})
    for n in sorted({row['n'] for row in rows}):
        entry = {}
        for arm in ARMS:
            mine, base = [find[seed, n, arm] for seed in seeds], [find[seed, n, 'bank32'] for seed in seeds]
            area, image = (np.array([error(row, key) for row in mine]) for key in C.KEYS)
            same = [a['q'] is not None and b['q'] is not None and E.image_distance(S.state(np.array(a['q'])), S.state(np.array(b['q']))) < SAME for a, b in zip(mine, base)]
            entry[arm] = dict(area_error=dict(C._interval(area), median=float(np.median(area))), image_error=dict(C._interval(image), median=float(np.median(image))),
                              area_error_minus_bank32=C._interval(area-np.array([error(row, 'area_error') for row in base])),
                              image_error_minus_bank32=C._interval(image-np.array([error(row, 'image_error') for row in base])),
                              passes=int(sum(row['passes'] for row in mine)), same_answer_as_bank32=int(sum(same)),
                              chosen_from_the_carried_answer=int(sum(row['from_the_carried_answer'] for row in mine)),
                              solves_so_far=float(np.mean([row['solves_so_far'] for row in mine])))
        out['steps'][str(n)] = entry
    (folder/(f'carry_{name}_report.json' if first is None else f'carry_{name}_report_{first:04d}.json')).write_text(json.dumps(out, indent=1))
    return out


def timing(folder, first, count, name, pairs_open=5):
    """Seconds a shape for one refit with ``pairs_open`` pairs: 32 starts, and 16, 8 or 4 with the carried answer.

    Take it alone on the card. The carried answer is the 32-start answer of the step before. ``carry_timing.json``.
    """
    from time import perf_counter
    order, seeds = W.ORDERS[name], R.groups(first, count, count)[0]
    cases = [T.make_case(seed) for seed in seeds]
    banks = [S.draw_starts(case.seed, 32) for case in cases]
    before, pairs = np.array(order[:pairs_open-1]), np.array(order[:pairs_open])
    last = [R.choose(records) for records in X.fit_many([(before, case.measure(before), case.eta, bank) for case, bank in zip(cases, banks)])]
    data = [case.measure(pairs) for case in cases]
    out = dict(order=name, shapes=len(cases), pairs=pairs_open, device=str(X.model_of(X.DEFAULT).device) if hasattr(X.model_of(X.DEFAULT), 'device') else None, arms={})
    for label, k, carries in (('bank32', 32, False), ('bank16_carry', 16, True), ('bank8_carry', 8, True), ('bank4_carry', 4, True)):
        best = np.inf
        for _ in range(3):                                                           # the best of three, the first warms up
            started = perf_counter()
            fits = X.fit_many([(pairs, y, case.eta, bank[:k]) for case, y, bank in zip(cases, data, banks)])
            warm = X.fit_many([(pairs, y, case.eta, np.array(now['q'])[None]) for case, y, now in zip(cases, data, last) if now is not None], ALL_FREE) if carries else []
            best = min(best, perf_counter()-started)
        solves = sum(r['solves'] for records in fits+warm for r in records)
        out['arms'][label] = dict(seconds_a_shape=best/len(cases), solves_a_shape=solves/len(cases))
    (folder/'carry_timing.json').write_text(json.dumps(out, indent=1))
    return out


if __name__ == '__main__':
    part, folder = sys.argv[1], Path(sys.argv[2])
    if part == 'timing':
        out = timing(folder, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
        print({arm: (round(v['seconds_a_shape'], 3), round(v['solves_a_shape'])) for arm, v in out['arms'].items()})
        sys.exit()
    if part == 'report':
        out = report(folder, sys.argv[3], *(int(v) for v in sys.argv[4:6]))
        print(out['shapes'], 'shapes', out['first_seed'], 'to', out['last_seed'])
        for n, entry in out['steps'].items():
            for arm, e in entry.items():
                g = e['area_error_minus_bank32']
                print(f"  n={n} {arm:24s} area {e['area_error']['mean']:.3f} (median {e['area_error']['median']:.3f}) gap {g['mean']:+.3f} [{g['low']:+.3f}, {g['high']:+.3f}] "
                      f"image {e['image_error']['mean']:.3f} | passes {e['passes']} same {e['same_answer_as_bank32']} carried {e['chosen_from_the_carried_answer']} | solves {e['solves_so_far']:.0f}")
    else:
        run(folder, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
