"""The fair ceiling: what the best possible NEXT pair is worth on average over its own noise. Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.expected run    <run folder> <first seed> <seeds> <draws> <name>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.expected refine <run folder> <first seed> <seeds> <more draws> <name>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.expected report <run folder> <name>

``name`` is a start layout of ``round0`` (all five frequencies; its ``pools`` must exist) or a step of ``poorer`` (a
layout with fewer frequencies; its ``poorer`` files must exist).

``round0 ceiling`` scores each candidate on one noise draw, so its best candidate is the lowest of 137 noisy outcomes, and
``round0 honest`` showed that this pick is an average pair on new noise. Here the data a rule has seen stay as they are
(the start pairs keep the case's noise) and only the added pair's noise is drawn anew, ``draws`` times a candidate:
draw k is the clean value plus eta times ``table.unit_noise(seed + 10000 k)`` at that pair.

Each refit has two starts: the fit family's cut of the truth, and the answer of the start layout (from ``pools``, chosen
without the truth). For a step of ``poorer`` the other separate minima of the start's pool are starts too (4 at most),
so that a rival state stays in the pool until the data refuse it. The final state is chosen from the data alone (``round0.choose``). So this is a ceiling: it reads the
truth for one start and for the score, and no rule may use it.

The best pair of a shape, chosen on three draws, is chosen with noise and so scores worse than the true best would;
chosen and scored on the same draws it scores better. ``refine`` narrows that: the best 12 candidates of each shape get
more draws; the pair is chosen on the first draws and half of the new ones and scored on the other half.

``report`` compares, each scored on draws it was not chosen on:
- the best candidate of a shape (chosen on half of the draws, scored on the other half, both ways);
- the best single pair for all shapes (chosen on the other shapes);
- the average candidate, the untuned pair (48,50), and a close pair aimed at the FITTED centre (no truth).
"""
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np

from dataclasses import replace

from . import fitter as X
from . import poorer as P
from . import round0 as R
from . import scene as S
from . import table as T

GROUP = 4
KEYS = ('area_error', 'image_error')
MOST_RIVALS = 4                                   # other minima of the start's pool that are given as starts too
TOP = 12                                          # candidates of a shape that get more draws in ``refine``
UNTUNED = {'kept4_5': (30, 32)}                   # the untuned pair of a setting: the next of the fixed order; (48,50) otherwise


def _setting(folder, name):
    """The start layout, the settings, and the start layout's answer of each seed (chosen without the truth)."""
    read = lambda pattern: [row for path in sorted(folder.glob(pattern)) for row in json.loads(path.read_text())]
    if name in R.LAYOUTS:
        return R.LAYOUTS[name], X.DEFAULT, {row['seed']: R.choose(row['fits']) for row in read(f'pools_{name}_[0-9]*.json')}
    layout, frequencies = P.STEPS[name]
    answers = {}
    for row in read(f'poorer_{name}_[0-9]*.json'):                              # the final state, and the pool's other separate minima as further starts
        answers[row['seed']] = None if row['final'] is None else dict(row['final'], rivals=[other['q'] for other in row['others'][:MOST_RIVALS]])
    return P.LAYOUTS[layout], replace(X.DEFAULT, frequencies=frequencies), answers


def _score(cases, chosen, numbers, layout, settings, answers, name):
    """Refit each case with each of its ``chosen`` candidates added, once for each noise draw of ``numbers``."""
    jobs, out = [], []
    for case, own in zip(cases, chosen):
        now = answers[case.seed]
        starts = np.array([S.numbers(case.truth)]+([] if now is None else [now['q']]+now.get('rivals', [])))
        noise = [T.unit_noise(case.seed+10000*k) for k in numbers]
        for extra in own:
            pairs = np.array(layout+(tuple(extra),))
            for draw in noise:
                y = case.measure(pairs).copy()
                y[:, -1] = case.clean[:, extra[0], extra[1]]+case.eta*draw[:, extra[0], extra[1]]
                jobs.append((pairs, y, case.eta, starts))
        out.append(dict(seed=case.seed, layout=name, candidates=own, draws=len(numbers), draw_numbers=list(numbers), now=R.scored(now, case.truth),
                        fitted_centre=None if now is None else now['q'][:2], true_centre=S.numbers(case.truth)[:2].tolist()))
    fits = iter(X.fit_many(jobs, settings))
    for entry, case, own in zip(out, cases, chosen):
        finals = [[R.choose(next(fits)) for _ in numbers] for _ in own]
        errors = [[R.scored(final, case.truth) for final in row] for row in finals]
        for key in KEYS:
            entry[key] = [[None if e is None else e[key] for e in row] for row in errors]
        entry['passes'] = [[bool(final and final['passes']) for final in row] for row in finals]
        entry['from_truth_chosen'] = [[bool(final and final['start'] == 0) for final in row] for row in finals]
    return out, len(jobs)


