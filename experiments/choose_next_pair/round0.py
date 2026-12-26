"""Round 0, the practice check (plan.md of activity 03): pools, the ceiling, stuck fits. Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.round0 pools   <run folder> <first seed> <seeds> <starts> <layout,layout>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.round0 ceiling <run folder> <first seed> <seeds> <starts> <layout,layout>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.round0 honest  <run folder> <first seed> <seeds> <starts> <layout>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.round0 report  <run folder>

``pools``: for each development case and each start layout, fit from the bank of starts and once from the truth. The fit
from the truth is for the stuck-fit count only; no pool and no choice reads it.
``ceiling``: for each case and layout, add each pair of a coarse candidate set in turn, refit from the same bank, choose
the final state without the truth, and score it with the truth.
Both write one file a group of cases and skip a group whose file exists. ``report`` reads them and reads the truth.
``honest`` (asked by investigator-pairs): the best of many refits is flattered, being the lowest of many noisy outcomes.
So the ceiling's best candidate of a case, its median candidate and one untuned close pair are each scored again on
``FRESH`` new noise draws for all their pairs, refitted from the same bank. It reads the truth to name the candidates.

The final state of a pool is chosen from the data alone: among the ends that pass, the lowest M (the larger of the two
resolutions); if none passes, the same among the valid ends; if there is no valid end, there is no answer and the case
is counted apart.
"""
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np

from . import fitter as X
from . import scene as S
from . import score as E
from . import table as T

LAYOUTS = {                                       # start layouts, angle indices of the 5 degree grid
    'main': ((0, 2), (24, 26)),                   # the main start from 03:40 UTC (investigator-pairs): two close pairs, no shared mirror line
    'two_wide': ((0, 18), (36, 54)),              # the start layout of the rounds (investigator-pairs): two pairs 90 degrees wide
    'two_far': ((0, 24), (36, 60)),               # two pairs 120 degrees wide, on opposite sides
    'three_far': ((0, 24), (24, 48), (0, 48)),    # a triangle of antennas, each pair 120 degrees wide
    'three_near': ((0, 3), (24, 27), (48, 51)),   # three places 120 degrees apart, antennas 15 degrees apart
}
CANDIDATE_STEP = 6                                # candidates for the next pair: every pair of 12 angles, 30 degrees apart,
CLOSE_STEP, CLOSE = 2, (2, 4)                     # and on the 10 degree grid every pair 10 or 20 degrees wide
IMAGE_DIFFERENT = 0.5                             # image distance from which two maps differ (investigator-pairs' second line)
GROUP = 4                                         # cases in one batch of the ceiling
POOL_GROUP = 16                                   # and of the pools
KEPT = ('start', 'stop', 'q', 'M', 'M_fine', 'N', 'valid', 'problem', 'passes', 'stationary', 'predicted_drop', 'weakest',
        'at_limit', 'steps', 'solves', 'last_trials')


def bank(case, count):
    """The starts of a case: row 0 is the fit family's cut of the truth (for the stuck count only), then the bank."""
    return np.concatenate((S.numbers(case.truth)[None], S.draw_starts(case.seed, count)))


def kept(record):
    return {name: record.get(name) for name in KEPT}


def level(record):
    return max(record['M'], record['M_fine'])


def choose(records):
    """The final state from the data alone: a record, or None. See the module text."""
    for group in ([r for r in records if r['passes']], [r for r in records if r['valid'] and r['M'] is not None]):
        if group:
            return min(group, key=level)
    return None


def scored(record, truth):
    return None if record is None or not record['valid'] else E.errors(S.state(np.array(record['q'])), truth)


def candidates(layout):
    have = {tuple(pair) for pair in layout}
    wide = [tuple(int(v) for v in pair) for pair in S.all_pairs(CANDIDATE_STEP)]
    close = [tuple(sorted((i, (i+gap) % S.ANGLES))) for gap in CLOSE for i in range(0, S.ANGLES, CLOSE_STEP)]
    return [pair for pair in wide+close if pair not in have]


def image_gap(final, records):
    """The largest image distance from the chosen state to another passing end; 0 without one."""
    if final is None or not final['passes']:
        return None
    chosen = S.state(np.array(final['q']))
    return max((E.image_distance(chosen, S.state(np.array(r['q']))) for r in records if r['passes'] and r is not final), default=0.)


def groups(first, count, size=GROUP):
    seeds = list(range(first, first+count))
    if not all(seed in S.DEVELOPMENT for seed in seeds):
        raise ValueError('Round 0 reads development seeds only.')
    return [seeds[low:low+size] for low in range(0, len(seeds), size)]


