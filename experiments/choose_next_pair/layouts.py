"""The best fixed layout of sensor pairs for each number of pairs: a cheap linear shortlist, then real fits.

Owner: layout-helper. Brief: docs/iterations/choose_measurements_actively/03_find_a_rule_for_the_next_pair_on_a_circle/
brief_find_the_best_fixed_layout.md. Layouts are chosen on development seeds 100 to 163 only.

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.layouts shortlist
    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.layouts fit <layouts.json> --seeds 100-123
    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.layouts table --seeds 100-163

``shortlist``: the linear model at the truth. The score of a layout is its predicted area error (``rules.predicted_area_error``
with the weak prior of the rules), cut at ``CAP`` a shape and averaged over the shapes and over turns of the whole layout
(the ring looks the same after a turn, so the turns only make the average steadier). An exchange search over the 630
pairs from random layouts, and every regular layout: n pairs spread evenly, all with one separation.

``fit``: ``run_round.Round`` fits each layout from the same 32 starts a shape, without a warm start. One line a (layout, seed)
goes to ``fits_<part>.jsonl`` (``fits_cpu_<part>.jsonl`` with NEXT_PAIR_DEVICE=cpu); what is there is not fitted again. The answer is chosen without the truth, as in every arm.
"""
import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from experiments.quantify_shape_uncertainty import family as F

from . import fitter as X
from . import rules as R
from . import run_round as RR
from . import scene as S
from . import table as T
from .report import BELOW, CAP

OUT = RR.OUT/('layouts' if S.SETTING == 'as now' else f'layouts_{S.SETTING_TAG}')   # another setting is a separate case
CHOICE, CHECK = range(100, 164), range(164, 200)          # the only seeds this module reads
KEPT = dict(kept=((0, 2), (24, 26)), kept_mirror=((0, 18), (36, 54)))   # start pairs of the sequences; the second has a mirror twin
GRID = 2
MAIN = Path(__file__).with_name('fixed_layouts.json')      # the main setting's choice
STARTS = 32
SETTINGS = X.Settings(gpu_gb=4.)
RETRY = None if S.SETTING == 'as now' else 0.025           # further out: a pool with no passing end is fitted again from the start grid of this spacing
POINTS = 64                                               # outline points of the predicted area error


def canonical(pairs):
    """One name for a layout and its turns and mirror images on the 10-degree grid."""
    best = None
    for turn in range(0, S.ANGLES, GRID):
        for sign in (1, -1):
            moved = tuple(sorted(tuple(sorted(((sign*i+turn) % S.ANGLES, (sign*j+turn) % S.ANGLES))) for i, j in pairs))
            best = moved if best is None or moved < best else best
    return best


def has_twin(pairs):
    """Whether every pair has the same mirror line, (i+j) mod 72: then each shape has an exact twin with the same data.
    The linear score cannot see it."""
    return len({(i+j) % S.ANGLES for i, j in pairs}) == 1


def spread(n, separation, first=0):
    """n pairs whose transmitters are spread evenly (rounded to the grid), every receiver ``separation`` steps on."""
    at = [GRID*round(S.ANGLES*k/n/GRID)+first for k in range(n)]
    return tuple(sorted(tuple(sorted((a % S.ANGLES, (a+separation) % S.ANGLES))) for a in at))


# --- the linear score -------------------------------------------------------------------------------