def run(folder, first, count, draws, name):
    layout, settings, answers = _setting(folder, name)
    own = R.candidates(layout)
    for seeds in R.groups(first, count, GROUP):
        path = folder/f'expected_{name}_{seeds[0]:04d}.json'
        if path.exists():
            continue
        cases, started = [T.make_case(seed) for seed in seeds], perf_counter()
        out, jobs = _score(cases, [own]*len(cases), range(1, draws+1), layout, settings, answers, name)
        print(f'expected seeds {seeds} {name}: {perf_counter()-started:.1f} s for {jobs} jobs', flush=True)
        path.write_text(json.dumps(out))


def _errors(entry, key):
    return np.array([[np.nan if v is None else v for v in row] for row in entry[key]], float)


def refine(folder, first, count, more, name):
    """More draws for the best candidates of each shape, so that the best pair of a shape is named with little noise.

    The ``TOP`` candidates by mean area error of the first draws, and the same by image error, get ``more`` further draws."""
    layout, settings, answers = _setting(folder, name)
    rows = {row['seed']: row for path in sorted(folder.glob(f'expected_{name}_[0-9]*.json')) for row in json.loads(path.read_text())}
    for seeds in R.groups(first, count, 16):
        path = folder/f'refined_{name}_{seeds[0]:04d}.json'
        if path.exists() or not all(seed in rows for seed in seeds):
            continue
        cases, chosen, started = [T.make_case(seed) for seed in seeds], [], perf_counter()
        for seed in seeds:
            top = {int(n) for key in KEYS for n in np.argsort(np.nanmean(_errors(rows[seed], key), 1))[:TOP]}
            chosen.append([rows[seed]['candidates'][n] for n in sorted(top)])
        draws = rows[seeds[0]]['draws']
        out, jobs = _score(cases, chosen, range(draws+1, draws+more+1), layout, settings, answers, name)
        print(f'refined seeds {seeds} {name}: {perf_counter()-started:.1f} s for {jobs} jobs', flush=True)
        path.write_text(json.dumps(out))


def _interval(values):
    """Mean and a 95% interval of the mean from 4000 resamples of the shapes."""
    values = np.asarray(values, float)
    draws = np.random.default_rng(20261226).choice(values, (4000, len(values))).mean(1)
    return dict(mean=float(values.mean()), low=float(np.percentile(draws, 2.5)), high=float(np.percentile(draws, 97.5)))


def _direction(pair):
    return np.angle(np.exp(1j*S.angle(np.array(pair))).sum())


def _aimed(own, centre, width):
    """The candidate ``width`` grid steps wide whose middle lies nearest to the direction of the centre."""
    close = [n for n, pair in enumerate(own) if S.separation(pair)[0] == width]
    toward = np.arctan2(centre[1], centre[0])
    return min(close, key=lambda n: abs(np.angle(np.exp(1j*(_direction(own[n])-toward)))))


