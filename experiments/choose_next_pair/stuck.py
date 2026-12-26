"""What frees a stuck search? Round 0, item 3 (plan.md). Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.stuck <run folder> <layout> <variant> [all]

A case counts as missed when the fit from the truth passes and lies lower in M than every end of the bank by more than 1
(``round0.report``). Each variant searches the missed cases of the layout's pools again, with one thing changed, and
counts the cases where an end now comes within 1 of the fit from the truth. With ``all`` it searches every case of the
pools instead, to see what the variant costs and whether it loses cases the baseline finds.

The fit from the truth is read here to count; no search reads it.
"""
import json
import sys
from dataclasses import replace
from pathlib import Path
from time import perf_counter

import numpy as np

from . import fitter as X
from . import poorer as P
from . import round0 as R
from . import scene as S
from . import table as T

ELLIPSE_NEXT = (X.CIRCLE_FIRST, tuple(range(5, S.NUMBERS-1)), ())      # circle, then the ellipse, then all
VARIANTS = ('baseline', 'starts_128', 'all_free', 'ellipse_next', 'low_frequency_first', 'two_low_first', 'restart_from_best')


def search(variant, pairs, cases, settings):
    """The ends of each case under the variant: a list of record lists."""
    jobs = lambda starts: [(pairs, c.measure(pairs), c.eta, s) for c, s in zip(cases, starts)]
    bank = [S.draw_starts(c.seed, 32) for c in cases]
    if variant == 'baseline':
        return X.fit_many(jobs(bank), settings)
    if variant == 'starts_128':
        return X.fit_many(jobs([S.draw_starts(c.seed, 128) for c in cases]), settings)
    if variant == 'all_free':
        return X.fit_many(jobs(bank), replace(settings, stages=((),)))
    if variant == 'ellipse_next':
        return X.fit_many(jobs(bank), replace(settings, stages=ELLIPSE_NEXT))
    if variant in ('low_frequency_first', 'two_low_first'):                # a ladder: the lowest frequencies, then all five from those ends
        low = (0,) if variant == 'low_frequency_first' else (0, 1)
        first = X.fit_many(jobs(bank), replace(settings, frequencies=low, fine=False, stages=(X.CIRCLE_FIRST,)))
        ends = [np.array([r['q'] for r in records]) for records in first]
        return X.fit_many(jobs(ends), settings)
    if variant == 'restart_from_best':                                     # the baseline, then 32 more starts around its best end
        first, more = X.fit_many(jobs(bank), settings), []
        for c, records in zip(cases, first):
            best = R.choose(records)
            generator = np.random.default_rng([20261226, 4, c.seed])
            centre = np.array(best['q']) if best else bank[0][0]
            spread = np.r_[np.full(S.NUMBERS-1, 0.004), 0.2]
            more.append(centre+spread*generator.standard_normal((32, S.NUMBERS)))
        second = X.fit_many(jobs(more), replace(settings, stages=((),)))
        return [a+b for a, b in zip(first, second)]
    raise ValueError(variant)


def main(run, layout, variant, everything=False):
    lowest = lambda records: min((R.level(r) for r in records if r['valid'] and r['M'] is not None), default=np.inf)
    if layout in R.LAYOUTS:
        rows = [row for path in sorted(run.glob(f'pools_{layout}_[0-9]*.json')) for row in json.loads(path.read_text())]
        before = {row['seed']: lowest(row['fits']) for row in rows}
        pairs, settings = np.array(R.LAYOUTS[layout]), X.DEFAULT
    else:                                                                  # a step of ``poorer``: fewer frequencies; its files keep the final state only
        rows = [row for path in sorted(run.glob(f'poorer_{layout}_[0-9]*.json')) for row in json.loads(path.read_text())]
        before = {row['seed']: lowest([row['final']] if row['final'] else []) for row in rows}
        pairs, settings = np.array(P.LAYOUTS[P.STEPS[layout][0]]), replace(X.DEFAULT, frequencies=P.STEPS[layout][1])
    missed = {row['seed'] for row in rows if row['from_truth']['passes'] and R.level(row['from_truth']) < before[row['seed']]-1.}
    own = [row for row in rows if everything or row['seed'] in missed]
    cases, started = [T.make_case(row['seed']) for row in own], perf_counter()
    found = search(variant, pairs, cases, settings)
    seconds, out = perf_counter()-started, []
    for row, case, records in zip(own, cases, found):
        errors = R.scored(R.choose(records), case.truth)
        out.append(dict(seed=row['seed'], was_missed=row['seed'] in missed, from_truth_M=R.level(row['from_truth']), baseline_lowest=before[row['seed']],
                        lowest=lowest(records), reached=bool(lowest(records) <= R.level(row['from_truth'])+1.), passing=sum(r['passes'] for r in records),
                        ends=len(records), solves=sum(r['solves'] for r in records), area_error=None if errors is None else errors['area_error']))
    summary = dict(layout=layout, variant=variant, cases=len(out), missed_before=sum(o['was_missed'] for o in out),
                   freed=sum(o['reached'] for o in out if o['was_missed']), lost=sum(not o['reached'] for o in out if not o['was_missed']),
                   cases_with_a_passing_end=sum(o['passing'] > 0 for o in out),
                   median_area_error=float(np.median([np.inf if o['area_error'] is None else o['area_error'] for o in out])),
                   solves_a_case=float(np.mean([o['solves'] for o in out])), seconds=seconds, device=X.DEFAULT.device)
    (run/f'stuck_{layout}_{variant}{"_all" if everything else ""}.json').write_text(json.dumps(dict(summary=summary, cases=out), indent=1))
    print(json.dumps(summary))


if __name__ == '__main__':
    main(Path(sys.argv[1]), sys.argv[2], sys.argv[3], len(sys.argv) > 4 and sys.argv[4] == 'all')
