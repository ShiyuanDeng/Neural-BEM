"""The blind check: with the opened values fixed, changing every hidden value changes no pool and no pick.

Owner: investigator-pairs. Asked for by the coordinator's decision on Codex's plan review.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.check_blind --seeds 0-3

Two runs of the round's own loop (``run_round.advance``) on every arm but the oracle, without the fit from the truth.
In the second run each case is replaced by one whose truth is another shape's and whose clean and noisy tables are random
numbers; only ``measure(pairs)`` answers as before. The pairs of every arm at every step and the pools' end states must
be the same. Exit 1 and the first difference if not.
"""
import argparse
import json
import sys

import numpy as np

from . import fitter as X
from . import rules as R
from . import run_round as D
from . import scene as S
from . import table as T


class Scrambled:
    """A case whose hidden values are wrong on purpose. ``measure`` is the open case's."""

    def __init__(self, case):
        generator = np.random.default_rng([20261226, 5, case.seed])
        noise = lambda: generator.normal(size=case.clean.shape)+1j*generator.normal(size=case.clean.shape)
        self.seed, self.eta, self.truth = case.seed, case.eta, S.draw_truth(case.seed+500)
        self.clean, self.noisy, self.checks = noise(), noise(), {}
        self.measure, self.count = case.measure, case.count


def paths(seeds, arms, steps, starts, cases, settings, candidates, start='even', first=2, retry=None, later=None):
    round_ = D.Round(seeds, starts, settings, truth_start=False, cases=cases)
    round_.many = any(arm.partition('/')[0] in R.MANY_RULES for arm in arms)
    round_.retry_bank = retry
    round_.retry = 'none' if retry is None else 'both'
    round_.later = later
    state, seen = D.first_state(seeds, arms, start, first), []
    for step in range(steps+1):
        picks = D.advance(round_, state, step, step == steps, first, candidates)
        seen.append({f'{seed} {arm}': dict(pairs=list(one[1]), next=pick.get('next'), by=pick.get('picked_by'),
                                           retries=list(round_.pools[one].get('retried') or []),
                                           q=[r['q'] for r in round_.pools[one]['pool']]) for (seed, arm), (one, pick) in picks.items()})
    return seen


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seeds', default='0-3')
    parser.add_argument('--steps', type=int, default=2)
    parser.add_argument('--starts', type=int, default=8)
    parser.add_argument('--out')
    parser.add_argument('--start', default='even', help='the start sequence: even (mirrored) or close (main)')
    parser.add_argument('--device', help='cpu for a small check beside the GPU queue')
    parser.add_argument('--first', type=int, default=2, help='the number of start pairs')
    parser.add_argument('--arms', nargs='*', help='check these arms in place of the usual list')
    parser.add_argument('--later-starts', type=int, help='bank starts of every fit after the first of a shape')
    parser.add_argument('--retry', action='store_true', help='with the second search from a coarse grid when no state passes')
    parser.add_argument('--grid-spacing', type=float, default=0.07, help='metres between the grid starts of the second search (the freeze: 0.015)')
    parser.add_argument('--layouts', help="a file of fixed layouts, as run_round's, for the arms layout:<name> and the start 'kept'")
    args = parser.parse_args()
    settings = X.Settings(device=args.device) if args.device else X.Settings()
    seeds, candidates = D.parse_seeds(args.seeds), S.all_pairs(2)
    if args.layouts:
        D.read_layouts(args.layouts)
    arms = [f'fixed:{args.start}', 'random', 'farthest', 'echo', 'aimed', 'information', 'area_information', 'outline_information']
    arms += [f'{rule}{by}/fixed:{args.start}' for rule in R.GAP_RULES for by in ('', '@image')]
    arms += [f'{rule}@valley' for rule in R.GAP_RULES]
    arms = args.arms or arms
    retry = S.grid_starts(args.grid_spacing) if args.retry else None
    cases = {seed: T.make_case(seed) for seed in seeds}
    open_run = paths(seeds, arms, args.steps, args.starts, cases, settings, candidates, args.start, args.first, retry, args.later_starts)
    blind = paths(seeds, arms, args.steps, args.starts, {seed: Scrambled(case) for seed, case in cases.items()}, settings, candidates, args.start, args.first, retry, args.later_starts)
    picks = sum(len(step) for step in open_run)
    triggered = sum(now['by'] is not None and '/' not in now['by'] and now['by'].partition('@')[0] in R.GAP_RULES for step in open_run for now in step.values())
    for number, (a, b) in enumerate(zip(open_run, blind)):
        for name in a:
            same = (a[name]['pairs'] == b[name]['pairs'] and a[name]['next'] == b[name]['next'] and a[name]['retries'] == b[name]['retries']
                    and np.shape(a[name]['q']) == np.shape(b[name]['q']) and np.allclose(a[name]['q'], b[name]['q'], rtol=0, atol=1e-9))
            if not same:
                print(f'DIFFERENT at step {number}, {name}: {a[name]["pairs"]} -> {a[name]["next"]} against {b[name]["pairs"]} -> {b[name]["next"]}')
                sys.exit(1)
    again = sorted({(name, tuple(now['retries'])) for step in open_run for name, now in step.items() if now['retries']})
    result = dict(seeds=args.seeds, start=args.start, first=args.first, retry=args.retry, later_starts=args.later_starts, grid_spacing=args.grid_spacing if args.retry else None, grid_starts=None if retry is None else len(retry),
                  pools_fitted_again=len([1 for step in open_run for now in step.values() if now['retries']]), fitted_again=[[name, list(stages)] for name, stages in again], arms=arms, steps=args.steps, starts=args.starts, pools_and_picks_compared=picks, gap_rule_picks=int(triggered), same=True)
    print(json.dumps(result))
    if args.out:
        open(args.out, 'w').write(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