def report(folder, name):
    rows = [row for path in sorted(folder.glob(f'expected_{name}_[0-9]*.json')) for row in json.loads(path.read_text())]
    own, draws = [tuple(pair) for pair in rows[0]['candidates']], rows[0]['draws']
    half, width = draws//2, S.separation(np.array(own))
    untuned = UNTUNED.get(name, R.UNTUNED)
    out = dict(layout=name, shapes=len(rows), candidates=len(own), draws=draws, untuned_pair=untuned)
    for key in KEYS:
        e = np.array([_errors(entry, key) for entry in rows])                                              # shape, candidate, draw
        mean = np.nanmean(e, 2)
        first, second = np.nanmean(e[:, :, :half], 2), np.nanmean(e[:, :, half:], 2)
        shapes = np.arange(len(rows))
        best = (second[shapes, np.nanargmin(first, 1)]+first[shapes, np.nanargmin(second, 1)])/2          # chosen on one half, scored on the other
        flattered = np.nanmin(mean, 1)
        one_draw = np.array([np.nanmean([e[s, np.nanargmin(e[s, :, k]), k] for k in range(draws)]) for s in shapes])
        total = np.nansum(mean, 0)
        fixed_index = np.array([np.nanargmin(total-mean[s]) for s in shapes])                              # the best single pair of the other shapes
        fixed = mean[shapes, fixed_index]
        arms = dict(best_of_the_shape=best, best_single_pair=fixed, best_single_pair_of_all_shapes=mean[:, np.nanargmin(total)],      # the second is chosen with the shape itself: a little flattered, but steady
                    average_candidate=np.nanmean(mean, 1),
                    average_close=np.nanmean(mean[:, width <= 4], 1), average_wide=np.nanmean(mean[:, width > 4], 1))
        if untuned in own:
            arms['untuned_pair'] = mean[:, own.index(untuned)]
        for label, source in (('fitted', 'fitted_centre'), ('true', 'true_centre')):
            for steps in (2, 4):
                have = [s for s in shapes if rows[s][source] is not None]
                picks = np.array([_aimed(own, rows[s][source], steps) if s in have else fixed_index[s] for s in shapes])
                arms[f'close_{5*steps}_deg_aimed_at_the_{label}_centre'] = mean[shapes, picks]
        table = {arm: _interval(values) | dict(median=float(np.median(values))) for arm, values in arms.items()}
        table['flattered_best_on_all_draws'] = _interval(flattered)
        table['flattered_best_on_one_draw'] = _interval(one_draw)
        table['now'] = _interval([entry['now'][key] for entry in rows if entry['now'] is not None])
        gaps = {f'{a}_minus_{b}': _interval(arms[a]-arms[b]) for a, b in (
            ('best_of_the_shape', 'best_single_pair'), ('best_of_the_shape', 'average_candidate'), ('best_single_pair', 'average_candidate'),
            ('close_10_deg_aimed_at_the_fitted_centre', 'best_single_pair'), ('close_10_deg_aimed_at_the_fitted_centre', 'average_candidate'),
            ('close_20_deg_aimed_at_the_fitted_centre', 'best_single_pair'), ('average_close', 'average_wide'))}
        within = np.nanmean(np.nanvar(e, 2, ddof=1), 1)                                                     # noise of one draw, a shape
        between = np.maximum(np.nanvar(mean, 1, ddof=1)-within/draws, 0.)                                   # spread of the candidates' true means
        counts = np.bincount(np.nanargmin(total[None]-mean, 1), minlength=len(own))
        ranked = np.argsort(total)
        out[key] = dict(arms=table, gaps=gaps, sd_of_one_draw=float(np.sqrt(within.mean())), sd_between_candidates=float(np.sqrt(between.mean())),
                        best_single_pairs=[dict(pair=own[n], mean=float(total[n]/len(rows))) for n in ranked[:8]],
                        worst_single_pairs=[dict(pair=own[n], mean=float(total[n]/len(rows))) for n in ranked[-3:]],
                        best_single_pair_chosen={str(own[n]): int(c) for n, c in enumerate(counts) if c})
    fine = {row['seed']: row for path in sorted(folder.glob(f'refined_{name}_[0-9]*.json')) for row in json.loads(path.read_text())}
    have = [n for n, entry in enumerate(rows) if entry['seed'] in fine]
    if have:
        out['refined'] = dict(shapes=len(have), more_draws=fine[rows[have[0]]['seed']]['draws'], top=TOP)
        for key in KEYS:
            e = np.array([_errors(rows[n], key) for n in have])
            mean, total = np.nanmean(e, 2), np.nansum(np.nanmean(np.array([_errors(entry, key) for entry in rows]), 2), 0)
            best, flattered, fixed = [], [], []
            for n, s in zip(have, range(len(have))):
                entry = fine[rows[n]['seed']]
                index, new = [own.index(tuple(pair)) for pair in entry['candidates']], _errors(entry, key)
                cut = new.shape[1]//2
                chosen_on = np.nanmean(np.concatenate((e[s, index], new[:, :cut]), 1), 1)
                best.append(np.nanmean(new[int(np.nanargmin(chosen_on)), cut:]))
                flattered.append(np.nanmin(np.nanmean(np.concatenate((e[s, index], new), 1), 1)))
                fixed.append(mean[s, np.nanargmin(total-np.nanmean(_errors(rows[n], key), 1))])
            best, flattered, fixed = np.array(best), np.array(flattered), np.array(fixed)
            out['refined'][key] = dict(best_of_the_shape=_interval(best), flattered_best_on_all_draws=_interval(flattered), best_single_pair=_interval(fixed),
                                       average_candidate=_interval(np.nanmean(mean, 1)), best_of_the_shape_minus_best_single_pair=_interval(best-fixed),
                                       best_of_the_shape_minus_average_candidate=_interval(best-np.nanmean(mean, 1)))
    out['draws_that_pass'] = float(np.mean([entry['passes'] for entry in rows]))
    out['from_truth_start_chosen'] = float(np.mean([entry['from_truth_chosen'] for entry in rows]))
    (folder/f'expected_{name}_report.json').write_text(json.dumps(out, indent=1))
    return out


if __name__ == '__main__':
    part, folder = sys.argv[1], Path(sys.argv[2])
    if part == 'report':
        print(json.dumps(report(folder, sys.argv[3]), indent=1))
    else:
        dict(run=run, refine=refine)[part](folder, int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
