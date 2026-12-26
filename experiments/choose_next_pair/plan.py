"""A rule that plans by refits: the ceiling's method with stand-in truths, no truth read. Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.plan run    <run folder> <first seed> <seeds> <name>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.plan report <run folder> <name>

Asked by investigator-pairs (26 December 2026, 04:55 UTC): the linear criteria do not rank the candidates, the refits of
``expected`` do. So do what the ceiling does without the truth. For each candidate pair: simulate its data from a
stand-in truth plus noise, keep the start pairs' measured data as they are, refit from the fitted state (one warm
start, all numbers free), and score the refit against the stand-in. Pick the candidate with the lowest mean score.

Two choices of stand-in truths:

- ``fitted``: the fitted state alone, ``FITTED_DRAWS`` noise draws (the request as worded). Its weak point: when the
  stand-in is the fitted state itself the answer is already right, and a pair that says nothing moves it least.
- ``valley``: the fitted state and the states of its valley that still fit the start data (``valley.trace_many``:
  half-way to each end and each end, both ways along four directions; 17 at most), one noise draw each. A pair then
  scores well when it tells those states apart.

``report`` scores each variant's pick on the table of ``expected`` (the real truth, fresh noise), beside the fixed
pair and the ceiling. A shape whose fitted state does not pass has no valley; the rule then takes the untuned pair.
"""
import json
import sys
from dataclasses import replace
from pathlib import Path
from time import perf_counter

import numpy as np

from . import expected as EX
from . import fitter as X
from . import round0 as R
from . import scene as S
from . import score as E
from . import table as T
from . import valley as V

FITTED_DRAWS = 4
VARIANTS = ('fitted', 'valley')
GROUP = 4


def run(folder, first, count, name):
    layout, settings, answers = EX._setting(folder, name)
    if settings.frequencies is not None:
        raise ValueError('The plan is written for all five frequencies.')
    own, start, warm, model = R.candidates(layout), np.array(layout), replace(settings, stages=((),)), X.model_of(settings)
    for seeds in R.groups(first, count, GROUP):
        path = folder/f'plan_{name}_{seeds[0]:04d}.json'
        if path.exists():
            continue
        cases, started = [T.make_case(seed) for seed in seeds], perf_counter()
        fitted = [answers[case.seed] for case in cases]
        have = [k for k, now in enumerate(fitted) if now is not None and now['passes']]
        valleys = V.trace_many([(start, cases[k].measure(start), cases[k].eta, np.array(fitted[k]['q'])) for k in have], settings)
        jobs, keys, out = [], [], {case.seed: dict(seed=case.seed, layout=name, candidates=own, planned=False) for case in cases}
        for k, valley in zip(have, valleys):
            case, q = cases[k], np.array(fitted[k]['q'])
            stand = dict(fitted=[q]*FITTED_DRAWS, valley=[q]+[np.array(entry['q']) for entry in valley['inside']])
            generator = np.random.default_rng([20261226, 6, case.seed])               # the plan's own noise, not the case's
            out[case.seed].update(planned=True, stand_ins={v: len(states) for v, states in stand.items()}, valley_solves=valley['solves'])
            for variant, states in stand.items():
                tables = model.predict(np.array(states))                             # (stand-in, frequency, 72, 72)
                for c, extra in enumerate(own):
                    pairs = np.array(layout+(extra,))
                    measured = case.measure(pairs)
                    for b, state in enumerate(states):
                        y = measured.copy()
                        draw = generator.standard_normal((len(y), 2))
                        y[:, -1] = tables[b][:, extra[0], extra[1]]+case.eta*(draw[:, 0]+1j*draw[:, 1])
                        jobs.append((pairs, y, case.eta, q[None]))
                        keys.append((case.seed, variant, c, state))
        fits = X.fit_many(jobs, warm) if jobs else []
        scores = {}
        for (seed, variant, c, state), records in zip(keys, fits):
            record = records[0]
            errors = E.errors(S.state(np.array(record['q'])), S.state(state)) if record['valid'] else None
            entry = scores.setdefault((seed, variant), dict(area=[[] for _ in own], image=[[] for _ in own], solves=0))
            entry['area'][c].append(np.nan if errors is None else errors['area_error'])
            entry['image'][c].append(np.nan if errors is None else errors['image_error'])
            entry['solves'] += record['solves']
        for (seed, variant), entry in scores.items():
            out[seed][variant] = dict(area_error=[float(np.nanmean(v)) for v in entry['area']], image_error=[float(np.nanmean(v)) for v in entry['image']],
                                      solves=int(entry['solves']))
        print(f'plan seeds {seeds} {name}: {perf_counter()-started:.1f} s for {len(jobs)} warm fits', flush=True)
        path.write_text(json.dumps(list(out.values())))


def report(folder, name):
    from scipy.stats import spearmanr
    plans = {row['seed']: row for path in sorted(folder.glob(f'plan_{name}_[0-9]*.json')) for row in json.loads(path.read_text())}
    rows = [row for path in sorted(folder.glob(f'expected_{name}_[0-9]*.json')) for row in json.loads(path.read_text()) if row['seed'] in plans]
    own = [tuple(pair) for pair in rows[0]['candidates']]
    untuned = own.index(tuple(EX.UNTUNED.get(name, R.UNTUNED)))
    out = dict(layout=name, shapes=len(rows), planned=sum(plans[row['seed']]['planned'] for row in rows))
    shapes = np.arange(len(rows))
    for key in EX.KEYS:
        mean = np.array([np.nanmean(EX._errors(row, key), 1) for row in rows])                       # the real table: shape, candidate
        arms = dict(untuned_pair=mean[:, untuned], best_single_pair_of_all_shapes=mean[:, np.argmin(mean.sum(0))], average_candidate=mean.mean(1),
                    flattered_best_of_the_shape=mean.min(1))
        ranks = {}
        for variant in VARIANTS:
            picks, agree = [], []
            for row in rows:
                plan = plans[row['seed']]
                if plan['planned']:
                    score = np.array(plan[variant][key])
                    picks.append(int(np.nanargmin(score)))
                    agree.append(spearmanr(score, mean[len(picks)-1], nan_policy='omit')[0])
                else:
                    picks.append(untuned)
            arms[f'plan_{variant}'] = mean[shapes, np.array(picks)]
            ranks[variant] = dict(mean_rank_correlation_with_the_real_table=float(np.mean(agree)), picks=[own[n] for n in picks])
        table = {arm: EX._interval(values) | dict(median=float(np.median(values))) for arm, values in arms.items()}
        gaps = {f'plan_{variant}_minus_{other}': EX._interval(arms[f'plan_{variant}']-arms[other])
                for variant in VARIANTS for other in ('untuned_pair', 'best_single_pair_of_all_shapes', 'average_candidate')}
        out[key] = dict(arms=table, gaps=gaps, ranks=ranks)
    out['solves_a_shape'] = {variant: float(np.mean([plans[row['seed']][variant]['solves'] for row in rows if plans[row['seed']]['planned']])) for variant in VARIANTS}
    (folder/f'plan_{name}_report.json').write_text(json.dumps(out, indent=1))
    return out


if __name__ == '__main__':
    part, folder = sys.argv[1], Path(sys.argv[2])
    if part == 'report':
        print(json.dumps(report(folder, sys.argv[3]), indent=1))
    else:
        run(folder, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
