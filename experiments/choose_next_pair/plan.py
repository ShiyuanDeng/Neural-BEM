"""A rule that plans by refits: the ceiling's method with stand-in truths, no truth read. Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.plan run    <run folder> <first seed> <seeds> <name>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.plan posterior <run folder> <first seed> <seeds> <name>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.plan report <run folder> <name>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.plan report_log <run folder> <name>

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

A third choice, added after both failed (06:15 UTC), with its own part ``posterior`` and its own files:

- ``posterior``: the valley's states are the far ends of what still fits, not typical states. Here the stand-ins are
  drawn from the data instead: the start data plus fresh noise, refitted from the fitted state (randomised maximum
  likelihood; for a linear model these are draws of the posterior). ``POSTERIOR_DRAWS`` stand-ins, one noise draw each.
  The pick is then the pair with the lowest expected error over what the data so far allow: the best a rule without
  the truth can aim at.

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


POSTERIOR_DRAWS = 16


def posterior(folder, first, count, name):
    """The plan with stand-ins drawn from the data. Files ``plan_posterior_<name>_<seed>.json``."""
    layout, settings, answers = EX._setting(folder, name)
    if settings.frequencies is not None:
        raise ValueError('The plan is written for all five frequencies.')
    own, start, warm, model = R.candidates(layout), np.array(layout), replace(settings, stages=((),)), X.model_of(settings)
    for seeds in R.groups(first, count, GROUP):
        path = folder/f'plan_posterior_{name}_{seeds[0]:04d}.json'
        if path.exists():
            continue
        cases, started = [T.make_case(seed) for seed in seeds], perf_counter()
        fitted = [answers[case.seed] for case in cases]
        have = [k for k, now in enumerate(fitted) if now is not None and now['passes']]
        generators = {k: np.random.default_rng([20261226, 7, cases[k].seed]) for k in have}        # the plan's own noise, not the case's
        again = []
        for k in have:
            y = cases[k].measure(start)
            for _ in range(POSTERIOR_DRAWS):
                draw = generators[k].standard_normal(y.shape+(2,))
                again.append((start, y+cases[k].eta*(draw[..., 0]+1j*draw[..., 1]), cases[k].eta, np.array(fitted[k]['q'])[None]))
        drawn = X.fit_many(again, warm) if again else []
        jobs, keys, out = [], [], {case.seed: dict(seed=case.seed, layout=name, candidates=own, planned=False) for case in cases}
        for place, k in enumerate(have):
            case, q = cases[k], np.array(fitted[k]['q'])
            records = [records[0] for records in drawn[place*POSTERIOR_DRAWS:(place+1)*POSTERIOR_DRAWS]]
            states = [np.array(record['q']) for record in records if record['valid']]
            if not states:
                continue
            here, truth = S.state(q), case.truth
            away = [E.errors(S.state(state), here) for state in states]
            out[case.seed].update(planned=True, stand_ins=len(states), draw_solves=int(sum(record['solves'] for record in records)),
                                  stand_ins_from_the_fitted_state=dict(area_error=float(np.mean([e['area_error'] for e in away])), image_error=float(np.mean([e['image_error'] for e in away]))),
                                  truth_from_the_fitted_state={key: float(E.errors(here, truth)[key]) for key in EX.KEYS})
            tables = model.predict(np.array(states))
            for c, extra in enumerate(own):
                pairs = np.array(layout+(extra,))
                measured = case.measure(pairs)
                for b, state in enumerate(states):
                    y = measured.copy()
                    draw = generators[k].standard_normal((len(y), 2))
                    y[:, -1] = tables[b][:, extra[0], extra[1]]+case.eta*(draw[:, 0]+1j*draw[:, 1])
                    jobs.append((pairs, y, case.eta, q[None]))
                    keys.append((case.seed, c, b))
            out[case.seed]['states'] = [state.tolist() for state in states]
        fits = X.fit_many(jobs, warm) if jobs else []
        scores = {}
        for (seed, c, b), records in zip(keys, fits):
            record = records[0]
            errors = E.errors(S.state(np.array(record['q'])), S.state(np.array(out[seed]['states'][b]))) if record['valid'] else None
            entry = scores.setdefault(seed, dict(area=[[] for _ in own], image=[[] for _ in own], solves=0))
            entry['area'][c].append(np.nan if errors is None else errors['area_error'])
            entry['image'][c].append(np.nan if errors is None else errors['image_error'])
            entry['solves'] += record['solves']
        for seed, entry in scores.items():
            out[seed]['posterior'] = dict(area_error=[float(np.nanmean(v)) for v in entry['area']], image_error=[float(np.nanmean(v)) for v in entry['image']],
                                          each_stand_in=dict(area_error=[[float(x) for x in v] for v in entry['area']]),
                                          solves=int(entry['solves'])+out[seed]['draw_solves'])
        print(f'plan posterior seeds {seeds} {name}: {perf_counter()-started:.1f} s for {len(jobs)} warm fits', flush=True)
        path.write_text(json.dumps(list(out.values())))


def report(folder, name):
    from scipy.stats import spearmanr
    plans = {row['seed']: row for path in sorted(folder.glob(f'plan_{name}_[0-9]*.json')) for row in json.loads(path.read_text())}
    drawn = {row['seed']: row for path in sorted(folder.glob(f'plan_posterior_{name}_[0-9]*.json')) for row in json.loads(path.read_text())}
    variants = VARIANTS+(('posterior',) if drawn and all(seed in drawn for seed in plans) else ())
    for seed, row in drawn.items():
        if seed in plans and row['planned']:
            plans[seed]['posterior'] = row['posterior']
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
        for variant in variants:
            picks, agree = [], []
            for row in rows:
                plan = plans[row['seed']]
                if plan['planned'] and variant in plan:
                    score = np.array(plan[variant][key])
                    picks.append(int(np.nanargmin(score)))
                    agree.append(spearmanr(score, mean[len(picks)-1], nan_policy='omit')[0])
                else:
                    picks.append(untuned)
            arms[f'plan_{variant}'] = mean[shapes, np.array(picks)]
            ranks[variant] = dict(mean_rank_correlation_with_the_real_table=float(np.mean(agree)), picks=[own[n] for n in picks])
        table = {arm: EX._interval(values) | dict(median=float(np.median(values))) for arm, values in arms.items()}
        gaps = {f'plan_{variant}_minus_{other}': EX._interval(arms[f'plan_{variant}']-arms[other])
                for variant in variants for other in ('untuned_pair', 'best_single_pair_of_all_shapes', 'average_candidate')}
        out[key] = dict(arms=table, gaps=gaps, ranks=ranks)
    out['solves_a_shape'] = {variant: float(np.mean([plans[row['seed']][variant]['solves'] for row in rows if plans[row['seed']]['planned'] and variant in plans[row['seed']]])) for variant in variants}
    if 'posterior' in variants:
        both = [drawn[row['seed']] for row in rows if drawn[row['seed']]['planned']]
        out['posterior_draws'] = dict(shapes=len(both), stand_ins=float(np.mean([row['stand_ins'] for row in both])),
                                      stand_ins_from_the_fitted_state={key: float(np.mean([row['stand_ins_from_the_fitted_state'][key] for row in both])) for key in EX.KEYS},
                                      truth_from_the_fitted_state={key: float(np.mean([row['truth_from_the_fitted_state'][key] for row in both])) for key in EX.KEYS})
    (folder/f'plan_{name}_report.json').write_text(json.dumps(out, indent=1))
    return out


def _ratio(logs):
    """Geometric-mean ratio and its 95% interval from 4000 resamples of the shapes."""
    logs = np.asarray(logs, float)
    draws = np.random.default_rng(20261226).choice(logs, (4000, len(logs))).mean(1)
    return dict(mean=float(np.exp(logs.mean())), low=float(np.exp(np.percentile(draws, 2.5))), high=float(np.exp(np.percentile(draws, 97.5))))


def report_log(folder, name):
    """Every variant's pick on the log scale, for all shapes that have it: ``plan_<name>_report_log.json``.

    Ratios are geometric means over shapes of the pick's mean error on the real table, so one heavy shape does not
    decide. The rank correlations are of the variant's scores with the real table of the shape, whole and after the
    mean of the other shapes is taken off (the shape's own part, see ``shares.py``).
    """
    from scipy.stats import spearmanr
    table = {row['seed']: row for path in sorted(folder.glob(f'expected_{name}_[0-9]*.json')) for row in json.loads(path.read_text())}
    sources = dict(fitted={}, valley={}, posterior={})
    for path in sorted(folder.glob(f'plan_{name}_[0-9]*.json')):
        for row in json.loads(path.read_text()):
            if row['planned']:
                sources['fitted'][row['seed']] = sources['valley'][row['seed']] = row
    for path in sorted(folder.glob(f'plan_posterior_{name}_[0-9]*.json')):
        for row in json.loads(path.read_text()):
            if row['planned']:
                sources['posterior'][row['seed']] = row
    seeds = sorted(table)
    own = [tuple(pair) for pair in table[seeds[0]]['candidates']]
    untuned = own.index(tuple(EX.UNTUNED.get(name, R.UNTUNED)))
    errors = np.array([EX._errors(table[seed], 'area_error') for seed in seeds], float)
    errors = np.where(np.isnan(errors), np.nanmean(errors, 2, keepdims=True), errors)
    cell, place = np.log(errors.mean(2)), {seed: k for k, seed in enumerate(seeds)}                # shape, candidate
    out = dict(layout=name, fixed_pair=list(own[untuned]), shapes_in_the_table=len(seeds))
    for variant, rows in sources.items():
        have = [seed for seed in seeds if seed in rows]
        if not have:
            continue
        at = np.array([place[seed] for seed in have])
        picks = np.array([int(np.nanargmin(rows[seed][variant]['area_error'])) for seed in have])
        pick, fixed, average = cell[at, picks], cell[at, untuned], np.log(errors[at].mean((1, 2)))
        whole, part = [], []
        for seed, k in zip(have, at):
            score = np.array(rows[seed][variant]['area_error'])
            others = (cell.sum(0)-cell[k])/(len(seeds)-1)
            whole.append(spearmanr(score, cell[k], nan_policy='omit')[0]), part.append(spearmanr(score, cell[k]-others, nan_policy='omit')[0])
        out[variant] = dict(shapes=len(have), pick_over_fixed_pair=_ratio(pick-fixed), pick_over_average_pair=_ratio(pick-average),
                            best_of_the_shape_on_the_same_draws_over_fixed_pair=_ratio(cell[at].min(1)-fixed), pick_lower_than_fixed_pair_in=int((pick < fixed).sum()),
                            mean_area_error=dict(pick=EX._interval(np.exp(pick)), fixed_pair=EX._interval(np.exp(fixed)), average_candidate=EX._interval(errors[at].mean((1, 2))),
                                                 pick_minus_fixed_pair=EX._interval(np.exp(pick)-np.exp(fixed))),
                            rank_correlation=dict(whole_table=float(np.mean(whole)), the_shapes_own_part=float(np.mean(part))),
                            solves_a_shape=float(np.mean([rows[seed][variant]['solves'] for seed in have])))
    (folder/f'plan_{name}_report_log.json').write_text(json.dumps(out, indent=1))
    return out


if __name__ == '__main__':
    part, folder = sys.argv[1], Path(sys.argv[2])
    if part == 'report':
        print(json.dumps(report(folder, sys.argv[3]), indent=1))
    elif part == 'report_log':
        for variant, entry in report_log(folder, sys.argv[3]).items():
            if isinstance(entry, dict):
                a, b, c = entry['pick_over_fixed_pair'], entry['pick_over_average_pair'], entry['mean_area_error']
                print(f"{variant:10s} {entry['shapes']} shapes: over fixed {a['mean']-1:+.0%} [{a['low']-1:+.0%}, {a['high']-1:+.0%}], over average {b['mean']-1:+.0%} [{b['low']-1:+.0%}, {b['high']-1:+.0%}]; "
                      f"mean {c['pick']['mean']:.3f} against {c['fixed_pair']['mean']:.3f} (gap {c['pick_minus_fixed_pair']['mean']:+.3f} [{c['pick_minus_fixed_pair']['low']:+.3f}, {c['pick_minus_fixed_pair']['high']:+.3f}]), "
                      f"average {c['average_candidate']['mean']:.3f}; rank {entry['rank_correlation']['whole_table']:+.2f}, own part {entry['rank_correlation']['the_shapes_own_part']:+.2f}; lower in {entry['pick_lower_than_fixed_pair_in']}")
    elif part == 'posterior':
        posterior(folder, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    else:
        run(folder, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
