"""One scene: six fixed pairs in ONE optimisation, against three pairs and then the pick rule, step by step.

Owner: investigator-pairs. Plan: docs/iterations/choose_measurements_actively/05_fit_six_fixed_pairs_at_once_against_the_rule/plan.md.

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.six_at_once              both optimisations
    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.six_at_once --refits     then what the data leave open
    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.six_at_once --same-refits   a check of the refit code

Fixed: the six even pairs are all measured before anything starts; one fit of the six together from each of the 308
circles of ``even_ring.circles``. Rule: the first three pairs are measured before anything starts and fitted together
from the same circles; then ``information@valley`` (the frozen ``Round.score`` and ``next_pair``) picks a pair from the
settled shape and the fit goes on from that shape on all pairs so far, all ten numbers free, with no other start. The
same for pairs 5 and 6. The data are the saved noisy ones (``Case.measure``).

The shown path of a side is that of the circle whose end has the lowest misfit on that side's own pairs. A path is read
off the frozen fitter by running it again with its step limit at 0, 1, 2, ...: the fitter is deterministic, so these are
the states after each accepted step. The last one is checked against the fit's own end.

Check only, never shown and never used: for the rule's pairs at 4, 5 and 6, a fit from the 308 circles.

``--refits``: the 200 refits with fresh noise of ``even_ring`` for each settled shape's pairs: the fixed six, and the
rule's three, four, five and six. Saved refits of activity 04 are taken over where the pair list is the same (same
data, same draws, same circles); the others are made by the same function.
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
from . import even_ring as A
from .even_ring import EVEN, RULE, SEED, circles
from .run_round import OUT, Round, key, next_pair

SETTINGS = X.Settings(gpu_gb=4.)                          # the frozen fitter: the circle's three numbers first, then all ten
ON = replace(SETTINGS, stages=((),))                      # a fit that goes on from a shape: all ten numbers free
MOST = 400                                                # more steps than a fit may take (120)


def path(pairs, y, eta, start, settings):
    """The states of one fit after 0, 1, 2, ... accepted steps: [dict(step, q, M, stop)].

    One fit alone runs ten times faster on the CPU than on the card, so the path is read there; ``checked`` compares
    its end with the end of the fit itself."""
    out = []
    for limit in range(MOST):
        record = X.fit_many([(np.array(pairs), y, eta, np.asarray(start, float)[None], None)], replace(settings, most_steps=limit, fine=False, device='cpu'))[0][0]
        if record['steps'] < limit:                                              # the fit had ended before this limit
            break
        out.append(dict(step=limit, q=record['q'], M=record['M'], stop=record['stop']))
        if record['stop'] != X.LONG:                                             # it ended at exactly this step
            break
    return out


def scored(states, truth):
    for state in states:
        state.update(E.errors(S.state(state['q']), truth))
    return states


def end_of(record, pairs, case):
    i, j = np.array(pairs).T
    return dict(q=record['q'], M=record['M'], M_fine=record['M_fine'], steps=record['steps'], solves=record['solves'], stop=record['stop'], valid=bool(record['valid']),
                passes=bool(record['passes']), N=int(case.count(pairs)), line95=float(chi2.ppf(.95, case.count(pairs))),
                M_truth=float(np.sum(np.abs(case.measure(pairs)-case.clean[:, i, j])**2)/case.eta**2), **E.errors(S.state(record['q']), case.truth))


def lowest(pool):
    first = R.judge(pool)['first']
    if first is None:
        raise ValueError('No valid end.')
    return first


def from_circles(pairs, case, bank):
    return X.fit_many([(np.array(pairs), case.measure(pairs), case.eta, bank, None)], SETTINGS)[0]


def checked(states, end):
    """The path must end where the fit itself ended. A state beyond the fit's own number of steps is round-off and is cut."""
    while len(states) > 1 and states[-1]['step'] > end['steps']:
        states.pop()
    gap = float(np.abs(np.array(states[-1]['q'])-np.array(end['q'])).max())
    if gap > 1e-6:
        raise ValueError(f"The path does not end at the fit's end: {gap}, after {states[-1]['step']} steps against the fit's {end['steps']}.")
    return gap