def pools(run, first, count, starts, layouts, settings=X.DEFAULT):
    for name in layouts:
        layout = LAYOUTS[name]
        for seeds in groups(first, count, POOL_GROUP):
            path = run/f'pools_{name}_{seeds[0]:04d}.json'
            if path.exists():
                continue
            cases, out, pairs, started = [T.make_case(seed) for seed in seeds], [], np.array(layout), perf_counter()
            fits = X.fit_many([(pairs, case.measure(pairs), case.eta, bank(case, starts)) for case in cases], settings)
            seconds = perf_counter()-started
            for case, records in zip(cases, fits):
                out.append(dict(seed=case.seed, layout=name, pairs=layout, starts=starts, seconds=seconds/len(cases),
                                from_truth=kept(records[0]), fits=[kept(r) for r in records[1:]]))
            print(f'pools seeds {seeds} {name}: {seconds:.1f} s', flush=True)
            path.write_text(json.dumps(out))


def ceiling(run, first, count, starts, layouts, settings=X.DEFAULT):
    for name in layouts:
        layout = LAYOUTS[name]
        for seeds in groups(first, count):
            path = run/f'ceiling_{name}_{seeds[0]:04d}.json'
            if path.exists():
                continue
            cases, out, jobs, keys, started = [T.make_case(seed) for seed in seeds], [], [], [], perf_counter()
            for case in cases:
                own = bank(case, starts)
                for extra in [None]+candidates(layout):
                    pairs = np.array(layout if extra is None else layout+(extra,))
                    jobs.append((pairs, case.measure(pairs), case.eta, own))
                    keys.append((case, extra))
            fits = X.fit_many(jobs, settings)
            seconds = perf_counter()-started
            for (case, extra), records in zip(keys, fits):
                rest, final = records[1:], choose(records[1:])
                good = [r for r in rest if r['passes']]
                areas = [S.state(np.array(r['q'])).area for r in good]
                out.append(dict(seed=case.seed, layout=name, added=extra, starts=starts,
                                passing=len(good), stationary=sum(r['stationary'] for r in good), valid=sum(r['valid'] for r in rest),
                                area_ratio=max(areas)/min(areas) if areas else None, image_gap=image_gap(final, rest),
                                final=None if final is None else kept(final), errors=scored(final, case.truth),
                                from_truth=kept(records[0]), from_truth_errors=scored(records[0], case.truth),
                                solves=sum(r['solves'] for r in rest), seconds=sum(r['seconds'] for r in rest)))
            print(f'ceiling seeds {seeds} {name}: {seconds:.1f} s for {len(jobs)} jobs, {sum(r["solves"] for f in fits for r in f)} solves', flush=True)
            path.write_text(json.dumps(out))


FRESH = 3                                         # new noise draws: the clean table plus eta times unit_noise(seed + 10000 k)
UNTUNED = (48, 50)                                # a close pair that no result chose: the third of three even close pairs


