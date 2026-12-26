"""The rules' scores against the ceiling: does a rule rank the candidate pairs as the refits with the truth do?

Owner: investigator-pairs. The ceiling files are investigator-fits' (``results/.../round0/ceiling_<layout>_<seed>.json``):
for each shape and each candidate pair added to a start layout, the errors of the answer after the refit.

    PYTHONPATH=solvers:. python -m experiments.choose_next_pair.compare_ceiling two_wide 0,18 36,54

For each shape the start layout is fitted from the bank, every rule scores the ceiling's own candidates, and three
things are read: the rank correlation of the score with minus the area error after the refit; the area error at the
rule's pick; and the best, the median and the mean of the candidates (the pick made with the truth, an average pick).
The truth is read for the errors only, through the ceiling files.
"""
import argparse
import ast
import glob
import json

import numpy as np
from scipy.stats import spearmanr

from . import fitter as X
from . import report as P
from . import rules as R
from . import run_round as D
from . import scene as S

RULES = ('profiled', 'held', 'raw', 'profiled@image', 'held@image', 'raw@image', 'profiled@valley', 'held@valley', 'raw@valley',
         'information', 'area_information', 'outline_information', 'aimed', 'oracle')


def read(layout):
    rows = []
    for path in sorted(glob.glob(str(D.OUT/'round0'/f'ceiling_{layout}_*.json'))):
        rows += json.loads(open(path).read())
    for row in rows:
        for name in ('errors', 'from_truth_errors', 'final'):
            if isinstance(row.get(name), str):
                row[name] = ast.literal_eval(row[name])
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('layout')
    parser.add_argument('pairs', nargs='+', help='the start layout, each pair as i,j')
    parser.add_argument('--starts', type=int, default=32)
    parser.add_argument('--device', default='cpu', help='small job: the CPU by default')
    args = parser.parse_args()
    start = D.key([list(map(int, p.split(','))) for p in args.pairs])
    rows = read(args.layout)
    seeds = sorted({r['seed'] for r in rows})
    error = lambda r, name: min(r['errors'][name], P.CAP) if r.get('errors') else P.CAP
    round_ = D.Round(seeds, args.starts, X.Settings(device=args.device), truth_start=False)
    table, picked = {}, {}
    for seed in seeds:
        own = [r for r in rows if r['seed'] == seed and r['added'] is not None]
        candidates = np.array([r['added'] for r in own])
        after = {name: np.array([error(r, name) for r in own]) for name in ('area_error', 'image_error')}
        one = (seed, start, None)
        round_.fit([one])
        round_.score([one], candidates, oracle=True)
        scores, said = round_.scores[one], {by: R.judge(round_.pools[one]['pool'], by) for by in ('area', 'image')}
        before = next(error(r, 'area_error') for r in rows if r['seed'] == seed and r['added'] is None)
        table[seed] = dict(before=before, best=float(after['area_error'].min()), median=float(np.median(after['area_error'])),
                           mean=float(after['area_error'].mean()), triggered_area=said['area']['triggered'], triggered_image=said['image']['triggered'],
                           best_pair=candidates[int(np.argmin(after['area_error']))].tolist(), rules={})
        answer = said['area']['first']
        if answer is not None:
            scores['aimed'] = R.aimed_scores(round_.pools[one]['pool'][answer]['q'], np.array(start), candidates)
        for rule in RULES:
            if rule not in scores or not np.isfinite(scores[rule]).any():
                continue
            at = R.pick(scores[rule], candidates, start)
            finite = np.isfinite(scores[rule])
            table[seed]['rules'][rule] = dict(rank=float(spearmanr(scores[rule][finite], -after['area_error'][finite])[0]), pick=candidates[at].tolist(),
                                              area_error=float(after['area_error'][at]), image_error=float(after['image_error'][at]),
                                              place=int((after['area_error'] < after['area_error'][at]).sum()))
        round_.scores.clear()
    out = D.OUT/'round0'/f'rules_against_ceiling_{args.layout}.json'
    out.write_text(json.dumps(table, indent=1))
    values = lambda name: np.array([t[name] for t in table.values()])
    print(f'{len(seeds)} shapes, start {start}: area error before {values("before").mean():.3f}; after the best pick {values("best").mean():.3f}, '
          f'the median pick {values("median").mean():.3f}, an average pick {values("mean").mean():.3f}')
    print(f'triggered by area {values("triggered_area").mean():.2f}, by image {values("triggered_image").mean():.2f}')
    print('| Rule | shapes with a score | mean rank correlation | area error at its pick | less the median pick [95%] | image error at its pick | median place of its pick |')
    print('|---|---|---|---|---|---|---|')
    for rule in RULES:
        own = [(t['rules'][rule], t['median']) for t in table.values() if rule in t['rules']]
        if own:
            d = P.interval([o['area_error']-median for o, median in own])
            print(f'| `{rule}` | {len(own)} | {np.mean([o["rank"] for o, _ in own]):+.2f} | {np.mean([o["area_error"] for o, _ in own]):.3f} | '
                  f'{d[0]:+.3f} [{d[1]:+.3f}, {d[2]:+.3f}] | {np.mean([o["image_error"] for o, _ in own]):.3f} | {np.median([o["place"] for o, _ in own]):.0f} |')


if __name__ == '__main__':
    main()