class Linear:
    def __init__(self, seeds, turns):
        device = 'cpu'                                                           # the GPU is kept for the fits
        model, self.pairs = X.model_of(X.Settings(device=device)), S.all_pairs(1)
        index = np.zeros((S.ANGLES, S.ANGLES), int)
        index[self.pairs[:, 0], self.pairs[:, 1]] = index[self.pairs[:, 1], self.pairs[:, 0]] = np.arange(len(self.pairs))
        self.candidates = S.all_pairs(GRID)
        H, moves = [], []
        for seed in seeds:
            truth = S.numbers(S.draw_truth(seed))
            J = R.pair_rows(model.jacobian_table(truth)[1], self.pairs, T.ETA)
            H.append(np.einsum('crp,crq->cpq', J, J))
            m, now = F.normal_moves(truth, S.FAMILY)[0], S.state(truth)
            t = 2*np.pi*np.arange(F.NODES)/F.NODES
            speed = np.abs(np.exp(1j*np.outer(t, F.STORED))@(1j*F.STORED*now.coefficients))
            every = F.NODES//POINTS
            moves.append((m*(np.sqrt(2/np.pi)*speed*2*np.pi/POINTS/now.area)[:, None])[::every])
            if len(H) == 1:                                                      # this short form against the rules' own
                C = np.linalg.inv(H[0][:3].sum(0)+np.diag(1/R.PRIOR**2))
                short = np.sqrt(np.einsum('sp,pq,sq->s', moves[0], C[:-1, :-1], moves[0])).sum()
                assert abs(short/R.predicted_area_error(C, truth)-1) < 1e-3
        put = lambda a: torch.as_tensor(np.array(a), device=device)
        self.H, self.moves = put(H), put(moves)                                  # (shape, pair, p, p), (shape, point, p-1)
        self.prior = put(np.diag(1/R.PRIOR**2))
        step = np.arange(turns)*(S.ANGLES//turns)
        self.turned = put([index[(self.pairs[:, 0]+k) % S.ANGLES, (self.pairs[:, 1]+k) % S.ANGLES] for k in step])  # (turn, pair)
        self.index = index

    def own(self, pairs):
        pairs = np.asarray(pairs, int).reshape(-1, 2)
        return torch.as_tensor(self.index[pairs[:, 0], pairs[:, 1]], device=self.H.device)

    def information(self, pairs):
        """The summed H of a pair list for every turn and shape: (turn, shape, p, p)."""
        base = self.prior.expand(len(self.turned), len(self.H), -1, -1).clone()
        for column in self.own(pairs):
            base += self.H[:, self.turned[:, column]].transpose(0, 1)
        return base

    def score(self, H):
        """Mean over shapes of the predicted area error, cut at CAP: H (..., shape, p, p) to (...)."""
        p = H.shape[-1]
        L = torch.linalg.cholesky(H)
        right = torch.nn.functional.pad(self.moves, (0, 1)).transpose(1, 2).expand(*H.shape[:-2], p, POINTS)
        error = torch.sqrt((torch.linalg.solve_triangular(L, right, upper=False)**2).sum(-2)).sum(-1)
        return error.clamp(max=CAP).mean(-1)

    def of(self, pairs):
        return float(self.score(self.information(pairs)).mean())

    def add(self, pairs, chunk=48):
        """The score of ``pairs`` with each candidate added: (candidates,)."""
        base, own, out = self.information(pairs), self.own(self.candidates), []
        for low in range(0, len(own), chunk):
            where = self.turned[:, own[low:low+chunk]]                           # (turn, candidate)
            total = base[:, None]+self.H[:, where].permute(1, 2, 0, 3, 4)
            out.append(self.score(total).mean(0))
        return torch.cat(out).cpu().numpy()

    def exchange(self, pairs, fixed=0, sweeps=6):
        """Replace one pair at a time by the best candidate until nothing changes; the first ``fixed`` pairs stay."""
        pairs, best = [tuple(p) for p in pairs], np.inf
        for _ in range(sweeps):
            changed = False
            for slot in range(fixed, len(pairs)):
                rest = pairs[:slot]+pairs[slot+1:]
                scores = self.add(rest)
                for k in np.argsort(scores):
                    if tuple(self.candidates[k].tolist()) not in rest:
                        break
                if scores[k] < best-1e-9:
                    best, changed = float(scores[k]), True
                    pairs[slot] = tuple(self.candidates[k].tolist())
            if not changed:
                break
        return pairs[:fixed]+sorted(pairs[fixed:]), best


def after(linear, pairs, count=40):
    """The best candidates to add to ``pairs`` by the linear score, [(score, pair)], without a layout that has a twin."""
    scores = linear.add(pairs)
    ranked = ((float(scores[k]), tuple(linear.candidates[k].tolist())) for k in np.argsort(scores))
    return [(score, pair) for score, pair in ranked if pair not in pairs and not has_twin([*pairs, pair])][:count]


def shortlist(args):
    """One JSON a call; the calls for different numbers of pairs are independent and can run side by side."""
    started = perf_counter()
    linear, generator = Linear(CHOICE, args.turns), np.random.default_rng(20261226)
    print(f'tables {perf_counter()-started:.0f} s', flush=True)
    main_free = {int(n): p for n, p in json.loads(MAIN.read_text())['layouts']['free'].items()} if args.from_main else {}
    out = dict(setting=S.SETTING, seeds=[CHOICE[0], CHOICE[-1]], turns=args.turns, free={}, regular={}, kept_next={})
    for n in args.numbers:
        found = {}
        begin = [linear.candidates[generator.choice(len(linear.candidates), n, replace=False)].tolist() for _ in range(args.restarts)]
        for pairs in begin+([main_free[n]] if n in main_free else []):
            pairs, score = linear.exchange(pairs)
            if not has_twin(pairs):
                found[canonical(pairs)] = score
        out['free'][n] = sorted(([score, pairs] for pairs, score in found.items()))
        out['regular'][n] = sorted([linear.of(spread(n, d)), d, spread(n, d)] for d in range(GRID, S.ANGLES//2+1, GRID) if not has_twin(spread(n, d)))
        print(f'n={n} {perf_counter()-started:.0f} s\n  free', *(f'{s:.4f} {p}' for s, p in out['free'][n][:4]), sep='\n    ')
        if n in main_free:
            print(f'  the main setting\'s layout {linear.of(main_free[n]):.4f} {canonical(main_free[n])}')
        print('  regular (score, separation)', [(round(s, 4), d) for s, d, _ in out['regular'][n]], flush=True)
    for start in args.kept:                                                      # the linear greedy sequence from each start
        pairs, out['kept_next'][start] = list(KEPT[start]), {}
        for n in range(3, 7):
            best = after(linear, pairs)
            out['kept_next'][start][n] = dict(before=list(pairs), best=best)
            print(f'{start} n={n}', [(round(s, 4), p) for s, p in best[:10]], flush=True)
            pairs.append(best[0][1])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/f'shortlist{args.tag}.json').write_text(json.dumps(out))
    print(f'{perf_counter()-started:.0f} s')


# --- real fits --------------------------------------------------------------------------------------

def name(pairs):
    return ' '.join(f'{i}-{j}' for i, j in sorted(tuple(p) for p in pairs))


def kept_rows():
    """One row a (layout, seed). With ``RETRY`` on, a row that had the second search replaces one that had not."""
    rows = [json.loads(line) for path in sorted(OUT.glob('fits*.jsonl')) for line in path.read_text().splitlines()]
    return list({(r['layout'], r['seed']): r for r in sorted(rows, key=lambda r: r.get('retried', False))}.values())


def whole(row):
    """Whether a row is what the rules of its setting ask for: a pool with no passing end needs the second search."""
    return RETRY is None or row['passing'] > 0 or row.get('retried', False)


def fit(layouts, seeds, own=0, parts=1, tag=''):
    """Fit each layout on each seed; rows that exist are skipped. ``parts`` processes share the jobs, each with a file of its own."""
    if not set(seeds) <= set(CHOICE) | set(CHECK):
        raise ValueError('Only seeds 100 to 199 are read here.')
    done, layouts = {(r['layout'], r['seed']) for r in kept_rows() if whole(r)}, [RR.key(sorted(map(tuple, p))) for p in layouts]
    round_ = RR.Round(seeds, STARTS, SETTINGS)
    if RETRY is not None:
        round_.retry_bank = S.grid_starts(RETRY)
    todo = [(seed, pairs, None) for pairs in dict.fromkeys(layouts) for seed in seeds if (name(pairs), seed) not in done]
    todo.sort(key=lambda one: len(one[1]))                                       # a batch is padded to its longest list
    todo = todo[own::parts]
    cpu, started = SETTINGS.device == 'cpu', perf_counter()
    each = 4 if cpu else RR.FITS//(STARTS+1)
    for low in range(0, len(todo), each):
        part = todo[low:low+each]
        round_.fit(part)
        with (OUT/f'fits_{"cpu_" if cpu else ""}{tag}{own}.jsonl').open('a') as file:
            for one in part:
                row = round_.row(one)
                file.write(json.dumps(dict(row, layout=name(one[1]), retried=round_.pools[one].get('retried', False)))+'\n')
        round_.pools.clear()
    print(f'{len(todo)} jobs in {perf_counter()-started:.0f} s', flush=True)


def table(layouts, seeds):
    """Per layout: shapes, mean, median and share below 0.10 of the area error, mean image error, stuck share.

    ``found`` is the mean with the fit from the truth in place of a stuck search's answer: a diagnosis that reads the
    truth, to tell what a layout measures from what the search misses. No layout is chosen by it."""
    at = {(r['layout'], r['seed']): r for r in kept_rows()}
    out = []
    for pairs in layouts:
        rows = [at[name(pairs), s] for s in seeds if (name(pairs), s) in at]
        if not rows:
            continue
        area, image = (np.array([min(r['answer'][k], CAP) if 'answer' in r else CAP for r in rows]) for k in ('area_error', 'image_error'))
        found = np.array([min(r['truth_start']['area_error'], CAP) if r.get('stuck', False) else a for r, a in zip(rows, area)])
        out.append(dict(layout=name(pairs), n=len(pairs), shapes=len(rows), mean=area.mean(), found=found.mean(), se=area.std(ddof=1)/np.sqrt(len(area)), median=np.median(area),
                        below=(area < BELOW).mean(), image=image.mean(), stuck=np.mean([r.get('stuck', False) for r in rows]),
                        retried=np.mean([r.get('retried', False) for r in rows]), no_pass=np.mean([r['passing'] == 0 for r in rows]), whole=all(map(whole, rows))))
    return sorted(out, key=lambda r: (r['n'], -r['shapes'], r['mean']))


def show(rows):
    print('| n | layout | shapes | area mean (s.e.) | median | below 0.10 | image mean | stuck | area mean if found | second search | no passing end |\n|---|---|---|---|---|---|---|---|---|---|---|')
    for r in rows:
        print(f'| {r["n"]} | {r["layout"]} | {r["shapes"]} | {r["mean"]:.3f} ({r["se"]:.3f}) | {r["median"]:.3f} | {r["below"]:.2f} | {r["image"]:.3f} | {r["stuck"]:.2f} | {r["found"]:.3f} | {r["retried"]:.2f} | {r["no_pass"]:.2f}{"" if r["whole"] else " (second search missing)"} |')


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest='command', required=True)
    one = commands.add_parser('shortlist')
    one.add_argument('--turns', type=int, default=12)
    one.add_argument('--restarts', type=int, default=8)
    one.add_argument('--numbers', type=int, nargs='*', default=[2, 3, 4, 5, 6])
    one.add_argument('--kept', nargs='*', default=list(KEPT))
    one.add_argument('--from-main', action='store_true', help='start an exchange from the main setting\'s free layout too')
    one.add_argument('--tag', default='')
    for command in ('fit', 'table'):
        one = commands.add_parser(command)
        one.add_argument('layouts', nargs='?', help='a JSON file with a list of pair lists; for table: all that were fitted by default')
        one.add_argument('--seeds', default='100-163')
        one.add_argument('--part', default='0/1', help='k/m: this process fits every m-th job from the k-th')
        one.add_argument('--tag', default='', help='in the name of the output file: launches that overlap need different ones')
    args = parser.parse_args()
    if args.command == 'shortlist':
        return shortlist(args)
    layouts = json.loads(open(args.layouts).read()) if args.layouts else [
        [tuple(map(int, p.split('-'))) for p in text.split()] for text in dict.fromkeys(r['layout'] for r in kept_rows())]
    seeds = RR.parse_seeds(args.seeds)
    if args.command == 'fit':
        return fit(layouts, seeds, *map(int, args.part.split('/')), args.tag)
    show(table(layouts, seeds))


if __name__ == '__main__':
    main()
