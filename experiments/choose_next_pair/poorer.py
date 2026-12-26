"""Is there a rival besides the mirror twin? Round 0, second part (the coordinator's points 3 and 4). Owner: investigator-fits.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.poorer run    <run folder> <first seed> <seeds> <starts> <step,step>
    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.poorer report <run folder>

A step is a start layout and the frequencies that are fitted. The data get poorer one change at a time from the main
start: 5, 3, 2, 1 frequencies; then one start pair with all five. The mirrored start and the three-pair starts are beside it.

For each case of a step:
- the pool: 32 starts of the bank, as in round 0; the final state is ``round0.choose`` (data only);
- its separate minima (``valley.minima``), each besides the best labelled: the mirror twin of the best, in one valley
  with the best (``valley.connected_many``), or another separate minimum;
- the passing end farthest from the final state in image distance, stationary or not, and whether a passing way joins
  the two (added 04:20 UTC on 26 December; files written before lack ``far_end``);
- the valley from the final state (``valley.trace_many``): the largest image distance and area ratio among the states
  that still pass, reached by held refits from the final state.

``run`` reads no truth. ``report`` reads it for the errors of the final state only.
"""
import json
import sys
from dataclasses import replace
from pathlib import Path
from time import perf_counter

import numpy as np

from . import fitter as X
from . import round0 as R
from . import scene as S
from . import score as E
from . import table as T
from . import valley as V

CLOSE12 = ((0, 2), (24, 26), (48, 50), (12, 14), (36, 38), (60, 62), (6, 8), (30, 32))      # the first of investigator-pairs' fixed order
KEPT = ((0, 2), (24, 26), (48, 50), (16, 18), (30, 32), (8, 10))                           # layout-helper's kept order (fixed_layouts.json)
LAYOUTS = dict(R.LAYOUTS, one=((0, 2),), kept4=KEPT[:4], **{f'close{n}': CLOSE12[:n] for n in (3, 4, 6, 8)})  # one: the first pair of the main start
STEPS = {
    'main_5': ('main', None), 'main_3': ('main', (0, 2, 4)), 'main_2': ('main', (0, 4)), 'main_1': ('main', (2,)),
    'one_pair_5': ('one', None),
    'mirrored_5': ('two_wide', None), 'three_near_5': ('three_near', None), 'three_far_5': ('three_far', None),
    'three_near_1': ('three_near', (2,)),
    'kept4_5': ('kept4', None),                   # four pairs, five frequencies: the start of the fair ceiling at the fifth pair
    # determined and still with rivals? (asked by investigator-pairs): few frequencies, more close pairs
    'close6_f2': ('close6', (2,)), 'close8_f2': ('close8', (2,)), 'close6_f4': ('close6', (4,)), 'close8_f4': ('close8', (4,)),
    'close3_f04': ('close3', (0, 4)), 'close4_f04': ('close4', (0, 4)), 'close6_f04': ('close6', (0, 4)),
    'close3_f34': ('close3', (3, 4)), 'close4_f34': ('close4', (3, 4)), 'close6_f34': ('close6', (3, 4)),
}
GROUP = 16
IMAGE_DIFFERENT, AREA_DIFFERENT = R.IMAGE_DIFFERENT, E.DIFFERENT
MOST_MINIMA = 8                                   # minima besides the best that are tested for a way to the best


def run(folder, first, count, starts, steps):
    for step in steps:
        name, frequencies = STEPS[step]
        pairs, settings = np.array(LAYOUTS[name]), replace(X.DEFAULT, frequencies=frequencies)
        for seeds in R.groups(first, count, GROUP):
            path = folder/f'poorer_{step}_{seeds[0]:04d}.json'
            if path.exists():
                continue
            started, cases = perf_counter(), [T.make_case(seed) for seed in seeds]
            fits = X.fit_many([(pairs, c.measure(pairs), c.eta, R.bank(c, starts)) for c in cases], settings)
            rows, traced, ways = [], [], []
            for c, records in zip(cases, fits):
                rest, final = records[1:], R.choose(records[1:])
                found = V.minima(rest)
                angle = V.mirror_angle(pairs)
                twin = None if angle is None or not found else V.mirrored(found[0]['state'], angle)
                others = []
                for entry in found[1:]:
                    kind = 'mirror twin' if twin is not None and E.image_distance(entry['state'], twin) < V.SAME else None
                    others.append(dict(q=entry['record']['q'], M=entry['record']['M'], ends=entry['ends'], kind=kind,
                                       image=E.image_distance(entry['state'], found[0]['state']), area_ratio=entry['state'].area/found[0]['state'].area))
                for other in [o for o in others if o['kind'] is None][:MOST_MINIMA]:
                    ways.append((other, (pairs, c.measure(pairs), c.eta, found[0]['record']['q'], other['q'])))
                row = dict(seed=c.seed, step=step, layout=name, frequencies=frequencies, N=rest[0]['N'], starts=starts,
                           passing=sum(r['passes'] for r in rest), stationary_passing=sum(r['passes'] and r['stationary'] for r in rest),
                           minima=len(found), best_ends=found[0]['ends'] if found else 0, others=others,
                           final=None if final is None else R.kept(final), final_passes=bool(final and final['passes']),
                           from_truth=R.kept(records[0]), pool_solves=sum(r['solves'] for r in rest), valley=None)
                rows.append(row)
                if final is not None and final['passes']:
                    traced.append((row, (pairs, c.measure(pairs), c.eta, np.array(final['q']))))
                    chosen = S.state(np.array(final['q']))                       # the passing end farthest from the chosen one, stationary or not
                    apart = [(E.image_distance(chosen, S.state(np.array(r['q']))), r) for r in rest if r['passes'] and r is not final]
                    if apart:
                        image, far = max(apart, key=lambda item: item[0])
                        row['far_end'] = dict(q=far['q'], M=far['M'], image=image, area_ratio=S.state(np.array(far['q'])).area/chosen.area,
                                              stationary=far['stationary'], kind=None)
                        if image >= IMAGE_DIFFERENT:
                            ways.append((row['far_end'], (pairs, c.measure(pairs), c.eta, final['q'], far['q'])))
                    else:
                        row['far_end'] = dict(image=0., area_ratio=1., kind=None)
            for (other, _), (joined, highest) in zip(ways, V.connected_many([item for _, item in ways], settings)):
                other['kind'], other['highest_M_on_the_way'] = 'same valley' if joined else 'separate', highest
            for (row, _), valley in zip(traced, V.trace_many([item for _, item in traced], settings)):
                row['valley'] = valley
            seconds = perf_counter()-started
            for row in rows:
                row['seconds'] = seconds/len(rows)
            path.write_text(json.dumps(rows))
            print(f'{step} seeds {seeds[0]}-{seeds[-1]}: {seconds:.1f} s', flush=True)