def refits(seed):
    """Refits for the pairs of every settled shape: {'fixed': (200, 10), 'rule': (4, 200, 10)}, taken over where saved."""
    started, out = perf_counter(), OUT/'six_at_once'
    note, case, bank = json.loads((out/f'paths_{seed:04d}.json').read_text()), T.make_case(seed), A.refit_bank(seed)
    saved = {}                                                                   # pair list -> the saved refits of activity 04
    for arm in ('fixed', 'rule'):
        rows = json.loads((OUT/'even_ring'/f'{A.name(arm, seed, True)}.json').read_text())['rows']
        kept = np.load(OUT/'even_ring'/f'{A.name(arm, seed, True)}_refits.npz')
        for row in rows:
            saved.setdefault(key(row['pairs']), (kept['q'][row['n']-1], kept['M'][row['n']-1], f"even_ring/{A.name(arm, seed, True)}_refits.npz, count {row['n']}"))
    q, records = {}, []
    for label, pairs in [('fixed', note['fixed']['pairs'])]+[(f"rule {stage['n']}", stage['pairs']) for stage in note['rule']]:
        if key(pairs) in saved:
            q[label], least, source = saved[key(pairs)]
            record = dict(taken_over=source, median_misfit=float(np.median(least)))
        else:
            q[label], least, record = A.refit_pairs(seed, case, key(pairs), bank)
        records.append(dict(label=label, pairs=pairs, **record))
        print(records[-1], flush=True)
    np.savez_compressed(out/f'refits_{seed:04d}.npz', fixed=q['fixed'], rule=np.array([q[f"rule {stage['n']}"] for stage in note['rule']]), truth=np.array(note['truth']))
    (out/f'refits_{seed:04d}.json').write_text(json.dumps(dict(seed=seed, draws=A.DRAWS, starts=A.REFIT_STARTS, refits=records, seconds=perf_counter()-started), indent=1))