def honest(run, first, count, starts, layouts, settings=X.DEFAULT):
    name, = layouts
    layout = LAYOUTS[name]
    rows = [row for path in sorted(run.glob(f'ceiling_{name}_*.json')) for row in json.loads(path.read_text())]
    out, jobs, keys = [], [], []
    for seed in range(first, first+count):
        added = [row for row in rows if row['seed'] == seed and row['added'] is not None and row['errors'] is not None]
        if not added:
            continue
        case, ranked = T.make_case(seed), sorted(added, key=lambda row: row['errors']['area_error'])
        picks = dict(best=ranked[0], median=ranked[len(ranked)//2], untuned=next(row for row in added if tuple(row['added']) == UNTUNED))
        entry = dict(seed=seed, layout=name, picks={kind: dict(added=row['added'], own=row['errors'], fresh=[]) for kind, row in picks.items()})
        out.append(entry)
        for kind, row in picks.items():
            pairs = np.array(layout+(tuple(row['added']),))
            for k in range(1, FRESH+1):
                noisy = case.clean+case.eta*T.unit_noise(seed+10000*k)
                jobs.append((pairs, noisy[:, pairs[:, 0], pairs[:, 1]], case.eta, S.draw_starts(seed, starts)))
                keys.append((entry, kind, case.truth))
    for (entry, kind, truth), records in zip(keys, X.fit_many(jobs, settings)):
        entry['picks'][kind]['fresh'].append(scored(choose(records), truth))
    summary = {}
    for kind in ('best', 'median', 'untuned'):
        for key in ('area_error', 'image_error'):
            own = np.array([entry['picks'][kind]['own'][key] for entry in out])
            fresh = np.array([[np.nan if e is None else e[key] for e in entry['picks'][kind]['fresh']] for entry in out])
            summary[f'{kind}_{key}'] = dict(own_noise_mean=float(own.mean()), fresh_noise_mean=float(np.nanmean(fresh)),
                                            fresh_noise_median=float(np.nanmedian(fresh)), no_answer=int(np.isnan(fresh).sum()))
    (run/f'honest_{name}.json').write_text(json.dumps(dict(seeds=len(out), fresh=FRESH, untuned=UNTUNED, summary=summary, cases=out), indent=1))
    print(json.dumps(summary, indent=1))


# --- the report (reads the truth) --------------------------------------------------------------------


def _share(flags):
    flags = list(flags)
    return f'{sum(flags)} of {len(flags)}'


def report(run):
    rows = [row for path in sorted(run.glob('pools_*.json')) for row in json.loads(path.read_text())]
    out = dict(pools={}, ceiling={})
    for name in LAYOUTS:
        own = [row for row in rows if row['layout'] == name]
        if not own:
            continue
        two, rival_of_best, any_pass, missed, errors, truth_errors, stops, stuck_kind = [], [], [], [], [], [], {}, {}
        two_image, rival_image, ratios, gaps = [], [], [], []
        for row in own:
            truth, good = S.draw_truth(row['seed']), [r for r in row['fits'] if r['passes']]
            states = [S.state(np.array(r['q'])) for r in good]
            final = choose(row['fits'])
            any_pass.append(bool(good))
            two.append(any(E.differs(a, b) for k, a in enumerate(states) for b in states[k+1:]))
            best = S.state(np.array(final['q'])) if final and final['passes'] else None
            rival_of_best.append(best is not None and any(E.differs(best, s) for s in states))
            apart = [E.image_distance(a, b) for k, a in enumerate(states) for b in states[k+1:]]
            two_image.append(max(apart, default=0.) >= IMAGE_DIFFERENT)
            rival_image.append(best is not None and max((E.image_distance(best, s) for s in states), default=0.) >= IMAGE_DIFFERENT)
            ratios.append(max(s.area for s in states)/min(s.area for s in states) if states else np.nan)
            gaps.append(max(apart, default=np.nan))
            # stuck: the fit from the truth passes and lies lower in M than every end of the bank by more than 1
            start = row['from_truth']
            lowest = min((level(r) for r in row['fits'] if r['valid'] and r['M'] is not None), default=np.inf)
            missed.append(bool(start['passes'] and level(start) < lowest-1.))
            errors.append(scored(final, truth))
            truth_errors.append(scored(start, truth))
            for r in row['fits']:
                stops[r['stop']] = stops.get(r['stop'], 0)+1
                if r['stop'] != X.CONVERGED:
                    last = r['last_trials'] or {}
                    kind = ('not valid: '+str(r['problem']) if not r['valid'] else 'permittivity at its limit' if r['at_limit']
                            else 'at the edge of the allowed outlines' if last.get('refused') else 'no lower trial' if r['stop'] == X.STALLED else r['stop'])
                    stuck_kind[kind] = stuck_kind.get(kind, 0)+1
        number = lambda values, key: [v[key] for v in values if v is not None]
        fits = [r for row in own for r in row['fits']]
        out['pools'][name] = dict(
            cases=len(own), starts=own[0]['starts'], seconds_a_case=float(np.mean([row['seconds'] for row in own])),
            solves_a_case=float(np.mean([sum(r['solves'] for r in row['fits']) for row in own])),
            cases_with_a_passing_state=_share(any_pass), cases_with_two_passing_states_that_differ=_share(two),
            cases_where_the_best_fitting_state_has_a_rival=_share(rival_of_best),
            by_image_cases_with_two_passing_states_that_differ=_share(two_image),
            by_image_cases_where_the_best_fitting_state_has_a_rival=_share(rival_image),
            largest_area_ratio_quartiles=[float(v) for v in np.nanquantile(ratios, [.25, .5, .75])],
            largest_image_distance_quartiles=[float(v) for v in np.nanquantile(gaps, [.25, .5, .75])],
            passing_ends=_share(r['passes'] for r in fits), stationary_among_passing=_share(r['stationary'] for r in fits if r['passes']),
            stops=stops, why_not_converged=stuck_kind,
            fit_from_truth_passes=_share(row['from_truth']['passes'] for row in own),
            search_missed_the_fit_from_truth=_share(missed),
            median_area_error=dict(chosen=float(np.median(number(errors, 'area_error'))), from_truth=float(np.median(number(truth_errors, 'area_error')))),
            median_image_error=dict(chosen=float(np.median(number(errors, 'image_error'))), from_truth=float(np.median(number(truth_errors, 'image_error')))),
            cases_without_an_answer=sum(e is None for e in errors))
    rows = [row for path in sorted(run.glob('ceiling_*_*.json')) for row in json.loads(path.read_text())]
    for name in LAYOUTS:
        own = [row for row in rows if row['layout'] == name]
        if not own:
            continue
        per_case = []
        for seed in sorted({row['seed'] for row in own}):
            mine = [row for row in own if row['seed'] == seed]
            now = next(row for row in mine if row['added'] is None)
            added = [row for row in mine if row['added'] is not None]
            get = lambda row, key: np.nan if row['errors'] is None else row['errors'][key]
            get_truth = lambda row, key: np.nan if row['from_truth_errors'] is None else row['from_truth_errors'][key]
            entry = dict(seed=seed, candidates=len(added), no_answer=sum(row['errors'] is None for row in added),
                         two_states_now=bool(now['area_ratio'] and now['area_ratio'] >= E.DIFFERENT),
                         two_maps_now=bool(now['image_gap'] and now['image_gap'] >= IMAGE_DIFFERENT))
            for key in ('area_error', 'image_error'):
                values, from_truth = np.array([get(row, key) for row in added]), np.array([get_truth(row, key) for row in added])
                entry[key] = dict(now=float(get(now, key)), mean=float(np.nanmean(values)), median=float(np.nanmedian(values)),
                                  best=float(np.nanmin(values)), worst=float(np.nanmax(values)), best_pair=added[int(np.nanargmin(values))]['added'],
                                  best_width=int(S.separation(added[int(np.nanargmin(values))]['added'])[0]),
                                  mean_close=float(np.nanmean(values[[S.separation(row['added'])[0] <= max(CLOSE) for row in added]])),
                                  mean_wide=float(np.nanmean(values[[S.separation(row['added'])[0] > max(CLOSE) for row in added]])),
                                  from_truth_mean=float(np.nanmean(from_truth)), from_truth_best=float(np.nanmin(from_truth)))
            entry['seconds'] = float(sum(row['seconds'] for row in mine))
            entry['solves'] = int(sum(row['solves'] for row in mine))
            per_case.append(entry)
        summary = dict(cases=len(per_case), candidates=per_case[0]['candidates'], seconds_a_case=float(np.mean([e['seconds'] for e in per_case])),
                       solves_a_case=float(np.mean([e['solves'] for e in per_case])))
        generator = np.random.default_rng(0)
        for key in ('area_error', 'image_error'):
            table = {k: np.array([e[key][k] for e in per_case]) for k in ('now', 'mean', 'median', 'best', 'worst', 'mean_close', 'mean_wide', 'from_truth_mean', 'from_truth_best')}
            gain = table['mean']-table['best']
            draws = [np.mean(generator.choice(gain, len(gain))) for _ in range(2000)]
            summary[key] = dict({f'mean_{k}': float(v.mean()) for k, v in table.items()}, **{f'median_{k}': float(np.median(v)) for k, v in table.items()},
                                mean_gain_of_best_over_average=float(gain.mean()), gain_interval_95=[float(np.quantile(draws, .025)), float(np.quantile(draws, .975))],
                                relative_gain=float(gain.mean()/table['mean'].mean()),
                                best_pair_is_close=_share(e[key]['best_width'] <= max(CLOSE) for e in per_case))
        summary['two_states_now'], summary['two_maps_now'] = _share(e['two_states_now'] for e in per_case), _share(e['two_maps_now'] for e in per_case)
        out['ceiling'][name] = dict(summary, cases_list=per_case)
    (run/'report.json').write_text(json.dumps(out, indent=1))
    brief = {part: {name: {k: v for k, v in value.items() if k != 'cases_list'} for name, value in out[part].items()} for part in out}
    print(json.dumps(brief, indent=1))


if __name__ == '__main__':
    part, run = sys.argv[1], Path(sys.argv[2])
    run.mkdir(parents=True, exist_ok=True)
    if part == 'report':
        report(run)
    else:
        dict(pools=pools, ceiling=ceiling, honest=honest)[part](run, *map(int, sys.argv[3:6]), sys.argv[6].split(','))