def _share(flags):
    flags = list(flags)
    return f'{sum(flags)} of {len(flags)}'


def report(folder):
    rows = [row for path in sorted(folder.glob('poorer_*_[0-9][0-9][0-9][0-9].json')) for row in json.loads(path.read_text())]
    out = {}
    for step in STEPS:
        own = [row for row in rows if row['step'] == step]
        if not own:
            continue
        traced = [row for row in own if row['valley'] is not None]
        kinds = lambda row, kind: [o for o in row['others'] if o['kind'] == kind]
        image, ratio = np.array([row['valley']['image'] for row in traced]), np.array([row['valley']['area_ratio'] for row in traced])
        errors = [R.scored(row['final'], S.draw_truth(row['seed'])) for row in own]
        number = lambda key: [e[key] for e in errors if e is not None]
        longer = [max(max(d['steps']) for d in row['valley']['directions']) >= V.STEPS[-1] for row in traced]
        separate_far = [any(o['image'] >= IMAGE_DIFFERENT for o in kinds(row, 'separate')) for row in own]
        out[step] = dict(
            layout=own[0]['layout'], pairs=LAYOUTS[own[0]['layout']], frequencies=own[0]['frequencies'], N=own[0]['N'], line=X.LINES['p95'](own[0]['N']),
            cases=len(own), cases_with_a_passing_end=_share(row['final_passes'] for row in own),
            cases_with_a_stationary_passing_end=_share(row['minima'] > 0 for row in own),
            cases_with_the_mirror_twin_in_the_pool=_share(bool(kinds(row, 'mirror twin')) for row in own),
            cases_with_another_separate_minimum=_share(bool(kinds(row, 'separate')) for row in own),
            cases_with_another_separate_minimum_far_in_image=_share(separate_far),
            cases_with_further_minima_in_the_same_valley=_share(bool(kinds(row, 'same valley')) for row in own),
            cases_with_minima_not_tested=_share(any(o['kind'] is None for o in row['others']) for row in own),
            # the same question without asking for a stationary end: is a passing end far from the chosen one, and is there a passing way to it?
            cases_with_a_far_passing_end=_share(row['far_end']['image'] >= IMAGE_DIFFERENT for row in own if 'far_end' in row),
            far_end_joined_to_the_chosen_one=_share(row['far_end']['kind'] == 'same valley' for row in own if 'far_end' in row and row['far_end']['image'] >= IMAGE_DIFFERENT),
            far_end_not_shown_joined=_share(row['far_end']['kind'] == 'separate' for row in own if 'far_end' in row and row['far_end']['image'] >= IMAGE_DIFFERENT),
            valley_cases=len(traced),
            valley_image_quartiles=[float(v) for v in np.quantile(image, [.25, .5, .75])] if len(traced) else None,
            valley_area_ratio_quartiles=[float(v) for v in np.quantile(ratio, [.25, .5, .75])] if len(traced) else None,
            valley_two_answers_by_image=_share(image >= IMAGE_DIFFERENT), valley_two_answers_by_area=_share(ratio >= AREA_DIFFERENT),
            valley_longer_than_the_trace=_share(longer),
            widest_direction={name: sum(row['valley']['widest'] == name for row in traced) for name in dict.fromkeys(row['valley']['widest'] for row in traced)},
            median_area_error=float(np.median(number('area_error'))) if errors else None,
            median_image_error=float(np.median(number('image_error'))) if errors else None,
            fit_from_truth_passes=_share(row['from_truth']['passes'] for row in own),
            seconds_a_case=float(np.mean([row['seconds'] for row in own])))
    (folder/'poorer_report.json').write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    part, folder = sys.argv[1], Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    if part == 'report':
        report(folder)
    else:
        run(folder, *map(int, sys.argv[3:6]), sys.argv[6].split(','))