def same_refits(seed):
    """``even_ring.refit_pairs`` was split out of ``even_ring.refits``: it must give activity 04's saved refits again (rule, 4 pairs)."""
    old = np.load(OUT/'even_ring'/f"{A.name('rule', seed, True)}_refits.npz")
    pairs = json.loads((OUT/'even_ring'/f"{A.name('rule', seed, True)}.json").read_text())['rows'][3]['pairs']
    kept, _, record = A.refit_pairs(seed, T.make_case(seed), key(pairs), A.refit_bank(seed))
    gap = np.abs(kept-old['q'][3]).max(1)
    note = dict(seed=seed, pairs=pairs, same_to_1e_6=int((gap < 1e-6).sum()), of=len(gap), largest_gap=float(gap.max()),
                median_misfit=record['median_misfit'], saved_median_misfit=float(np.median(old['M'][3])))
    (OUT/'six_at_once'/f'same_refits_{seed:04d}.json').write_text(json.dumps(note, indent=1))
    print(note, flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--refits', action='store_true')
    parser.add_argument('--same-refits', action='store_true')
    args = parser.parse_args()
    if args.refits:
        return refits(SEED)
    if args.same_refits:
        return same_refits(SEED)
    started, seed = perf_counter(), SEED
    case, bank, candidates = T.make_case(seed), circles(seed), S.all_pairs(2)
    out = OUT/'six_at_once'
    out.mkdir(exist_ok=True)

    # --- fixed: all six pairs, one fit from each circle
    six = key(EVEN)
    pool = from_circles(six, case, bank)
    first = lowest(pool)
    end = end_of(pool[first], six, case)
    states = scored(path(six, case.measure(six), case.eta, bank[first], SETTINGS), case.truth)
    fixed = dict(pairs=[list(p) for p in six], start=first, circle=bank[first].tolist(), end=end, path=states, path_gap=checked(states, end),
                 passing=sum(r['passes'] for r in pool), valid=sum(bool(r['valid'] and r['M'] is not None) for r in pool))
    print(f"fixed: circle {first}, {end['steps']} steps, M {end['M']:.1f} (95% line {end['line95']:.1f}, truth {end['M_truth']:.1f}), area error {end['area_error']:.4f}, "
          f"image error {end['image_error']:.4f}; {fixed['passing']} of {len(pool)} circles end under the line", flush=True)

    # --- the rule: three pairs from each circle, then it goes on from the shape it has
    round_ = Round([seed], 1, SETTINGS, truth_start=False, cases={seed: case})
    pairs = key(EVEN[:3])
    pool = from_circles(pairs, case, bank)
    first = lowest(pool)
    end = end_of(pool[first], pairs, case)
    states = scored(path(pairs, case.measure(pairs), case.eta, bank[first], SETTINGS), case.truth)
    stages = [dict(n=3, pairs=[list(p) for p in pairs], start=f'circle {first}', circle=bank[first].tolist(), end=end, path=states, path_gap=checked(states, end),
                   passing=sum(r['passes'] for r in pool))]
    one, shape = (seed, pairs, None), pool[first]
    round_.pools[one] = dict(pool=pool, truth=None, bank=len(bank))
    for n in (4, 5, 6):
        round_.score([one], candidates)
        pair, by, _ = next_pair(RULE, one, n-4, round_, candidates, None)
        stages[-1].update(next=list(pair), picked_by=by, valley=round_.scores[one].get('valley'))
        round_.scores.clear()
        pairs, warm = pairs+(tuple(pair),), np.array(shape['q'])
        shape = X.fit_many([(np.array(pairs), case.measure(pairs), case.eta, warm[None], None)], ON)[0][0]
        if not shape['valid']:
            raise ValueError('The fit that went on ended at a state that is not valid.')
        end = end_of(shape, pairs, case)
        states = scored(path(pairs, case.measure(pairs), case.eta, warm, ON), case.truth)
        again = from_circles(pairs, case, bank)                                  # the check: never shown, never used
        best = again[lowest(again)]
        check = dict(M=best['M'], lower_by=float(end['M']-best['M']), passing=sum(r['passes'] for r in again),
                     image_distance=E.image_distance(S.state(best['q']), S.state(shape['q'])), **E.errors(S.state(best['q']), case.truth))
        stages.append(dict(n=n, pairs=[list(p) for p in pairs], start='the shape it has', end=end, path=states, path_gap=checked(states, end), from_circles=check))
        print(f"rule: pair {n} = {pair} by {by}; {end['steps']} steps on from the shape, M {end['M']:.1f} (95% line {end['line95']:.1f}, truth {end['M_truth']:.1f}), "
              f"area error {end['area_error']:.4f}, image error {end['image_error']:.4f}; from circles: M {check['M']:.1f} (lower by {check['lower_by']:.2g}), "
              f"area error {check['area_error']:.4f}, image distance to the shown end {check['image_distance']:.4f}", flush=True)
        one = (seed, pairs, tuple(shape['q']))
        round_.pools[one] = dict(pool=[shape], truth=None, bank=0)
    first_stage = stages[0]['end']
    print(f"rule: three pairs from {stages[0]['start']}, {first_stage['steps']} steps, M {first_stage['M']:.1f} (95% line {first_stage['line95']:.1f}), "
          f"area error {first_stage['area_error']:.4f}; steps in all {sum(s['end']['steps'] for s in stages)}", flush=True)
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(['git', 'status', '--porcelain', '--', 'experiments/choose_next_pair'], capture_output=True, text=True).stdout.split('\n')[:-1]
    note = dict(seed=seed, noise='the saved noise of the confirmation run', eta=case.eta, starts=len(bank), truth=S.numbers(case.truth).tolist(), fixed=fixed, rule=stages,
                commit=commit, uncommitted=dirty, seconds=perf_counter()-started)
    (out/f'paths_{seed:04d}.json').write_text(json.dumps(note))
    print(f'{perf_counter()-started:.0f} s', flush=True)


if __name__ == '__main__':
    main()
